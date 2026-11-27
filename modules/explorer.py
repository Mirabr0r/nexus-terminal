import curses
import subprocess

from pathlib import Path
from utils.helpers import format_size
from utils.theme import init_theme


def file_viewer(screen, path):
    try:
        if not path.is_file():
            return

        if path.stat().st_size > 1024**2:
            lines = ["File is too large to preview."]
        else:
            lines = path.read_text(encoding="utf-8").splitlines()

            lines = [line.expandtabs(4) for line in lines]

    except UnicodeDecodeError:
        lines = ["This is not a supported text file."]

    except OSError as error:
        lines = [f"Error: {error}"]

    offset = 0

    while True:
        screen.erase()

        height, width = screen.getmaxyx()

        if height < 7 or width < 30:
            screen.addnstr(0, 0, "Resize window", width - 1)
            screen.refresh()

            if screen.getch() in (ord("q"), ord("Q"), ord("й"), ord("Й"), 27):
                break

            continue

        visible_rows = height - 5

        offset = min(offset, max(0, len(lines) - visible_rows))

        screen.addnstr(
            0, 0, "NEXUS FILE VIEWER", width - 1, curses.color_pair(1) | curses.A_BOLD
        )

        screen.addnstr(1, 0, f"File: {path.name}", width - 1, curses.color_pair(1))

        for row, line in enumerate(lines[offset : offset + visible_rows]):
            number = offset + row + 1

            text = f"{number:4} | {line}"

            screen.addnstr(row + 3, 0, text, width - 1, curses.color_pair(1))

        screen.addnstr(
            height - 1,
            0,
            "UP/DOWN: Scroll | Q/Esc: Back",
            width - 1,
            curses.color_pair(1),
        )

        screen.refresh()

        key = screen.get_wch()
        if isinstance(key, str):
            key = ord(key)

        if key == curses.KEY_UP:
            offset = max(0, offset - 1)

        elif key == curses.KEY_DOWN:
            offset = min(max(0, len(lines) - visible_rows), offset + 1)

        elif key in (ord("q"), ord("Q"), ord("й"), ord("Й"), 27):
            break


def file_explorer(screen):
    screen.timeout(-1)
    curses.curs_set(0)
    init_theme()

    screen.keypad(True)

    start_path = Path.cwd()
    current_path = start_path

    selected = 0
    offset = 0
    message = ""

    while True:
        screen.erase()

        height, width = screen.getmaxyx()

        if height < 10 or width < 30:
            screen.addnstr(0, 0, "Resize window", width - 1)
            screen.refresh()

            if screen.getch() in (ord("q"), ord("Q"), ord("й"), ord("Й"), 27):
                break

            continue

        try:
            entries = sorted(
                current_path.iterdir(),
                key=lambda item: (not item.is_dir(), item.name.lower()),
            )

        except OSError as error:
            entries = []
            message = str(error)

        items = [current_path.parent] + entries

        folders = sum(1 for item in entries if item.is_dir())

        files = sum(1 for item in entries if item.is_file())

        selected = min(selected, len(items) - 1)
        visible_rows = height - 8

        if selected < offset:
            offset = selected

        elif selected >= offset + visible_rows:
            offset = selected - visible_rows + 1

        screen.addnstr(
            0,
            0,
            "NEXUS FILE EXPLORER v0.6.1",
            width - 1,
            curses.color_pair(1) | curses.A_BOLD,
        )

        screen.addnstr(2, 0, f"Path: {current_path}", width - 1, curses.color_pair(1))

        screen.addnstr(
            3,
            0,
            f"Folders: {folders} | Files: {files}",
            width - 1,
            curses.color_pair(1),
        )

        for row, item in enumerate(items[offset : offset + visible_rows]):
            index = row + offset

            if index == 0:
                text = "[DIR]  .."

            elif item.is_dir():
                text = f"[DIR]  {item.name}"

            else:
                try:
                    size = format_size(item.stat().st_size)
                except OSError:
                    size = "Unknown"

                text = f"[FILE] {item.name} ({size})"

            if index == selected:
                color = curses.color_pair(2)
            else:
                color = curses.color_pair(1)

            screen.addnstr(row + 5, 0, text.ljust(width - 1), width - 1, color)

        screen.addnstr(height - 3, 0, message, width - 1, curses.color_pair(1))

        screen.addnstr(
            height - 2,
            0,
            "UP/DOWN | Enter | H Home | R Reset",
            width - 1,
            curses.color_pair(1),
        )

        screen.addnstr(
            height - 1,
            0,
            "Backspace: Parent | Q/Esc: Exit",
            width - 1,
            curses.color_pair(1),
        )

        screen.refresh()

        key = screen.get_wch()
        if isinstance(key, str):
            key = ord(key)
        message = ""

        if key == curses.KEY_UP:
            selected = max(0, selected - 1)

        elif key == curses.KEY_DOWN:
            selected = min(len(items) - 1, selected + 1)

        elif key in (10, 13, curses.KEY_ENTER):
            target = items[selected]

            if target.is_dir():
                current_path = target
                selected = 0
                offset = 0

            else:
                file_viewer(screen, target)

        elif key == ord("e"):
            target = items[selected]

            if target.is_life():
                try:
                    subprocess.Popen(
                        ["code", str(target)],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )

                    message = "Opening in VS Code..."

                except OSError:
                    message = "VS Code is not available."

        elif key == ord("h"):
            current_path = Path.home()
            selected = 0
            offset = 0

        elif key == ord("r"):
            current_path = start_path
            selected = 0
            offset = 0

        elif key in (curses.KEY_BACKSPACE, 127, 8):
            current_path = current_path.parent
            selected = 0
            offset = 0

        elif key in (ord("q"), ord("Q"), ord("й"), ord("Й"), 27):
            break
