"""Hardware detection for the provider node agent."""
import platform
import subprocess
from typing import Any, Dict, Optional

import psutil


def detect_hardware() -> Dict[str, Any]:
    """Detect hardware capabilities of this machine.

    Returns a dictionary with CPU, RAM, disk, GPU, and Docker info.
    """
    info: Dict[str, Any] = {}

    # CPU info
    info["cpu_cores"] = psutil.cpu_count(logical=True)
    info["cpu_physical_cores"] = psutil.cpu_count(logical=False)
    info["cpu_model"] = _get_cpu_model()

    # RAM info
    mem = psutil.virtual_memory()
    info["ram_total_gb"] = round(mem.total / (1024**3), 2)
    info["ram_available_gb"] = round(mem.available / (1024**3), 2)

    # Disk info
    disk = psutil.disk_usage("/")
    info["disk_total_gb"] = round(disk.total / (1024**3), 2)
    info["disk_free_gb"] = round(disk.free / (1024**3), 2)

    # GPU info
    info["gpu"] = _detect_gpu()

    # Docker availability
    info["docker_available"] = _check_docker()

    # OS info
    info["os_info"] = f"{platform.system()} {platform.release()}"
    info["platform"] = platform.platform()

    return info


def _get_cpu_model() -> str:
    """Get the CPU model name."""
    # Try /proc/cpuinfo on Linux
    try:
        with open("/proc/cpuinfo", "r") as f:
            for line in f:
                if line.strip().startswith("model name"):
                    return line.split(":")[1].strip()
    except (FileNotFoundError, IndexError):
        pass

    # Fallback to platform.processor()
    processor = platform.processor()
    if processor:
        return processor

    return "Unknown CPU"


def _detect_gpu() -> Optional[Dict[str, Any]]:
    """Detect NVIDIA GPU using nvidia-smi."""
    try:
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0 and result.stdout.strip():
            parts = result.stdout.strip().split(",")
            if len(parts) >= 2:
                return {
                    "name": parts[0].strip(),
                    "vram_mb": int(parts[1].strip()),
                }
    except (FileNotFoundError, subprocess.TimeoutExpired, ValueError):
        pass

    return None


def _check_docker() -> bool:
    """Check if Docker is available."""
    try:
        import docker
        client = docker.from_env()
        client.ping()
        return True
    except Exception:
        return False
