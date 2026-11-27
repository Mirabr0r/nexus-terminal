import os
import psutil
from config import settings
from utils.process_view import process_view


def collect_processes():
    rows = []
    for p in psutil.process_iter(['pid', 'name', 'exe', 'ppid', 'memory_info', 'cpu_percent'], ad_value=None):
        try:
            i = p.info
            name = i['name'] or 'Unknown'
            if name.lower() in ('mainthread', 'main thread') and i['exe']:
                name = os.path.basename(i['exe'])
            rows.append(dict(pid=i['pid'], name=name, exe=i['exe'], ppid=i['ppid'], cpu=i['cpu_percent'], memory=i['memory_info'].rss if i['memory_info'] else 0))
        except (psutil.Error, OSError):
            continue
    return rows


def process_manager(screen):
    collect_processes()  # Prime non-blocking CPU measurements.
    process_view(screen, collect_processes, 'UBUNTU PROCESSES', settings['refresh_interval'])
