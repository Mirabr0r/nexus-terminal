import time
import curses
import psutil

from config import APP_NAME, VERSION, RESET
from utils.helpers import clear, progress_bar
from utils.theme import init_theme, get_ansi_color

from modules.system import system_info
from modules.resources import resource_monitor
from modules.matrix import matrix_animation
from modules.explorer import file_explorer
from modules.network import network_monitor
from modules.about import about
from modules.settings import settings_menu
from modules.windows import windows_info
from modules.processes import process_manager
from modules.windows_processes import windows_process_manager
from modules.windows_resources import windows_resource_monitor


def boot():
    clear()

    print(get_ansi_color())
    print("=" * 40)
    print(APP_NAME.upper().center(40))
    print(f"v{VERSION}".center(40))
    print("=" * 40)

    print("\nInitializing system...\n")

    for i in range(101):
        print(f"\r{progress_bar(i)}", end="", flush=True)

        time.sleep(0.02)

    print("\n\n[OK] System initialized")
    print("[OK] Modules loaded")
    print("[OK] NEXUS is ready")

    time.sleep(1)


def menu(screen, selected=0):
    curses.curs_set(0)
    screen.keypad(True)
    curses.set_escdelay(25)
    screen.timeout(100)

    options = [
        "System information (Ubuntu)",
        "Windows information",
        "Resource monitor (Ubuntu)",
        "Process manager (Ubuntu)",
        "Matrix simulation",
        "File explorer",
        "Network monitor",
        "Settings",
        "About NEXUS",
        "Process manager (Windows)",
        "Resource monitor (Windows)",
        "Exit",
    ]

    psutil.cpu_percent()

    cpu = 0.0
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage("/").percent

    last_update = time.monotonic()

    init_theme()
    while True:
        screen.erase()

        height, width = screen.getmaxyx()

        if height < 26 or width < 40:
            screen.addnstr(0, 0, "Please enlarge terminal", width - 1)

            screen.refresh()

            if screen.getch() == 27:
                return len(options) - 1

            continue

        now = time.monotonic()

        if now - last_update >= 1.0:
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            disk = psutil.disk_usage("/").percent

            last_update = now

        header = [
            "=" * 50,
            APP_NAME.upper().center(50),
            f"v{VERSION}".center(50),
            "=" * 50,
            "",
            f"WSL CPU:  {progress_bar(cpu)}",
            f"WSL RAM:  {progress_bar(ram)}",
            f"WSL DISK: {progress_bar(disk)}",
            "",
            "-" * 50,
        ]

        for row, line in enumerate(header):
            screen.addnstr(row, 0, line, width - 1, curses.color_pair(1))

        for index, option in enumerate(options):
            active = index == selected

            color = curses.color_pair(2 if active else 1)
            prefix = "> " if active else "  "

            text = f"{prefix}{index + 1:02}. {option}"

            screen.addnstr(
                index + 11, 0, text.ljust(min(50, width - 1)), width - 1, color
            )

        screen.addnstr(
            height - 2,
            0,
            "UP/DOWN: Navigate | ENTER: Select",
            width - 1,
            curses.color_pair(1),
        )

        screen.addnstr(height - 1, 0, "ESC: Exit", width - 1, curses.color_pair(1))

        screen.refresh()

        key = screen.getch()

        if key == curses.KEY_UP:
            selected = (selected - 1) % len(options)

        elif key == curses.KEY_DOWN:
            selected = (selected + 1) % len(options)

        elif key in (10, 13, curses.KEY_ENTER):
            return selected

        elif key == 27:
            return len(options) - 1


def run():
    boot()

    selected = 0

    while True:
        selected = curses.wrapper(menu, selected)

        if selected == 0:
            system_info()
            input("\nPress Enter to return...")

        elif selected == 1:
            windows_info()
            input("\nPress Enter to return...")

        elif selected == 2:
            curses.wrapper(resource_monitor)

        elif selected == 3:
            curses.wrapper(process_manager)

        elif selected == 4:
            curses.wrapper(matrix_animation)

        elif selected == 5:
            curses.wrapper(file_explorer)

        elif selected == 6:
            curses.wrapper(network_monitor)

        elif selected == 7:
            curses.wrapper(settings_menu)

        elif selected == 8:
            about()
            input("\nPress Enter to return...")

        elif selected == 9:
            curses.wrapper(windows_process_manager)

        elif selected == 10:
            curses.wrapper(windows_resource_monitor)

        elif selected == 11:
            break


if __name__ == "__main__":
    try:
        run()

    except (KeyboardInterrupt, EOFError):
        pass

    finally:
        clear()
        print(RESET, end="")
        print("[INFO] NEXUS SYSTEM OFFLINE")
