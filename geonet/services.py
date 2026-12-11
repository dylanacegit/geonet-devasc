"""Service logic. Import external clients lazily so pure unit tests stay offline."""

from datetime import datetime, timezone
from ipaddress import ip_address
import math
from urllib.parse import parse_qs, urlsplit
from xml.etree import ElementTree as ET


class ServiceError(Exception):
    def __init__(self, message, status=502):
        super().__init__(message)
        self.status = status


def public_ip(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 64:
        raise ServiceError("Enter a public IPv4 or IPv6 address.", 400)
    try:
        address = ip_address(value.strip())
    except ValueError as exc:
        raise ServiceError("The IP address format is invalid.", 400) from exc
    if ("%" in value or not address.is_global or address.is_multicast
            or address.is_reserved or address.is_loopback or address.is_link_local
            or getattr(address, "ipv4_mapped", None) is not None):
        raise ServiceError("Use a globally routable public IP address.", 400)
    return str(address)


def text_field(value):
    return value[:256] if isinstance(value, str) else None


def coordinate(value, limit):
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and -limit <= number <= limit else None


def request_json(method, url, **kwargs):
    """HTTPS-only, bounded response, no redirects or automatic POST retries."""
    import requests
    if not url.startswith("https://"):
        raise ServiceError("External requests require HTTPS.", 500)
    try:
        with requests.request(method, url, timeout=(5, 15), stream=True,
                              allow_redirects=False, **kwargs) as response:
            if response.status_code == 429:
                raise ServiceError("Service request limit reached. Please try again later.", 429)
            if response.status_code in (401, 403):
                raise ServiceError("Service access was denied. Check its account settings.")
            if not 200 <= response.status_code < 300:
                raise ServiceError("The external service could not complete the request.")
            body = bytearray()
            for chunk in response.iter_content(8192):
                body.extend(chunk)
                if len(body) > 131072:
                    raise ServiceError("The service response exceeded the permitted size.")
            import json
            result = json.loads(body)
            if not isinstance(result, dict):
                raise ServiceError("The service returned an unexpected response format.")
            return result
    except ServiceError:
        raise
    except requests.Timeout as exc:
        raise ServiceError("The service timed out. Please try again.", 504) from exc
    except (requests.RequestException, ValueError, UnicodeError) as exc:
        raise ServiceError("The service could not be reached or returned invalid data.") from exc


def lookup_ip(value, api_key="", transport=None):
    address = public_ip(value)
    send = transport or request_json
    params = {"key": api_key} if api_key else {}
    payload = send("GET", f"https://ipapi.co/{address}/json/", params=params,
                   headers={"Accept": "application/json", "User-Agent": "GeoNet/0.1 (academic project)"})
    if not isinstance(payload, dict) or payload.get("error"):
        raise ServiceError("The provider has no usable lookup result for this address.")
    try:
        returned = ip_address(payload.get("ip", ""))
    except ValueError as exc:
        raise ServiceError("The provider returned an invalid IP address.") from exc
    if returned != ip_address(address):
        raise ServiceError("The provider response did not match the requested address.")
    result = {"ip": address, "version": f"IPv{ip_address(address).version}",
              "latitude": coordinate(payload.get("latitude"), 90),
              "longitude": coordinate(payload.get("longitude"), 180),
              "looked_up_at": datetime.now(timezone.utc).isoformat(), "source": "ipapi.co"}
    for name in ("city", "region", "country_name", "timezone", "asn", "org"):
        result[name] = text_field(payload.get(name))
    return result


def build_summary(result):
    fields = [("IP", result["ip"]), ("Version", result["version"]),
              ("City", result.get("city")), ("Region", result.get("region")),
              ("Country", result.get("country_name")), ("Network", result.get("org")),
              ("ASN", result.get("asn")), ("Timezone", result.get("timezone")),
              ("Latitude", result.get("latitude")), ("Longitude", result.get("longitude"))]
    lines = ["GeoNet lookup summary"]
    for label, value in fields:
        safe = "Unavailable" if value is None else str(value).replace("\r", " ").replace("\n", " ")
        lines.append(f"{label}: {safe}")
    lines.append("Approximate IP-based location; not a verified physical address.")
    return "\n".join(lines)


def send_webex(result, token, room_id, transport=None):
    if not token or not room_id:
        raise ServiceError("Webex is not configured. Set the server token and space ID.", 503)
    send = transport or request_json
    payload = send("POST", "https://webexapis.com/v1/messages",
                   headers={"Authorization": f"Bearer {token}"},
                   json={"roomId": room_id, "text": build_summary(result)})
    if not isinstance(payload, dict) or not isinstance(payload.get("id"), str) or not payload["id"]:
        raise ServiceError("Webex did not confirm message creation. Check the space before retrying.")
    return {"message_id": payload["id"]}


IF_NS = "urn:ietf:params:xml:ns:yang:ietf-interfaces"
NETCONF_NS = "urn:ietf:params:xml:ns:netconf:base:1.0"
IF_FILTER = (f'<filter xmlns="{NETCONF_NS}" type="subtree"><interfaces xmlns="{IF_NS}"/>'
             f'<interfaces-state xmlns="{IF_NS}"/></filter>')


def supports_interfaces(capabilities):
    for item in capabilities:
        cap = str(item)
        if cap.split("?", 1)[0] == IF_NS or "ietf-interfaces" in parse_qs(urlsplit(cap).query).get("module", []):
            return True
    return False


def parse_interfaces(xml):
    if not isinstance(xml, str) or len(xml) > 2_000_000 or "<!DOCTYPE" in xml.upper() or "<!ENTITY" in xml.upper():
        raise ServiceError("The device returned unsupported or oversized XML.")
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as exc:
        raise ServiceError("The device returned invalid XML.") from exc
    ns = {"if": IF_NS}
    interfaces = {}
    for interface in root.findall(".//if:interface", ns):
        name = interface.findtext("if:name", namespaces=ns)
        if not name:
            continue
        if len(interfaces) >= 500 and name not in interfaces:
            raise ServiceError("The interface inventory exceeds the single-device limit.")
        item = interfaces.setdefault(name, {"name": name[:256], "description": None,
                    "type": None, "enabled": None, "admin_status": None, "oper_status": None})
        for key, tag in (("description", "description"), ("type", "type"),
                         ("enabled", "enabled"), ("admin_status", "admin-status"),
                         ("oper_status", "oper-status")):
            value = interface.findtext(f"if:{tag}", namespaces=ns)
            if value is not None:
                item[key] = value[:256]
    return sorted(interfaces.values(), key=lambda item: item["name"])


def inspect_device(config, connector=None):
    if not all(config.get(key) for key in ("NETCONF_HOST", "NETCONF_USERNAME", "NETCONF_PASSWORD")):
        raise ServiceError("NETCONF is not configured. Enter your sandbox connection details on the server.", 503)
    if connector is None:
        try:
            from ncclient import manager
        except ImportError as exc:
            raise ServiceError("The ncclient dependency is not installed.", 503) from exc
        connector = manager.connect
    try:
        port, timeout = int(config.get("NETCONF_PORT", 830)), int(config.get("NETCONF_TIMEOUT", 15))
        if not 1 <= port <= 65535 or not 1 <= timeout <= 120:
            raise ValueError
    except (TypeError, ValueError) as exc:
        raise ServiceError("Invalid NETCONF port or timeout configuration.", 503) from exc
    try:
        with connector(host=config["NETCONF_HOST"], port=port,
                       username=config["NETCONF_USERNAME"], password=config["NETCONF_PASSWORD"],
                       hostkey_verify=True, allow_agent=False, look_for_keys=False,
                       timeout=timeout) as device:
            capabilities = list(map(str, device.server_capabilities))
            if not supports_interfaces(capabilities):
                raise ServiceError("This device does not advertise the ietf-interfaces model.", 422)
            reply = device.get(filter=IF_FILTER)
            return {"interfaces": parse_interfaces(reply.data_xml),
                    "model": "ietf-interfaces", "operation": "get", "read_only": True,
                    "retrieved_at": datetime.now(timezone.utc).isoformat()}
    except ServiceError:
        raise
    except Exception as exc:
        # Do not expose credentials, raw RPC responses, or transport details to the browser.
        raise ServiceError("NETCONF retrieval failed. Check sandbox access, credentials, and the verified SSH host key.") from exc
