
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from src.monitor.checker import check_endpoint
from src.monitor.config import EndpointConfig


class SlowResponseHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        # Send the HTTP headers immediately.
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.flush()

        # Delay the response body to simulate a slow endpoint.
        time.sleep(1.5)

        try:
            self.wfile.write(b"OK")
        except (BrokenPipeError, ConnectionResetError):
            # The client may have disconnected after timing out.
            pass

    def log_message(self, format, *args):
        # Keep the test output clean.
        pass


class TestRealRequestTimeout(unittest.TestCase):

    def test_total_timeout_includes_response_body(self):
        # Start a real local HTTP server on an available port.
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            SlowResponseHandler
        )

        server_thread = threading.Thread(
            target=server.serve_forever,
            daemon=True
        )
        server_thread.start()

        try:
            port = server.server_address[1]

            endpoint = EndpointConfig(
                name="Slow Test Service",
                url=f"http://127.0.0.1:{port}/health"
            )

            timeout = 0.5

            start_time = time.monotonic()
            result = check_endpoint(endpoint, timeout)
            elapsed_time = time.monotonic() - start_time

            # The endpoint should fail because its body takes too long.
            self.assertFalse(result["is_healthy"])
            self.assertIsNone(result["status_code"])
            self.assertEqual(result["error"], "TimeoutError")

            # The request should finish near the configured deadline,
            # not wait for the server's full 1.5-second delay.
            self.assertLess(elapsed_time, 1.3)

            print(
                f"\nConfigured timeout: {timeout}s"
                f"\nActual elapsed time: {elapsed_time:.2f}s"
                f"\nResult: {result}"
            )

        finally:
            server.shutdown()
            server.server_close()
            server_thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
