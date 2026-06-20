#!/usr/bin/env python3
"""
Bible Clock Screensaver -- data builder  (OPTIONAL)
===================================================

You do NOT need to run this to use the screensaver: it already ships with
verses.tsv and headings.tsv.  Run it only if you want to *regenerate* that
bundled data -- for example to switch translations, or to re-apply a personal
list of "downvoted" verses to leave out.

It writes two tab-separated files next to itself:

  verses.tsv    DisplayBook <TAB> chapter <TAB> verse <TAB> text
                Only chapters 1-12 and verses 1-59 (all a 12-hour clock needs).

  headings.tsv  DisplayBook <TAB> chapter <TAB> headingText
                The heading shown at the top of each hour (:00, no verse 0).

Inputs (all optional -- the script degrades gracefully):

  * Scripture text  -- downloaded from the public-domain insert-bible-verse
    repository.  Change TRANSLATION below to pick a different version.

  * Downvotes to exclude  -- a ratings.json file in the format used by the
    original interactive Bible Clock app:
        { "book:chapter:verse": "like" | "dislike", ... }
    Every "dislike" entry is removed from verses.tsv.  If no ratings.json is
    found, nothing is excluded.

  * Chapter headings  -- lifted from the original bible-clock.html if it is
    present.  If it is not found, the existing headings.tsv is left untouched.

Usage:
    python build_data.py [PATH_TO_ORIGINAL_BIBLE_CLOCK_FOLDER]

If no path is given, it looks for a sibling folder named "Bible Clock".
"""

import json
import os
import re
import sys
import urllib.request

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# Translation to bundle. Any <key>.csv that exists in the source repo works,
# e.g. "kjv", "asv", "wbt", "web", "ylt".
TRANSLATION = "web"
CSV_URL = ("https://raw.githubusercontent.com/stephenharris/insert-bible-verse/"
           "master/assets/scripture/%s.csv" % TRANSLATION)


def display_name(csv_book):
    """'1 samuel' -> '1 Samuel', 'song of solomon' -> 'Song Of Solomon'."""
    return csv_book.title()


def source_dir():
    """Folder that may hold ratings.json and bible-clock.html (both optional)."""
    if len(sys.argv) > 1:
        return sys.argv[1]
    return os.path.join(os.path.dirname(OUT_DIR), "Bible Clock")


def load_disliked(src):
    path = os.path.join(src, "ratings.json")
    try:
        ratings = json.load(open(path, encoding="utf-8"))
        dis = {k for k, v in ratings.items() if v == "dislike"}
        print("Excluding %d downvoted verses (from %s)." % (len(dis), path))
        return dis
    except Exception:
        print("No ratings.json found -- not excluding any verses.")
        return set()


def build_verses(disliked):
    print("Downloading %s ..." % CSV_URL)
    raw = urllib.request.urlopen(CSV_URL, timeout=60).read().decode("utf-8", "replace")

    nospace_to_csv = {}
    rows = []
    for line in raw.split("\n"):
        parts = line.split("\t", 3)
        if len(parts) < 4:
            continue
        book, ch_s, vs_s, text = parts
        nospace_to_csv[book.replace(" ", "")] = book
        try:
            ch, vs = int(ch_s), int(vs_s)
        except ValueError:
            continue
        if not (1 <= ch <= 12 and 1 <= vs <= 59):
            continue
        if ("%s:%d:%d" % (book, ch, vs)) in disliked:
            continue
        rows.append((display_name(book), ch, vs, text.strip()))

    out = os.path.join(OUT_DIR, "verses.tsv")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        for dn, ch, vs, text in rows:
            f.write("%s\t%d\t%d\t%s\n" % (dn, ch, vs, text))
    print("Wrote %d verses -> %s" % (len(rows), out))
    return nospace_to_csv


def build_headings(src, nospace_to_csv):
    html_path = os.path.join(src, "bible-clock.html")
    if not os.path.exists(html_path):
        print("No bible-clock.html found -- left existing headings.tsv unchanged.")
        return

    html = open(html_path, encoding="utf-8").read()
    m = re.search(r"const CHAPTER_HEADINGS\s*=\s*\{(.*?)\n\};", html, re.S)
    if not m:
        print("CHAPTER_HEADINGS block not found -- left headings.tsv unchanged.")
        return

    book_re = re.compile(r"^\s*'?([0-9a-z ]+?)'?:\s*\{\s*$")
    entry_re = re.compile(r"^\s*(\d+):\s*([\"'])(.*)\2\s*,?\s*$")

    cur = None
    rows = []
    for line in m.group(1).split("\n"):
        if line.strip() in ("},", "}"):
            cur = None
            continue
        bm = book_re.match(line)
        if bm:
            cur = bm.group(1)
            continue
        em = entry_re.match(line)
        if em and cur is not None:
            ch = int(em.group(1))
            text = em.group(3).replace("\\'", "'").replace('\\"', '"')
            csv_book = nospace_to_csv.get(cur, cur)
            rows.append((display_name(csv_book), ch, text))

    out = os.path.join(OUT_DIR, "headings.tsv")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        for dn, ch, text in rows:
            f.write("%s\t%d\t%s\n" % (dn, ch, text))
    print("Wrote %d chapter headings -> %s" % (len(rows), out))


def main():
    src = source_dir()
    disliked = load_disliked(src)
    nospace_to_csv = build_verses(disliked)
    build_headings(src, nospace_to_csv)


if __name__ == "__main__":
    main()
