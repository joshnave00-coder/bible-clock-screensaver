#!/usr/bin/env python3
"""
Bible Clock Screensaver  --  fullscreen display
================================================

Shows Bible verses whose chapter matches the current hour (12-hour clock)
and whose verse matches the current minute -- e.g. at 3:16 it cycles through
John 3:16, Genesis 3:16, and every other Book 3:16.  At the top of the hour
(:00, no verse 0) it shows curated chapter headings instead.

* No voting / no rating UI -- it is a passive, hands-off screensaver.
* Verses the user previously downvoted were stripped out when the bundled
  data files were built, so they never appear here.
* Fully offline & self-contained: reads verses.tsv + headings.tsv from its
  own folder.  No network, no server.

Launch it directly to preview.  ANY key, mouse click, mouse wheel, or real
mouse movement exits immediately -- a screensaver must never trap the user.
The companion idle_watcher.pyw launches this automatically after the laptop
has been idle for a while.
"""

import os
import sys
import math
import random
import datetime
import tkinter as tk

# ── Palette (mirrors the original web app: gold on near-black) ──────────
BG       = "#080807"
GOLD     = "#c9a84c"
GOLD_LT  = "#e8d5a3"
GOLD_DIM = "#7a5e1a"
TEXT     = "#e8d5b7"
TEXT_DIM = "#9a8060"
RED      = "#b83226"
BEZEL    = "#14120a"
RING     = "#3a2e10"
FACE     = "#0c0b08"
HAND     = "#ddd0b8"
RING_GOLD = "#6b5a2a"   # muted gold for the thin chapter ring

HERE = os.path.dirname(os.path.abspath(__file__))


def set_dpi_awareness():
    """Render at native resolution so text/clock stay crisp on HiDPI laptops."""
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)   # per-monitor aware
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def screen_size(root):
    """Physical primary-screen pixels (matches Tk's space once DPI-aware)."""
    try:
        import ctypes
        w = ctypes.windll.user32.GetSystemMetrics(0)
        h = ctypes.windll.user32.GetSystemMetrics(1)
        if w > 1 and h > 1:
            return w, h
    except Exception:
        pass
    return root.winfo_screenwidth(), root.winfo_screenheight()


