#!/usr/bin/env python3
"""
Enable the Bible Clock Screensaver.

  * Installs a Startup shortcut so the idle watcher runs automatically every
    time you sign in to Windows.
  * Starts the idle watcher right now (so it is active without a sign-out).

Run it again any time -- it is safe to repeat (a second watcher won't start;
they are guarded by a named mutex).
"""

import os
import sys
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
WATCHER = os.path.join(HERE, "idle_watcher.pyw")
CREATE_NO_WINDOW = 0x08000000


def pythonw_path():
    exe = sys.executable
    if exe.lower().endswith("python.exe"):
        cand = exe[:-len("python.exe")] + "pythonw.exe"
        if os.path.exists(cand):
            return cand
    return exe


def startup_lnk():
    startup = os.path.join(os.environ["APPDATA"],
                           r"Microsoft\Windows\Start Menu\Programs\Startup")
    return os.path.join(startup, "Bible Clock Screensaver.lnk")


def make_shortcut(lnk, target, arguments, workdir):
    ps = (
        '$ws = New-Object -ComObject WScript.Shell; '
        '$s = $ws.CreateShortcut(%s); '
        '$s.TargetPath = %s; '
        '$s.Arguments = %s; '
        '$s.WorkingDirectory = %s; '
        '$s.WindowStyle = 7; '
        '$s.Description = "Bible Clock Screensaver"; '
        '$s.Save()'
    ) % (
        _ps_str(lnk), _ps_str(target),
        _ps_str('"' + arguments + '"'), _ps_str(workdir),
    )
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                   creationflags=CREATE_NO_WINDOW)


def _ps_str(s):
    # Single-quoted PowerShell literal (escape embedded single quotes).
    return "'" + s.replace("'", "''") + "'"


def main():
    pyw = pythonw_path()
    make_shortcut(startup_lnk(), pyw, WATCHER, HERE)
    subprocess.Popen([pyw, WATCHER], cwd=HERE, creationflags=CREATE_NO_WINDOW)


if __name__ == "__main__":
    main()
