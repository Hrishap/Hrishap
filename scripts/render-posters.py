#!/usr/bin/env python3
"""Project compositions, credential and capability tiles, rendered from HTML to WebP.

    python scripts/render-posters.py      # needs: pip install playwright pillow && playwright install chromium

Screenshots in scripts/shots are real captures of each project.
"""
import io, tempfile
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

import brand

OUT = brand.ROOT / "assets"
SHOTS = (Path(__file__).resolve().parent / "shots").as_uri()
FONT = brand.FONT_DIR.as_uri()

CSS = "".join(
    f"@font-face{{font-family:{n};font-weight:{w};src:url({FONT}/{f}-latin-{w}-normal.woff)}}"
    for n, f, ws in [("Bri", "bricolage-grotesque", (500, 700, 800)),
                     ("Ins", "instrument-sans", (400, 500, 600))] for w in ws)
CSS += f"""@font-face{{font-family:Hand;font-weight:700;src:url({FONT}/caveat-latin-700-normal.woff)}}
@font-face{{font-family:Mono;src:url({FONT}/ibm-plex-mono-latin-400-normal.woff)}}
*{{box-sizing:border-box;margin:0;padding:0}} html,body{{background:transparent}} body{{font:400 16px/1.45 Ins;color:#F3F4FA}}
h1,h2,h3,.d{{font-family:Bri;line-height:1;letter-spacing:-.02em}} img{{display:block}}
.card{{position:relative;overflow:hidden;clip-path:polygon(0 0,calc(100% - 26px) 0,100% 26px,100% 100%,0 100%)}}
.mono{{font-family:Mono;font-size:13px}} .chip{{display:inline-block;padding:5px 11px;border:1px solid #ffffff2e;border-radius:6px;font-size:14px;background:#ffffff0d}}"""


def tokens(theme):
    return brand.THEMES[theme]


# ------------------------------------------------------------ credentials
def credentials(theme, narrow):
    t = tokens(theme)
    ink, muted, panel, line = t["ink"], t["muted"], t["panel"], t["line"]
    box = f"background:{panel};box-shadow:inset 0 0 0 1px {line};padding:22px 24px"
    acko = f"""<div class="card" style="{box};grid-row:span 2;{'grid-column:span 2;' if narrow else ''}">
<div style="display:flex;justify-content:space-between;align-items:baseline"><h2 style="font-size:34px">Acko</h2><span class="mono" style="color:{muted};margin-right:14px">Jan to Sep 2026</span></div>
<p style="color:{muted};margin-top:4px">Software engineering intern, Bengaluru</p>
<div style="display:flex;gap:16px;align-items:center;margin-top:22px"><span class="d" style="font-size:88px;font-weight:800;color:{t['indigo']}">6+</span><p style="font-size:18px;line-height:1.35">Java and Spring Boot<br>microservices on AWS Lambda</p></div>
<div style="margin-top:18px;border-top:1px solid {line};padding-top:14px;font-size:16px">Fixed a data integrity bug open for 3+ months, across 3 services.</div></div>"""
    lc = f"""<div class="card" style="background:linear-gradient(140deg,#524EDB,#3A36B0);color:#fff;padding:20px 22px">
<div class="d" style="font-size:52px;font-weight:800">1700+</div><p style="font-weight:600">LeetCode rating</p><p style="font-size:14px;color:#E2E1FF">1000+ DSA problems solved</p></div>"""
    hack = f"""<div class="card" style="{box}"><div class="d" style="font-size:52px;font-weight:800;color:{t['teal']}">1st</div>
<p style="font-weight:600">Hack-o-Fiesta</p><p style="font-size:14px;color:{muted}">36 hour hackathon, IIIT Lucknow</p></div>"""
    edu = f"""<div class="card" style="{box};grid-column:span 2;display:flex;justify-content:space-between;align-items:center;gap:12px">
<div><h3 style="font-size:26px">IIIT Lucknow</h3><p style="color:{muted};font-size:15px;margin-top:4px">B.Tech, Computer Science and AI, 2026. CGPA 8.55</p></div>
<div style="text-align:right;font-size:14px;color:{muted};{'display:none' if narrow else ''}"><b style="color:{ink}">3rd place</b><br>institute coding contest</div></div>"""
    cols = "1fr 1fr" if narrow else "2fr 1fr 1fr"
    w = 420 if narrow else 880
    return w, f"""<body style="color:{ink};width:{w}px"><div style="display:grid;grid-template-columns:{cols};gap:10px">{acko}{lc}{hack}{edu}</div></body>"""


