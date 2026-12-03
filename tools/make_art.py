#!/usr/bin/env python3
"""Builds the README images in assets/ (light and dark). Run: python -I tools/make_art.py

The banner draws a tool cabinet in isometric view: six drawers, one per stage, each with its own
icon. Only the Design drawer is open, holding its lead skill, because the kit's rules load one lead
per stage. Every shape is computed here; nothing is traced or copied.
"""
import math
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent

# Four shading tones per theme (top, front, side, cavity) plus text and the one signal colour.
THEMES = {
    "light": dict(bg="#EDF2F4", ink="#12232E", muted="#56676F", hair="#C9D5DB", signal="#E3A02C",
                  top="#FBFCFD", front="#E1E9EE", side="#BFCDD5", inner="#9FB1BB", cavity="#22323C",
                  edge="#12232E", shadow="#12232E", on_signal="#12232E", tile="#FBFCFD"),
    "dark": dict(bg="#0E1920", ink="#E4ECF0", muted="#93A6B0", hair="#2A3A44", signal="#F0B23A",
                 top="#3A4B56", front="#2A3943", side="#1E2B34", inner="#16212A", cavity="#050B0F",
                 edge="#8DA1AC", shadow="#000000", on_signal="#0E1920", tile="#16232B"),
}
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', monospace"

# Icons on a 24-unit grid, drawn as 1.75-unit round strokes. One set, used everywhere.
ICONS = {
    "flag": "M5 21V4M5 4h11l-2.5 4 2.5 4H5",
    "question": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM9.6 9.4a2.5 2.5 0 1 1 3.4 2.4c-.6.3-1 .8-1 1.5v.7M12 17v.1",
    "plan": "M4 6l1.5 1.5L8 5M4 12l1.5 1.5L8 11M4 18l1.5 1.5L8 17M11 6h9M11 12h9M11 18h6",
    "code": "M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16",
    "review": "M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20.5 20.5l-4.6-4.6M8 11l2 2 4-4",
    "braces": "M9 4c-2 0-3 1-3 3v2.5c0 1.2-.8 2-2 2.5 1.2.5 2 1.3 2 2.5V17c0 2 1 3 3 3M15 4c2 0 3 1 3 3v2.5"
              "c0 1.2.8 2 2 2.5-1.2.5-2 1.3-2 2.5V17c0 2-1 3-3 3",
    "design": "M12 3l6 8-6 10-6-10zM12 21v-7.5M12 10.5a1.6 1.6 0 1 0 0 3.2 1.6 1.6 0 0 0 0-3.2z",
    "secure": "M12 3l8 3v6c0 4.6-3.4 8-8 9-4.6-1-8-4.4-8-9V6zM8.5 12l2.5 2.5 4.5-5",
    "write": "M4 20l1-4.5L15.5 5l3.5 3.5L8.5 19zM13.5 7l3.5 3.5M13 20h7",
    "handoff": "M4 8h14l-3.5-3.5M20 16H6l3.5 3.5",
}

# Banner drawers: stage, lead skill, icon. Mirrors KIT-RULES.md.
STATIONS = [("Plan", "Superpowers", "plan"), ("Build", "kit-build", "code"), ("Design", "kit-design", "design"),
            ("Secure", "kit-security", "secure"), ("Write", "kit-writing", "write"),
            ("Hand off", "kit-handoff", "handoff")]

# Diagram rows: stage, lead, fallback (None = no fallback), icon. Mirrors KIT-RULES.md.
ROWS = [("New project", "project-preflight", None, "flag"),
        ("Requirements", "Matt Pocock skills", "superpowers:brainstorming", "question"),
        ("Planning", "Superpowers", None, "plan"),
        ("Coding", "kit-build, Ponytail, Karpathy", None, "code"),
        ("Reviews and launch", "Agent Skills, /eg-precommit-review", "built-in /code-review", "review"),
        ("Language review", "ECC agents", "kit-build", "braces"),
        ("Design", "kit-design", None, "design"),
        ("Security", "kit-security, gitleaks, OSV-Scanner", None, "secure"),
        ("Writing", "kit-writing, MdH Humanizer", None, "write"),
        ("Long chats", "kit-handoff", None, "handoff")]

# The open drawer shows that only its stage's lead loads. REPORT is the line the kit's rules tell
# Claude to end each task with (KIT-RULES.md); it is captioned as an example, not a measurement.
LIT = 2
REPORT = "Skills: kit-design · skipped: kit-security, no auth in this change · Context 21%"


