
import logging


class AlertManager:

    def __init__(self, failure_threshold: int, logger: logging.Logger):
        self.failure_threshold = failure_threshold
        self.logger = logger

        # Stores the monitoring state of each endpoint.
        self.endpoint_states = {}

    def process_result(self, result: dict) -> None:
        endpoint_name = result["name"]
        is_healthy = result["is_healthy"]

        # Initialize endpoint state if this is the first check.
        if endpoint_name not in self.endpoint_states:
            self.endpoint_states[endpoint_name] = {
                "consecutive_failures": 0,
                "alert_active": False
            }

        state = self.endpoint_states[endpoint_name]

        if is_healthy:
            self._handle_recovery(endpoint_name, state)

        else:
            self._handle_failure(endpoint_name, state, result)

    def _handle_failure(self, endpoint_name: str, state: dict, result: dict) -> None:
        state["consecutive_failures"] += 1

        self.logger.warning(
            f"{endpoint_name}: Failure "
            f"{state['consecutive_failures']}/{self.failure_threshold}"
        )

        # Trigger an alert once the failure threshold is reached.
        if (
            state["consecutive_failures"] >= self.failure_threshold
            and not state["alert_active"]
        ):
            state["alert_active"] = True

            self.logger.critical(
                f"{endpoint_name} is unavailable! "
                f"Error: {result['error']}"
            )

    def _handle_recovery(self, endpoint_name: str, state: dict) -> None:
        was_unhealthy = state["alert_active"]

        state["consecutive_failures"] = 0
        state["alert_active"] = False

        if was_unhealthy:
            self.logger.info(
                f"RECOVERY: {endpoint_name} is healthy again!"
            )
