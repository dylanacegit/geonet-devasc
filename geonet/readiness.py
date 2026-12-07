"""Configuration status only: configured never means a live connection was tested."""
from pathlib import Path

VERSION = (Path(__file__).resolve().parents[1] / "VERSION").read_text().strip()


def readiness(config):
    def configured(keys):
        return all(str(config.get(key, "")).strip() for key in keys)

    return {
        "version": VERSION,
        "mode": "demo" if config.get("GEONET_DEMO") else "live",
        "geolocation": {"configured": True, "verified": False,
                        "detail": "ipapi.co HTTPS lookup; availability is checked on each lookup."},
        "netconf": {"configured": configured(("NETCONF_HOST", "NETCONF_USERNAME", "NETCONF_PASSWORD")),
                    "verified": False, "detail": "Requires a current sandbox and verified SSH host key."},
        "webex": {"configured": configured(("WEBEX_ACCESS_TOKEN", "WEBEX_ROOM_ID")),
                  "verified": False, "detail": "Requires an authorized token and designated space."},
    }
