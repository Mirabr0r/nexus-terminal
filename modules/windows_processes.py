"""Sample Windows process counters using a single persistent PowerShell."""
import json
import subprocess
import threading
from queue import SimpleQueue, Empty
from utils.process_view import process_view
from config import settings

SCRIPT = r'''
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$n = [Environment]::ProcessorCount
while ($null -ne [Console]::ReadLine()) {
    try {
        $rows = @(Get-CimInstance Win32_PerfFormattedData_PerfProc_Process | Where-Object { $_.IDProcess -gt 0 } | ForEach-Object {
            @{pid=[int]$_.IDProcess; name=[string]$_.Name; cpu=[double]$_.PercentProcessorTime / $n; memory=[long]$_.WorkingSet; ppid=[int]$_.CreatingProcessID}
        })
        [Console]::WriteLine((ConvertTo-Json -InputObject @{rows=$rows} -Depth 4 -Compress))
    } catch {
        [Console]::WriteLine((ConvertTo-Json -InputObject @{error=$_.Exception.Message} -Compress))
    }
}
'''

class WindowsSource:
    def __init__(self):
        self.process = subprocess.Popen(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', SCRIPT], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding='utf-8', errors='replace', bufsize=1)
        self.queue = SimpleQueue()
        self.pending = False
        self.reader = threading.Thread(target=self.read, daemon=True)
        self.reader.start()

    def read(self):
        for line in self.process.stdout:
            try: self.queue.put(json.loads(line.strip().lstrip('\ufeff')))
            except ValueError: continue

    def __call__(self):
        import time
        data = None
        try: data = self.queue.get_nowait()
        except Empty: pass
        if data is not None: self.pending = False
        if self.process.poll() is not None: raise RuntimeError('PowerShell disconnected')
        if self.pending and time.monotonic() - self.requested > 20:
            raise RuntimeError('Windows response timeout; reopen monitor')
        if not self.pending:
            self.process.stdin.write('UPDATE\n')
            self.process.stdin.flush()
            self.pending = True
            self.requested = time.monotonic()
        if data is None: return None
        if 'error' in data: raise RuntimeError(data['error'])
        return data['rows']

    def close(self):
        try: self.process.stdin.close()
        except OSError: pass
        try: self.process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        self.reader.join(timeout=2)
        self.process.stdout.close()


def windows_process_manager(screen):
    try: source = WindowsSource()
    except OSError as exc:
        def source(): raise RuntimeError('PowerShell unavailable: ' + message)
        message = str(exc)
        process_view(screen, source, 'WINDOWS PROCESSES', 3)
        return
    try: process_view(screen, source, 'WINDOWS PROCESSES', settings['windows_refresh'])
    finally: source.close()
