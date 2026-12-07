import importlib.util
import unittest
from unittest.mock import patch

WEB_DEPS = all(importlib.util.find_spec(name) for name in ("flask", "dotenv"))


@unittest.skipUnless(WEB_DEPS, "Install requirements-dev.txt to run Flask route tests")
class DashboardTests(unittest.TestCase):
    def setUp(self):
        from geonet.web import create_app
        self.app = create_app({"TESTING":True, "SECRET_KEY":"tests-only", "WEBEX_ACCESS_TOKEN":"", "WEBEX_ROOM_ID":"", "NETCONF_HOST":"", "NETCONF_USERNAME":"", "NETCONF_PASSWORD":""})
        self.client = self.app.test_client()
        self.client.get("/")
        with self.client.session_transaction() as session:
            self.headers = {"X-CSRF-Token":session["csrf"]}

    def test_dashboard_has_accessible_lookup_and_no_credentials(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Public IP lookup", response.data)
        self.assertNotIn(b"tests-only", response.data)

    def test_lookup_rejects_missing_csrf(self):
        self.assertEqual(self.client.post("/api/lookup", json={"ip":"8.8.8.8"}).status_code, 403)

    def test_lookup_rejects_non_object(self):
        response = self.client.post("/api/lookup", json=["8.8.8.8"], headers=self.headers)
        self.assertEqual(response.status_code, 400)

    def test_untrusted_host_rejected(self):
        self.assertEqual(self.client.get("/", headers={"Host":"attacker.example"}).status_code, 400)

    def test_notification_requires_successful_lookup(self):
        with patch("geonet.web.send_webex") as send:
            response = self.client.post("/api/notify", json={}, headers=self.headers)
        self.assertEqual(response.status_code, 400)
        send.assert_not_called()

    def test_notification_uses_session_result_not_client_text(self):
        result = {"ip":"8.8.8.8", "version":"IPv4"}
        with patch("geonet.web.lookup_ip", return_value=result):
            self.client.post("/api/lookup", json={"ip":"8.8.8.8"}, headers=self.headers)
        with patch("geonet.web.send_webex", return_value={"message_id":"test"}) as send:
            response = self.client.post("/api/notify", json={"text":"arbitrary", "roomId":"other"}, headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(send.call_args.args[0], result)

    def test_failed_lookup_clears_previous_result(self):
        from geonet.services import ServiceError
        with self.client.session_transaction() as session:
            session["lookup"] = {"ip":"8.8.8.8", "version":"IPv4"}
        with patch("geonet.web.lookup_ip", side_effect=ServiceError("Invalid", 400)):
            self.client.post("/api/lookup", json={"ip":"bad"}, headers=self.headers)
        with self.client.session_transaction() as session:
            self.assertNotIn("lookup", session)

    def test_device_not_configured(self):
        response = self.client.post("/api/device", json={}, headers=self.headers)
        self.assertEqual(response.status_code, 503)


if __name__ == "__main__":
    unittest.main()
