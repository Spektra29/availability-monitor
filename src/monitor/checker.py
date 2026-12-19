
import time
import requests

from src.monitor.config import EndpointConfig


def check_endpoint(endpoint: EndpointConfig, timeout: int) -> dict:
    start_time = time.monotonic()

    try:
        response = requests.get(
            endpoint.url,
            timeout=timeout
        )

        elapsed_time = time.monotonic() - start_time
        response_time_ms = round(elapsed_time * 1000, 2)

        is_healthy = 200 <= response.status_code < 300

        return {
            "name": endpoint.name,
            "url": endpoint.url,
            "is_healthy": is_healthy,
            "status_code": response.status_code,
            "response_time_ms": response_time_ms,
            "error": None
        }

    except requests.exceptions.RequestException as error:
        elapsed_time = time.monotonic() - start_time
        response_time_ms = round(elapsed_time * 1000, 2)

        return {
            "name": endpoint.name,
            "url": endpoint.url,
            "is_healthy": False,
            "status_code": None,
            "response_time_ms": response_time_ms,
            "error": str(error)
        }
