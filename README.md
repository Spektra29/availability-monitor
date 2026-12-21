# Simple Availability Monitor

A Python-based availability monitoring tool that periodically checks HTTP endpoints, tracks consecutive failures, and generates alerts when a service becomes unavailable. It also detects service recovery and records monitoring activity in UTC logs.

## Features

- **HTTP health checks:** Periodically sends HTTP GET requests to configured endpoints.
- **Configurable monitoring:** Supports custom check intervals, request timeouts, and failure thresholds.
- **Failure tracking:** Tracks consecutive failures independently for each endpoint.
- **Alert management:** Generates one alert after the configured failure threshold is reached and prevents duplicate alerts during the same outage.
- **Recovery detection:** Logs a recovery message when an unavailable service becomes healthy again.
- **UTC logging:** Records monitoring events in both the console and a persistent log file.
- **Error handling:** Handles connection errors, request timeouts, and unsuccessful HTTP responses.

## Project Structure

```text
availability-monitor/
├── config.json
├── requirements.txt
├── README.md
├── test_services.py
├── src/
│   └── monitor/
│       ├── __init__.py
│       ├── config.py
│       ├── checker.py
│       ├── alert_manager.py
│       ├── monitor.py
│       └── logger.py
├── tests/
│   ├── __init__.py
│   ├── test_config.py
│   ├── test_logger.py
│   ├── test_checker.py
│   └── test_alert_manager.py
└── logs/
    └── availability_monitor.log
```

## Requirements

- Python 3.10 or newer
- pip

## Installation

Clone the repository:

```bash
git clone <your-repository-url>
cd availability-monitor
```

Create a virtual environment:

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Configuration

Monitoring settings are defined in `config.json`.

Example:

```json
{
    "check_interval": 30,
    "timeout": 5,
    "failure_threshold": 3,
    "endpoints": [
        {
            "name": "Service A",
            "url": "http://localhost:8001/health"
        },
        {
            "name": "Service B",
            "url": "http://localhost:8002/health"
        },
        {
            "name": "Service C",
            "url": "http://localhost:8003/health"
        }
    ]
}
```

| Setting | Description |
|---|---|
| `check_interval` | Time between monitoring cycles, in seconds |
| `timeout` | Maximum time to wait for an HTTP response, in seconds |
| `failure_threshold` | Number of consecutive failures required to trigger an alert |
| `endpoints` | List of services to monitor, each with a name and URL |

The configuration loader validates the settings before monitoring starts.

## Running the Monitor

From the project root, activate your virtual environment and run:

```powershell
python -m src.monitor.monitor
```

The monitor will periodically check every configured endpoint and report its health status.

Press `Ctrl+C` to stop the monitor gracefully.

## Local Testing

The project includes a small HTTP test server that allows services to be started and stopped independently.

Open a separate terminal and run:

```powershell
python test_services.py
```

The test server starts three local services:

| Service | URL | Port |
|---|---|---|
| Service A | `http://localhost:8001/health` | 8001 |
| Service B | `http://localhost:8002/health` | 8002 |
| Service C | `http://localhost:8003/health` | 8003 |

Available commands in the test server:

```text
stop A
stop B
stop C
start A
start B
start C
status
quit
```

This allows individual services to be taken offline without affecting the others.

### Scenarios to Verify

1. **Healthy services:** Start all services and verify that the monitor reports successful health checks.
2. **Failure threshold:** Stop a service and verify that one alert is generated after three consecutive failures.
3. **Duplicate alert prevention:** Keep the service offline and verify that additional failures do not generate duplicate alerts.
4. **Recovery:** Restart the service and verify that a recovery message is logged.
5. **Independent monitoring:** Stop one service and verify that the remaining services continue reporting healthy.
6. **Non-consecutive failures:** Verify that the sequence `failure → failure → success → failure → failure` does not trigger an alert.
7. **Second outage:** After a service recovers, stop it again and verify that a new alert can be generated.

## Automated Tests

The project uses Python's built-in `unittest` framework.

Run all automated tests from the project root:

```powershell
python -m unittest discover -s tests -v
```

The test suite currently covers:

- Successful HTTP responses.
- Unsuccessful HTTP status codes.
- Connection errors.
- Request timeouts.
- Configured request timeout handling.
- Alerts after consecutive failures.
- Duplicate alert prevention.
- Recovery detection.
- Second outages after recovery.
- Independent failure tracking for multiple endpoints.
- Non-consecutive failures.

## Logging

Monitoring events are written to:

```text
logs/availability_monitor.log
```

Logs include UTC timestamps and severity levels:

- `INFO` — successful health checks, recovery, and monitor lifecycle events.
- `WARNING` — unsuccessful health checks and consecutive failure counts.
- `CRITICAL` — service availability alerts.

Example:

```text
2026-12-20 19:12:27 UTC | WARNING | Service B: Failure 3/3
2026-12-20 19:12:27 UTC | CRITICAL | Service B is unavailable!
2026-12-20 19:12:55 UTC | INFO | Service B: HEALTHY | HTTP 200
2026-12-20 19:12:55 UTC | INFO | RECOVERY: Service B is healthy again!
```

## Current Status

The local monitoring application and automated tests are implemented. Cloud deployment and additional monitoring interfaces are planned as future work.