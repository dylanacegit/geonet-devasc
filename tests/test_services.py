import unittest
from unittest.mock import MagicMock, Mock

from geonet.services import (IF_NS, ServiceError, build_summary, coordinate,
    inspect_device, lookup_ip, parse_interfaces, public_ip, send_webex,
    supports_interfaces)


class AddressTests(unittest.TestCase):
    def test_public_ipv4(self):
        self.assertEqual(public_ip(" 8.8.8.8 "), "8.8.8.8")

    def test_public_ipv6_is_canonicalized(self):
        self.assertEqual(public_ip("2001:4860:4860:0:0:0:0:8888"), "2001:4860:4860::8888")

    def test_invalid_and_non_global_addresses(self):
        for value in (None, "", 1234, "example.com", "999.1.1.1", "10.0.0.1",
                      "127.0.0.1", "169.254.1.2", "100.64.0.1", "192.0.2.1",
                      "224.0.0.1", "::1", "fe80::1", "fc00::1", "ff02::1",
                      "2001:db8::1", "2001:4860::1%eth0", "::ffff:8.8.8.8"):
            with self.subTest(value=value), self.assertRaises(ServiceError) as error:
                public_ip(value)
            self.assertEqual(error.exception.status, 400)

    def test_coordinates_reject_bad_and_out_of_range_values(self):
        for value in (True, "not-a-number", "NaN", float("inf"), 91, -91, []):
            with self.subTest(value=value):
                self.assertIsNone(coordinate(value, 90))
        self.assertEqual(coordinate(0, 90), 0)
        self.assertEqual(coordinate("-90", 90), -90)


class LookupTests(unittest.TestCase):
    def test_calls_explicit_https_endpoint(self):
        transport = Mock(return_value={"ip":"8.8.8.8", "city":"Mountain View", "latitude":0, "longitude":0})
        result = lookup_ip("8.8.8.8", transport=transport)
        self.assertEqual(transport.call_args.args, ("GET", "https://ipapi.co/8.8.8.8/json/"))
        self.assertEqual(result["version"], "IPv4")
        self.assertEqual(result["latitude"], 0)
        self.assertEqual(result["city"], "Mountain View")
        self.assertIsNone(result["org"])

    def test_invalid_input_never_contacts_provider(self):
        transport = Mock()
        with self.assertRaises(ServiceError):
            lookup_ip("10.1.1.1", transport=transport)
        transport.assert_not_called()

    def test_ipv6_response_normalization(self):
        result = lookup_ip("2001:4860:4860::8888", transport=Mock(return_value={"ip":"2001:4860:4860:0:0:0:0:8888"}))
        self.assertEqual(result["version"], "IPv6")

    def test_provider_error_and_mismatched_response_rejected(self):
        for response in ({"error":True}, {"ip":"1.1.1.1"}, {"ip":"bad"}, [], {}):
            with self.subTest(response=response), self.assertRaises(ServiceError):
                lookup_ip("8.8.8.8", transport=Mock(return_value=response))

    def test_missing_location_is_not_fabricated(self):
        result = lookup_ip("8.8.8.8", transport=Mock(return_value={"ip":"8.8.8.8"}))
        self.assertIsNone(result["latitude"])
        self.assertIsNone(result["country_name"])

    def test_timeout_preserves_error_status(self):
        with self.assertRaises(ServiceError) as error:
            lookup_ip("8.8.8.8", transport=Mock(side_effect=ServiceError("Timeout", 504)))
        self.assertEqual(error.exception.status, 504)


class WebexTests(unittest.TestCase):
    def setUp(self):
        self.result = {"ip":"8.8.8.8", "version":"IPv4", "city":"City\nInjected label", "latitude":0}

    def test_summary_preserves_zero_and_sanitizes_newlines(self):
        summary = build_summary(self.result)
        self.assertIn("Latitude: 0", summary)
        self.assertIn("City: City Injected label", summary)
        self.assertIn("Country: Unavailable", summary)

    def test_missing_configuration_never_sends(self):
        transport = Mock()
        with self.assertRaises(ServiceError) as error:
            send_webex(self.result, "", "", transport=transport)
        self.assertEqual(error.exception.status, 503)
        transport.assert_not_called()

    def test_sends_to_only_configured_space(self):
        transport = Mock(return_value={"id":"message-123"})
        actual = send_webex(self.result, "unit-test-token", "unit-test-room", transport=transport)
        self.assertEqual(actual, {"message_id":"message-123"})
        self.assertEqual(transport.call_args.kwargs["json"]["roomId"], "unit-test-room")
        self.assertEqual(transport.call_args.args, ("POST", "https://webexapis.com/v1/messages"))

    def test_missing_confirmation_is_not_success(self):
        with self.assertRaises(ServiceError):
            send_webex(self.result, "test", "test", transport=Mock(return_value={}))


