"""Shared identity: palette, type, the HJ monogram and the hero artwork."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = Path(__file__).resolve().parent / "fonts"

INDIGO, VIOLET, TEAL = "#6D6AFE", "#A18BFF", "#3FD9C2"

THEMES = {
    "dark": dict(bg="#0C0E15", bg2="#171A2B", panel="#151828", line="#2A2F48",
                 ink="#F3F4FA", muted="#9DA3BD", teal="#3FD9C2", indigo="#8B88FF",
                 top="#6D6AFE", side="#3C39B8", front="#4F4CD8", cube=("#2B3052", "#171A30", "#20243F")),
    "light": dict(bg="#F4F4FB", bg2="#E7E7FA", panel="#FFFFFF", line="#D5D6EA",
                  ink="#14162A", muted="#545A7A", teal="#08766A", indigo="#4B47D6",
                  top="#8381FF", side="#4B47C9", front="#6562E8", cube=("#D9DAF1", "#B5B7DC", "#C6C8E8")),
}


def monogram(x, y, s, ink, gate=TEAL, box=None):
    """H and J share a stem. The crossbar is the gate: the one teal stroke."""
    k = s / 100
    frame = ""
    if box:
        frame = f'<path d="M0 0H80L100 20V100H0Z" fill="{box}"/>'
    return (f'<g transform="translate({x} {y}) scale({k})">{frame}'
            f'<g fill="none" stroke="{ink}" stroke-width="9">'
            f'<path d="M26 22V78"/><path d="M72 22V62Q72 78 57 78Q45 78 43 67"/></g>'
            f'<path d="M26 46H72" stroke="{gate}" stroke-width="9" fill="none"/></g>')


def _iso(cx, cy, u):
    """Isometric projection: grid x goes down-right, grid y goes down-left, z is up."""
    def p(x, y, z=0):
        return (cx + (x - y) * u * .866, cy + (x + y) * u * .5 - z * u)
    return p


def _poly(pts, fill, stroke="none", extra=""):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return f'<polygon points="{d}" fill="{fill}" stroke="{stroke}" {extra}/>'


def _box(p, x, y, z, w, d, h, top, left, right, extra=""):
    return (_poly([p(x, y+d, z), p(x+w, y+d, z), p(x+w, y+d, z+h), p(x, y+d, z+h)], left, extra=extra)
            + _poly([p(x+w, y, z), p(x+w, y+d, z), p(x+w, y+d, z+h), p(x+w, y, z+h)], right, extra=extra)
            + _poly([p(x, y, z+h), p(x+w, y, z+h), p(x+w, y+d, z+h), p(x, y+d, z+h)], top, extra=extra))


def artwork(cx, cy, u, theme, animate=True):
    """A section through a system: intelligence on top, one gate, a strict grid below.

    (cx, cy) is the back corner of the bottom layer; u is the grid unit in px.
    """
    t = THEMES[theme]
    p = _iso(cx, cy, u)
    o = []
    o.append(f'<defs><radialGradient id="halo"><stop offset="0" stop-color="{INDIGO}" stop-opacity="{.5 if theme=="dark" else .28}"/>'
             f'<stop offset="1" stop-color="{INDIGO}" stop-opacity="0"/></radialGradient>'
             f'<linearGradient id="slab" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIOLET}"/>'
             f'<stop offset="1" stop-color="{INDIGO}"/></linearGradient></defs>')
    hx, hy = p(2.5, 2.5, 3.4)
    o.append(f'<ellipse cx="{hx:.0f}" cy="{hy:.0f}" rx="{u*6}" ry="{u*4.6}" fill="url(#halo)"/>')
    # strict layer: a 5x5 grid of equal blocks
    c_top, c_left, c_right = t["cube"]
    lit = {(2, 2), (2, 3), (3, 2)}
    for s in range(9):
        for x in range(5):
            y = s - x
            if 0 <= y < 5:
                top = t["teal"] if (x, y) in lit else c_top
                o.append(_box(p, x+.08, y+.08, 0, .84, .84, .55, top, c_left, c_right))
    # the gate: a thin plane with one opening
    z = 2.15
    gate_fill = f'fill-opacity="{.13 if theme=="dark" else .16}"'
    for x0, y0, w, d in [(0, 0, 5, 2), (0, 3, 5, 2), (0, 2, 2, 1), (3, 2, 2, 1)]:
        o.append(_poly([p(x0, y0, z), p(x0+w, y0, z), p(x0+w, y0+d, z), p(x0, y0+d, z)], t["teal"], extra=gate_fill))
    o.append(_poly([p(0, 0, z), p(5, 0, z), p(5, 5, z), p(0, 5, z)], "none", t["teal"], 'stroke-width="2"'))
    o.append(_poly([p(2, 2, z), p(3, 2, z), p(3, 3, z), p(2, 3, z)], "none", t["teal"], 'stroke-width="3"'))
    # the one request that passes
    a, b = p(2.5, 2.5, 4.3), p(2.5, 2.5, .55)
    o.append(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" stroke="{t["teal"]}" stroke-width="3" fill="none"/>')
    # and one that does not: stops on the plane
    a2, b2 = p(.8, 4.1, 4.3), p(.8, 4.1, z)
    o.append(f'<path d="M{a2[0]:.1f} {a2[1]:.1f}L{b2[0]:.1f} {b2[1]:.1f}" stroke="{t["muted"]}" stroke-width="2" stroke-dasharray="3 7" fill="none"/>')
    r = u * .2
    o.append(f'<path d="M{b2[0]-r:.1f} {b2[1]-r*.6:.1f}l{2*r:.1f} {1.2*r:.1f}M{b2[0]+r:.1f} {b2[1]-r*.6:.1f}l{-2*r:.1f} {1.2*r:.1f}" stroke="{t["ink"]}" stroke-width="3"/>')
    # intelligent layer: a floating slab carrying a small network
    zs = 4.3
    o.append(_box(p, 0, 0, zs, 5, 5, .22, "url(#slab)", t["side"], t["front"], 'fill-opacity=".92"'))
    nodes = [(.7, .9), (1.6, 3.9), (2.5, 2.5), (3.7, .8), (4.2, 3.4), (.8, 2.4), (3.0, 4.4), (2.0, 1.1)]
    edges = [(0, 7), (7, 2), (7, 3), (2, 4), (2, 5), (5, 1), (1, 6), (6, 4), (3, 4), (2, 1), (0, 5)]
    for i, j in edges:
        a, b = p(*nodes[i], zs+.22), p(*nodes[j], zs+.22)
        o.append(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" stroke="#FFFFFF" stroke-opacity=".55" stroke-width="1.6"/>')
    for i, n in enumerate(nodes):
        x, y = p(*n, zs+.22)
        cls = f' class="n n{i%3}"' if animate else ""
        o.append(f'<ellipse{cls} cx="{x:.1f}" cy="{y:.1f}" rx="{u*(.2 if i==2 else .12):.1f}" ry="{u*(.12 if i==2 else .072):.1f}" fill="#FFFFFF"/>')
    if animate:
        top, gate, end = p(2.5, 2.5, 4.3), p(2.5, 2.5, z), p(2.5, 2.5, .55)
        dy = end[1] - top[1]
        o.append(f'<ellipse class="pk" cx="{top[0]:.1f}" cy="{top[1]:.1f}" rx="{u*.17:.1f}" ry="{u*.17:.1f}" fill="#FFFFFF" stroke="{t["teal"]}" stroke-width="3"/>')
        o.append(f'<style>.pk{{animation:fall 3.6s cubic-bezier(.5,0,.3,1) infinite}}'
                 f'@keyframes fall{{0%{{transform:translateY(0);opacity:0}}10%{{opacity:1}}'
                 f'80%{{transform:translateY({dy:.0f}px);opacity:1}}100%{{transform:translateY({dy:.0f}px);opacity:0}}}}'
                 f'.n{{animation:glow 4s ease-in-out infinite}}.n1{{animation-delay:1.3s}}.n2{{animation-delay:2.6s}}'
                 f'@keyframes glow{{50%{{opacity:.35}}}}'
                 f'@media (prefers-reduced-motion:reduce){{.pk{{animation:none;transform:translateY({(gate[1]-top[1])*.55:.0f}px)}}.n{{animation:none}}}}</style>')
    return "".join(o)
