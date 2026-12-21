# Simple Availability Monitor

A Python-based availability monitoring tool that periodically checks HTTP endpoints, tracks consecutive failures, and generates alerts when a service becomes unavailable. It also detects service recovery and records monitoring activity in UTC logs.

## Architecture

The following diagram shows the intended deployment architecture. OCI Compute and systemd integration are planned deployment steps, not yet completed.

```mermaid

flowchart TB
    OCI["Oracle Cloud Infrastructure<br/>OCI Compute - Ubuntu Linux VM"]

    subgraph SYSTEM["systemd Service"]
        MON["Python Availability Monitor<br/>Main monitoring process"]

        subgraph COMPONENTS["Monitor Components"]
            direction LR
            CFG["config.py<br/>Configuration loading<br/>and validation"]
            CHECK["checker.py<br/>HTTP health checks<br/>and timing"]
            ALERT["alert_manager.py<br/>Failure state, alerts<br/>and recovery"]
            LOG["logger.py<br/>UTC logs and output"]
        end

        MON --> CFG
        MON --> CHECK
        CHECK --> ALERT
        ALERT --> LOG
    end

    subgraph ENDPOINTS["Monitored HTTP Endpoints"]
        direction LR
        A["Service A<br/>/health"]
        B["Service B<br/>/health"]
        C["Service C<br/>/health"]
    end

    OUTPUT["Monitoring Logs<br/>Console | Log File | systemd Journal"]

    OCI --> MON
    CHECK -->|"HTTP GET - Sequential Checks"| A
    CHECK -->|"HTTP GET - Sequential Checks"| B
    CHECK -->|"HTTP GET - Sequential Checks"| C

    A -->|"Check Result"| ALERT
    B -->|"Check Result"| ALERT
    C -->|"Check Result"| ALERT

    LOG --> OUTPUT

    SYSTEM -.->|"Managed and restarted by"| MON

```

## Features

- **HTTP health checks:** Periodically sends HTTP GET requests to configured endpoints.
- **Configurable monitoring:** Supports custom monitoring intervals, total request timeouts, and failure thresholds.
- **Independent failure tracking:** Maintains a separate consecutive failure counter for each endpoint.
- **Alert management:** Generates an alert when an endpoint reaches the configured failure threshold and suppresses duplicate alerts during the same outage.
- **Recovery detection:** Generates a recovery notification when an unavailable endpoint becomes healthy again.
- **Repeated outage handling:** Allows a new alert to be generated if an endpoint fails again after recovery.
- **UTC logging:** Records monitoring activity in the console and a persistent log file.
- **Error handling:** Handles connection failures, request timeouts, and unsuccessful HTTP responses.
- **HTTP status validation:** Treats HTTP 2xx responses as healthy and all other HTTP status codes as failures.
- **Redirect handling:** Disables automatic HTTP redirects.
- **TLS security:** Keeps TLS certificate verification enabled.
- **Request timing:** Uses Python's monotonic clock to measure elapsed request time.
- **Safer error logging:** Records error types instead of potentially sensitive request details.

## Project Structure

```text
availability-monitor/
├── config.json
├── config.demo.json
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
└── docs/
    └── demo-evidence/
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
            "url": "http://127.0.0.1:8001/health"
        },
        {
            "name": "Service B",
            "url": "http://127.0.0.1:8002/health"
        },
        {
            "name": "Service C",
            "url": "http://127.0.0.1:8003/health"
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

The monitor uses aiohttp.ClientTimeout(total=timeout) to enforce a total request deadline, including receiving the response body.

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

The test suite currently contains 12 passing tests covering:

- Successful HTTP responses.
- Unsuccessful HTTP status codes.
- Connection errors.
- Request timeout handling.
- Configured total request timeout.
- Real HTTP timeout behavior with a delayed response body.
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
2026-12-21 03:53:04 UTC | INFO | Service A | HTTP 200 | 23.81 ms | consecutive_failures=0
2026-12-21 03:53:04 UTC | WARNING | Service B | ConnectTimeout | 511.73 ms | consecutive_failures=1
2026-12-21 03:53:08 UTC | CRITICAL | ALERT: Service B is unavailable! Error: ConnectTimeout
2026-12-21 03:53:08 UTC | WARNING | Service B | ConnectTimeout | 515.29 ms | consecutive_failures=3
2026-12-21 03:53:16 UTC | INFO | RECOVERY: Service B is healthy again!
2026-12-21 03:53:16 UTC | INFO | Service B | HTTP 200 | 15.32 ms | consecutive_failures=0
```
## Demo Configuration

