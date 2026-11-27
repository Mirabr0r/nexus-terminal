import curses
import time
import psutil

from collections import deque
from datetime import datetime

from config import settings, VERSION
from utils.helpers import format_size, progress_bar
from utils.theme import init_theme
from utils.graphs import graph_panel
from utils.ui import draw_lines, put


def resource_monitor(screen):
    curses.curs_set(0)
    curses.set_escdelay(25)

    screen.keypad(True)
    screen.timeout(200)

    init_theme()

    refresh = settings["refresh_interval"]

    cpu_history = deque(maxlen=120)
    ram_history = deque(maxlen=120)

    cpu = 0.0
    cpu_cores = psutil.cpu_percent(percpu=True)

    ram = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    last_update = time.monotonic()

    def percent_format(value):
        return f"{value:.1f}%"

    offset = 0
    dirty = True
    previous_size = None
    try:
        while True:
            now = time.monotonic()

            if now - last_update >= refresh:
                cpu_cores = psutil.cpu_percent(percpu=True)

                cpu = sum(cpu_cores) / len(cpu_cores) if cpu_cores else 0.0

                ram = psutil.virtual_memory()
                disk = psutil.disk_usage("/")

                cpu_history.append(cpu)
                ram_history.append(ram.percent)

                last_update = now
                dirty = True

            height, width = screen.getmaxyx()
            dirty = dirty or previous_size != (height, width)
            previous_size = (height, width)
            if dirty:
                screen.erase()

                if height < 24 or width < 45:
                    put(screen, 0, "Enlarge terminal | Q/Esc: Back")

                else:
                    panel_width = min(width - 2, 110)

                    graph_height = max(2, min(8, (height - 20) // 2))

                    lines = [f"NEXUS / RESOURCES    v{VERSION}", "Scope: Ubuntu / WSL2", ""]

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
                            "RAM USAGE",
                            ram_history,
                            ram.percent,
                            panel_width,
                            graph_height,
                            percent_format,
                            maximum=100,
                        )
                    )

                    lines.extend(
                        [
                            "",
                            f"RAM total:     {format_size(ram.total)}",
                            f"RAM used:      {format_size(ram.total - ram.available)}",
                            f"RAM available: {format_size(ram.available)}",
                            "",
                            f"DISK: {progress_bar(disk.percent)}",
                            f"Used: {format_size(disk.used)}",
                            f"Free: {format_size(disk.free)}",
                            "",
                            f"Logical CPUs: {len(cpu_cores)}",
                        ]
                    )

                    for index, value in enumerate(cpu_cores, start=1):
                        lines.append(f"CPU {index:02}: {progress_bar(value)}")

                    lines.append("")
                    lines.append(datetime.now().strftime("Time: %H:%M:%S"))

                    offset = draw_lines(screen, lines, "UP/DOWN: Scroll | Q/Esc: Back", offset)
                screen.refresh()
                dirty = False

            try:
                key = screen.get_wch()

            except curses.error:
                key = None

            if key in ("q", "Q", "й", "Й", "\x1b"):
                break
            elif key == curses.KEY_UP:
                offset = max(0, offset - 1)
                dirty = True
            elif key == curses.KEY_DOWN:
                offset += 1
                dirty = True

    except KeyboardInterrupt:
        pass
