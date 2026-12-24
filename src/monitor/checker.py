
import time
import requests

from src.monitor.config import EndpointConfig


def check_endpoint(endpoint: EndpointConfig, timeout: float) -> dict:
    start_time = time.monotonic()

    try:
        response = requests.get(
            endpoint.url,
            allow_redirects=False,
            timeout=timeout
        )

        # Read the response body to complete the request.
        response.content

        status_code = response.status_code

        result = {
            "name": endpoint.name,
            "is_healthy": 200 <= status_code < 300,
            "status_code": status_code,
            "error": None
        }

    except requests.RequestException as error:
        result = {
            "name": endpoint.name,
            "is_healthy": False,
            "status_code": None,
            "error": type(error).__name__
        }

    elapsed_time = time.monotonic() - start_time
    response_time_ms = round(elapsed_time * 1000, 2)

    result["response_time_ms"] = response_time_ms

    return result
