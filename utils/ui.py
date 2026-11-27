"""Shared terminal drawing and keyboard helpers."""
import curses
import unicodedata

BACK = ('q', 'Q', 'й', 'Й', '\x1b')
ENTER = (10, 13, curses.KEY_ENTER, '\n', '\r')


def put(screen, row, text, attr=0):
    height, width = screen.getmaxyx()
    if not 0 <= row < height or width < 2:
        return
    # Strip control characters and account for wide Unicode characters.
    chars, size = [], 0
    for ch in str(text):
        if not ch.isprintable():
            ch = ' '
        cells = 0 if unicodedata.combining(ch) else (2 if unicodedata.east_asian_width(ch) in 'WF' else 1)
        if size + cells > width - 1:
            break
        chars.append(ch)
        size += cells
    try:
        screen.addstr(row, 0, ''.join(chars), attr)
    except curses.error:
        pass  # Terminal may have resized during drawing.


def keypress(screen):
    try:
        return screen.get_wch()
    except curses.error:
        return None


def draw_lines(screen, lines, footer, offset=0):
    h, w = screen.getmaxyx()
    visible = max(0, h - 1)
    offset = max(0, min(offset, len(lines) - visible))
    for row, line in enumerate(lines[offset:offset + visible]):
        put(screen, row, line, curses.color_pair(1))
    put(screen, h - 1, footer, curses.color_pair(1) | curses.A_DIM)
    return offset
