import curses
import random
import time
from utils.theme import init_theme
from config import settings


def matrix_animation(screen):
    curses.curs_set(0)
    init_theme()

    screen.nodelay(True)

    height, width = screen.getmaxyx()

    chars = "01"

    drops = [random.randint(0, max(0, height - 2)) for _ in range(width - 1)]

    try:
        while True:
            new_height, new_width = screen.getmaxyx()
            if (new_height, new_width) != (height, width):
                height, width = new_height, new_width
                drops = [random.randint(0, max(0, height - 2)) for _ in range(width - 1)]
            screen.erase()

            for x in range(width - 1):
                y = drops[x]

                for trail in range(12):
                    row = y - trail

                    if 0 <= row < height - 1:
                        char = random.choice(chars)

                        screen.addstr(row, x, char, curses.color_pair(1))

                drops[x] += 1

                if drops[x] >= height + 12:
                    drops[x] = random.randint(-10, 0)

            screen.refresh()
            try:
                key = screen.get_wch()
            except curses.error:
                key = None

            if key in ("q", "Q", "й", "Й", "\x1b"):
                break

            time.sleep(settings["matrix_delay"])

    except KeyboardInterrupt:
        pass
