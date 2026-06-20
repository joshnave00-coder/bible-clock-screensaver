#!/usr/bin/env python3
"""
Bible Clock Screensaver — data builder.

Produces the two bundled data files the screensaver reads at runtime:

  verses.tsv    DisplayBook \t chapter \t verse \t text
                Only chapters 1-12 and verses 1-59 (all a 12-hour clock needs).
                Downvoted verses (from the original ratings.json) are removed.

  headings.tsv  DisplayBook \t chapter \t headingText
                Curated chapter headings shown at the top of each hour (:00),
                lifted verbatim from the original bible-clock.html.

This runs once at build time so the screensaver itself needs no network,
no Python, and no server — it just reads these two files next to the .scr.
"""

import json
import os
import re
import urllib.request

# ── Paths to the ORIGINAL (untouched) Bible Clock project ─────────────
ORIG_DIR     = r"C:\Users\joshn\Documents\Bible Clock"
RATINGS_FILE = os.path.join(ORIG_DIR, "ratings.json")
HTML_FILE    = os.path.join(ORIG_DIR, "bible-clock.html")

# ── Output directory (this script's own folder) ──────────────────────
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# World English Bible — the translation the user last had selected.
CSV_URL = ("https://raw.githubusercontent.com/stephenharris/insert-bible-verse/"
           "master/assets/scripture/web.csv")


def display_name(csv_book):
    """'1 samuel' -> '1 Samuel', 'song of solomon' -> 'Song Of Solomon'."""
    return csv_book.title()


def main():
    # ── 1. Downvoted verse keys to exclude (value == 'dislike') ───────
    ratings = json.load(open(RATINGS_FILE, encoding="utf-8"))
    disliked = {k for k, v in ratings.items() if v == "dislike"}
    print(f"Excluding {len(disliked)} downvoted verses.")

    # ── 2. Download + parse the scripture CSV ─────────────────────────
    print("Downloading World English Bible text...")
    raw = urllib.request.urlopen(CSV_URL, timeout=60).read().decode("utf-8", "replace")

    # Map a no-space book key ('1corinthians') back to the CSV book
    # name ('1 corinthians') so chapter-heading keys resolve consistently.
    nospace_to_csv = {}
    verse_rows = []
    kept = 0
    for line in raw.split("\n"):
        parts = line.split("\t", 3)
        if len(parts) < 4:
            continue
        book, ch_s, vs_s, text = parts
        nospace_to_csv[book.replace(" ", "")] = book
        try:
            ch = int(ch_s)
            vs = int(vs_s)
        except ValueError:
            continue
        # A 12-hour clock only ever needs chapters 1-12 and verses 1-59.
        if not (1 <= ch <= 12 and 1 <= vs <= 59):
            continue
        key = f"{book}:{ch}:{vs}"
        if key in disliked:
            continue
        verse_rows.append((display_name(book), ch, vs, text.strip()))
        kept += 1

    verses_path = os.path.join(OUT_DIR, "verses.tsv")
    with open(verses_path, "w", encoding="utf-8", newline="\n") as f:
        for dn, ch, vs, text in verse_rows:
            f.write(f"{dn}\t{ch}\t{vs}\t{text}\n")
    print(f"Wrote {kept} verses -> {verses_path}")

    # ── 3. Lift the curated chapter headings out of the HTML ──────────
    html = open(HTML_FILE, encoding="utf-8").read()
    block = re.search(r"const CHAPTER_HEADINGS\s*=\s*\{(.*?)\n\};",
                      html, re.S).group(1)

    book_re  = re.compile(r"^\s*'?([0-9a-z ]+?)'?:\s*\{\s*$")
    entry_re = re.compile(r"^\s*(\d+):\s*([\"'])(.*)\2\s*,?\s*$")

    cur_book = None
    heading_rows = []
    for line in block.split("\n"):
        if line.strip() in ("},", "}"):
            cur_book = None
            continue
        m = book_re.match(line)
        if m:
            cur_book = m.group(1)
            continue
        m = entry_re.match(line)
        if m and cur_book is not None:
            ch = int(m.group(1))
            text = m.group(3).replace("\\'", "'").replace('\\"', '"')
            csv_book = nospace_to_csv.get(cur_book, cur_book)
            heading_rows.append((display_name(csv_book), ch, text))

    headings_path = os.path.join(OUT_DIR, "headings.tsv")
    with open(headings_path, "w", encoding="utf-8", newline="\n") as f:
        for dn, ch, text in heading_rows:
            f.write(f"{dn}\t{ch}\t{text}\n")
    print(f"Wrote {len(heading_rows)} chapter headings -> {headings_path}")


if __name__ == "__main__":
    main()
