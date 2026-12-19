
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class EndpointConfig:
    name: str
    url: str


@dataclass
class MonitorConfig:
    check_interval: int
    timeout: int
    failure_threshold: int
    endpoints: list[EndpointConfig]


def load_config(config_path: str = "config.json") -> MonitorConfig:
    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    endpoints = [
        EndpointConfig(
            name=endpoint["name"],
            url=endpoint["url"]
        )
        for endpoint in data["endpoints"]
    ]

    config = MonitorConfig(
        check_interval=data["check_interval"],
        timeout=data["timeout"],
        failure_threshold=data["failure_threshold"],
        endpoints=endpoints
    )

    validate_config(config)

    return config


def validate_config(config: MonitorConfig) -> None:
    if config.check_interval <= 0:
        raise ValueError("Check interval must be greater than zero.")

    if config.timeout <= 0:
        raise ValueError("Timeout must be greater than zero.")

    if config.failure_threshold <= 0:
        raise ValueError("Failure threshold must be greater than zero.")

    if not config.endpoints:
        raise ValueError("At least one endpoint must be configured.")

    for endpoint in config.endpoints:
        if not endpoint.name.strip():
            raise ValueError("Endpoint name cannot be empty.")

        if not endpoint.url.startswith(("http://", "https://")):
            raise ValueError(
                f"Invalid URL for endpoint {endpoint.name}: {endpoint.url}"
            )


from src.monitor.config import load_config

config = load_config()

print("Check interval:", config.check_interval)
print("Timeout:", config.timeout)
print("Failure threshold:", config.failure_threshold)

for endpoint in config.endpoints:
    print(endpoint.name, endpoint.url)