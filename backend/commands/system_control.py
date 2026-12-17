
import subprocess
import psutil
import os
import time


class SystemControl:
    """Manage and monitor Windows system functions."""

    def get_cpu_usage(self):
        return psutil.cpu_percent(interval=1)

    def get_ram_usage(self):
        memory = psutil.virtual_memory()

        return {
            "total_gb": round(memory.total / (1024 ** 3), 2),
            "used_gb": round(memory.used / (1024 ** 3), 2),
            "percent": memory.percent,
        }

    def get_disk_usage(self):
        disk = psutil.disk_usage(os.path.abspath(os.sep))

        return {
            "total_gb": round(disk.total / (1024 ** 3), 2),
            "used_gb": round(disk.used / (1024 ** 3), 2),
            "percent": disk.percent,
        }

    def get_battery_status(self):
        battery = psutil.sensors_battery()

        if battery is None:
            return "Battery information is unavailable."

        return {
            "percent": battery.percent,
            "plugged_in": battery.power_plugged,
        }

    def get_top_memory_processes(self, limit=5):
        """Return the processes using the most RAM."""

        processes = []

        for process in psutil.process_iter(["pid", "name"]):
            try:
                memory_mb = process.memory_info().rss / (1024 ** 2)

                processes.append({
                    "pid": process.info["pid"],
                    "name": process.info["name"] or "Unknown",
                    "memory_mb": round(memory_mb, 2),
                })

            except (psutil.NoSuchProcess, psutil.AccessDenied,
                    psutil.ZombieProcess):
                continue

        return sorted(
            processes,
            key=lambda item: item["memory_mb"],
            reverse=True
        )[:limit]

    
    def get_top_cpu_processes(self, limit=5):
         """Return the processes using the most CPU."""

         processes = []

         for process in psutil.process_iter(["pid", "name"]):
             try:
                   if process.info["pid"] == 0:
                      continue

                   process.cpu_percent(interval=None)
                   processes.append(process)

             except (psutil.NoSuchProcess, psutil.AccessDenied,
                psutil.ZombieProcess):
                  continue

         time.sleep(0.5)

         results = []
         cpu_count = psutil.cpu_count(logical=True) or 1

         for process in processes:
              try:
                  cpu_percent = process.cpu_percent(interval=None)

    
                  cpu_percent = cpu_percent / cpu_count

                  results.append({
                     "pid": process.pid,
                     "name": process.name() or "Unknown",
                      "cpu_percent": round(cpu_percent, 2),
                        })

              except (psutil.NoSuchProcess, psutil.AccessDenied,
                psutil.ZombieProcess):
               continue

         return sorted(
        results,
        key=lambda item: item["cpu_percent"],
        reverse=True
    )[:limit]


         for process in processes:
            try:
                cpu_percent = process.cpu_percent(interval=None)

                results.append({
                    "pid": process.pid,
                    "name": process.name() or "Unknown",
                    "cpu_percent": round(cpu_percent, 2),
                })

            except (psutil.NoSuchProcess, psutil.AccessDenied,
                    psutil.ZombieProcess):
                continue

         return sorted(
            results,
            key=lambda item: item["cpu_percent"],
            reverse=True
        )[:limit]

    def lock_computer(self):
        """Lock the current Windows session."""

        try:
            subprocess.Popen([
                "rundll32.exe",
                "user32.dll,LockWorkStation"
            ])
            return True, "Locking computer."

        except OSError as error:
            return False, f"Could not lock computer: {error}"

    def shutdown_computer(self, confirmed=False):
        """Shut down only after explicit confirmation."""

        if not confirmed:
            return False, "Shutdown requires confirmation."

        try:
            subprocess.Popen(["shutdown", "/s", "/t", "60"])
            return True, "Shutdown scheduled in 60 seconds."

        except OSError as error:
            return False, f"Shutdown failed: {error}"

    def restart_computer(self, confirmed=False):
        """Restart only after explicit confirmation."""

        if not confirmed:
            return False, "Restart requires confirmation."

        try:
            subprocess.Popen(["shutdown", "/r", "/t", "60"])
            return True, "Restart scheduled in 60 seconds."

        except OSError as error:
            return False, f"Restart failed: {error}"


# Reusable system controller
system_control = SystemControl()


def get_cpu_usage():
    return system_control.get_cpu_usage()


def get_ram_usage():
    return system_control.get_ram_usage()


def get_disk_usage():
    return system_control.get_disk_usage()


def get_battery_status():
    return system_control.get_battery_status()


def get_top_memory_processes(limit=5):
    return system_control.get_top_memory_processes(limit)


def get_top_cpu_processes(limit=5):
    return system_control.get_top_cpu_processes(limit)


def lock_computer():
    return system_control.lock_computer()


def shutdown_computer(confirmed=False):
    return system_control.shutdown_computer(confirmed)


def restart_computer(confirmed=False):
    return system_control.restart_computer(confirmed)


