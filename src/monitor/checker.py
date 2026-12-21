
import time
import requests

from src.monitor.config import EndpointConfig


def check_endpoint(endpoint: EndpointConfig, timeout: int) -> dict:
    start_time = time.monotonic()

    try:
        response = requests.get(
            endpoint.url,
            timeout=timeout,
            allow_redirects=False,
            verify=True
        )

        status_code = response.status_code
        is_healthy = 200 <= status_code < 300
        error_type = None

    except requests.exceptions.RequestException as error:
        status_code = None
        is_healthy = False

        # Store the exception type instead of the full error,
        # which could contain sensitive URL information.
        error_type = type(error).__name__

    elapsed_time = time.monotonic() - start_time
    response_time_ms = round(elapsed_time * 1000, 2)

    return {
        "name": endpoint.name,
        "url": endpoint.url,
        "is_healthy": is_healthy,
        "status_code": status_code,
        "response_time_ms": response_time_ms,
        "error": error_type
    }
