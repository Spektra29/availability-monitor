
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
        pass


class ServiceManager:

    def __init__(self):
        self.services = {
            "A": {"port": 8001, "server": None, "thread": None},
            "B": {"port": 8002, "server": None, "thread": None},
            "C": {"port": 8003, "server": None, "thread": None}
        }

    def start_service(self, name: str):
        service = self.services[name]

        if service["server"] is not None:
            print(f"Service {name} is already running.")
            return

        server = HTTPServer(
            ("localhost", service["port"]),
            HealthHandler
        )

        thread = Thread(
            target=server.serve_forever,
            daemon=True
        )

        thread.start()

        service["server"] = server
        service["thread"] = thread

        print(
            f"Service {name} started on port {service['port']}."
        )

    def stop_service(self, name: str):
        service = self.services[name]

        if service["server"] is None:
            print(f"Service {name} is already stopped.")
            return

        server = service["server"]
        thread = service["thread"]

        server.shutdown()
        server.server_close()
        thread.join()

        service["server"] = None
        service["thread"] = None

        print(f"Service {name} stopped.")

    def start_all(self):
        for name in self.services:
            self.start_service(name)

    def stop_all(self):
        for name in self.services:
            self.stop_service(name)

    def show_status(self):
        print("\nService Status:")

        for name, service in self.services.items():
            status = (
                "RUNNING"
                if service["server"] is not None
                else "STOPPED"
            )

            print(
                f"Service {name}: {status} "
                f"(Port {service['port']})"
            )


if __name__ == "__main__":

    manager = ServiceManager()

    manager.start_all()

    print("\nAvailable commands:")
    print("stop A / stop B / stop C")
    print("start A / start B / start C")
    print("status")
    print("quit")

    try:
        while True:
            command = input("\nEnter command: ").strip().lower()
            parts = command.split()

            if command == "status":
                manager.show_status()

            elif command == "quit":
                break

            elif len(parts) == 2:
                action, name = parts
                name = name.upper()

                if name not in manager.services:
                    print("Unknown service. Choose A, B, or C.")

                elif action == "stop":
                    manager.stop_service(name)

                elif action == "start":
                    manager.start_service(name)

                else:
                    print("Unknown command.")

            else:
                print("Invalid command.")

    except (KeyboardInterrupt, EOFError):
        print("\nShutting down test services...")

    finally:
        manager.stop_all()
        print("All test services stopped.")
