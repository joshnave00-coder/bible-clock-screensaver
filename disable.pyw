#!/usr/bin/env python3
"""
Disable the Bible Clock Screensaver.

  * Removes the Startup shortcut so it no longer runs at sign-in.
  * Stops the idle watcher and closes the screensaver if it is showing.

Re-enable any time by running enable.pyw (or its shortcut).
"""

import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CREATE_NO_WINDOW = 0x08000000


def startup_lnk():
    startup = os.path.join(os.environ["APPDATA"],
                           r"Microsoft\Windows\Start Menu\Programs\Startup")
    return os.path.join(startup, "Bible Clock Screensaver.lnk")


def main():
    # Remove the autostart shortcut.
    try:
        lnk = startup_lnk()
        if os.path.exists(lnk):
            os.remove(lnk)
    except Exception:
        pass

    # Stop the running watcher and any visible screensaver.
    ps = (
        "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" | "
        "Where-Object { $_.CommandLine -like '*idle_watcher*' -or "
        "$_.CommandLine -like '*bible_screensaver*' } | "
        "ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
    )
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                   creationflags=CREATE_NO_WINDOW)


if __name__ == "__main__":
    main()
