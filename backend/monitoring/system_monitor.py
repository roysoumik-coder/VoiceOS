
import psutil
from pathlib import Path


def get_cpu_usage() -> float:
    """Return current CPU usage as a percentage."""
    return psutil.cpu_percent(interval=0.1)


def get_memory_info() -> dict:
    """Return RAM usage information."""
    memory = psutil.virtual_memory()

    return {
        "ram_percent": memory.percent,
        "ram_used_gb": round(memory.used / (1024 ** 3), 2),
        "ram_total_gb": round(memory.total / (1024 ** 3), 2),
    }


def get_disk_info() -> dict:
    """Return disk usage information for the Windows system drive."""
    drive = Path.home().anchor
    disk = psutil.disk_usage(drive)

    return {
        "disk_percent": disk.percent,
        "disk_used_gb": round(disk.used / (1024 ** 3), 2),
        "disk_total_gb": round(disk.total / (1024 ** 3), 2),
    }


def get_network_info() -> dict:
    """Return total network data sent and received."""
    network = psutil.net_io_counters()

    return {
        "network_sent_mb": round(network.bytes_sent / (1024 ** 2), 2),
        "network_received_mb": round(network.bytes_recv / (1024 ** 2), 2),
    }


def get_system_info() -> dict:
    """Collect all system monitoring information."""
    return {
        "cpu_percent": get_cpu_usage(),
        **get_memory_info(),
        **get_disk_info(),
        **get_network_info(),
    }

