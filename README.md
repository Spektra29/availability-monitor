# Simple Availability Monitor

A Python-based HTTP availability monitoring tool that periodically checks configured endpoints, tracks consecutive failures, generates outage alerts, and detects service recovery.

The project includes configurable monitoring, independent endpoint failure tracking, UTC logging, automated tests, and an Oracle Cloud Infrastructure (OCI) deployment using Ubuntu and systemd.

## Architecture

```mermaid

flowchart TD
    OCI["Oracle Cloud Infrastructure"]
    VM["Ubuntu Compute Instance"]

    MON["Python Availability Monitor"]
    CONFIG["JSON Configuration"]
    ALERT["Alert Manager"]

    subgraph SERVICES["Independent Demo HTTP Services"]
        A["Service A :8001"]
        B["Service B :8002"]
        C["Service C :8003"]
    end

    subgraph LOGGING["Logging"]
        FILE["Persistent Log File"]
        JOURNAL["systemd Journal"]
    end

    OCI --> VM
    VM --> MON
    CONFIG --> MON

    MON -->|"HTTP GET"| A
    MON -->|"HTTP GET"| B
    MON -->|"HTTP GET"| C

    MON -->|"Check results"| ALERT

    ALERT --> FILE
    ALERT --> JOURNAL

```

The monitor runs as an independent systemd service. Each demo HTTP service runs in its own systemd-managed process and exposes a local /health endpoint.

## Features

- **HTTP health checks:** Periodically sends HTTP GET requests to configured endpoints.
- **Configurable monitoring:** Supports custom monitoring intervals, request timeouts, and failure thresholds.
- **Independent failure tracking:** Maintains a separate consecutive failure counter for each endpoint.
- **Alert management:** Generates a critical alert when an endpoint reaches its configured failure threshold.
- **Duplicate alert prevention:** Suppresses repeated alerts during an ongoing outage.
- **Recovery detection:** Logs a recovery notification when an unavailable endpoint becomes healthy again.
- **Repeated outage handling:** Generates a new alert if an endpoint fails again after recovery.
- **HTTP status validation:** Treats HTTP 2xx responses as healthy and other status codes as failures.
- **Redirect handling:** Disables automatic HTTP redirects.
- **TLS security:** Keeps TLS certificate verification enabled.
- **Request timing:** Uses Python's monotonic clock to measure request duration.
- **Error handling:** Handles connection failures, timeouts, and unsuccessful HTTP responses.
- **Safer error logging:** Records error types instead of potentially sensitive request details.
- **UTC logging:** Records monitoring events in UTC in both the console and a persistent log file.
- **Configuration validation:** Validates monitoring settings and endpoint definitions before starting.
- **Linux process management:** Uses systemd to manage the monitor and demo services.
- **Automatic startup:** Configures services to start automatically after a VM reboot.

## Project Structure

```text
availability-monitor/
├── config.json
├── config.demo.json
├── requirements.txt
├── README.md
├── .gitignore
├── test_services.py
├── deployment/
│   └── demo_service.py
├── src/
│   └── monitor/
│       ├── __init__.py
│       ├── config.py
│       ├── checker.py
│       ├── alert_manager.py
│       ├── monitor.py
│       └── logger.py
└── tests/
    ├── test_alert_manager.py
    ├── test_checker.py
    ├── test_checker_integration.py
    ├── test_logger.py
    └── test_monitor.py
```

## Requirements

- Python 3.10 or newer
- pip
- Git

The application uses the Python requests library.

## Installation

Clone the repository:

```bash
git clone https://github.com/Spektra29/availability-monitor.git
cd availability-monitor
```

## Linux / Ubuntu

Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Windows PowerShell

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
| `timeout` | Requests connect/read timeout value, in seconds. |
| `failure_threshold` | Number of consecutive failures required to trigger an alert |
| `endpoints` | List of services to monitor, each with a name and URL |

The configuration loader validates the settings before monitoring starts.

## Request Timeout Behavior

The application uses the Python requests library with a configured timeout.

The checker also reads the response body before completing the check and uses time.monotonic() to measure elapsed request time.

## Running the Monitor

From the project root, activate your virtual environment and run:

```powershell
python -m src.monitor.monitor
```

To specify a different configuration file:

```powershell
python -m src.monitor.monitor --config config.demo.json
```

The monitor will periodically check every configured endpoint and report its health status.

Press `Ctrl+C` to stop the monitor gracefully.

## Local Testing

The project includes an interactive HTTP test server that starts three local services in separate threads.

Open a separate terminal and run:

```powershell
python test_services.py
```

The test server starts:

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

- Successful and unsuccessful HTTP responses.
- Connection errors and timeout handling.
- Alert generation after consecutive failures.
- Duplicate alert prevention.
- Recovery detection and repeated outages.
- Independent endpoint failure tracking.
- Non-consecutive failure sequences.
- Monitor behavior.

Verification: All 12 automated tests passed on the OCI Ubuntu instance.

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
The application uses two logging destinations:

- Log file: Persistent application logs at logs/availability_monitor.log.

- systemd journal: Captures console output from the monitor service.

On OCI, journal logs can be viewed with:

```bash
sudo journalctl -u availability-monitor.service -f --no-pager
```

## Demo Configuration

The project includes config.demo.json for faster demonstrations without modifying the default configuration.

Demo settings:

- Monitoring interval: 2 seconds
- Request timeout: 0.5 seconds
- Failure threshold: 3 consecutive failures
- Endpoints: Three locally controlled HTTP services

