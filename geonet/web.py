"""Local-only Flask dashboard and JSON routes."""

import hmac
import os
import secrets

from flask import Flask, jsonify, render_template, request, session
from dotenv import load_dotenv
from werkzeug.exceptions import HTTPException

from .services import ServiceError, inspect_device, lookup_ip, send_webex
from .readiness import VERSION, readiness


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
        return render_template("index.html", csrf=session["csrf"], version=VERSION, readiness=readiness(app.config),
            webex_ready=bool(app.config["WEBEX_ACCESS_TOKEN"] and app.config["WEBEX_ROOM_ID"]),
            netconf_ready=bool(app.config["NETCONF_HOST"] and app.config["NETCONF_USERNAME"] and app.config["NETCONF_PASSWORD"]))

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
        result = lookup_ip(data.get("ip"), app.config["IPAPI_KEY"])
        session["lookup"] = result
        return jsonify(result)

    @app.post("/api/notify")
    def notify():
        # Use only the signed session's last result, not arbitrary client-supplied message text.
        result = session.get("lookup")
        if not result:
            raise ServiceError("Complete a successful lookup before sending a summary.", 400)
        return jsonify(send_webex(result, app.config["WEBEX_ACCESS_TOKEN"], app.config["WEBEX_ROOM_ID"]))

    @app.post("/api/device")
    def device():
        return jsonify(inspect_device(app.config))

    return app
