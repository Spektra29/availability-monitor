
import unittest
from unittest.mock import Mock

from src.monitor.alert_manager import AlertManager


class TestAlertManager(unittest.TestCase):

    def setUp(self):
        # Create a mock logger to track log messages.
        self.logger = Mock()

        # Create an alert manager with a threshold of 3.
        self.alert_manager = AlertManager(
            failure_threshold=3,
            logger=self.logger
        )

    def make_result(self, name, is_healthy):
        # Create a sample health-check result.
        return {
            "name": name,
            "url": f"http://localhost/{name}/health",
            "is_healthy": is_healthy,
            "status_code": 200 if is_healthy else None,
            "response_time_ms": 10,
            "error": None if is_healthy else "Connection refused"
        }

    def test_alert_after_three_consecutive_failures(self):
        # Three consecutive failures should trigger one critical alert.
        for _ in range(3):
            self.alert_manager.process_result(
                self.make_result("Service A", False)
            )

        self.logger.critical.assert_called_once()

    def test_no_duplicate_alert_after_threshold(self):
        # A fourth failure should not trigger another critical alert.
        for _ in range(4):
            self.alert_manager.process_result(
                self.make_result("Service A", False)
            )

        self.logger.critical.assert_called_once()

    def test_recovery_after_alert(self):
        # Trigger an alert.
        for _ in range(3):
            self.alert_manager.process_result(
                self.make_result("Service A", False)
            )

        # A healthy result should trigger one recovery message.
        self.alert_manager.process_result(
            self.make_result("Service A", True)
        )

        self.logger.info.assert_called_once()

        # Another healthy result should not trigger another recovery.
        self.alert_manager.process_result(
            self.make_result("Service A", True)
        )

        self.logger.info.assert_called_once()

    def test_non_consecutive_failures_do_not_trigger_alert(self):
        # Required sequence: failure, failure, success, failure, failure.
        sequence = [False, False, True, False, False]

        for is_healthy in sequence:
            self.alert_manager.process_result(
                self.make_result("Service A", is_healthy)
            )

        # Failures before and after recovery must not be combined.
        self.logger.critical.assert_not_called()

    def test_second_outage_after_recovery(self):
        # First outage: three failures trigger an alert.
        for _ in range(3):
            self.alert_manager.process_result(
                self.make_result("Service A", False)
            )

        # Recovery.
        self.alert_manager.process_result(
            self.make_result("Service A", True)
        )

        # Second outage: three more failures trigger a new alert.
        for _ in range(3):
            self.alert_manager.process_result(
                self.make_result("Service A", False)
            )

        self.assertEqual(self.logger.critical.call_count, 2)
        self.assertEqual(self.logger.info.call_count, 1)

    def test_endpoint_failure_counters_are_independent(self):
        # Service A fails twice.
        for _ in range(2):
            self.alert_manager.process_result(
                self.make_result("Service A", False)
            )

        # Service B fails once.
        self.alert_manager.process_result(
            self.make_result("Service B", False)
        )

        # Service A's third failure should trigger its alert.
        self.alert_manager.process_result(
            self.make_result("Service A", False)
        )

        self.logger.critical.assert_called_once()

        # Service B should still have only one consecutive failure.
        self.assertEqual(
            self.alert_manager.endpoint_states["Service B"]["consecutive_failures"],
            1
        )


if __name__ == "__main__":
    unittest.main()
