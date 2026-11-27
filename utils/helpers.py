import os


def clear():
    os.system("clear")


def format_size(size):
    units = ["B", "KiB", "MiB", "GiB", "TiB"]

    for unit in units:
        if size < 1024 or unit == "TiB":
            return f"{size:.1f} {unit}"

        size /= 1024


def progress_bar(percent):
    percent = max(0, min(100, percent))

    filled = int(percent / 5)
    empty = 20 - filled

    bar = "█" * filled + "░" * empty

    return f"[{bar}] {percent:.1f}%"
