
import time

from src.monitor.config import load_config
from src.monitor.checker import check_endpoint
from src.monitor.alert_manager import AlertManager
from src.monitor.logger import setup_logger


class AvailabilityMonitor:

    def __init__(self, config_path: str = "config.json"):
        # Load application configuration.
        self.config = load_config(config_path)

        # Initialize application logger.
        self.logger = setup_logger()

        # Initialize alert manager with the shared logger.
        self.alert_manager = AlertManager(
            failure_threshold=self.config.failure_threshold,
            logger=self.logger
        )

    def run_cycle(self) -> None:
        self.logger.info("Starting monitoring cycle...")

        # Check every configured endpoint independently.
        for endpoint in self.config.endpoints:
            result = check_endpoint(
                endpoint,
                self.config.timeout
            )

            # Log endpoint health information.
            if result["is_healthy"]:
                self.logger.info(
                    f"{endpoint.name}: HEALTHY | "
                    f"HTTP {result['status_code']} | "
                    f"{result['response_time_ms']} ms"
                )
            else:
                self.logger.warning(
                    f"{endpoint.name}: UNHEALTHY | "
                    f"{result['error']}"
                )

            # Send result to alert manager.
            self.alert_manager.process_result(result)

    def start(self) -> None:
        self.logger.info("Availability Monitor started.")
        self.logger.info(
            f"Monitoring interval: {self.config.check_interval} seconds"
        )

        try:
            while True:
                cycle_start = time.monotonic()

                self.run_cycle()

                # Account for time spent checking endpoints.
                elapsed_time = time.monotonic() - cycle_start

                sleep_time = max(
                    0,
                    self.config.check_interval - elapsed_time
                )

                time.sleep(sleep_time)

        except KeyboardInterrupt:
            self.logger.info("Availability Monitor stopped.")


if __name__ == "__main__":
    monitor = AvailabilityMonitor()
    monitor.start()
