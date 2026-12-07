"""Local-only Flask dashboard and JSON routes."""

import hmac
import os
import secrets

from flask import Flask, jsonify, render_template, request, session
from dotenv import load_dotenv
from werkzeug.exceptions import HTTPException

from .services import ServiceError, inspect_device, lookup_ip, send_webex
from .readiness import VERSION, readiness
from . import demo


def create_app(test_config=None):
    load_dotenv()
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=secrets.token_hex(32), MAX_CONTENT_LENGTH=4096,
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict",
        TRUSTED_HOSTS=["localhost", "127.0.0.1"],
        IPAPI_KEY=os.getenv("IPAPI_KEY", ""),
        WEBEX_ACCESS_TOKEN=os.getenv("WEBEX_ACCESS_TOKEN", ""),
        WEBEX_ROOM_ID=os.getenv("WEBEX_ROOM_ID", ""),
        NETCONF_HOST=os.getenv("NETCONF_HOST", ""),
        NETCONF_PORT=os.getenv("NETCONF_PORT", "830"),
        NETCONF_USERNAME=os.getenv("NETCONF_USERNAME", ""),
        NETCONF_PASSWORD=os.getenv("NETCONF_PASSWORD", ""),
        NETCONF_TIMEOUT=os.getenv("NETCONF_TIMEOUT", "15"),
        GEONET_DEMO=os.getenv("GEONET_DEMO", "false").lower() == "true",
    )
    if test_config:
        app.config.update(test_config)

    @app.before_request
    def verify_request():
        if request.method == "POST":
            expected, supplied = session.get("csrf", ""), request.headers.get("X-CSRF-Token", "")
            if not expected or not supplied.isascii() or not hmac.compare_digest(expected, supplied):
                return jsonify(error="Refresh the page before continuing."), 403
            if not request.is_json:
                return jsonify(error="A JSON request is required."), 415

    @app.after_request
    def headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        if request.path.startswith("/api/") or request.path == "/":
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(ServiceError)
    def service_error(error):
        return jsonify(error=str(error)), error.status

    @app.errorhandler(HTTPException)
    def http_error(error):
        if request.path.startswith("/api/"):
            return jsonify(error=error.description), error.code
        return error

    @app.get("/")
    def index():
        session.setdefault("csrf", secrets.token_urlsafe(32))
        current = readiness(app.config)
        return render_template("index.html", csrf=session["csrf"], version=VERSION, readiness=current,
            demo_mode=app.config["GEONET_DEMO"],
            webex_ready=app.config["GEONET_DEMO"] or current["webex"]["configured"],
            netconf_ready=app.config["GEONET_DEMO"] or current["netconf"]["configured"])

    @app.get("/health")
    def health():
        return jsonify(status="ok", application="GeoNet", version=VERSION)

    @app.get("/api/status")
    def configuration_status():
        return jsonify(readiness(app.config))

    @app.post("/api/lookup")
    def lookup():
        session.pop("lookup", None)
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            raise ServiceError("Send an object containing an IP address.", 400)
        result = demo.lookup(data.get("ip")) if app.config["GEONET_DEMO"] else lookup_ip(data.get("ip"), app.config["IPAPI_KEY"])
        session["lookup"] = result
        return jsonify(result)

    @app.get("/api/export")
    def export_lookup():
        result = session.get("lookup")
        if not result:
            raise ServiceError("Complete a successful lookup before exporting.", 400)
        response = jsonify(application="GeoNet", version=VERSION,
                           mode="demo" if app.config["GEONET_DEMO"] else "live", lookup=result)
        response.headers["Content-Disposition"] = 'attachment; filename="geonet-lookup.json"'
        return response

    @app.post("/api/notify")
    def notify():
        # Use only the signed session's last result, not arbitrary client-supplied message text.
        result = session.get("lookup")
        if not result:
            raise ServiceError("Complete a successful lookup before sending a summary.", 400)
        if app.config["GEONET_DEMO"]:
            return jsonify(demo.notification(result))
        return jsonify(send_webex(result, app.config["WEBEX_ACCESS_TOKEN"], app.config["WEBEX_ROOM_ID"]))

    @app.post("/api/device")
    def device():
        if app.config["GEONET_DEMO"]:
            return jsonify(demo.device())
        return jsonify(inspect_device(app.config))

    return app
