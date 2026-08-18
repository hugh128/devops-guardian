import os
import time
import psutil
import subprocess
import json
import requests

def load_configuration():
  try:
    with open("config.json", "r") as f:
      return json.load(f)
  except FileNotFoundError:
    print("[!] Error: The config.json file was not found. Using default values")
    return {
      "alert_thresholds": {"max_cpu_percent": 80.0, "max_ram_percent": 85.0, "max_disk_percent": 90.0}
    }

def get_health_system():
  cpu_usage = psutil.cpu_percent(interval=1)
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

def monitor_system(config):
  thresholds = config["alert_thresholds"]
  uptime_config = config["uptime_monitor"]
  interval = uptime_config.get("check_interval_seconds", 5)

  try:
    while True:
      cpu, ram, disk = get_health_system()
      uptime_results = check_uptime(uptime_config["targets"])

      is_windows = os.name == "nt"
      terminal_cmd = "cls" if is_windows else "clear"
      subprocess.run(terminal_cmd, shell=is_windows)

      print("==================================================================")
      print("                   DEVOPS GUARDIAN: LIVE DASHBOARD                ")
      print("==================================================================")

      # Section A
      print("\n--- SYSTEM INTERNAL HEALTH ---")

      # Evaluate CPU
      cpu_status = "[ OK ]" if cpu <= thresholds["max_cpu_percent"] else "[ALERT: CPU HIGH!]"
      print(f"{cpu_status:<20} CPU: {cpu}% (Max: {thresholds['max_cpu_percent']}%)")

      # Evaluate RAM
      ram_status = "[ OK ]" if ram <= thresholds["max_ram_percent"] else "[ALERT: RAM HIGH!]"
      print(f"{ram_status:<20} RAM: {ram}% (Max: {thresholds['max_ram_percent']}%)")

      # Evaluate Disk
      diks_status = "[ OK ]" if disk <= thresholds["max_disk_percent"] else "[ALERT: DISK FULL!]"
      print(f"{diks_status:<20} DISK: {disk}% (Max: {thresholds['max_disk_percent']}%)")

      # Section B
      print("\n--- EXTERNAL UPTIME MONITORING ---")
      for result in uptime_results:
        web_status = "[ ONLINE ]" if result["ok"] else "[ OFFLINE ]"
        print(f"{web_status:<20} {result['name']}: Status: {result['status']} | Latency {result['ms']}ms")

      print("==================================================================")
      print(f"\nNext update in {interval}s. Press Ctrl + C to exit.")
      time.sleep(interval)

  except KeyboardInterrupt:
    print("\n[!] Monitoring stopped by the user. Goodbye!")

if __name__ == "__main__":
  config = load_configuration()
  monitor_system(config)
