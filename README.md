# Bible Clock Screensaver

A standalone, hands-off **screensaver** version of the Bible Clock. When your
laptop sits idle, the screen fills with a Bible verse whose **chapter matches
the current hour** (12-hour clock) and whose **verse matches the current
minute** — e.g. at 3:16 it cycles through John 3:16, Genesis 3:16, and every
other Book 3:16 — alongside an analog chronograph and the digital time. Move
the mouse or press any key and it vanishes instantly.

This is completely separate from the original interactive **Bible Clock** app
(in the neighboring folder). That one is untouched.

## What's different from the original

- **No upvote / downvote.** There is no rating UI — it's a passive screensaver.
- **Your downvoted verses are gone.** The 120 verses you had thumbs-downed were
  stripped out when the verse data was bundled, so they never appear.
- **No server, no browser, no internet.** Everything runs locally from two
  bundled data files. It works fully offline.

## Why it's built in Python (not a `.scr` file)

This laptop has **Smart App Control** turned on, which blocks home-built,
unsigned programs — a custom `.scr` screensaver would simply be refused by
Windows. Python is a trusted, signed app (it's why your original Bible Clock
already runs), so the screensaver is built on Python instead. It behaves like a
screensaver: a tiny background **watcher** shows it after the laptop has been
idle, and it closes the moment you touch the keyboard or mouse.

## How it works

| File | Role |
|------|------|
| `bible_screensaver.pyw` | The fullscreen display (verse + analog clock + time). |
| `idle_watcher.pyw` | Runs in the background; launches the screensaver after idle. |
| `enable.pyw` | Turns it on: installs autostart + starts the watcher now. |
| `disable.pyw` | Turns it off: removes autostart + stops the watcher. |
| `verses.tsv` | Bundled scripture (World English Bible), downvotes removed. |
| `headings.tsv` | Curated chapter headings shown at the top of each hour (`:00`). |
| `timeout.txt` | Minutes-of-idle setting, in **seconds**. Default `300` (5 min). |
| `build_data.py` | Re-generates the two `.tsv` files (only needed to rebuild). |

It is **already installed and running** — it auto-starts each time you sign in.

## Everyday use

- **Preview it right now:** double-click **`Preview Screensaver`** (or run
  `bible_screensaver.pyw`). Move the mouse to exit.
- **Change the idle delay:** edit `timeout.txt` — put the number of **seconds**
  of inactivity before it appears (e.g. `600` for 10 minutes). No restart needed.
- **Turn it off:** double-click **`Disable Autostart`** (or run `disable.pyw`).
- **Turn it back on:** double-click **`Enable Autostart`** (or run `enable.pyw`).

## Notes

- It shows on your **primary screen**. Any input anywhere dismisses it.
- It does not change your Windows power/sleep settings or the built-in Windows
  screensaver — it runs independently of both.
- Scripture text: public-domain **World English Bible**, from
  [stephenharris/insert-bible-verse](https://github.com/stephenharris/insert-bible-verse).