# ------------------------------------------------------------ MOSAIC
def mosaic(narrow):
    w = 420 if narrow else 880
    note = lambda color, title, body: f"""<div style="border-top:3px solid {color};padding-top:10px"><div class="d" style="font-size:24px;font-weight:700;color:{color}">{title}</div><p style="font-size:14.5px;color:#C7CAE0;margin-top:6px">{body}</p></div>"""
    reads = note("#3FD9C2", "Reads run.", "Looking at notes, files and windows is marked read only.")
    writes = note("#F0B267", "Changes wait.", "Anything that alters state sits under an approval line until you say yes.")

    def thumb(src, pos, title, body):
        return f"""<div style="background:#151829;border:1px solid #30345A"><div style="height:{210 if narrow else 220}px;overflow:hidden"><img src="{SHOTS}/{src}" style="width:100%;height:100%;object-fit:cover;object-position:{pos}"></div>
<div style="padding:13px 16px"><b>{title}</b><p style="font-size:14px;color:#A9ADC8">{body}</p></div></div>"""
    thumbs = (thumb("memory.jpg", "0 0", "Memory you can see into", "Indexes only the folders you allow.")
              + thumb("hub.jpg", "0 0", "A hub for coding agents", "Each agent request gets an answer from you."))
    head = f"""<p class="mono" style="color:#ABA9FF">01 &#8195;flagship</p>
<h1 style="font-size:{62 if narrow else 106}px;font-weight:800;margin-top:6px;white-space:nowrap">MOSAIC OS</h1>
<p class="d" style="font-size:{27 if narrow else 40}px;font-weight:500;color:#3FD9C2;margin-top:6px">AI that asks first.</p>
<p style="font-size:{16 if narrow else 19}px;color:#C7CAE0;max-width:560px;margin-top:10px">A context-aware desktop where the model can look around freely but cannot change a thing on its own.</p>"""
    shot = f"""<img src="{SHOTS}/plan.jpg" style="width:100%;box-shadow:0 30px 70px #000000b0,0 0 0 1px #6D6AFE66">"""
    steps = shot.replace("plan.jpg", "plan-steps.jpg")
    mid = (f"""<div style="margin-top:22px">{steps}</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:22px">{reads}{writes}</div>""" if narrow else
           f"""<div style="display:grid;grid-template-columns:604px 1fr;gap:28px;margin-top:34px;align-items:start">{shot}<div style="padding-top:150px">{reads}<div style="height:36px"></div>{writes}</div></div>""")
    chips = "".join(f'<span class="chip">{c}</span> ' for c in
                    ["800+ unit tests", "Playwright and axe checks", "Undo beside reversible actions"])
    return w, f"""<body style="width:{w}px"><div class="card" style="padding:{26 if narrow else 40}px;background:radial-gradient(ellipse 90% 45% at 85% 0,#4540B8,transparent),#0E1020">
{head}{mid}<div style="display:grid;grid-template-columns:{'1fr' if narrow else '1fr 1fr'};gap:14px;margin-top:28px">{thumbs}</div>
<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:22px;align-items:center">{chips}<span class="mono" style="color:#8E93B3;margin-left:{'0' if narrow else 'auto'}">web prototype, simulated data</span></div></div></body>"""


