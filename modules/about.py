from config import APP_NAME, VERSION
from utils.theme import get_ansi_color
from utils.helpers import clear


def about():
    clear()

    print(get_ansi_color())
    print("=" * 40)
    print("ABOUT NEXUS".center(40))
    print("=" * 40)

    print(f"\nProject: {APP_NAME}")
    print(f"Version: {VERSION}")
    print("Developer: Mirabror")
    print("Language: Python")
    print("Status: Release candidate")

    print("\n" + "=" * 40)
