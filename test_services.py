
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread


class HealthHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()

            self.wfile.write(b'{"status": "healthy"}')

        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        # Keep the test server output clean.
        pass


def start_service(port: int, service_name: str):
    server = HTTPServer(("localhost", port), HealthHandler)

    print(f"{service_name} running on port {port}")

    server.serve_forever()


if __name__ == "__main__":

    services = [
        (8001, "Service A"),
        (8002, "Service B"),
        (8003, "Service C")
    ]

    for port, name in services:
        thread = Thread(
            target=start_service,
            args=(port, name),
            daemon=True
        )

        thread.start()

    print("\nAll test services started.")
    print("Press Ctrl+C to stop all services.")

    try:
        while True:
            pass

    except KeyboardInterrupt:
        print("\nStopping test services.")