# ------------------------------------------------------------ DevPulse
def devpulse(narrow):
    w = 420 if narrow else 880

    def node(title, body, hot=False):
        edge = "#3FD9C2" if hot else "#3A3F70"
        return f"""<div style="flex:1;background:linear-gradient(160deg,#20243F,#141729);border:1px solid {edge};border-radius:12px;padding:16px 15px;box-shadow:{'0 0 34px #3FD9C230' if hot else 'none'}">
<div class="d" style="font-size:21px;font-weight:700">{title}</div><div style="font-size:13.5px;color:#A9ADC8;margin-top:8px;line-height:1.5">{body}</div></div>"""

    def link(label=""):
        if narrow:
            return f"""<div style="height:34px;display:flex;justify-content:center;gap:10px;align-items:center"><div style="width:3px;height:100%;background:linear-gradient(#6D6AFE,#3FD9C2)"></div><span class="mono" style="color:#3FD9C2">{label}</span></div>"""
        return f"""<div style="width:{46 if label else 30}px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px"><span class="mono" style="color:#3FD9C2;font-size:11px">{label}</span><div style="height:3px;width:100%;background:linear-gradient(90deg,#6D6AFE,#3FD9C2)"></div></div>"""
    pipe = (node("VS Code extension", "batches events<br>keeps unsent ones") + link("API key")
            + node("Spring Boot API", "validates<br>drops duplicates", True) + link()
            + node("PostgreSQL", "raw events<br>Flyway migrations") + link()
            + node("Next.js", "flow score<br>timeline"))
    # how FlowDetector cuts sessions: a new one after >120 s idle or a repository switch
    ticks = lambda color, n: "".join(f'<i style="width:5px;height:26px;background:{color};border-radius:2px"></i>' for _ in range(n))
    cut = lambda text: f'<div style="flex:1;min-width:{56 if narrow else 120}px;text-align:center;border-left:2px dashed #ffffff45;border-right:2px dashed #ffffff45;font-size:{11 if narrow else 13}px;color:#A9ADC8;line-height:1.3;padding:0 4px">{text}</div>'
    group = lambda color, n: f'<div style="display:flex;gap:{3 if narrow else 5}px">{ticks(color, n)}</div>'
    n = (7, 8, 6) if narrow else (17, 20, 13)
    strip = (group("#6D6AFE", n[0]) + cut("idle over<br>2 minutes") + group("#8F8CFF", n[1])
             + cut("repository<br>switch") + group("#3FD9C2", n[2]))
    return w, f"""<body style="width:{w}px"><div class="card" style="padding:{24 if narrow else 36}px;background:radial-gradient(ellipse 70% 60% at 0 100%,#10554F66,transparent),#0E1020">
<p class="mono" style="color:#ABA9FF">02 &#8195;engineering depth</p>
<div style="display:{'block' if narrow else 'flex'};align-items:flex-end;justify-content:space-between;margin-top:8px"><h1 style="font-size:{56 if narrow else 72}px;font-weight:800">DevPulse</h1>
<p class="d" style="font-size:{21 if narrow else 25}px;font-weight:500;color:#C7CAE0;{'margin-top:8px' if narrow else 'text-align:right'}">Focus time, measured<br>without a start button.</p></div>
<div style="display:flex;flex-direction:{'column' if narrow else 'row'};margin-top:28px;align-items:stretch">{pipe}</div>
<div style="margin-top:26px;background:#ffffff08;border-radius:12px;padding:18px 18px 16px"><p style="font-weight:600">Where one flow session ends and the next begins</p>
<div style="display:flex;align-items:center;gap:8px;margin-top:14px">{strip}</div></div></div></body>"""


# ------------------------------------------------------------ PawPatrol and Skinwise
def pawpatrol():
    return 420, f"""<body style="width:420px"><div class="card" style="height:580px;padding:30px;background:radial-gradient(ellipse 100% 60% at 80% 100%,#1D7A62,transparent),#0C211D">
<p class="mono" style="color:#7FE3CC">03 &#8195;real-world coordination</p><h2 style="font-size:58px;font-weight:800;margin-top:10px">PawPatrol</h2>
<p class="d" style="font-size:23px;font-weight:500;color:#D5EFE8;margin-top:10px;line-height:1.2">Whoever spots an injured stray<br>can rarely rescue it. This closes the gap.</p>
<img src="{SHOTS}/paw-list.png" style="position:absolute;width:196px;right:26px;top:262px;border-radius:26px;transform:rotate(7deg);border:6px solid #06100E">
<img src="{SHOTS}/paw-map.png" style="position:absolute;width:212px;left:44px;top:226px;border-radius:28px;transform:rotate(-5deg);border:6px solid #06100E;box-shadow:0 24px 50px #000c">
<div style="position:absolute;left:0;right:0;bottom:0;padding:18px 30px;background:#06100EEC;font-size:15px"><b style="color:#7FE3CC">Rules live in Postgres.</b> A modified app cannot skip verification.</div></div></body>"""


def skinwise():
    return 420, f"""<body style="width:420px"><div class="card" style="height:580px;padding:30px;background:radial-gradient(ellipse 100% 60% at 20% 100%,#8B3FA8,transparent),#1F1030">
<p class="mono" style="color:#F4A9D2">04 &#8195;applied AI, live</p><h2 style="font-size:58px;font-weight:800;margin-top:10px">Skinwise</h2>
<p class="d" style="font-size:23px;font-weight:500;color:#F0DDF7;margin-top:10px;line-height:1.2">A selfie in, a routine out,<br>matched to your budget.</p>
<div style="position:absolute;left:30px;top:222px;width:360px;height:262px;overflow:hidden;border-radius:10px;border:1px solid #ffffff30;box-shadow:0 24px 50px #000a;background:#1a0f29">
<img src="{SHOTS}/skin.jpg" style="position:absolute;width:850px;max-width:none;left:-430px;top:-190px"></div>
<div style="position:absolute;left:30px;bottom:34px"><span class="chip">MediaPipe</span> <span class="chip">Gemini</span> <span class="chip">Next.js</span></div></div></body>"""