class NetconfTests(unittest.TestCase):
    def setUp(self):
        self.xml = f'<data><interfaces xmlns="{IF_NS}"><interface><name>GigabitEthernet1</name><enabled>true</enabled></interface></interfaces><interfaces-state xmlns="{IF_NS}"><interface><name>GigabitEthernet1</name><oper-status>up</oper-status></interface></interfaces-state></data>'
        self.config = {"NETCONF_HOST":"lab.example.test", "NETCONF_USERNAME":"unit-test", "NETCONF_PASSWORD":"unit-test"}

    def test_merges_configuration_and_state_by_name(self):
        result = parse_interfaces(self.xml)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["enabled"], "true")
        self.assertEqual(result[0]["oper_status"], "up")
        self.assertIsNone(result[0]["description"])

    def test_empty_inventory_is_distinct_from_invalid_xml(self):
        self.assertEqual(parse_interfaces("<data/>"), [])
        with self.assertRaises(ServiceError):
            parse_interfaces("<data>")

    def test_rejects_dtd_and_entity_declarations(self):
        with self.assertRaises(ServiceError):
            parse_interfaces('<!DOCTYPE data [<!ENTITY x "value">]><data>&x;</data>')

    def test_ignores_wrong_namespace(self):
        self.assertEqual(parse_interfaces("<data><interface><name>wrong</name></interface></data>"), [])

    def test_requires_advertised_interfaces_model(self):
        self.assertTrue(supports_interfaces([IF_NS + "?module=ietf-interfaces&revision=2018-02-20"]))
        self.assertFalse(supports_interfaces(["urn:ietf:params:netconf:base:1.0"]))

    def test_connection_is_read_only_and_verifies_host_key(self):
        device = MagicMock()
        device.server_capabilities = [IF_NS]
        device.get.return_value.data_xml = self.xml
        connector = MagicMock()
        connector.return_value.__enter__.return_value = device
        result = inspect_device(self.config, connector=connector)
        self.assertTrue(connector.call_args.kwargs["hostkey_verify"])
        device.get.assert_called_once()
        device.edit_config.assert_not_called()
        self.assertTrue(result["read_only"])

    def test_unsupported_model_does_not_issue_get(self):
        connector = MagicMock()
        device = connector.return_value.__enter__.return_value
        device.server_capabilities = []
        with self.assertRaises(ServiceError) as error:
            inspect_device(self.config, connector=connector)
        self.assertEqual(error.exception.status, 422)
        device.get.assert_not_called()

    def test_get_request_serializes_netconf_filter_namespace(self):
        """Exercise ncclient serialization, which a mocked get cannot validate."""
        from ncclient.operations.retrieve import Get
        from lxml import etree

        netconf_ns = "urn:ietf:params:xml:ns:netconf:base:1.0"
        rpc = Mock()

        def accept_request(node):
            wire = etree.fromstring(etree.tostring(node))
            self.assertEqual(wire.tag, f"{{{netconf_ns}}}get")
            request_filter = wire.find(f"{{{netconf_ns}}}filter")
            self.assertIsNotNone(request_filter, "filter must belong to the NETCONF base namespace")
            self.assertEqual(request_filter.get("type"), "subtree")
            self.assertEqual([child.tag for child in request_filter],
                             [f"{{{IF_NS}}}interfaces", f"{{{IF_NS}}}interfaces-state"])
            return Mock(data_xml=self.xml)

        rpc._request.side_effect = accept_request
        connector = MagicMock()
        device = connector.return_value.__enter__.return_value
        device.server_capabilities = [IF_NS]
        device.get.side_effect = lambda **kwargs: Get.request(rpc, **kwargs)
        self.assertEqual(len(inspect_device(self.config, connector=connector)["interfaces"]), 1)
        rpc._request.assert_called_once()
        device.edit_config.assert_not_called()

    def test_missing_credentials_does_not_connect(self):
        connector = Mock()
        with self.assertRaises(ServiceError):
            inspect_device({}, connector=connector)
        connector.assert_not_called()

    def test_connection_errors_do_not_disclose_secrets(self):
        with self.assertRaises(ServiceError) as error:
            inspect_device(self.config, connector=Mock(side_effect=RuntimeError("SECRET-CREDENTIAL")))
        self.assertNotIn("SECRET-CREDENTIAL", str(error.exception))

    def test_invalid_port_is_configuration_error(self):
        with self.assertRaises(ServiceError) as error:
            inspect_device({**self.config, "NETCONF_PORT":"invalid"}, connector=Mock())
        self.assertEqual(error.exception.status, 503)


if __name__ == "__main__":
    unittest.main()
