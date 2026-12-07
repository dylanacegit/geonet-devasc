import importlib.util
import unittest
from unittest.mock import MagicMock, patch
from geonet.services import ServiceError, request_json


@unittest.skipUnless(importlib.util.find_spec("requests"), "Install requests")
class TransportTests(unittest.TestCase):
    def response(self, status=200, chunks=(b'{"ip":"8.8.8.8"}',)):
        response = MagicMock(status_code=status)
        response.__enter__.return_value = response
        response.iter_content.return_value = iter(chunks)
        return response

    def test_https_timeout_and_no_redirects(self):
        with patch("requests.request", return_value=self.response()) as request:
            self.assertEqual(request_json("GET", "https://ipapi.co/8.8.8.8/json/")["ip"], "8.8.8.8")
        self.assertEqual(request.call_args.kwargs["timeout"], (5, 15))
        self.assertFalse(request.call_args.kwargs["allow_redirects"])

    def test_insecure_endpoint_never_sends(self):
        with patch("requests.request") as request:
            with self.assertRaises(ServiceError): request_json("GET", "http://example.com")
        request.assert_not_called()

    def test_rate_limit_auth_and_redirect_failures(self):
        for status, expected in ((429,429),(401,502),(403,502),(302,502),(500,502)):
            with self.subTest(status=status), patch("requests.request", return_value=self.response(status)):
                with self.assertRaises(ServiceError) as caught: request_json("GET", "https://example.com")
                self.assertEqual(caught.exception.status, expected)

    def test_malformed_and_non_object_json(self):
        for payload in (b"not json", b"[]", b"null"):
            with self.subTest(payload=payload), patch("requests.request", return_value=self.response(chunks=(payload,))):
                with self.assertRaises(ServiceError): request_json("GET", "https://example.com")

    def test_response_size_is_bounded(self):
        with patch("requests.request", return_value=self.response(chunks=(b"x"*131073,))):
            with self.assertRaises(ServiceError): request_json("GET", "https://example.com")

    def test_timeout_does_not_retry_a_notification(self):
        import requests
        with patch("requests.request", side_effect=requests.Timeout("secret")) as request:
            with self.assertRaises(ServiceError) as caught: request_json("POST", "https://example.com")
        self.assertEqual(caught.exception.status, 504)
        self.assertNotIn("secret", str(caught.exception))
        self.assertEqual(request.call_count, 1)
