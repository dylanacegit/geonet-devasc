import unittest
from geonet.readiness import readiness


class ReadinessTests(unittest.TestCase):
    def test_missing_configuration_is_not_ready(self):
        status = readiness({})
        self.assertFalse(status["netconf"]["configured"])
        self.assertFalse(status["webex"]["configured"])
        self.assertTrue(status["geolocation"]["configured"])

    def test_partial_and_blank_configuration_is_not_ready(self):
        status = readiness({"NETCONF_HOST":"lab", "NETCONF_USERNAME":"user", "NETCONF_PASSWORD":" ",
                            "WEBEX_ACCESS_TOKEN":"token"})
        self.assertFalse(status["netconf"]["configured"])
        self.assertFalse(status["webex"]["configured"])

    def test_configured_services_remain_unverified(self):
        status = readiness({"NETCONF_HOST":"lab", "NETCONF_USERNAME":"user", "NETCONF_PASSWORD":"secret",
                            "WEBEX_ACCESS_TOKEN":"token", "WEBEX_ROOM_ID":"room"})
        for name in ("netconf", "webex"):
            self.assertTrue(status[name]["configured"])
            self.assertFalse(status[name]["verified"])
