import os
import platform
import socket
import getpass

from datetime import datetime
from utils.helpers import clear
from utils.theme import get_ansi_color


def system_info():
    clear()

    current_dir = os.getcwd()
    home_dir = os.path.expanduser("~")
    now = datetime.now()

    print(get_ansi_color())
    print("=" * 40)
    print("SYSTEM INFORMATION".center(40))
    print("=" * 40)

    print(f"\nOS: {platform.system()}")
    print(f"Kernel: {platform.release()}")
    print(f"Architecture: {platform.machine()}")
    print(f"Python: {platform.python_version()}")
    print(f"Hostname: {socket.gethostname()}")
    print(f"User: {getpass.getuser()}")
    print(f"CPU threads: {os.cpu_count()}")

    print(f"Current directory: {current_dir}")
    print(f"Home directory: {home_dir}")

    print(f"Day: {now.strftime('%A')}")
    print(f"Date: {now.strftime('%d.%m.%Y')}")
    print(f"Time: {now.strftime('%H:%M:%S')}")

    print("\n" + "=" * 40)