def load_data():
    """Read the two bundled data files into lookup tables."""
    verses = {}     # chapter*100+verse -> [ (book, ch, vs, text, is_heading), ... ]
    headings = {}   # chapter           -> [ (book, ch, 0,  text, True),       ... ]

    vpath = os.path.join(HERE, "verses.tsv")
    with open(vpath, encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t", 3)
            if len(parts) < 4:
                continue
            book, ch_s, vs_s, text = parts
            try:
                ch, vs = int(ch_s), int(vs_s)
            except ValueError:
                continue
            verses.setdefault(ch * 100 + vs, []).append((book, ch, vs, text, False))

    hpath = os.path.join(HERE, "headings.tsv")
    if os.path.exists(hpath):
        with open(hpath, encoding="utf-8") as f:
            for line in f:
                parts = line.rstrip("\n").split("\t", 2)
                if len(parts) < 3:
                    continue
                book, ch_s, text = parts
                try:
                    ch = int(ch_s)
                except ValueError:
                    continue
                headings.setdefault(ch, []).append((book, ch, 0, text, True))
    return verses, headings


def spaced(s, gap=" "):
    """Add gentle letter-spacing (Cinzel-style tracking) for labels."""
    return gap.join(list(s))


class Screensaver:
    def __init__(self):
        self.verses, self.headings = load_data()

        self.root = tk.Tk()
        self.root.title("Bible Clock")
        self.root.configure(bg=BG)
        self.root.attributes("-fullscreen", True)
        self.root.attributes("-topmost", True)
        self.root.config(cursor="none")

        # Use the physical primary-screen size from the Win32 API. With the
        # process marked DPI-aware this equals Tk's render coordinate space,
        # so the layout can never be computed against a different size than
        # what actually gets drawn (the bug that pushed content off-screen).
        self.root.update_idletasks()
        self.W, self.H = screen_size(self.root)

        self.canvas = tk.Canvas(self.root, width=self.W, height=self.H,
                                bg=BG, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)

        # ── Fonts (scaled to the screen) ────────────────────────────────
        vf = max(20, int(self.H * 0.030))
        rf = max(14, int(self.H * 0.020))
        df = max(34, int(self.H * 0.058))
        af = max(12, int(self.H * 0.018))
        tf = max(11, int(self.H * 0.013))
        self.verse_font = ("Georgia", vf, "italic")
        self.ref_font   = ("Georgia", rf)
        self.dig_font   = ("Georgia", df)
        self.ampm_font  = ("Georgia", af)
        self.title_font = ("Georgia", tf)

        # ── Clock geometry (top-right corner) ───────────────────────────
        self.R = int(min(self.W, self.H) * 0.085)
        pad = int(self.R * 0.55)
        self.cx = self.W - pad - self.R
        self.cy = pad + self.R

        # ── Rotation state ──────────────────────────────────────────────
        self.cur_list = []
        self.cur_idx = 0
        self.last_minute = -1
        self.last_rotate = datetime.datetime.now()
        self.rot_interval_ms = 10000

        # ── Static scenery ──────────────────────────────────────────────
        self.canvas.create_text(self.W / 2, self.H * 0.07,
                                 text=spaced("BIBLE CLOCK"), fill=GOLD_DIM,
                                 font=self.title_font)
        self.draw_clock_face()

        # ── Exit-on-input wiring ────────────────────────────────────────
        self.start = datetime.datetime.now()
        for ev in ("<Motion>", "<Key>", "<Button>", "<MouseWheel>"):
            self.root.bind_all(ev, self.on_activity)
        self.root.bind_all("<Escape>", lambda e: self.quit())  # always exits

        self.root.after(250, lambda: self.root.focus_force())
        self.tick()

    # ── Input handling ──────────────────────────────────────────────────
    def on_activity(self, event):
        # Ignore the spurious events that fire as the window first appears.
        if (datetime.datetime.now() - self.start).total_seconds() < 0.8:
            return
        self.quit()

    def quit(self):
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    # ── Verse selection ─────────────────────────────────────────────────
    def build_current(self, now):
        h12 = now.hour % 12 or 12
        m = now.minute
        src = self.headings.get(h12, []) if m == 0 else self.verses.get(h12 * 100 + m, [])
        self.cur_list = list(src)
        random.shuffle(self.cur_list)
        self.cur_idx = 0
        self.last_rotate = now
        count = max(1, len(self.cur_list))
        self.rot_interval_ms = max(8000, 60000 // count)
        self.render_verse()

    def render_verse(self):
        self.canvas.delete("content")
        if not self.cur_list:
            self.canvas.create_text(self.W / 2, self.H * 0.46, tags="content",
                                    text="No scripture found for this hour and minute.",
                                    fill=TEXT_DIM, font=self.verse_font,
                                    width=int(self.W * 0.72), justify="center")
            return

        book, ch, vs, text, is_heading = self.cur_list[self.cur_idx]
        if is_heading:
            ref = "%s, Chapter %d" % (book, ch)
        else:
            ref = "%s   %d:%d" % (book, ch, vs)

        item = self.canvas.create_text(
            self.W / 2, self.H * 0.44, tags="content",
            text=text, fill=TEXT, font=self.verse_font,
            width=int(self.W * 0.72), justify="center", anchor="center")

        bbox = self.canvas.bbox(item)
        ref_y = (bbox[3] if bbox else self.H * 0.5) + self.H * 0.045
        self.canvas.create_text(self.W / 2, ref_y, tags="content",
                                text=ref, fill=GOLD, font=self.ref_font)

    # ── Analog chronograph ───────────────────────────────────────────────
    def _pt(self, cx, cy, r, deg):
        t = math.radians(deg - 90)
        return cx + r * math.cos(t), cy + r * math.sin(t)

    def draw_clock_face(self):
        c, cx, cy, R = self.canvas, self.cx, self.cy, self.R
        c.create_oval(cx - R, cy - R, cx + R, cy + R, fill=BEZEL, outline=RING, width=2)
        ir = R * 0.93
        c.create_oval(cx - ir, cy - ir, cx + ir, cy + ir, fill=FACE, outline="")
        gr = R * 0.89
        c.create_oval(cx - gr, cy - gr, cx + gr, cy + gr, outline=RING_GOLD, width=1)

        # minute ticks
        for i in range(60):
            if i % 5 == 0:
                continue
            x1, y1 = self._pt(cx, cy, R * 0.84, i * 6)
            x2, y2 = self._pt(cx, cy, R * 0.90, i * 6)
            c.create_line(x1, y1, x2, y2, fill=RING, width=1)

        # hour markers
        for i in range(12):
            cardinal = (i % 3 == 0)
            col = GOLD if cardinal else GOLD_DIM
            w = max(3, int(R * 0.05)) if cardinal else max(2, int(R * 0.03))
            r1 = R * 0.74 if cardinal else R * 0.78
            x1, y1 = self._pt(cx, cy, r1, i * 30)
            x2, y2 = self._pt(cx, cy, R * 0.90, i * 30)
            c.create_line(x1, y1, x2, y2, fill=col, width=w, capstyle="round")

        # sub-dial ring at 6 o'clock
        sx, sy, sr = cx, cy + R * 0.48, R * 0.22
        c.create_oval(sx - sr, sy - sr, sx + sr, sy + sr, fill="#0a0907", outline=RING, width=1)
        self._sub = (sx, sy, sr)

    def draw_hands(self, now):
        c, cx, cy, R = self.canvas, self.cx, self.cy, self.R
        c.delete("hands")

        ms = now.microsecond / 1_000_000
        sec = now.second + ms
        minute = now.minute + sec / 60.0
        hour = (now.hour % 12) + minute / 60.0

        # hour hand
        x, y = self._pt(cx, cy, R * 0.50, hour / 12.0 * 360)
        c.create_line(cx, cy, x, y, fill=HAND, width=max(4, int(R * 0.055)),
                      capstyle="round", tags="hands")
        # minute hand
        x, y = self._pt(cx, cy, R * 0.74, minute / 60.0 * 360)
        c.create_line(cx, cy, x, y, fill=HAND, width=max(3, int(R * 0.035)),
                      capstyle="round", tags="hands")
        # second hand (+ short tail)
        sa = sec / 60.0 * 360
        x, y = self._pt(cx, cy, R * 0.80, sa)
        xt, yt = self._pt(cx, cy, R * 0.18, sa + 180)
        c.create_line(xt, yt, x, y, fill=RED, width=max(1, int(R * 0.02)),
                      capstyle="round", tags="hands")

        # sub-dial second hand
        sx, sy, sr = self._sub
        x, y = self._pt(sx, sy, sr * 0.78, sa)
        c.create_line(sx, sy, x, y, fill=RED, width=max(1, int(R * 0.018)),
                      capstyle="round", tags="hands")
        c.create_oval(sx - 2, sy - 2, sx + 2, sy + 2, fill=RED, outline="", tags="hands")

        # centre cap
        cr = max(3, int(R * 0.06))
        c.create_oval(cx - cr, cy - cr, cx + cr, cy + cr, fill=GOLD, outline="", tags="hands")

    # ── Time display (digital) ───────────────────────────────────────────
    def draw_digital(self, now):
        self.canvas.delete("time")
        hd = now.hour % 12 or 12
        digital = "%02d:%02d" % (hd, now.minute)
        ampm = "AM" if now.hour < 12 else "PM"
        item = self.canvas.create_text(self.W / 2, self.H * 0.76, tags="time",
                                       text=digital, fill=GOLD_LT, font=self.dig_font)
        bb = self.canvas.bbox(item)
        ampm_y = (bb[3] if bb else self.H * 0.80) + self.H * 0.018
        self.canvas.create_text(self.W / 2, ampm_y, tags="time",
                                text=spaced(ampm), fill=GOLD_DIM, font=self.ampm_font)

    # ── Main loop ─────────────────────────────────────────────────────────
    def tick(self):
        now = datetime.datetime.now()
        self.draw_hands(now)
        self.draw_digital(now)

        if now.minute != self.last_minute:
            self.last_minute = now.minute
            self.build_current(now)
        elif len(self.cur_list) > 1:
            elapsed = (now - self.last_rotate).total_seconds() * 1000
            if elapsed >= self.rot_interval_ms:
                self.cur_idx = (self.cur_idx + 1) % len(self.cur_list)
                self.last_rotate = now
                self.render_verse()

        self.root.after(50, self.tick)

    def run(self):
        self.root.mainloop()


def main():
    set_dpi_awareness()
    try:
        Screensaver().run()
    except Exception as exc:
        # Never crash silently into a black screen the user can't escape.
        try:
            import tkinter.messagebox as mb
            mb.showerror("Bible Clock Screensaver", str(exc))
        except Exception:
            pass


if __name__ == "__main__":
    main()
