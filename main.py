import os
import time
import psutil
import subprocess
import json
import requests
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

console = Console()

load_dotenv()

alerts_triggered = {
  "cpu": False,
  "ram": False,
  "disk": False,
  "sites": {}
}

def load_configuration():
  try:
    with open("config.json", "r") as f:
      return json.load(f)
  except FileNotFoundError:
    print("[!] Error: The config.json file was not found. Using default values")
    return {
      "alert_thresholds": {"max_cpu_percent": 80.0, "max_ram_percent": 85.0, "max_disk_percent": 90.0},
      "uptime_monitor": {"check_interval_seconds": 10, "targets": []}
    }

def send_slack_alert(webhook_url, message):
  if not webhook_url:
    return

  payload = {"text": message}

  try:
    requests.post(webhook_url, json=payload, timeout=5)
  except requests.RequestException:
    pass

def get_health_system():
  cpu_usage = psutil.cpu_percent(interval=None)
  memory = psutil.virtual_memory()
  ram_usage = memory.percent
  disk = psutil.disk_usage('/')
  disk_usage = disk.percent

  return cpu_usage, ram_usage, disk_usage

def check_uptime(targets):
  results = []

  for target in targets:
    start = time.time()

    try:
      response = requests.get(target["url"], timeout=5)
      duration_ms = int((time.time() - start) * 1000)

      is_alive = 200 <= response.status_code < 400
      results.append({
        "name": target["name"],
        "status": f"{response.status_code} OK" if is_alive else f"{response.status_code} ERROR",
        "ms": duration_ms,
        "ok": is_alive
      })
    except requests.RequestException:
      results.append({
        "name": target["name"],
        "status": "DOWN / TIMEOUT",
        "ms": 0,
        "ok": False
      })

  return results

def generate_progress_bar(percentage, threshold):
  total_blocks = 20
  full_blocks = int((percentage / 100) * total_blocks)
  empty_blocks = total_blocks - full_blocks

  color = "green"

  if percentage > threshold:
      color = "red bold"
  elif percentage > (threshold - 15):
      color = "yellow"

  bar = "█" * full_blocks + "░" * empty_blocks

  return f"[{color}]{bar}[/{color}]"


