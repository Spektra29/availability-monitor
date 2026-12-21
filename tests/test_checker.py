
import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

import aiohttp

from src.monitor.checker import check_endpoint
from src.monitor.config import EndpointConfig


class TestCheckEndpoint(unittest.TestCase):

    def setUp(self):
        self.endpoint = EndpointConfig(
            name="Test Service",
            url="http://localhost:8001/health"
        )

        self.timeout = 5

    def create_mock_session(self, status_code=200):
        # Mock the asynchronous HTTP response.
        mock_response = MagicMock()
        mock_response.status = status_code
        mock_response.read = AsyncMock(return_value=b"OK")
        mock_response.__aenter__ = AsyncMock(
            return_value=mock_response
        )
        mock_response.__aexit__ = AsyncMock(return_value=None)

        # Mock the asynchronous HTTP session.
        mock_session = MagicMock()
        mock_session.get.return_value = mock_response
        mock_session.__aenter__ = AsyncMock(
            return_value=mock_session
        )
        mock_session.__aexit__ = AsyncMock(return_value=None)

        return mock_session

    @patch("src.monitor.checker.aiohttp.ClientSession")
    def test_healthy_endpoint(self, mock_client_session):
        # Simulate a successful HTTP 200 response.
        mock_session = self.create_mock_session(200)
        mock_client_session.return_value = mock_session

        result = check_endpoint(self.endpoint, self.timeout)

        self.assertTrue(result["is_healthy"])
        self.assertEqual(result["status_code"], 200)
        self.assertIsNone(result["error"])
        self.assertGreaterEqual(result["response_time_ms"], 0)

    @patch("src.monitor.checker.aiohttp.ClientSession")
    def test_unhealthy_http_status(self, mock_client_session):
        # Simulate an HTTP 500 response.
        mock_session = self.create_mock_session(500)
        mock_client_session.return_value = mock_session

        result = check_endpoint(self.endpoint, self.timeout)

        self.assertFalse(result["is_healthy"])
        self.assertEqual(result["status_code"], 500)
        self.assertIsNone(result["error"])

    @patch("src.monitor.checker._check_endpoint_async")
    def test_connection_error(self, mock_check):
        # Simulate a connection failure.
        mock_check.side_effect = aiohttp.ClientConnectionError(
            "Connection refused"
        )

        result = check_endpoint(self.endpoint, self.timeout)

        self.assertFalse(result["is_healthy"])
        self.assertIsNone(result["status_code"])
        self.assertEqual(result["error"], "ClientConnectionError")

    @patch("src.monitor.checker._check_endpoint_async")
    def test_timeout(self, mock_check):
        # Simulate the total request timeout being exceeded.
        mock_check.side_effect = asyncio.TimeoutError()

        result = check_endpoint(self.endpoint, self.timeout)

        self.assertFalse(result["is_healthy"])
        self.assertIsNone(result["status_code"])
        self.assertEqual(result["error"], "TimeoutError")

    @patch("src.monitor.checker.aiohttp.ClientSession")
    def test_request_uses_configured_total_timeout(
        self, mock_client_session
    ):
        # Verify that the configured timeout becomes a total deadline.
        mock_session = self.create_mock_session(200)
        mock_client_session.return_value = mock_session

        check_endpoint(self.endpoint, 0.5)

        call_args = mock_client_session.call_args
        configured_timeout = call_args.kwargs["timeout"]

        self.assertIsInstance(
            configured_timeout,
            aiohttp.ClientTimeout
        )
        self.assertEqual(configured_timeout.total, 0.5)

        # Verify redirects are disabled.
        mock_session.get.assert_called_once_with(
            self.endpoint.url,
            allow_redirects=False
        )


if __name__ == "__main__":
    unittest.main()