def style(t):
    return (f"<style>.bg{{fill:{t['bg']}}}.ink{{fill:{t['ink']}}}.muted{{fill:{t['muted']}}}"
            f".hair{{stroke:{t['hair']};stroke-width:1}}"
            f".dash{{stroke:{t['muted']};stroke-width:1.5;stroke-dasharray:4 5;fill:none}}"
            f".e{{stroke:{t['edge']};stroke-width:1.4;stroke-linejoin:round}}"
            f".top{{fill:{t['top']}}}.front{{fill:{t['front']}}}.side{{fill:{t['side']}}}"
            f".inner{{fill:{t['inner']}}}.cavity{{fill:{t['cavity']}}}.sig{{fill:{t['signal']}}}"
            f".shadow{{fill:{t['shadow']};opacity:.10}}.tile{{fill:{t['tile']};stroke:{t['hair']};stroke-width:1.5}}"
            f".tile-lit{{fill:{t['signal']}}}.on-sig{{fill:{t['on_signal']}}}"
            f".ic{{fill:none;stroke:{t['ink']};stroke-width:1.75;stroke-linecap:round;stroke-linejoin:round}}"
            f".ic-sig{{fill:none;stroke:{t['on_signal']};stroke-width:1.75;stroke-linecap:round;stroke-linejoin:round}}"
            f".sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}</style>")


def icon(name, x, y, size, cls="ic"):
    k = size / 24
    return f'<path class="{cls}" transform="translate({x:.1f} {y:.1f}) scale({k:.3f})" d="{ICONS[name]}"/>'


# Isometric projection. x runs right and up, y comes toward the viewer (right and down), z is up.
C, S = math.cos(math.pi / 6), 0.5


def P(x, y, z):
    return C * (x + y), S * (y - x) - z


def poly(cls, *pts):
    return f'<path class="{cls}" d="M' + " L".join(f"{a:.1f} {b:.1f}" for a, b in (P(*q) for q in pts)) + 'Z"/>'


