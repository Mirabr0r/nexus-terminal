
# NEXUS Terminal

> Your system. One terminal.

![Version](https://img.shields.io/badge/version-1.0.0-green)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20WSL2-orange)
![Tests](https://img.shields.io/badge/tests-6%20passing-green)

## Overview

NEXUS Terminal is a lightweight, Btop-inspired
system monitoring dashboard built with Python and curses.

Monitor Linux and Windows resources, inspect processes,
explore files, and track network activity directly
from your terminal.

## Features

- Real-time CPU and RAM monitoring
- Windows host monitoring through WSL2
- Interactive process managers
- Process search and sorting
- Live network traffic monitoring
- Custom Unicode Braille graphics engine
- File explorer and file viewer
- VS Code integration
- Matrix-style animation
- Five customizable color themes
- Persistent settings
- Modular architecture
- Read-only process monitoring

## Requirements

- Python 3.10+ (3.12 recommended)
- Linux or Ubuntu on WSL2
- UTF-8 terminal with Braille support
- Windows PowerShell and WSL interop
  for Windows-specific modules

## Installation

Install system dependencies on Ubuntu:

```bash
sudo apt update
sudo apt install git python3-venv iputils-ping
```

Clone the repository:

```bash
git clone https://github.com/Mirabr0r/nexus-terminal.git
cd nexus-terminal
```

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run NEXUS:

```bash
python main.py
```

## Keyboard Controls

| Key | Action |
| --- | --- |
| Up / Down | Navigate |
| Enter | Select / Process details |
| Q / Esc | Return or exit |
| / | Search processes |
| C | Sort by CPU |
| M | Sort by memory |
| N | Sort by name |
| R | Refresh processes |
| PgUp / PgDn | Scroll |

Process-specific shortcuts are available
inside the process managers.

## System Metrics

Linux modules display Linux or WSL resources.
Windows modules display Windows host resources.

Linux process CPU usage may exceed 100%
when multiple logical CPUs are used.

Windows CPU usage is normalized across
logical processors.

Process memory is reported as RSS or Working Set.
These values may include shared memory.

Graph history is stored in memory only.

Network connectivity is checked against 1.1.1.1.
A failed ping does not necessarily indicate
a complete loss of internet connectivity.

## Project Structure

```text
nexus-terminal/
├── main.py
├── config.py
├── modules/
│   ├── about.py
│   ├── explorer.py
│   ├── matrix.py
│   ├── network.py
│   ├── processes.py
│   ├── resources.py
│   ├── settings.py
│   ├── system.py
│   ├── windows.py
│   ├── windows_processes.py
│   └── windows_resources.py
├── utils/
│   ├── graphs.py
│   ├── helpers.py
│   ├── process_view.py
│   ├── theme.py
│   └── ui.py
├── tests/
├── requirements.txt
└── README.md
```

## Technologies

- Python
- Curses
- Psutil
- PowerShell
- Threading
- Subprocess
- JSON
- Unicode Braille
- Unittest

## Testing

```bash
python -m compileall -q main.py config.py modules utils
python -m unittest discover -s tests -v
```

Windows-specific functionality requires
manual testing on a Windows host with WSL2.

## Privacy

NEXUS is designed to monitor system resources locally.
Process monitoring is read-only.

Local settings, virtual environments, and environment
files are excluded from the Git repository.

## Roadmap

- [x] Linux system monitoring
- [x] Windows host monitoring
- [x] Interactive process managers
- [x] Braille graphics engine
- [x] Custom themes
- [x] Persistent settings
- [x] Automated tests
- [ ] Extended test coverage
- [ ] Additional terminal improvements
