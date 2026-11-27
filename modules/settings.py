import curses

from config import settings, save_settings, DEFAULT_SETTINGS
from utils.theme import init_theme


def settings_menu(screen):
    curses.curs_set(0)
    screen.keypad(True)
    curses.set_escdelay(25)

    screen.timeout(-1)

    options = [
        ("Color theme", "theme", ["green", "blue", "amber", "purple", "white"]),
        ("Matrix delay", "matrix_delay", [0.04, 0.09, 0.15]),
        ("Monitor refresh", "refresh_interval", [0.5, 1.0, 2.0]),
        ("Windows refresh", "windows_refresh", [3.0, 5.0, 10.0]),
    ]

    selected = 0
    message = ""

    while True:
        init_theme()
        screen.erase()

        height, width = screen.getmaxyx()

        lines = [
            "NEXUS SETTINGS",
            "=" * 40,
            "",
        ]

        for title, name, values in options:
            lines.append(f"{title}: {settings[name]}")

        lines.extend(
            [
                "Reset to default",
                "Save and return",
                "",
                message,
                "",
                "UP/DOWN: Navigate",
                "LEFT/RIGHT: Change value",
                "ENTER: Select | ESC: Save and back",
            ]
        )

        for row, line in enumerate(lines):
            if row >= height - 1:
                break

            if row == selected + 3:
                color = curses.color_pair(2)
            else:
                color = curses.color_pair(1)

            screen.addnstr(row, 0, line.ljust(width - 1), width - 1, color)

        screen.refresh()

        key = screen.getch()

        if key == curses.KEY_UP:
            selected = (selected - 1) % (len(options) + 2)

        elif key == curses.KEY_DOWN:
            selected = (selected + 1) % (len(options) + 2)

        elif key in (curses.KEY_LEFT, curses.KEY_RIGHT):
            if selected < len(options):
                title, name, values = options[selected]

                index = values.index(settings[name])

                if key == curses.KEY_RIGHT:
                    index += 1
                else:
                    index -= 1

                settings[name] = values[index % len(values)]

        elif key in (10, 13, curses.KEY_ENTER):
            if selected == len(options):
                settings.clear()
                settings.update(DEFAULT_SETTINGS)
                message = "Default settings restored"

            elif selected == len(options) + 1:
                try:
                    save_settings()
                    return
                except OSError:
                    message = "Unable to save settings"

        elif key in (27, ord("q"), ord("Q")):
            try:
                save_settings()
                return
            except OSError:
                message = "Unable to save settings"