def box(x0, x1, y0, y1, z0, z1, top="top", side="side", front="front"):
    """The three faces of a box a viewer can see: the left side (x0), the top and the front (y1)."""
    return [poly(f"{side} e", (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (x0, y0, z0)),
            poly(f"{top} e", (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),
            poly(f"{front} e", (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0))]


def on_front(x, y, z):
    """Transform for drawing flat on a front face: u runs along x, v runs down, starting at (x, y, z)."""
    a, b = P(x, y, z)
    return f'matrix({C:.4f} {-S} 0 1 {a:.1f} {b:.1f})'


W, D, H, BASE = 420, 150, 262, 14        # cabinet width, depth, height, plinth
M, G = 14, 10                            # frame margin and gap between drawers
DW = (W - 2 * M - 2 * G) / 3
DH = (H - BASE - 6 - 2 * M - G) / 2
PULL = 122                               # how far the open drawer slides out


def drawer_face(i, lit):
    stage, _, ic = STATIONS[i]
    text_cls = "on-sig" if lit else "ink"
    return [f'<rect class="{"sig" if lit else "front"} e" width="{DW:.1f}" height="{DH:.1f}" rx="2"/>',
            icon(ic, DW / 2 - 17, 12, 34, "ic-sig" if lit else "ic"),
            f'<text class="{text_cls} sans" x="{DW / 2:.1f}" y="{72}" font-size="21" font-weight="600" '
            f'text-anchor="middle">{escape(stage)}</text>',
            f'<rect class="{"front" if lit else "side"} e" x="{DW / 2 - 21:.1f}" y="{DH - 23:.1f}" width="42" '
            f'height="8" rx="4"/>']


def cabinet():
    """The cabinet in local units, with the LIT drawer pulled out. Returns SVG parts and the screen bbox."""
    out = [poly("shadow", (-4, 0, 0), (W + 10, 0, 0), (W + 10, D + PULL + 22, 0), (-4, D + PULL + 22, 0))]
    out += box(12, W - 12, 6, D - 10, 0, BASE + 1, front="side", side="inner")
    out += box(0, W, 0, D, BASE, H)
    # A lip around the top, the kind a steel cabinet has.
    out.append(poly("front e", (0, D, H), (W, D, H), (W, D, H - 6), (0, D, H - 6)))
    lit_at = None
    for i in range(len(STATIONS)):
        # Three columns, two rows, filled from the bottom: the open drawer then slides out over
        # open floor instead of covering a neighbour.
        r, k = 1 - i // 3, i % 3
        x0 = M + k * (DW + G)
        ztop = H - 6 - M - r * (DH + G)
        if i == LIT:
            lit_at = (x0, ztop)
            out.append(f'<g transform="{on_front(x0, D, ztop)}"><rect class="cavity" width="{DW:.1f}" '
                       f'height="{DH:.1f}"/></g>')
            continue
        out.append(f'<g transform="{on_front(x0, D, ztop)}">' + "".join(drawer_face(i, False)) + "</g>")

    # The open drawer, drawn back to front: floor, far wall, the card it holds, near wall, front panel.
    x0, ztop = lit_at
    tx0, tx1 = x0 + 5, x0 + DW - 5
    zb, zw = ztop - DH + 8, ztop - 22
    y1 = D + PULL
    out.append(poly("inner e", (tx0, D, zb), (tx1, D, zb), (tx1, y1, zb), (tx0, y1, zb)))
    out.append(poly("side e", (tx1 - 3, D, zb), (tx1 - 3, y1, zb), (tx1 - 3, y1, zw), (tx1 - 3, D, zw)))
    cy, cz = D + PULL * 0.42, ztop + 30
    cx0, cx1 = tx0 + 2, tx1 - 5
    out.append(poly("top e", (cx0, cy - 2, cz), (cx1, cy - 2, cz), (cx1, cy, cz), (cx0, cy, cz)))
    out.append(poly("top e", (cx0, cy, cz), (cx1, cy, cz), (cx1, cy, zb), (cx0, cy, zb)))
    out.append(f'<g transform="{on_front(cx0, cy, cz)}">'
               f'<rect class="sig" x="0" y="0" width="{cx1 - cx0:.1f}" height="5"/>'
               f'<text class="ink mono" x="{(cx1 - cx0) / 2:.1f}" y="27" font-size="17" font-weight="700" '
               f'text-anchor="middle">{escape(STATIONS[LIT][1])}</text></g>')
    out += box(tx0, tx0 + 3, D, y1, zb, zw, top="front", side="side", front="side")
    out += box(x0, x0 + DW, y1, y1 + 8, ztop - DH, ztop, top="top", side="side", front="sig")
    out.append(f'<g transform="{on_front(x0, y1 + 8, ztop)}">' + "".join(drawer_face(LIT, True)[1:]) + "</g>")

    pts = [P(x, y, z) for x in (-4, W + 10) for y in (0, D + PULL + 22) for z in (0, H + 40)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    top_y = P(W, 0, H)[1]
    return out, (min(xs), top_y, max(xs), max(ys))


def placed(box_xywh):
    """The cabinet scaled to fit a target box (x, y, w, h), centred in it."""
    parts, (bx0, by0, bx1, by1) = cabinet()
    x, y, w, h = box_xywh
    k = min(w / (bx1 - bx0), h / (by1 - by0))
    dx = x + (w - (bx1 - bx0) * k) / 2 - bx0 * k
    dy = y + (h - (by1 - by0) * k) / 2 - by0 * k
    return [f'<g transform="translate({dx:.1f} {dy:.1f}) scale({k:.4f})">'] + parts + ["</g>"]


def header(w, h, title, desc):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="t d">', f'<title id="t">{escape(title)}</title>',
            f'<desc id="d">{escape(desc)}</desc>']


def banner(t):
    w, h, left = 1280, 600, 80
    stage, lead, _ = STATIONS[LIT]
    desc = ("A tool cabinet with six drawers, one for each stage of work, each with its lead skill: "
            + ", ".join(f"{s}: {k}" for s, k, _ in STATIONS)
            + f". Only the {stage} drawer is open, holding a card that reads {lead}, to show that only that"
              f" stage's lead loads. Below it, an example of the line Claude ends each task with: {REPORT}")
    out = header(w, h, "Claude Starter Kit", desc) + [style(t), f'<rect class="bg" width="{w}" height="{h}"/>']
    out += [f'<text class="ink sans" x="{left - 3}" y="150" font-size="62" font-weight="700">Claude Starter Kit</text>',
            f'<text class="muted sans" x="{left}" y="202" font-size="25">The right skill at each stage of your work.</text>',
            f'<text class="muted sans" x="{left}" y="236" font-size="25">Free, set up with one prompt.</text>']
    # Six small icons in a row: the stages, in order, with the open one lit.
    for i, (s, _, ic) in enumerate(STATIONS):
        x = left + i * 70
        lit = i == LIT
        out.append(f'<rect class="{"tile-lit" if lit else "tile"}" x="{x}" y="290" width="52" height="52" rx="12"/>')
        out.append(icon(ic, x + 12, 302, 28, "ic-sig" if lit else "ic"))
    out.append(f'<text class="muted sans" x="{left}" y="380" font-size="19">Six stages, one drawer open: only the lead</text>')
    out.append(f'<text class="muted sans" x="{left}" y="406" font-size="19">for the stage you are in loads.</text>')
    out += placed((600, 12, 660, 462))
    out += [f'<path class="hair" d="M{left} 486H{w - left}"/>',
            f'<text class="muted sans" x="{left}" y="526" font-size="19">Each task ends with a line like this one:</text>',
            f'<text class="ink mono" x="{left}" y="562" font-size="21">{escape(REPORT)}</text>', "</svg>"]
    return "\n".join(out)


def diagram(t):
    top, row, w = 170, 64, 1280
    h = top + row * len(ROWS) + 64
    tile_x, stage_x, lead_x, fb_x = 80, 148, 420, 915
    desc = "; ".join(f"{s}: {l}" + (f", fallback {f}" if f else "") for s, l, f, _ in ROWS) + "."
    out = header(w, h, "How a task finds its skill", desc) + [style(t), f'<rect class="bg" width="{w}" height="{h}"/>']
    out += ['<text class="ink sans" x="78" y="72" font-size="38" font-weight="700">How a task finds its skill</text>',
            '<text class="muted sans" x="80" y="108" font-size="20">Each stage has one lead. Claude loads it when the work reaches that stage, and no others.</text>',
            f'<text class="muted sans" x="{stage_x}" y="{top - 22}" font-size="17">Stage</text>',
            f'<text class="muted sans" x="{lead_x}" y="{top - 22}" font-size="17">Lead skill</text>',
            f'<text class="muted sans" x="{fb_x}" y="{top - 22}" font-size="17">If the lead isn\'t installed</text>',
            f'<path class="hair" d="M80 {top - 8}H{w - 80}"/>']
    for i, (stage, lead, fb, ic) in enumerate(ROWS):
        y = top + i * row + row / 2
        lit = stage == "Design"
        out.append(f'<rect class="{"tile-lit" if lit else "tile"}" x="{tile_x}" y="{y - 22:.0f}" width="44" height="44" rx="10"/>')
        out.append(icon(ic, tile_x + 10, y - 12, 24, "ic-sig" if lit else "ic"))
        out.append(f'<text class="ink sans" x="{stage_x}" y="{y + 7:.0f}" font-size="21" font-weight="600">{escape(stage)}</text>')
        out.append(f'<text class="ink mono" x="{lead_x}" y="{y + 6:.0f}" font-size="18" font-weight="{700 if lit else 400}">{escape(lead)}</text>')
        if fb:
            out.append(f'<path class="dash" d="M{fb_x - 64} {y:.0f}H{fb_x - 14}"/>')
            out.append(f'<text class="muted mono" x="{fb_x}" y="{y + 6:.0f}" font-size="18">{escape(fb)}</text>')
        out.append(f'<path class="hair" d="M{stage_x} {top + (i + 1) * row}H{w - 80}"/>')
    out.append(f'<text class="muted sans" x="80" y="{h - 26}" font-size="18">The lit tile matches the open drawer in the banner. A dashed line points to the fallback the rules use instead.</text>')
    out.append("</svg>")
    return "\n".join(out)


def social(t):
    """1280x640 card for GitHub's social preview (Settings > General). Content stays 80px from every edge."""
    w, h, left = 1280, 640, 80
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           style(t), f'<rect class="bg" width="{w}" height="{h}"/>',
           f'<text class="ink sans" x="{left - 4}" y="232" font-size="76" font-weight="700">Claude</text>',
           f'<text class="ink sans" x="{left - 4}" y="316" font-size="76" font-weight="700">Starter Kit</text>',
           f'<text class="muted sans" x="{left}" y="384" font-size="30">The right skill at each stage</text>',
           f'<text class="muted sans" x="{left}" y="424" font-size="30">of your work.</text>',
           f'<text class="muted sans" x="{left}" y="532" font-size="24">Free, set up with one prompt. MIT license.</text>']
    out += placed((620, 80, 580, 480))
    out.append("</svg>")
    return "\n".join(out)


def main():
    d = ROOT / "assets"
    d.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        # ASCII with character references, so no viewer can misread the encoding.
        for stem, svg in (("banner", banner(t)), ("how-it-works", diagram(t))):
            (d / f"{stem}-{name}.svg").write_bytes(svg.encode("ascii", "xmlcharrefreplace") + b"\n")
    # GitHub's social preview takes PNG only. Render it with Chrome: chrome --headless
    # --window-size=1280,640 --screenshot=assets/social-preview.png assets/social-preview.svg
    (d / "social-preview.svg").write_bytes(social(THEMES["light"]).encode("ascii", "xmlcharrefreplace") + b"\n")
    print("wrote", sorted(p.name for p in d.glob("*.svg")))


if __name__ == "__main__":
    main()
