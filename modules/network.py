import curses
import psutil
import socket
import subprocess
import time
import re

from collections import deque

from utils.helpers import format_size
from utils.theme import init_theme
from utils.graphs import graph_panel
from utils.ui import draw_lines, put
from config import settings, VERSION


def get_network_traffic():
    interfaces = psutil.net_io_counters(pernic=True)

    received = 0
    sent = 0

    for name, data in interfaces.items():
        if name != "lo":
            received += data.bytes_recv
            sent += data.bytes_sent

    return received, sent


# def network_graph(history, width):
#     symbols = "▁▂▃▄▅▆▇█"

#     values = list(history)[-width:]

#     if not values:
#         return "Waiting for data..."

#     peak = max(max(values), 1)

#     graph = ""

#     for value in values:
#         level = int(value / peak * 7)
#         level = max(0, min(7, level))

#         graph += symbols[level]

#     return graph.rjust(width, "▁")


def start_ping():
    try:
        return subprocess.Popen(
            ["ping", "-n", "-c", "1", "-W", "1", "1.1.1.1"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )

    except OSError:
        return None


def network_monitor(screen):
    curses.curs_set(0)
    curses.set_escdelay(25)

    screen.keypad(True)
    screen.timeout(250)

    init_theme()

    refresh = settings["refresh_interval"]

    download_history = deque(maxlen=120)
    upload_history = deque(maxlen=120)

    prev_recv, prev_sent = get_network_traffic()
    prev_time = time.monotonic()

    received = prev_recv
    sent = prev_sent

    download = 0.0
    upload = 0.0

    hostname = socket.gethostname()

    ping_value = "Checking..."
    status = "Checking..."

    ping_process = None
    last_ping = float("-inf")

    def speed_format(value):
        return f"{format_size(value)}/s"

    offset = 0
    dirty = True
    previous_size = None
    try:
        while True:
            now = time.monotonic()

            # Update traffic measurements
            elapsed = now - prev_time

            if elapsed >= refresh:
                received, sent = get_network_traffic()

                download = max(0, received - prev_recv) / elapsed

                upload = max(0, sent - prev_sent) / elapsed

                download_history.append(download)
                upload_history.append(upload)

                prev_recv = received
                prev_sent = sent
                prev_time = now
                dirty = True

            # Read ping results
            if ping_process is not None:
                if ping_process.poll() is not None:
                    output, _ = ping_process.communicate()

                    match = re.search(r"time([=<])([\d.]+)\s*ms", output)

                    if match:
                        prefix = "<" if match.group(1) == "<" else ""

                        ping_value = f"{prefix}{match.group(2)} ms"

                        status = "REACHABLE"

                    elif ping_process.returncode == 0:
                        ping_value = "N/A"
                        status = "REACHABLE"

                    else:
                        ping_value = "Unavailable"
                        status = "NO RESPONSE"

                    ping_process = None
                    dirty = True

            # Start a new ping every 5 seconds
            if ping_process is None and now - last_ping >= 5:
                ping_process = start_ping()
                last_ping = now

                if ping_process is None:
                    status = "PING UNAVAILABLE"
                    ping_value = "N/A"

            height, width = screen.getmaxyx()
            dirty = dirty or previous_size != (height, width)
            previous_size = (height, width)
            if dirty:
                screen.erase()

                if height < 24 or width < 45:
                    put(screen, 0, "Enlarge terminal | Q/Esc: Back")

                else:
                    panel_width = min(width - 2, 110)

                    graph_height = max(3, min(8, (height - 18) // 2))

                    # Header
                    lines = [
                        f"NEXUS / NETWORK    v{VERSION}",
                        f"Host: {hostname} | WSL2",
                        "",
                    ]

                    # Download panel
                    lines.extend(
                        graph_panel(
                            "DOWNLOAD",
                            download_history,
                            download,
                            panel_width,
                            graph_height,
                            speed_format,
                        )
                    )

                    lines.append("")

                    # Upload panel
                    lines.extend(
                        graph_panel(
                            "UPLOAD",
                            upload_history,
                            upload,
                            panel_width,
                            graph_height,
                            speed_format,
                        )
                    )

                    lines.extend(
                        [
                            "",
                            f"Connection: {status}",
                            f"Ping:       {ping_value}",
                            f"Received:   {format_size(received)}",
                            f"Sent:       {format_size(sent)}",
                            "",
                        ]
                    )

                    # Network interfaces
                    for name, addresses in psutil.net_if_addrs().items():
                        if name == "lo":
                            continue

                        for address in addresses:
                            if address.family == socket.AF_INET:
                                lines.append(f"{name}: {address.address}")

                    loopback = psutil.net_io_counters(pernic=True).get("lo")

                    if loopback is not None:
                        lines.append(f"Local RX: {format_size(loopback.bytes_recv)}")

                        lines.append(f"Local TX: {format_size(loopback.bytes_sent)}")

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

    finally:
        if ping_process is not None:
            if ping_process.poll() is None:
                ping_process.terminate()

            try:
                ping_process.communicate(timeout=2)

            except subprocess.TimeoutExpired:
                ping_process.kill()
                ping_process.communicate()
