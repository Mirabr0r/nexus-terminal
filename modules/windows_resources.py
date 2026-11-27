import curses
import json
import subprocess
import threading
import time

from collections import deque
from queue import SimpleQueue, Empty

from config import VERSION, settings
from utils.helpers import format_size, progress_bar
from utils.theme import init_theme
from utils.graphs import graph_panel

POWERSHELL_SCRIPT = """
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

while ($null -ne [Console]::ReadLine()) {
    try {
        $cpu = Get-CimInstance Win32_PerfFormattedData_PerfOS_Processor |
            Where-Object { $_.Name -eq '_Total' }

        $os = Get-CimInstance Win32_OperatingSystem

        $memory = Get-CimInstance Win32_PerfFormattedData_PerfOS_Memory

        $disks = @(
            Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" |
            Select-Object DeviceID, Size, FreeSpace
        )

        $info = @{
            cpu = [double]$cpu.PercentProcessorTime
            ram_total = [long]$os.TotalVisibleMemorySize * 1024
            ram_available = [long]$memory.AvailableBytes
            disks = $disks
        }

        $json = $info | ConvertTo-Json -Depth 4 -Compress

        [Console]::WriteLine($json)

    } catch {
        $errorInfo = @{
            error = $_.Exception.Message
        }

        [Console]::WriteLine(
            ($errorInfo | ConvertTo-Json -Compress)
        )
    }
}
"""


def start_windows_monitor():
    return subprocess.Popen(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            POWERSHELL_SCRIPT,
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    )


def read_windows_data(process, messages):
    for line in process.stdout:
        try:
            data = json.loads(line.strip().lstrip("\ufeff"))
            messages.put(data)

        except ValueError:
            continue


def windows_resource_monitor(screen):
    curses.curs_set(0)
    curses.set_escdelay(25)

    screen.keypad(True)
    screen.timeout(250)

    init_theme()

    refresh = settings["windows_refresh"]

    cpu_history = deque(maxlen=120)
    ram_history = deque(maxlen=120)

    messages = SimpleQueue()

    process = None
    reader = None
    pending = False

    last_request = float("-inf")

    cpu = 0.0
    ram_percent = 0.0

    ram_total = 0
    ram_available = 0
    ram_used = 0

    disks = []
    offset = 0

    status = "Starting Windows monitor..."

    def percent_format(value):
        return f"{value:.1f}%"

    try:
        process = start_windows_monitor()

        reader = threading.Thread(
            target=read_windows_data, args=(process, messages), daemon=True
        )

        reader.start()

        while True:
            now = time.monotonic()

            # Read available Windows data
            while True:
                try:
                    data = messages.get_nowait()

                except Empty:
                    break

                pending = False

                if "error" in data:
                    status = data["error"]
                    continue

                cpu = data["cpu"]

                ram_total = data["ram_total"]
                ram_available = data["ram_available"]

                ram_used = max(0, ram_total - ram_available)

                ram_percent = ram_used / ram_total * 100 if ram_total else 0

                disks = data.get("disks", [])

                cpu_history.append(cpu)
                ram_history.append(ram_percent)

                status = "LIVE"

            # Request new data every 3 seconds
            if process.poll() is not None:
                status = "PowerShell disconnected"

            elif pending and now - last_request > 20:
                status = "Windows response timeout"

            elif not pending and now - last_request >= refresh:
                try:
                    process.stdin.write("UPDATE\n")
                    process.stdin.flush()

                    pending = True
                    last_request = now

                except OSError:
                    status = "Unable to request data"

            # Draw interface
            screen.erase()

            height, width = screen.getmaxyx()

            if height < 24 or width < 45:
                if width > 1:
                    screen.addnstr(0, 0, "Please enlarge terminal", width - 1)

            else:
                panel_width = min(width - 2, 110)

                graph_height = max(2, min(8, (height - 20) // 2))

                lines = [
                    f"NEXUS / WINDOWS    v{VERSION}",
                    "Scope: Windows host",
                    f"Status: {status}",
                    "",
                ]

                lines.extend(
                    graph_panel(
                        "CPU USAGE",
                        cpu_history,
                        cpu,
                        panel_width,
                        graph_height,
                        percent_format,
                        maximum=100,
                    )
                )

                lines.append("")

                lines.extend(
                    graph_panel(
                        "PHYSICAL MEMORY",
                        ram_history,
                        ram_percent,
                        panel_width,
                        graph_height,
                        percent_format,
                        maximum=100,
                    )
                )

                lines.extend(
                    [
                        "",
                        f"RAM total:     {format_size(ram_total)}",
                        f"RAM used:      {format_size(ram_used)}",
                        f"RAM available: {format_size(ram_available)}",
                        "",
                        "WINDOWS DISKS",
                        "-" * panel_width,
                    ]
                )

                for disk in disks:
                    total = disk["Size"] or 0
                    free = disk["FreeSpace"] or 0

                    used = max(0, total - free)

                    percent = used / total * 100 if total else 0

                    lines.append(f"{disk['DeviceID']} " f"{progress_bar(percent)}")

                    lines.append(
                        f"Used: {format_size(used)} | " f"Free: {format_size(free)}"
                    )

                    lines.append("")

                visible = height - 1

                offset = min(offset, max(0, len(lines) - visible))

                for row, line in enumerate(lines[offset : offset + visible]):
                    screen.addnstr(row, 0, line, width - 1, curses.color_pair(1))

            if height >= 2 and width > 1:
                screen.addnstr(
                    height - 1,
                    0,
                    "UP/DOWN: Scroll | Q/Esc: Back",
                    width - 1,
                    curses.color_pair(1),
                )

            screen.refresh()

            try:
                key = screen.get_wch()

            except curses.error:
                key = None

            if key in ("q", "Q", "й", "Й", "\x1b"):
                break

            elif key == curses.KEY_UP:
                offset = max(0, offset - 1)

            elif key == curses.KEY_DOWN:
                offset += 1

    except KeyboardInterrupt:
        pass

    except OSError as error:
        screen.erase()

        height, width = screen.getmaxyx()

        if width > 1:
            screen.addnstr(0, 0, f"Windows monitor error: {error}", width - 1)

        screen.refresh()
        screen.timeout(-1)
        screen.getch()

    finally:
        if process is not None:
            if process.stdin is not None:
                try:
                    process.stdin.close()
                except OSError:
                    pass

            try:
                process.wait(timeout=2)

            except subprocess.TimeoutExpired:
                process.terminate()

                try:
                    process.wait(timeout=2)

                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()

            if reader is not None:
                reader.join(timeout=2)
            if process.stdout is not None:
                process.stdout.close()
