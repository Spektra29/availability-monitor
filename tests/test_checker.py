
import unittest
from unittest.mock import Mock, patch

import requests

from src.monitor.checker import check_endpoint
from src.monitor.config import EndpointConfig


class TestCheckEndpoint(unittest.TestCase):

    def setUp(self):
        self.endpoint = EndpointConfig(
            name="Test Service",
            url="http://127.0.0.1:8001/health"
        )

        self.timeout = 5

    def create_mock_response(self, status_code=200):
        # Simulate an HTTP response.
        mock_response = Mock()
        mock_response.status_code = status_code
        mock_response.content = b"OK"

        return mock_response

    @patch("src.monitor.checker.requests.get")
    def test_healthy_endpoint(self, mock_get):
        # Simulate a successful HTTP 200 response.
        mock_get.return_value = self.create_mock_response(200)

        result = check_endpoint(self.endpoint, self.timeout)

        self.assertTrue(result["is_healthy"])
        self.assertEqual(result["status_code"], 200)
        self.assertIsNone(result["error"])
        self.assertGreaterEqual(result["response_time_ms"], 0)

    @patch("src.monitor.checker.requests.get")
    def test_unhealthy_http_status(self, mock_get):
        # Simulate an HTTP 500 response.
        mock_get.return_value = self.create_mock_response(500)

        result = check_endpoint(self.endpoint, self.timeout)

        self.assertFalse(result["is_healthy"])
        self.assertEqual(result["status_code"], 500)
        self.assertIsNone(result["error"])

    @patch("src.monitor.checker.requests.get")
    def test_connection_error(self, mock_get):
        # Simulate a connection failure.
        mock_get.side_effect = requests.ConnectionError(
            "Connection refused"
        )

        result = check_endpoint(self.endpoint, self.timeout)

        self.assertFalse(result["is_healthy"])
        self.assertIsNone(result["status_code"])
        self.assertEqual(result["error"], "ConnectionError")

    @patch("src.monitor.checker.requests.get")
    def test_timeout(self, mock_get):
        # Simulate an HTTP request timeout.
        mock_get.side_effect = requests.Timeout()

        result = check_endpoint(self.endpoint, self.timeout)

        self.assertFalse(result["is_healthy"])
        self.assertIsNone(result["status_code"])
        self.assertEqual(result["error"], "Timeout")

    @patch("src.monitor.checker.requests.get")
    def test_request_uses_configured_timeout(self, mock_get):
        # Simulate a successful response.
        mock_get.return_value = self.create_mock_response(200)

        check_endpoint(self.endpoint, 0.5)

        # Verify the configured timeout is passed to requests.
        mock_get.assert_called_once_with(
            self.endpoint.url,
            allow_redirects=False,
            timeout=0.5
        )


if __name__ == "__main__":
    unittest.main()
