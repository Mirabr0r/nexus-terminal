import curses

from config import settings

CURSES_COLORS = {
    "green": curses.COLOR_GREEN,
    "blue": curses.COLOR_CYAN,
    "amber": curses.COLOR_YELLOW,
    "purple": curses.COLOR_MAGENTA,
    "white": curses.COLOR_WHITE,
}

ANSI_COLORS = {
    "green": "\033[32m",
    "blue": "\033[36m",
    "amber": "\033[33m",
    "purple": "\033[35m",
    "white": "\033[37m",
}


def get_ansi_color():
    return ANSI_COLORS[settings["theme"]]


def init_theme():
    curses.start_color()

    color = CURSES_COLORS[settings["theme"]]

    curses.init_pair(1, color, curses.COLOR_BLACK)

    curses.init_pair(2, curses.COLOR_BLACK, color)