# ------------------------------------------------------------ portfolio
def portfolio(narrow):
    w = 420 if narrow else 880
    ink = "#22211E"
    pill = f"display:inline-block;background:{ink};color:#F6F5F1;border-radius:6px;padding:11px 18px;font-weight:600;font-size:16px;white-space:nowrap"
    return w, f"""<body style="width:{w}px;color:{ink}"><div class="card" style="background:#F6F5F1;box-shadow:inset 0 0 0 1px #D8D5CB">
<div style="padding:{'24px 22px 4px' if narrow else '34px 38px 0'}"><h1 style="font-family:Hand;font-size:{46 if narrow else 74}px;letter-spacing:0;white-space:nowrap">My portfolio is a city.</h1>
<p style="font-size:{15 if narrow else 18}px;color:#55524A;margin-top:8px;max-width:640px">A hand-drawn place you can drive around. Experience is a tower, projects are a gallery, and MOSAIC is still under construction.</p></div>
<div style="overflow:hidden;margin-top:{8 if narrow else 4}px"><img src="{SHOTS}/city.jpg" style="display:block;width:{124 if narrow else 100}%;margin-left:{-12 if narrow else 0}%"></div>
<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;padding:{'14px 22px 22px' if narrow else '18px 38px 30px'};border-top:2px solid {ink}">
<span style="{pill}">Drive into the city</span><span class="mono" style="color:#55524A;text-align:right">city-portfolio-one.vercel.app</span></div></div></body>"""


# ------------------------------------------------------------ smaller builds
def lab(name, line, art):
    return 300, f"""<body style="width:300px"><div class="card" style="height:310px;background:#131626;box-shadow:inset 0 0 0 1px #2A2F48">
<div style="height:186px;overflow:hidden;background:#20243F">{art}</div><div style="padding:16px 18px"><h3 style="font-size:28px">{name}</h3><p style="font-size:15px;color:#A9ADC8;margin-top:8px">{line}</p></div></div></body>"""


def _svg(inner):
    return f'<svg width="300" height="186" viewBox="0 0 300 186" style="display:block;background:linear-gradient(150deg,#252A55,#111426)">{inner}</svg>'


def _tree():
    paths = [("M34 93C80 93 80 46 128 46", 0), ("M34 93C80 93 80 140 128 140", 1), ("M128 46C180 46 180 24 236 24", 0),
             ("M128 46C180 46 180 76 236 76", 0), ("M128 140C180 140 180 118 266 118", 1), ("M128 140C180 140 180 164 236 164", 0)]
    lines = "".join(f'<path d="{d}" fill="none" stroke="{"#3FD9C2" if hot else "#6D6AFE"}" stroke-width="{3 if hot else 2}" opacity="{1 if hot else .65}"/>' for d, hot in paths)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x, y, r, c in
                   [(34, 93, 11, "#F3F4FA"), (128, 46, 8, "#8B88FF"), (128, 140, 8, "#3FD9C2"), (236, 24, 6, "#8B88FF"),
                    (236, 76, 6, "#8B88FF"), (266, 118, 9, "#3FD9C2"), (236, 164, 6, "#8B88FF")])
    return _svg(lines + dots)


def _swarm():
    pts = [(62, 70), (106, 126), (150, 54), (168, 112), (214, 78), (246, 132), (118, 92), (206, 148)]
    ground = "".join(f'<ellipse cx="150" cy="112" rx="{r}" ry="{r*.46}" fill="none" stroke="#6D6AFE" opacity="{o}"/>' for r, o in [(60, .5), (100, .32), (140, .18)])
    links = "".join(f'<path d="M{pts[i][0]} {pts[i][1]}L{pts[j][0]} {pts[j][1]}" stroke="#A9A7FF" opacity=".55"/>' for i, j in
                    [(0, 6), (6, 2), (2, 4), (4, 3), (3, 6), (6, 1), (4, 5), (3, 7), (5, 7)])
    agents = "".join(f'<circle cx="{x}" cy="{y}" r="{13 if i == 6 else 8}" fill="{"#3FD9C2" if i in (6, 4) else "#8B88FF"}"/>'
                     f'<circle cx="{x}" cy="{y}" r="{20 if i == 6 else 14}" fill="none" stroke="#ffffff" opacity=".18"/>' for i, (x, y) in enumerate(pts))
    return _svg(ground + links + agents)