The project includes a separate `config.demo.json` for faster
demonstrations without changing the default production configuration.

Demo settings:

- Monitoring interval: 2 seconds
- Request timeout: 0.5 seconds
- Failure threshold: 3 consecutive failures
- Endpoints: Three locally controlled HTTP services

Run the demo:

\`\`\`powershell
python -m src.monitor.monitor --config config.demo.json
\`\`\`

The default configuration remains unchanged:

\`\`\`powershell
python -m src.monitor.monitor
\`\`\`

## Verification Evidence

The application has been tested using local HTTP endpoints and automated unit and integration tests.

Automated testing:

- 12 automated tests passing.
- Successful and unsuccessful HTTP responses.
- Connection errors and request timeouts.
- Independent endpoint failure tracking.
- Alert threshold and duplicate suppression.
- Recovery and subsequent outage handling.
- Non-consecutive failure sequence.
- Real HTTP total timeout verification.

## Real HTTP Timeout Verification

A local HTTP server was configured to delay its response body by 1.5 seconds while returning the response headers immediately.

The monitor was configured with a 0.5-second total request timeout.

| Measurement | Result |
|---|---|
| Configured timeout | 0.50 seconds |
| Server response-body delay | 1.50 seconds |
| Actual elapsed time | Approximately 0.51–0.52 seconds |
| Result | TimeoutError |

This verifies that the configured timeout applies to the complete HTTP request, including response-body reception.

Manual demonstration:

- All three endpoints returned HTTP 200.
- Service B was stopped while Services A and C remained healthy.
- An alert was emitted after the third consecutive failure.
- No duplicate alert was emitted during the continued outage.
- Service B recovery generated one RECOVERY event.
- The failure counter reset to zero.

The automated test suite completed successfully with 11 passing tests
during local verification.

The non-consecutive sequence
(failure → failure → success → failure → failure)
was verified with an automated sequence-based test.

## Design Decisions

- **Cycle scheduling:** The monitor uses a monotonic clock and does not
  allow overlapping cycles. If a cycle finishes before the next interval,
  it sleeps for the remaining time. If a cycle exceeds the interval,
  the next cycle starts immediately after the previous cycle finishes.
- **Sequential checks:** Keeps implementation simple and avoids
  unnecessary concurrency for three endpoints.
- **Monotonic timing:** Prevents system clock adjustments from
  affecting elapsed-time measurements and cycle scheduling.
- **In-memory alert state:** Avoids requiring a database for this
  small monitoring application.
- **Independent endpoint state:** A failure in one service does not
  affect another service's failure counter.
- **Separate demo configuration:** Allows faster demonstrations
  without changing normal monitoring settings.

## Known Limitations

- Alert state is stored in memory and resets when the monitor restarts.
- Sequential checks can cause a monitoring cycle to exceed its
  configured interval.
- The monitor does not provide email, SMS, or external paging alerts.
- Monitoring availability depends on the VM and the monitor process.
- A process restart does not guarantee recovery from a VM-level failure.
- Alert history is not persisted in an external database.

## Cleanup

Stop the monitor with Ctrl+C.

Stop all local test services by entering `quit` in the test server
terminal.

Remove the virtual environment if it is no longer needed:

\`\`\`powershell
deactivate
Remove-Item -Recurse -Force venv
\`\`\`

## Current Status

The local monitoring application, automated unit tests, and real HTTP timeout integration test are implemented and passing.