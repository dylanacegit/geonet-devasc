"""Explicitly synthetic rehearsal data. No external service is contacted here."""
from datetime import datetime, timezone
from ipaddress import ip_address
from .services import ServiceError, public_ip, parse_interfaces, build_summary

SAMPLE_IPS = ("8.8.8.8", "2606:4700:4700::1111", "8.8.4.4")


def lookup(value):
    address = public_ip(value)
    if address not in SAMPLE_IPS:
        raise ServiceError("Demo mode supports 8.8.8.8, 2606:4700:4700::1111, and 8.8.4.4 only.", 422)
    missing = address == "8.8.4.4"
    return {"ip": address, "version": f"IPv{ip_address(address).version}",
            "city": "Sample city", "region": "Sample region", "country_name": "Sample country",
            "timezone": "Etc/UTC", "org": "Synthetic demonstration network", "asn": None,
            "latitude": None if missing else 14.60, "longitude": None if missing else 120.98,
            "source": "Synthetic demo fixture (not ipapi.co)", "simulated": True,
            "looked_up_at": datetime.now(timezone.utc).isoformat()}


def device():
    # Exercise the same YANG-aware parser as a live NETCONF response.
    xml = '''<data><interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
      <interface><name>GigabitEthernet1</name><description>DEMO management interface</description><enabled>true</enabled></interface>
      <interface><name>Loopback100</name><description>DEMO loopback</description><enabled>false</enabled></interface>
      </interfaces><interfaces-state xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
      <interface><name>GigabitEthernet1</name><admin-status>up</admin-status><oper-status>up</oper-status></interface>
      <interface><name>Loopback100</name><admin-status>down</admin-status><oper-status>down</oper-status></interface>
      </interfaces-state></data>'''
    return {"interfaces": parse_interfaces(xml), "model": "ietf-interfaces", "operation": "fixture",
            "read_only": True, "simulated": True, "retrieved_at": datetime.now(timezone.utc).isoformat()}


def notification(result):
    return {"simulated": True, "sent": False,
            "preview": "DEMO PREVIEW — NO MESSAGE SENT\n" + build_summary(result)}
