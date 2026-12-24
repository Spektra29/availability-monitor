
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from src.monitor.checker import check_endpoint
from src.monitor.config import EndpointConfig


class SlowResponseHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        # Send HTTP headers immediately.
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.flush()

        # Delay the response body.
        time.sleep(1.5)

        try:
            self.wfile.write(b"OK")
        except (BrokenPipeError, ConnectionResetError):
            # Client may have disconnected.
            pass

    def log_message(self, format, *args):
        pass


class TestRealRequestTimeout(unittest.TestCase):

    def test_delayed_response_body_exceeds_read_timeout(self):
        # Start a real HTTP server on an available port.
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

            # The delayed response should cause a request failure.
            self.assertFalse(result["is_healthy"])
            self.assertIsNone(result["status_code"])

            # Requests may wrap a body-read timeout in ConnectionError.
            self.assertIn(
                result["error"],
                ("Timeout", "ConnectionError")
            )

            # The request should fail before the server sends its body.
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