LAB = {
    "lives": ("ParallelLives", "Branch your life choices and compare the outcomes.", _tree()),
    "swarm": ("SwarmMind", "AI agents with memories, living in a 3D world.", _swarm()),
    "mood": ("MoodMenu", "Tell it your mood. Get something to cook.",
             '<div style="height:100%;display:flex;flex-direction:column;justify-content:center;gap:8px;padding:0 24px;background:linear-gradient(150deg,#3A2A66,#12343A)">'
             + "".join(f'<span class="d" style="font-size:{s}px;font-weight:800;color:{c};opacity:{o}">{m}</span>' for m, s, c, o in
                       [("comfort", 46, "#F3F4FA", 1), ("quick", 36, "#3FD9C2", .9), ("healthy", 30, "#A9A7FF", .7)]) + "</div>"),
}


# ------------------------------------------------------------ capabilities
ICONS = {
    "server": '<path d="M4 5h16v5H4zM4 14h16v5H4zM7 7.5h.01M7 16.5h.01"/>',
    "gate": '<path d="M3 12h5M16 12h5M8 4v16M16 4v16M8 12h8" stroke-dasharray="none"/>',
    "screen": '<path d="M3 4h18v13H3zM9 21h6M12 17v4"/>',
    "tree": '<path d="M12 4v5M12 9H6v5M12 9h6v5M4 14h4v5H4zM16 14h4v5h-4z"/>',
}


def toolkit(theme, narrow):
    t = tokens(theme)
    ink, muted, panel, line = t["ink"], t["muted"], t["panel"], t["line"]

    def card(icon, title, lead, rest, color):
        return f"""<div class="card" style="background:{panel};box-shadow:inset 0 0 0 1px {line};padding:22px 24px">
<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.8">{ICONS[icon]}</svg>
<h3 style="font-size:26px;margin-top:12px">{title}</h3><p style="font-size:18px;font-weight:600;margin-top:10px">{lead}</p><p style="font-size:15px;color:{muted};margin-top:4px">{rest}</p></div>"""
    cards = (card("server", "Backends that stay correct", "Java, Spring Boot, PostgreSQL", "Spring Security, JPA, REST, microservices, Node.js, MongoDB, Supabase, AWS Lambda, Docker", t["indigo"])
             + card("gate", "AI features with limits", "Gemini API, MediaPipe", "Human approval flows, face analysis, scikit-learn", t["teal"])
             + card("screen", "Interfaces that stay clear", "TypeScript, React, Next.js", "React Native, Expo, Tailwind CSS, Vitest, Playwright", t["indigo"])
             + card("tree", "Problem solving underneath", "C++, data structures, algorithms", "Distributed systems, system design, networking, Python, SQL", t["teal"]))
    w = 420 if narrow else 880
    return w, f"""<body style="width:{w}px;color:{ink}"><div style="display:grid;grid-template-columns:{'1fr' if narrow else '1fr 1fr'};gap:10px">{cards}</div></body>"""


def main():
    jobs = {}
    for theme in ("dark", "light"):
        for narrow in (False, True):
            s = f"-{theme}{'-narrow' if narrow else ''}"
            jobs["credentials" + s] = credentials(theme, narrow)
            jobs["toolkit" + s] = toolkit(theme, narrow)
    for narrow in (False, True):
        s = "-narrow" if narrow else ""
        jobs["mosaic" + s] = mosaic(narrow)
        jobs["devpulse" + s] = devpulse(narrow)
        jobs["portfolio" + s] = portfolio(narrow)
    jobs["pawpatrol"], jobs["skinwise"] = pawpatrol(), skinwise()
    for key, args in LAB.items():
        jobs["lab-" + key] = lab(*args)
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        browser = p.chromium.launch()
        for name, (w, body) in jobs.items():
            page = browser.new_page(viewport={"width": w, "height": 200}, device_scale_factor=2)
            f = Path(tmp) / f"{name}.html"
            f.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{body}")
            page.goto(f.as_uri())
            page.wait_for_load_state("networkidle")
            page.evaluate("document.fonts.ready")
            png = page.locator("body").screenshot(omit_background=True)
            Image.open(io.BytesIO(png)).save(OUT / f"{name}.webp", "WEBP", quality=90, method=6)
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
