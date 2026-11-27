
import json
import subprocess

from utils.helpers import clear, format_size
from utils.theme import get_ansi_color


def get_windows_info():
    command = """
    $ErrorActionPreference = 'Stop'
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8

    $os = Get-CimInstance Win32_OperatingSystem
    $cpu = Get-CimInstance Win32_Processor
    $gpu = Get-CimInstance Win32_VideoController
    $ram = Get-CimInstance Win32_PhysicalMemory

    $disks = @(
        Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" |
        Select-Object DeviceID, Size, FreeSpace
    )

    $info = @{
        os = $os.Caption
        version = $os.Version
        cpu = ($cpu.Name -join ", ")
        cores = ($cpu.NumberOfCores | Measure-Object -Sum).Sum
        threads = ($cpu.NumberOfLogicalProcessors | Measure-Object -Sum).Sum
        gpu = ($gpu.Name -join ", ")
        ram_installed = ($ram.Capacity | Measure-Object -Sum).Sum
        ram_total = [long]$os.TotalVisibleMemorySize * 1024
        ram_free = [long]$os.FreePhysicalMemory * 1024
        disks = $disks
    }

    $info | ConvertTo-Json -Depth 4 -Compress
    """

    result = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            command
        ],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
        check=True
    )

    return json.loads(result.stdout.strip())


def windows_info():
    clear()

    print(get_ansi_color())
    print("=" * 50)
    print("WINDOWS SYSTEM INFORMATION".center(50))
    print("=" * 50)

    print("\nCollecting Windows information...\n")

    try:
        info = get_windows_info()

        print(f"OS: {info['os']}")
        print(f"Version: {info['version']}")

        print("\nPROCESSOR")
        print(f"Model: {info['cpu']}")
        print(f"Cores: {info['cores']}")
        print(f"Threads: {info['threads']}")

        print("\nGRAPHICS")
        print(f"GPU: {info['gpu']}")

        total = info["ram_total"]
        free = info["ram_free"]
        used = total - free

        percent = used / total * 100 if total else 0

        print("\nMEMORY")
        print(f"Installed: {format_size(info['ram_installed'])}")
        print(f"Usable: {format_size(total)}")
        print(f"Used: {format_size(used)}")
        print(f"Free: {format_size(free)}")
        print(f"Usage: {percent:.1f}%")

        print("\nWINDOWS DISKS")

        for disk in info["disks"]:
            total = disk["Size"]
            free = disk["FreeSpace"]

            if not total or free is None:
                continue

            used = total - free

            print(f"\nDrive: {disk['DeviceID']}")
            print(f"Total: {format_size(total)}")
            print(f"Used: {format_size(used)}")
            print(f"Free: {format_size(free)}")

    except (OSError, subprocess.SubprocessError, ValueError) as error:
        print(f"[ERROR] {error}")

    print("\n" + "=" * 50)

