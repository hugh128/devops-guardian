# DevOps Guardian: Live Health & Uptime Monitor

A lightweight, cross-platform command-line interface (CLI) tool designed for System Administrators and DevOps engineers to monitor local machine resource health and external service availability simultaneously in real-time.

## Live Preview & Dashboards

### Alert State Dashboard

When system metrics exceed your configured safety thresholds, progress bars and status tags dynamically shift to warning colors to catch your attention immediately:

![Alert Dashboard](./images/dashboard-alerts.png)

### Healthy State Dashboard

When all systems are operating normally under the maximum limits:

![Healthy Dashboard](./images/dashboard-ok.png)

### Instant Slack Notifications

Real-time critical alerts dispatched directly to your operational Slack workspace via secured incoming webhooks:

![Slack Alerts](./images/slack-notifications.png)

---

## Features

- **Rich Terminal UI/UX**: Using `rich` library to render sleek text panels, tabular alignments, and dynamic colored progress bars for system metrics.
- **Internal Health Telemetry**: Monitors real-time local CPU usage, Memory (RAM) utilization, and Disk Space usage using `psutil`.
- **External Uptime Monitoring**: Scrapes configured web URLs or APIs periodically using `requests`, measuring HTTP status codes and round-trip latency in milliseconds.
- **Hot-Reloading Configuration**: Dynamically reads thresholds, targets, and intervals from `config.json` on every loop cycle. Adjust settings on the fly without restarting the script!
- **Slack Alerting**: Integrates seamlessly with Slack Incoming Webhooks to dispatch instant alerts. Features an intelligent threshold state-machine to prevent spamming notifications.
- **Production Secret Isolation**: Uses `.env` environment files via `python-dotenv` to safeguard sensitive operational webhook URLs out of the code base.

---

## Architecture & File Structure

```text
devops-guardian/
├── .env                  # Local secret environment variables (Ignored by Git)
├── .gitignore            # Tells Git which files to ignore
├── README.md             # Project documentation and guide
├── config.json           # Non-sensitive targets and evaluation thresholds
├── main.py               # Main runtime execution script loop
├── requirements.txt      # Third-party application library dependencies
└── images/               # Gallery folder hosting image assets
```

---

## Installation & Setup Guide

### 1. Prerequisites

Ensure you have Python 3 installed on your system. You can verify it by running:

```bash
python3 --version
```

### 2. Clone and Setup Environment

Clone this repository to your local system or virtual machine, and navigate into the project root folder:

```bash
git clone https://github.com/hugh128/devops-guardian.git
cd devops-guardian
```

### 3. Install Dependencies

Install all required third-party system and network communication libraries specified in `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 4. Configure Environmental Secrets (`.env`)

Create a `.env` file in the root directory to store your private Slack channel incoming webhook URL safely:

```bash
# Inside .env file:
SLACK_WEBHOOK_URL="https://slack.com"
```

### 5. Tune System Thresholds (`config.json`)

Open `config.json` to customize monitor metrics, time intervals, or add website endpoint URLs that you wish to monitor:

```json
{
  "alert_thresholds": {
    "max_cpu_percent": 80.0,
    "max_ram_percent": 85.0,
    "max_disk_percent": 90.0
  },
  "uptime_monitor": {
    "check_interval_seconds": 10,
    "targets": [
      {
        "name": "Google DNS",
        "url": "https://google.com"
      },
      {
        "name": "Boot.dev API",
        "url": "https://boot.dev"
      }
    ]
  }
}
```

---

## How to Run

Launch the monitoring loop by executing the python runtime from your shell terminal terminal:

```bash
python main.py
```

To stop the execution loop at any moment, simply press `Ctrl + C` in your terminal window.