def monitor_guardian():
  try:
    while True:
      config = load_configuration()

      webhook_url = os.getenv("SLACK_WEBHOOK_URL", "")

      thresholds = config["alert_thresholds"]
      uptime_config = config["uptime_monitor"]
      interval = uptime_config.get("check_interval_seconds", 10)

      cpu, ram, disk = get_health_system()
      max_cpu_percent = thresholds["max_cpu_percent"]
      max_ram_percent = thresholds["max_ram_percent"]
      max_disk_percent = thresholds["max_disk_percent"]
      uptime_results = check_uptime(uptime_config["targets"])

      is_windows = os.name == "nt"
      terminal_cmd = "cls" if is_windows else "clear"
      subprocess.run(terminal_cmd, shell=is_windows)

      # Alerts evaluation
      # CPU alert
      if cpu > max_cpu_percent and not alerts_triggered["cpu"]:
        send_slack_alert(webhook_url, f"🚨 *[SYSTEM ALERT]* CPU usage has exceeded the limit: *{cpu}%* (Max: {max_cpu_percent}%)")
        alerts_triggered["cpu"] = True
      elif cpu <= max_cpu_percent and alerts_triggered["cpu"]:
        send_slack_alert(webhook_url, f"✅ *[RECOVERY]* CPU usage has returned to normal: *{cpu}%*")
        alerts_triggered["cpu"] = False

      # RAM alert
      if ram > max_ram_percent and not alerts_triggered["ram"]:
        send_slack_alert(webhook_url, f"🚨 *[SYSTEM ALERT]* RAM is full: *{ram}%* (Max: {max_ram_percent}%)")
        alerts_triggered["ram"] = True
      elif ram <= max_ram_percent and alerts_triggered["ram"]:
        send_slack_alert(webhook_url, f"✅ *[RECOVERY]* RAM has been freed: *{ram}%*")
        alerts_triggered["ram"] = False

      # Disk alert
      if disk > max_disk_percent and not alerts_triggered["disk"]:
        send_slack_alert(webhook_url, f"🚨 *[SYSTEM ALERT]* DISK is full: *{disk}* (Max: {max_disk_percent}%)")
        alerts_triggered["disk"] = True
      elif disk <= max_disk_percent and alerts_triggered["disk"]:
        send_slack_alert(webhook_url, f"✅ *[RECOVERY]* DISK has been freed: *{disk}%*")
        alerts_triggered["disk"] = False

      # Website uptime alert
      for r in uptime_results:
        site_name = r["name"]
        if site_name not in alerts_triggered["sites"]:
          alerts_triggered["sites"][site_name] = False

        if not r["ok"] and not alerts_triggered["sites"][site_name]:
          send_slack_alert(webhook_url, f"🔴 *[OFFLINE SERVICE]* The target *{site_name}* is down.\nStatus: `{r['status']}`")
          alerts_triggered["sites"][site_name] = True
        elif r["ok"] and alerts_triggered["sites"][site_name]:
          send_slack_alert(webhook_url, f"🟢 *[ONLINE SERVICE]* The target *{site_name}* has been successfully retrived.\nStatus: `{r['status']}` | Latency: `{r['ms']}ms`")
          alerts_triggered["sites"][site_name] = False

      # Rendered with rich
      title = Text("DEVOPS GUARDIAN: LIVE MONITORING STATION", justify="center", style="bold cyan")
      console.print(Panel(title, border_style="bright_blue"))

      # Section A: System internal health
      console.print("\n[bold magenta]INTERNAL SYSTEM HEALTH[/bold magenta]")

      system_table = Table(
        show_header=False,
        box=None,
        padding=(0, 1)
      )

      system_table.add_column("Status", width=24)
      system_table.add_column("Resource", width=12)
      system_table.add_column("Bar", width=20)
      system_table.add_column("Usage", width=8, justify="right")
      system_table.add_column("Maximum", width=14)

      # CPU
      cpu_bar = generate_progress_bar(cpu, max_cpu_percent)

      cpu_status = (
        "[green][ OK ][/green]"
        if cpu <= max_cpu_percent
        else "[red bold][ALERT: CPU HIGH!][/red bold]"
      )

      system_table.add_row(
        cpu_status,
        "CPU usage:",
        cpu_bar,
        f"[bold]{cpu:.1f}%[/bold]",
        f"(Max: {max_cpu_percent:.1f}%)"
      )

      # RAM
      ram_bar = generate_progress_bar(ram, max_ram_percent)

      ram_status = (
        "[green][ OK ][/green]"
        if ram <= max_ram_percent
        else "[red bold][ALERT: RAM HIGH!][/red bold]"
      )

      system_table.add_row(
        ram_status,
        "RAM usage:",
        ram_bar,
        f"[bold]{ram:.1f}%[/bold]",
        f"(Max: {max_ram_percent:.1f}%)"
      )

      # Disk
      disk_bar = generate_progress_bar(disk, max_disk_percent)

      disk_status = (
        "[green][ OK ][/green]"
        if disk <= max_disk_percent
        else "[red bold][ALERT: DISK FULL!][/red bold]"
      )

      system_table.add_row(
        disk_status,
        "DISK usage:",
        disk_bar,
        f"[bold]{disk:.1f}%[/bold]",
        f"(Max: {max_disk_percent:.1f}%)"
      )

      console.print(system_table)

      # Section B: Uptime monitor
      console.print("\n[bold magenta]EXTERNAL SERVICE AVAILABILITY[/bold magenta]")

      table = Table(
        show_header=True,
        header_style="bold bright_blue",
        box=None
      )

      table.add_column("Service Target Name", width=25)
      table.add_column("Network Status", justify="center", width=18)
      table.add_column("HTTP Response", justify="center", width=18)
      table.add_column("Latency Time", justify="right", width=12)

      for result in uptime_results:

        if result["ok"]:
          status_style = "[bold green]● ONLINE[/bold green]"
          http_style = f"[green]{result['status']}[/green]"
          ms_style = f"[cyan]{result['ms']}ms[/cyan]"

        else:
          status_style = "[bold red]○ OFFLINE[/bold red]"
          http_style = f"[red]{result['status']}[/red]"
          ms_style = "[dim]-[/dim]"

        table.add_row(
          result["name"],
          status_style,
          http_style,
          ms_style
        )

      console.print(table)
      console.print("[dim]" + "-" * 66 + "[/dim]")
      console.print(
        f"[italic dim]Next probe heartbeat cycle in {interval}s. "
        f"Press Ctrl + C to exit."
      )

      time.sleep(interval)

  except KeyboardInterrupt:
    console.print("\n[bold yellow][!] Operational monitoring halted by the operator. Standby for disconnection... Goodbye![/bold yellow]")

if __name__ == "__main__":
  monitor_guardian()
