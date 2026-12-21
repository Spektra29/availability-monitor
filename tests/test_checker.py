
import unittest
from unittest import result
from unittest.mock import patch, Mock

import requests

from src.monitor.checker import check_endpoint
from src.monitor.config import EndpointConfig


class TestCheckEndpoint(unittest.TestCase):

    def setUp(self):
        # Create a sample endpoint for testing.
        self.endpoint = EndpointConfig(
            name="Test Service",
            url="http://localhost:8001/health"
        )

        self.timeout = 5

    @patch("src.monitor.checker.requests.get")
    def test_healthy_endpoint(self, mock_get):
        # Simulate a successful HTTP 200 response.
        mock_response = Mock()
        mock_response.status_code = 200

        mock_get.return_value = mock_response

        result = check_endpoint(self.endpoint, self.timeout)

        self.assertTrue(result["is_healthy"])
        self.assertEqual(result["status_code"], 200)
        self.assertIsNone(result["error"])
        self.assertGreaterEqual(result["response_time_ms"], 0)

    @patch("src.monitor.checker.requests.get")
    def test_unhealthy_http_status(self, mock_get):
        # Simulate an HTTP 500 response.
        mock_response = Mock()
        mock_response.status_code = 500

        mock_get.return_value = mock_response

        result = check_endpoint(self.endpoint, self.timeout)

        self.assertFalse(result["is_healthy"])
        self.assertEqual(result["status_code"], 500)
        self.assertIsNone(result["error"])

    @patch("src.monitor.checker.requests.get")
    def test_connection_error(self, mock_get):
        # Simulate a connection failure.
        mock_get.side_effect = requests.exceptions.ConnectionError(
            "Connection refused"
        )

        result = check_endpoint(self.endpoint, self.timeout)

        self.assertFalse(result["is_healthy"])
        self.assertIsNone(result["status_code"])
        self.assertEqual(result["error"], "ConnectionError")

    @patch("src.monitor.checker.requests.get")
    def test_timeout(self, mock_get):
        # Simulate a request timeout.
        mock_get.side_effect = requests.exceptions.Timeout(
            "Request timed out"
        )

        result = check_endpoint(self.endpoint, self.timeout)

        self.assertFalse(result["is_healthy"])
        self.assertIsNone(result["status_code"])
        self.assertEqual(result["error"], "Timeout")

    @patch("src.monitor.checker.requests.get")
    def test_request_uses_configured_timeout(self, mock_get):
        # Verify that the configured timeout is passed to requests.
        mock_response = Mock()
        mock_response.status_code = 200

        mock_get.return_value = mock_response

        check_endpoint(self.endpoint, self.timeout)

        mock_get.assert_called_once_with(
            self.endpoint.url,
            timeout=self.timeout,
            allow_redirects=False,
            verify=True
        )


if __name__ == "__main__":
    unittest.main()
