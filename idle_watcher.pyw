#!/usr/bin/env python3
"""
Bible Clock Screensaver  --  idle watcher
=========================================

Runs quietly in the background (no window).  When the laptop has had no
keyboard / mouse activity for the configured number of seconds, it launches
the fullscreen Bible Clock screensaver.  The screensaver itself closes on the
first key press or mouse movement; this watcher also force-closes it the
moment activity resumes, as a safety backstop, and then waits for the next
idle period.

Why a watcher instead of a real Windows .scr screensaver?
  This PC has Smart App Control enabled, which blocks home-built unsigned
  executables (a custom .scr would never run).  Python is a trusted, signed
  app, so this approach works within that policy.

Timeout:  edit timeout.txt (a whole number of seconds) in this folder.
          Default is 300 seconds (5 minutes).  Re-read automatically.

Only one watcher runs at a time (guarded by a named mutex).
"""

import ctypes
import os
import sys
import time
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SCREENSAVER = os.path.join(HERE, "bible_screensaver.pyw")
TIMEOUT_FILE = os.path.join(HERE, "timeout.txt")
DEFAULT_TIMEOUT = 300          # seconds of idle before the screensaver appears

CREATE_NO_WINDOW = 0x08000000


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]


def idle_seconds():
    """Seconds since the last system-wide keyboard or mouse input."""
    lii = LASTINPUTINFO()
    lii.cbSize = ctypes.sizeof(lii)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
    tick = ctypes.windll.kernel32.GetTickCount()
    return ((tick - lii.dwTime) & 0xFFFFFFFF) / 1000.0


def read_timeout():
    try:
        with open(TIMEOUT_FILE, encoding="utf-8") as f:
            val = int(f.read().strip())
            if val >= 5:
                return val
    except Exception:
        pass
    return DEFAULT_TIMEOUT


def single_instance():
    """Return True if we are the only watcher; False if one already runs."""
    ERROR_ALREADY_EXISTS = 183
    ctypes.windll.kernel32.CreateMutexW(None, False, "BibleClockScreensaverWatcher")
    return ctypes.windll.kernel32.GetLastError() != ERROR_ALREADY_EXISTS


def launch():
    return subprocess.Popen([sys.executable, SCREENSAVER],
                            cwd=HERE, creationflags=CREATE_NO_WINDOW)


def main():
    if not single_instance():
        return

    proc = None
    while True:
        try:
            timeout = read_timeout()
            idle = idle_seconds()

            # The screensaver exited (user dismissed it) -> reset.
            if proc is not None and proc.poll() is not None:
                proc = None

            if proc is None:
                if idle >= timeout:
                    proc = launch()
            else:
                # Activity resumed -> make sure the screensaver is gone.
                if idle < 1.5:
                    try:
                        proc.terminate()
                    except Exception:
                        pass
                    proc = None
        except Exception:
            # Never let the watcher die on a transient error.
            pass
        time.sleep(0.5)


if __name__ == "__main__":
    main()
