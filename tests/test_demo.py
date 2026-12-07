import importlib.util
import unittest
from unittest.mock import patch
from geonet import demo
from geonet.services import ServiceError


class DemoDataTests(unittest.TestCase):
    def test_ipv4_and_ipv6_are_explicitly_synthetic(self):
        for address in demo.SAMPLE_IPS[:2]:
            result = demo.lookup(address)
            self.assertTrue(result["simulated"])
            self.assertIn("Synthetic", result["source"])

    def test_missing_coordinates_scenario(self):
        self.assertIsNone(demo.lookup("8.8.4.4")["latitude"])

    def test_non_global_address_is_still_rejected(self):
        with self.assertRaises(ServiceError) as caught:
            demo.lookup("192.168.1.1")
        self.assertEqual(caught.exception.status, 400)

    def test_other_addresses_do_not_silently_get_fake_data(self):
        with self.assertRaises(ServiceError) as caught:
            demo.lookup("1.1.1.1")
        self.assertEqual(caught.exception.status, 422)

    def test_sample_xml_exercises_real_parser(self):
        result = demo.device()
        self.assertTrue(result["simulated"])
        self.assertEqual(result["interfaces"][0]["oper_status"], "up")
        self.assertEqual(result["interfaces"][1]["enabled"], "false")

    def test_notification_has_no_delivery_receipt(self):
        result = demo.notification(demo.lookup("8.8.8.8"))
        self.assertFalse(result["sent"])
        self.assertNotIn("message_id", result)
        self.assertIn("NO MESSAGE SENT", result["preview"])


@unittest.skipUnless(all(importlib.util.find_spec(n) for n in ("flask", "dotenv")), "Install web dependencies")
class DemoRouteTests(unittest.TestCase):
    def setUp(self):
        from geonet.web import create_app
        self.app = create_app({"TESTING": True, "GEONET_DEMO": True, "SECRET_KEY": "test-demo"})
        self.client = self.app.test_client()
        self.client.get("/")
        with self.client.session_transaction() as session:
            self.headers = {"X-CSRF-Token": session["csrf"]}

    def test_demo_cannot_call_live_services_even_when_credentials_exist(self):
        self.app.config.update(WEBEX_ACCESS_TOKEN="configured", WEBEX_ROOM_ID="configured",
                               NETCONF_HOST="configured", NETCONF_USERNAME="configured", NETCONF_PASSWORD="configured")
        with patch("geonet.web.lookup_ip") as lookup, patch("geonet.web.inspect_device") as device, patch("geonet.web.send_webex") as send:
            for endpoint, payload in (("lookup", {"ip":"8.8.8.8"}), ("device", {}), ("notify", {})):
                response = self.client.post(f"/api/{endpoint}", json=payload, headers=self.headers)
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.json["simulated"])
            for mocked in (lookup, device, send): mocked.assert_not_called()

    def test_demo_banner_and_preview_are_visible(self):
        response = self.client.get("/")
        self.assertIn(b"DEMO MODE", response.data)
        self.assertIn(b"Preview Webex summary", response.data)
        self.assertEqual(self.client.get("/api/status").json["mode"], "demo")

    def test_export_is_labeled_and_requires_a_result(self):
        self.assertEqual(self.client.get("/api/export").status_code, 400)
        self.client.post("/api/lookup", json={"ip":"8.8.8.8"}, headers=self.headers)
        response = self.client.get("/api/export")
        self.assertEqual(response.json["mode"], "demo")
        self.assertTrue(response.json["lookup"]["simulated"])
        self.assertIn("attachment", response.headers["Content-Disposition"])

    def test_failed_lookup_removes_export_and_preview(self):
        self.client.post("/api/lookup", json={"ip":"8.8.8.8"}, headers=self.headers)
        self.client.post("/api/lookup", json={"ip":"bad"}, headers=self.headers)
        self.assertEqual(self.client.get("/api/export").status_code, 400)
        self.assertEqual(self.client.post("/api/notify", json={}, headers=self.headers).status_code, 400)

    def test_request_cannot_enable_demo_mode(self):
        self.app.config["GEONET_DEMO"] = False
        with patch("geonet.web.lookup_ip", return_value={"ip":"8.8.8.8", "source":"test"}) as live:
            self.client.post("/api/lookup", json={"ip":"8.8.8.8", "demo":True}, headers=self.headers)
        live.assert_called_once()
