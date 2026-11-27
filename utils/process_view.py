"""Read-only process table shared by Windows and Linux."""
import curses
import time
from utils.ui import BACK, ENTER, put, keypress
from utils.helpers import format_size
from utils.theme import init_theme


def filter_rows(rows, query, sort_by):
    query = query.casefold()
    rows = [r for r in rows if query in f"{r['pid']} {r['name']}".casefold()]
    if sort_by == 'name':
        return sorted(rows, key=lambda r: (r['name'].casefold(), r['pid']))
    return sorted(rows, key=lambda r: (r.get(sort_by) or 0, -r['pid']), reverse=True)


def process_view(screen, source, title, interval):
    init_theme()
    screen.keypad(True)
    screen.timeout(200)
    rows, status = [], 'Collecting data...'
    query, sort_by = '', 'memory'
    selected, offset = 0, 0
    editing = details = False
    pinned = None
    next_update = 0
    dirty = True
    size = None
    filtered = []
    while True:
        now = time.monotonic()
        if now >= next_update:
            try:
                result = source()
                if result is not None:
                    rows, status = result, 'LIVE'
            except (OSError, ValueError, RuntimeError) as exc:
                status = str(exc)
            next_update = now + interval
            dirty = True
        h, w = screen.getmaxyx()
        if size != (h, w):
            size, dirty = (h, w), True
        if dirty:
            filtered = filter_rows(rows, query, sort_by)
        if pinned is not None:
            selected = next((i for i, r in enumerate(filtered) if r['pid'] == pinned), selected)
        selected = min(max(0, selected), max(0, len(filtered)-1))
        if dirty:
            screen.erase()
            visible = max(1, h - 6)
            offset = min(max(0, offset), max(0, len(filtered)-visible))
            offset = max(0, min(offset, selected))
            offset = max(offset, selected-visible+1)
            color = curses.color_pair(1)
            put(screen, 0, f'╭─ NEXUS / {title} ─', color | curses.A_BOLD)
            put(screen, 1, f'{status} | {len(filtered)}/{len(rows)} | Sort: {sort_by}', color)
            put(screen, 2, f'Search: {query}' + ('_' if editing else ''), color)
            if details and filtered:
                r = filtered[selected]
                lines = [f"PID: {r['pid']}", f"Name: {r['name']}", ("CPU: N/A" if r.get("cpu") is None else f"CPU: {r['cpu']:.1f}%"), f"RAM (resident): {format_size(r['memory'])}", f"Executable: {r.get('exe') or 'Unavailable'}", f"Parent PID: {r.get('ppid', 'Unavailable')}"]
                for i, line in enumerate(lines, 3):
                    if i < h-1: put(screen, i, line, color)
            else:
                name_width = max(8, min(45, w - 34))
                put(screen, 3, f"{'PID':<8}{'NAME':<{name_width}}{'CPU':>8}{'RAM':>14}", color | curses.A_BOLD)
                for i, r in enumerate(filtered[offset:offset+visible]):
                    cpu = r.get('cpu')
                    cpu_text = f'{cpu:.1f}%' if cpu is not None else 'N/A'
                    line = f"{r['pid']:<8}{r['name'][:name_width]:<{name_width}}{cpu_text:>8}{format_size(r['memory']):>14}"
                    put(screen, i+4, line, curses.color_pair(2 if i+offset == selected else 1))
            footer = 'Type search | Enter/Esc: Done' if editing else ('Enter/Esc: List' if details else '↑↓ PgUp/PgDn | / Search | C CPU M RAM N Name | Enter Details | R Refresh | Q Back')
            put(screen, h-1, footer, color)
            screen.refresh()
            dirty = False
        key = keypress(screen)
        if key is None: continue
        dirty = True
        if editing:
            if key in ENTER or key == '\x1b': editing = False
            elif key in (curses.KEY_BACKSPACE, '\x7f', '\b'): query = query[:-1]
            elif isinstance(key, str) and key.isprintable(): query = (query + key)[:80]
            selected, pinned = 0, None
        elif details:
            if key in ENTER or key in BACK: details = False
        elif key in BACK: return
        elif key in ('/', 's', 'S'): editing = True
        elif key in ('c', 'C', 'с', 'С'): sort_by, selected, pinned = 'cpu', 0, None
        elif key in ('m', 'M', 'ь', 'Ь'): sort_by, selected, pinned = 'memory', 0, None
        elif key in ('n', 'N', 'т', 'Т'): sort_by, selected, pinned = 'name', 0, None
        elif key in ('r', 'R', 'к', 'К'): next_update = 0
        elif key in ENTER and filtered: details = True
        elif key in (curses.KEY_UP, curses.KEY_DOWN, curses.KEY_PPAGE, curses.KEY_NPAGE):
            delta = {curses.KEY_UP:-1, curses.KEY_DOWN:1, curses.KEY_PPAGE:-max(1,h-6), curses.KEY_NPAGE:max(1,h-6)}[key]
            selected = max(0, min(selected+delta, len(filtered)-1))
            pinned = filtered[selected]['pid'] if filtered else None
