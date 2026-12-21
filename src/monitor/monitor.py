
import time
import argparse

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

        for endpoint in self.config.endpoints:
            result = check_endpoint(endpoint, self.config.timeout)

            # Update alert state and retrieve the failure count.
            failure_count = self.alert_manager.process_result(result)

            # Build the status information for this check.
            if result["is_healthy"]:
                status = f"HTTP {result['status_code']}"
                log_level = "info"
            else:
                status = result["error"]
                log_level = "warning"

            message = (
                f"{endpoint.name} | "
                f"{status} | "
                f"{result['response_time_ms']} ms | "
                f"consecutive_failures={failure_count}"
            )

            if log_level == "info":
                self.logger.info(message)
            else:
                self.logger.warning(message)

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
    parser = argparse.ArgumentParser(
        description="HTTP Availability Monitor"
    )

    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to the monitoring configuration file"
    )

    args = parser.parse_args()

    monitor = AvailabilityMonitor(config_path=args.config)
    monitor.start()