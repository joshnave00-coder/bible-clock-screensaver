# Bible Clock Screensaver

A calm, hands-off **screensaver for Windows** that turns idle time into
scripture. When your PC sits untouched, the screen fills with a Bible verse
whose **chapter matches the current hour** (12-hour clock) and whose **verse
matches the current minute** — so at 3:16 it cycles through John 3:16,
Genesis 3:16, and every other Book 3:16 — beside an analog chronograph and the
digital time. Touch the keyboard or move the mouse and it disappears instantly.

![Screenshot](docs/screenshot.png)

It is fully **offline and self-contained**: all scripture is bundled in two
small data files. No internet, no server, no account, nothing to sign in to.

---

## Features

- **Time-matched verses** — chapter = hour, verse = minute. New verses every
  minute, rotated through if several books share the same chapter:verse.
- **Chapter headings on the hour** — there is no "verse 0", so at `:00` it
  shows a curated chapter heading for each matching book.
- **Analog chronograph** — hour/minute/second hands, a chapter ring, and a
  seconds sub-dial, in a warm gold-on-near-black theme.
- **Digital time** below the verse.
- **Instant exit** — any key, mouse click, scroll, or real mouse movement
  closes it immediately. It can never trap you.
- **Offline** — the World English Bible text is bundled; no network needed.

---

## Requirements

- **Windows 10 or 11.** (It uses Windows APIs for idle detection and the
  Startup folder, so it is Windows-only.)
- **Python 3.8 or newer**, from [python.org](https://www.python.org/downloads/).
  The standard installer includes **Tkinter**, which this needs — so a normal
  install is all you need. During setup it helps to tick *"Add python.exe to
  PATH"*.

No third-party packages are required.

---

## Get it

Clone the repo:

```bash
git clone https://github.com/joshnave00-coder/bible-clock-screensaver.git
```

…or click **Code ▸ Download ZIP** on GitHub and unzip it anywhere you like
(e.g. your Documents folder).

---

## Quick start

### 1. Try it right now

Double-click **`bible_screensaver.pyw`**. It opens full screen. Move the mouse
to exit. (If double-clicking doesn't run it, see *Troubleshooting* below, or
run `pythonw bible_screensaver.pyw` from a terminal in the folder.)

### 2. Turn it into a real screensaver (auto-start when idle)

Double-click **`enable.pyw`**. This:

- installs a shortcut in your Windows **Startup** folder so it runs every time
  you sign in, and
- starts the background watcher immediately.

That's it — after the idle delay (default **5 minutes**) with no input, the
screensaver appears on its own.

### 3. Turn it off

Double-click **`disable.pyw`**. This removes the Startup shortcut and stops the
watcher. To remove it completely, run `disable.pyw` and then delete the folder.

---

## Configure the idle delay

Edit **`timeout.txt`** — put the number of **seconds** of inactivity before the
screensaver appears:

| Value | Delay |
|------:|-------|
| `60`  | 1 minute |
| `300` | 5 minutes *(default)* |
| `600` | 10 minutes |
| `900` | 15 minutes |

The change takes effect within a second — no restart needed.

---

## How it works

The display reads two bundled, tab-separated data files and never touches the
network:

- **`verses.tsv`** — `Book ⇥ chapter ⇥ verse ⇥ text`, limited to chapters 1–12
  and verses 1–59 (everything a 12-hour clock can land on).
- **`headings.tsv`** — `Book ⇥ chapter ⇥ heading`, shown at the top of the hour.

| Time | Looks up | Example match |
|------|----------|---------------|
| 3:16 PM  | chapter 3, verse 16  | *John 3:16* |
| 11:05 AM | chapter 11, verse 5  | *John 11:5* |
| 1:01 AM  | chapter 1, verse 1   | *Genesis 1:1* |
| 12:00 PM | chapter 12 headings  | *Romans 12 — "Living Sacrifices…"* |

Two small programs work together:

- **`bible_screensaver.pyw`** — the full-screen display. It renders at your
  monitor's native resolution, picks the verses for the current minute,
  shuffles and rotates them, and closes on any input.
- **`idle_watcher.pyw`** — a windowless background process. It checks how long
  the system has been idle and launches the screensaver once the delay is
  reached; when you return, it makes sure the screensaver is gone, then waits
  for the next idle period. Only one watcher runs at a time.

It shows on your **primary monitor** and runs independently of Windows' own
power/sleep settings and built-in screensaver.

---

## Why Python instead of a `.scr` file?

Windows screensavers are normally `.scr` programs. Many modern Windows 11 PCs
have **Smart App Control** enabled, which blocks home-built, unsigned programs —
so a custom `.scr` would simply be refused by Windows, and Smart App Control
can't be safely turned off. Python *is* trusted, so this screensaver is built on
Python instead. It behaves like a screensaver (idle → show, activity → hide); it
just isn't selectable from the classic Windows *Screen saver* dropdown.

---

## Rebuilding the verse data (optional)

You don't need this — the data is already bundled. But if you want a different
translation, or to leave out a personal list of verses, run:

```bash
python build_data.py
```

It downloads the chosen translation from the public-domain
[insert-bible-verse](https://github.com/stephenharris/insert-bible-verse)
project and rewrites `verses.tsv`. To use a different version, change the
`TRANSLATION` value near the top of `build_data.py` (e.g. `kjv`, `asv`, `ylt`).

It can also re-apply a personal "downvote" list and regenerate chapter
headings — see the docstring at the top of `build_data.py` for the optional
inputs and how to point it at them.

---

## Files

| File | Purpose |
|------|---------|
| `bible_screensaver.pyw` | The full-screen display. |
| `idle_watcher.pyw` | Background watcher that shows it after idle. |
| `enable.pyw` | Install auto-start + start the watcher now. |
| `disable.pyw` | Remove auto-start + stop the watcher. |
| `timeout.txt` | Idle delay, in seconds (default `300`). |
| `verses.tsv` | Bundled scripture (World English Bible). |
| `headings.tsv` | Curated chapter headings for the top of the hour. |
| `build_data.py` | Optional: regenerate the two `.tsv` files. |
| `docs/screenshot.png` | The screenshot above. |

---

## Troubleshooting

- **Double-clicking a `.pyw` does nothing.** Python's file association may be
  missing. Open a terminal (PowerShell) in the folder and run
  `pythonw bible_screensaver.pyw`. If `pythonw` isn't found, reinstall Python
  from python.org with *"Add python.exe to PATH"* ticked.
- **`ModuleNotFoundError: No module named 'tkinter'`.** Your Python was
  installed without Tkinter (common with some minimal or Store builds).
  Reinstall using the standard python.org installer.
- **It never appears.** The idle delay may not have elapsed, or the watcher
  isn't running. Run `enable.pyw` again (safe to repeat), and lower the value
  in `timeout.txt` to test.
- **I want it gone for good.** Run `disable.pyw`, then delete the folder.

---

## Credits

Scripture text: the public-domain **World English Bible**, via
[stephenharris/insert-bible-verse](https://github.com/stephenharris/insert-bible-verse).

This is a standalone spin-off of an interactive *Bible Clock* web app. The
scripture is public domain; you're free to use and adapt this however you like.