Run the demo:

```powershell
python -m src.monitor.monitor --config config.demo.json
```

The default configuration remains unchanged:

```powershell
python -m src.monitor.monitor
```

## Oracle Cloud Infrastructure Deployment

The application was deployed to an OCI Compute instance running Ubuntu 22.04 LTS.

The deployment uses systemd to manage the monitor and three independent demo HTTP services.

**Deployment Overview**

| Component | Description |
|---|---|
| `Cloud provider` | Oracle Cloud Infrastructure |
| `Compute OS` | Ubuntu 22.04 LTS |
| `Runtime` | Python 3.10 |
| `Monitor` | Python Availability Monitor |
| `Process manager` | systemd |
| `Demo endpoints` | Three local HTTP services |
| `Logging` | Application log file and systemd journal |

The demo endpoints listen on 127.0.0.1 using ports 8001, 8002, and 8003. They are intended as controlled test targets, not publicly exposed production services.

### 1. Prepare the VM

Install the required packages:

```bash
sudo apt update
sudo apt install -y git python3 python3-pip python3-venv
```

Clone the repository and install dependencies:

```bash
git clone https://github.com/Spektra29/availability-monitor.git
cd availability-monitor

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

Run the automated tests:

```bash
python -m unittest discover -s tests -v
```

### 2. Configure the Demo Services

The script deployment/demo_service.py accepts a port argument and starts an independent HTTP health service.

A systemd template unit can manage multiple instances. Create:

```bash
sudo nano /etc/systemd/system/availability-demo@.service
```

Configuration:

```bash
[Unit]
Description=Availability Monitor Demo Service on port %i
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/availability-monitor
ExecStart=/usr/bin/python3 /home/ubuntu/availability-monitor/deployment/demo_service.py --port %i
Restart=on-failure
RestartSec=2

[Install]
WantedBy=multi-user.target
```

Reload systemd:

```bash
sudo systemctl daemon-reload
```

Enable and start all three instances:

```bash
sudo systemctl enable --now availability-demo@8001.service
sudo systemctl enable --now availability-demo@8002.service
sudo systemctl enable --now availability-demo@8003.service
```

Verify:

```bash
systemctl status availability-demo@8001.service
systemctl status availability-demo@8002.service
systemctl status availability-demo@8003.service
```

Test the endpoints:

```bash
for port in 8001 8002 8003; do
    echo "Port $port:"
    curl -s http://127.0.0.1:$port/health
    echo
done
```

### 3. Configure the Availability Monitor

Create:

```bash
sudo nano /etc/systemd/system/availability-monitor.service
```

Configuration:

```bash
[Unit]
Description=HTTP Availability Monitor
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/availability-monitor
ExecStart=/home/ubuntu/availability-monitor/venv/bin/python -m src.monitor.monitor --config /home/ubuntu/availability-monitor/config.json
Restart=on-failure
RestartSec=5
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

Reload systemd and enable the monitor:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now availability-monitor.service
```

Verify:

```bash
sudo systemctl status availability-monitor.service
```

View live logs:

```bash
sudo journalctl -u availability-monitor.service -f --no-pager
```

### 4. Simulate a Service Outage

Stop Service B:

```bash
sudo systemctl stop availability-demo@8002.service
```

The monitor continues checking all three endpoints.

After three consecutive failures, it generates a critical alert.

Restore Service B:

```bash
sudo systemctl start availability-demo@8002.service
```

The monitor detects the successful health check and logs a recovery event.

### 5. Verify Automatic Startup

All four services are enabled to start automatically after a VM reboot.

Verify their enabled state:

```bash
systemctl is-enabled availability-monitor.service
systemctl is-enabled availability-demo@8001.service
systemctl is-enabled availability-demo@8002.service
systemctl is-enabled availability-demo@8003.service
```

After rebooting the VM, verify that they are active:

```bash
systemctl is-active availability-monitor.service
systemctl is-active availability-demo@8001.service
systemctl is-active availability-demo@8002.service
systemctl is-active availability-demo@8003.service
```

## Verification Results

The application was verified through automated tests, local HTTP endpoint demonstrations, and deployment on Oracle Cloud Infrastructure (OCI).

### Automated Testing

- All 12 automated tests passed on the OCI Ubuntu instance.
- Healthy and unhealthy HTTP responses.
- Connection errors and request timeouts.
- Independent endpoint failure tracking.
- Alert threshold and duplicate suppression.
- Recovery and subsequent outage handling.
- Non-consecutive failure sequence.

### OCI Deployment Verification

- Deployed the monitor and three demo services on an OCI Ubuntu VM.
- Configured all four processes as systemd services.
- Verified persistent logging to logs/availability_monitor.log.
- Tested service failure, alert generation, and recovery on OCI.
- Rebooted the VM and verified that all four services started automatically.
- Confirmed that all three endpoints returned healthy responses after reboot.

## Design Considerations and Limitations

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
- The current implementation is designed for a small number of endpoints rather than large-scale concurrent monitoring.

## Cleanup

Stop the monitor with Ctrl+C.

Stop all local test services by entering `quit` in the test server
terminal.

Remove the virtual environment if it is no longer needed:



```bash
deactivate
Remove-Item -Recurse -Force venv
```
## Current Status

The availability monitor, automated tests, and HTTP demo services have been implemented and verified locally and on Oracle Cloud Infrastructure. The monitor and demo services run as systemd-managed processes, with automatic startup verified after a full VM reboot.