
import asyncio
import time

import aiohttp

from src.monitor.config import EndpointConfig


async def _check_endpoint_async(
    endpoint: EndpointConfig,
    timeout: float
) -> dict:
    # Apply one deadline to the complete HTTP request.
    request_timeout = aiohttp.ClientTimeout(total=timeout)

    async with aiohttp.ClientSession(timeout=request_timeout) as session:
        async with session.get(
            endpoint.url,
            allow_redirects=False
        ) as response:
            status_code = response.status

            # Read the response body so the total timeout covers
            # receiving the complete response, not just its headers.
            await response.read()

            return {
                "name": endpoint.name,
                "is_healthy": 200 <= status_code < 300,
                "status_code": status_code,
                "error": None
            }


def check_endpoint(endpoint: EndpointConfig, timeout: float) -> dict:
    start_time = time.monotonic()

    try:
        result = asyncio.run(
            _check_endpoint_async(endpoint, timeout)
        )

    except (aiohttp.ClientError, asyncio.TimeoutError) as error:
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
