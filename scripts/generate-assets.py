#!/usr/bin/env python3
"""Vector assets: hero, activity strip, sign-off.

    python scripts/generate-assets.py            # hero and sign-off
    python scripts/generate-assets.py activity   # weekly commit strip (needs network)

Needs: pip install fonttools. Project compositions are built by render-posters.py.
"""
import json, os, subprocess, sys, tempfile, urllib.request
from datetime import date, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

import brand

USER = "Hrishap"
AUTHOR = "Hrishap"
OUT = brand.ROOT / "assets"
FONTS = {"display": "bricolage-grotesque-latin-800-normal.woff",
         "medium": "bricolage-grotesque-latin-500-normal.woff",
         "body": "instrument-sans-latin-400-normal.woff",
         "mono": "ibm-plex-mono-latin-400-normal.woff"}
_loaded = {}


def font(key):
    if key not in _loaded:
        f = TTFont(brand.FONT_DIR / FONTS[key])
        _loaded[key] = (f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
    return _loaded[key]


class Canvas:
    def __init__(self, w, h, theme, title):
        self.w, self.h, self.theme, self.title = w, h, theme, title
        self.c, self.defs, self.body = brand.THEMES[theme], {}, []

    def text(self, x, y, s, key="body", size=20, fill="ink", anchor="start", track=0.0):
        f, glyphs, cmap, upm = font(key)
        adv = sum(f["hmtx"][cmap.get(ord(ch), ".notdef")][0] for ch in s)
        width = adv * size / upm + track * size * max(len(s) - 1, 0)
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        scale, pen_x, uses = size / upm, 0, []
        for ch in s:
            name = cmap.get(ord(ch), ".notdef")
            gid = f"g-{key}-{ord(ch):x}"
            if gid not in self.defs:
                pen = SVGPathPen(glyphs)
                glyphs[name].draw(pen)
                self.defs[gid] = pen.getCommands()
            if ch != " ":
                uses.append(f'<use href="#{gid}" x="{pen_x:.0f}"/>')
            pen_x += f["hmtx"][name][0] + track * upm
        self.body.append(f'<g fill="{self.c[fill]}" transform="translate({x:.1f} {y:.1f}) '
                         f'scale({scale:.5f} {-scale:.5f})">{"".join(uses)}</g>')

    def save(self, name, narrow):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.defs.items())
        c, w, h = self.c, self.w, self.h
        OUT.mkdir(exist_ok=True)
        (OUT / f"{name}-{self.theme}{'-narrow' if narrow else ''}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{escape(self.title)}"><title>{escape(self.title)}</title>'
            f'<defs>{defs}<linearGradient id="ground" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{c["bg"]}"/><stop offset="1" stop-color="{c["bg2"]}"/></linearGradient>'
            f'<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
            f'<path d="M40 0H0V40" fill="none" stroke="{c["line"]}" stroke-width="1" opacity=".45"/></pattern></defs>'
            f'<clipPath id="shape"><path d="M0 0H{w-44}L{w} 44V{h}H0Z"/></clipPath><g clip-path="url(#shape)">'
            f'<rect width="{w}" height="{h}" fill="url(#ground)"/><rect width="{w}" height="{h}" fill="url(#grid)"/>'
            f'{"".join(self.body)}</g></svg>\n', encoding="utf-8")


def hero(theme, narrow):
    title = ("Hrishap Joshi. Intelligent on top, strict underneath. Artwork: a network of nodes floats above "
             "a gate; one request passes through to an ordered grid below, another is stopped.")
    if not narrow:
        c = Canvas(1200, 540, theme, title)
        c.body.append(brand.artwork(918, 262, 52, theme))
        c.body.append(brand.monogram(60, 48, 62, c.c["ink"], c.c["teal"], box=c.c["panel"]))
        c.text(140, 87, "Software engineer", "medium", 24, "muted")
        c.text(52, 258, "Hrishap", "display", 144, track=-.035)
        c.text(52, 378, "Joshi", "display", 144, track=-.035)
        c.text(60, 452, "Intelligent on top.", "medium", 38, track=-.01)
        c.text(60, 498, "Strict underneath.", "medium", 38, "teal", track=-.01)
    else:
        c = Canvas(720, 1120, theme, title)
        c.body.append(brand.artwork(360, 830, 58, theme))
        c.body.append(brand.monogram(48, 44, 72, c.c["ink"], c.c["teal"], box=c.c["panel"]))
        c.text(140, 91, "Software engineer", "medium", 30, "muted")
        c.text(40, 270, "Hrishap", "display", 164, track=-.035)
        c.text(40, 406, "Joshi", "display", 164, track=-.035)
        c.text(48, 486, "Intelligent on top.", "medium", 50)
        c.text(48, 546, "Strict underneath.", "medium", 50, "teal")
    c.save("hero", narrow)


