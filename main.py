import os
import time
import psutil
import subprocess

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

def monitor_system():
  print("==== DEVOPS GUARDIAN: HEALTH MONITOR ====")
  print("Press ctrl+c to stop monitoring\n")

  try:
    while True:
      cpu, ram, disk = get_health_system()

      is_windows = os.name == "nt"
      terminal_cmd = "cls" if is_windows else "clear"
      subprocess.run(terminal_cmd, shell=is_windows)

      print("====   CURRENT STATE   ====")
      print(f"[CPU]  Current use: {cpu}%")
      print(f"[RAM]  Current use: {ram}%")
      print(f"[DISK] Current use: {disk}%")
      print("===========================")

      time.sleep(5)

  except KeyboardInterrupt:
    print("\n[!] Monitoring stopped by the user. Goodbye!")

if __name__ == "__main__":
  monitor_system()
