import os
import time
import psutil
import subprocess
import json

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
  # get cpu usage
  cpu_usage = psutil.cpu_percent(interval=1)

  # get ram memory statistics
  memory = psutil.virtual_memory()
  ram_usage = memory.percent

  # get disk statistics
  disk = psutil.disk_usage('/')
  disk_usage = disk.percent

  return cpu_usage, ram_usage, disk_usage

def monitor_system(config):
  thresholds = config["alert_thresholds"]

  print("==== DEVOPS GUARDIAN: INSTALLED ====")

  try:
    while True:
      cpu, ram, disk = get_health_system()

      is_windows = os.name == "nt"
      terminal_cmd = "cls" if is_windows else "clear"
      subprocess.run(terminal_cmd, shell=is_windows)

      print("====== DEVOPS GUARDIAN: HEALTH DASHBOARD ======")

      # Evaluate CPU
      cpu_status = "[ OK ]"
      if cpu > thresholds["max_cpu_percent"]:
        cpu_status = "[ALERT: CPU HIGH!]"
      print(f"{cpu_status:<20} CPU: {cpu}% (Max: {thresholds['max_cpu_percent']})")

      # Evaluate RAM
      ram_status = "[ OK ]"
      if ram > thresholds["max_ram_percent"]:
        ram_status = "[ALERT: RAM HIGH!]"
      print(f"{ram_status:<20} RAM: {ram}% (Max: {thresholds['max_ram_percent']})")

      # Evaluate Disk
      diks_status = "[ OK ]"
      if disk > thresholds["max_disk_percent"]:
        diks_status = "[ALERT: DISK HIGH!]"
      print(f"{diks_status:<20} DISK: {disk}% (Max: {thresholds['max_disk_percent']})")
      
      print("===============================================")
      time.sleep(5)

  except KeyboardInterrupt:
    print("\n[!] Monitoring stopped by the user. Goodbye!")

if __name__ == "__main__":
  config = load_configuration()
  monitor_system(config)