def signoff(theme, narrow):
    a, b = "Let\u2019s build something", "that holds."
    w, h = (720, 430) if narrow else (1200, 300)
    c = Canvas(w, h, theme, "Let's build something that holds.")
    c.body.append(f'<path d="M0 {h*.34:.0f}H{w}" stroke="{c.c["teal"]}" stroke-width="2" opacity=".5"/>')
    c.body.append(brand.monogram(w / 2 - 48, h * .34 - 48, 96, c.c["ink"], c.c["teal"], box=c.c["panel"]))
    if narrow:
        c.text(w / 2, 290, a, "display", 52, anchor="middle", track=-.02)
        c.text(w / 2, 352, b, "display", 52, "teal", "middle", track=-.02)
    else:
        c.text(w / 2, 232, f"{a} {b}", "display", 56, anchor="middle", track=-.02)
    c.save("signoff", narrow)


# ---------------------------------------------------------------- commit history
def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def commit_days(repos_dir=None):
    """Author dates of commits in public, non-fork repositories."""
    since = date.today() - timedelta(days=371)
    with tempfile.TemporaryDirectory() as tmp:
        if repos_dir:
            paths = [p for p in Path(repos_dir).iterdir() if (p / ".git").exists()]
        else:
            headers = {"Accept": "application/vnd.github+json"}
            if os.environ.get("GITHUB_TOKEN"):
                headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
            url = f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner"
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as r:
                repos = [x for x in json.load(r) if not x["fork"] and not x["private"] and x["size"]]
            paths = []
            for repo in repos:
                dest = Path(tmp) / repo["name"]
                git("clone", "--quiet", "--bare", "--filter=blob:none", repo["clone_url"], str(dest))
                paths.append(dest)
        days = []
        for p in paths:
            if p.name == USER:      # leave out edits to this profile itself
                continue
            out = git("log", f"--author={AUTHOR}", f"--since={since}", "--format=%ad",
                      "--date=short", cwd=p)
            days += [date.fromisoformat(d) for d in out.split()]
    return days


def activity(repos_dir=None):
    days = commit_days(repos_dir)
    monday = date.today() - timedelta(days=date.today().weekday())
    weeks = [monday - timedelta(weeks=51 - i) for i in range(52)]
    counts = [sum(w <= d < w + timedelta(days=7) for d in days) for w in weeks]
    total = sum(counts)
    title = f"{total} commits in public repositories over the last 52 weeks, one cell per week."
    for theme in brand.THEMES:
        for narrow in (False, True):
            w, h = (720, 330) if narrow else (1200, 170)
            c = Canvas(w, h, theme, title)
            per_row = 26 if narrow else 52
            cell = (w - 72) / per_row
            c.text(36, 52, f"{total} commits in public repositories", "medium", 32 if narrow else 26)
            c.text(w - 36 if not narrow else 36, 52 if not narrow else 92, "last 52 weeks", "body",
                   24 if narrow else 20, "muted", "start" if narrow else "end")
            top = 118 if narrow else 82
            for i, n in enumerate(counts):
                x, y = 36 + (i % per_row) * cell, top + (i // per_row) * (cell * 2.4 + 10)
                alpha = 0 if not n else .3 if n < 5 else .55 if n < 15 else .78 if n < 40 else 1
                fill, op = (c.c["teal"], alpha) if n else (c.c["line"], 1)
                c.body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell*.74:.1f}" height="{cell*2.4:.1f}" '
                              f'rx="3" fill="{fill}" fill-opacity="{op}"/>')
            if not narrow:
                c.text(36, 156, weeks[0].strftime("%b %Y"), "mono", 15, "muted")
                c.text(w - 36, 156, "this week", "mono", 15, "muted", "end")
            c.save("activity", narrow)
    print(title)


if __name__ == "__main__":
    if sys.argv[1:2] == ["activity"]:
        activity(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        for theme in brand.THEMES:
            for narrow in (False, True):
                hero(theme, narrow)
                signoff(theme, narrow)
