"""System resource monitoring for the provider node agent."""
import time

import psutil


def get_system_stats() -> dict:
    """Get current system resource usage statistics.

    Returns:
        Dictionary with cpu_percent, ram_percent, ram_used_gb,
        disk_percent, and uptime_seconds.
    """
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    return {
        "cpu_percent": psutil.cpu_percent(interval=0.1),
        "ram_percent": mem.percent,
        "ram_used_gb": round(mem.used / (1024**3), 2),
        "ram_total_gb": round(mem.total / (1024**3), 2),
        "disk_percent": disk.percent,
        "disk_used_gb": round(disk.used / (1024**3), 2),
        "disk_free_gb": round(disk.free / (1024**3), 2),
        "uptime_seconds": int(time.time() - psutil.boot_time()),
    }
