
from src.monitor.alert_manager import AlertManager

alert_manager = AlertManager(failure_threshold=3)

# Simulate an unhealthy endpoint.
failure_result = {
    "name": "Service A",
    "is_healthy": False,
    "error": "Connection refused"
}

# Simulate a healthy endpoint.
success_result = {
    "name": "Service A",
    "is_healthy": True,
    "error": None
}

print("\n--- Simulating failures ---")

alert_manager.process_result(failure_result)
alert_manager.process_result(failure_result)
alert_manager.process_result(failure_result)
alert_manager.process_result(failure_result)

print("\n--- Simulating recovery ---")

alert_manager.process_result(success_result)
