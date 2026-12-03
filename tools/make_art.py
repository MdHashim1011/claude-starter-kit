#!/usr/bin/env python3
"""Builds the README images in assets/ (light and dark). Run: python -I tools/make_art.py"""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
THEMES = {
    "light": dict(bg="#EDF2F4", ink="#12232E", muted="#5B6C76", hair="#C9D5DB", signal="#D9901A"),
    "dark": dict(bg="#0E1920", ink="#E4ECF0", muted="#8DA1AC", hair="#2A3A44", signal="#F0B23A"),
}
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', monospace"

# Banner stations: stage, lead skill. Mirrors KIT-RULES.md.
STATIONS = [("Plan", "Superpowers"), ("Build", "kit-build"), ("Design", "kit-design"), ("Secure", "kit-security"),
            ("Write", "kit-writing"), ("Hand off", "kit-handoff")]

# Diagram rows: stage, lead, fallback (None = no fallback). Mirrors KIT-RULES.md.
ROWS = [("New project", "project-preflight", None),
        ("Requirements", "Matt Pocock skills", "superpowers:brainstorming"),
        ("Planning", "Superpowers", None),
        ("Coding", "kit-build, Ponytail, Karpathy", None),
        ("Reviews and launch", "Agent Skills, /eg-precommit-review", "built-in /code-review"),
        ("Language review", "ECC agents", "kit-build"),
        ("Design", "kit-design", None),
        ("Security", "kit-security, gitleaks, OSV-Scanner", None),
        ("Writing", "kit-writing, MdH Humanizer", None),
        ("Long chats", "kit-handoff", None)]


def style(t):
    return (f"<style>.bg{{fill:{t['bg']}}}.ink{{fill:{t['ink']}}}.muted{{fill:{t['muted']}}}"
            f".rail{{stroke:{t['ink']};stroke-width:4;fill:none}}.hair{{stroke:{t['hair']};stroke-width:1}}"
            f".dash{{stroke:{t['muted']};stroke-width:2;stroke-dasharray:5 5;fill:none}}"
            f".stop{{fill:{t['bg']};stroke:{t['ink']};stroke-width:4}}.end{{fill:{t['signal']};stroke:{t['ink']};stroke-width:4}}"
            f".sig{{stroke:{t['signal']};stroke-width:4;fill:none}}"
            f".sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}</style>")


# The banner lights one stage to show that only its lead loads. REPORT is the line the kit's rules
# tell Claude to end each task with (KIT-RULES.md); it is captioned as an example, not a measurement.
LIT = 2
REPORT = "Skills: kit-design · skipped: kit-security, no auth in this change · Context 21%"


def line(left, rail_y, stage_size, lead_size, step=200, r=11):
    """The station line: stage names above the rail, lead skills below, the LIT stage in amber."""
    xs = [left + 14 + i * step for i in range(len(STATIONS))]
    out = [f'<path class="rail" d="M{xs[0]} {rail_y}H{xs[-1]}"/>']
    for i, (s, k) in enumerate(STATIONS):
        x, lit = xs[i], i == LIT
        out.append(f'<circle class="{"end" if lit else "stop"}" cx="{x}" cy="{rail_y}" r="{r + 5 if lit else r}"/>')
        out.append(f'<text class="ink sans" x="{x - 14}" y="{rail_y - 32}" font-size="{stage_size}" font-weight="{700 if lit else 500}">{escape(s)}</text>')
        cls, weight = ("ink", 700) if lit else ("muted", 400)
        out.append(f'<text class="{cls} mono" x="{x - 14}" y="{rail_y + 28 + lead_size}" font-size="{lead_size}" font-weight="{weight}">{escape(k)}</text>')
    return out


def banner(t):
    w, h, left = 1280, 470, 80
    rail_y = 262
    stage, lead = STATIONS[LIT]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">',
           '<title id="t">Claude Starter Kit</title>',
           '<desc id="d">' + escape(
               "Six stages of work on one line, each with its lead skill: "
               + ", ".join(f"{s}: {k}" for s, k in STATIONS)
               + f". The {stage} stage is lit to show that only its lead, {lead}, loads. Below it, an example of the"
               f" line Claude ends each task with: {REPORT}") + '</desc>',
           style(t), f'<rect class="bg" width="{w}" height="{h}"/>',
           f'<text class="ink sans" x="{left - 3}" y="112" font-size="60" font-weight="700">Claude Starter Kit</text>',
           f'<text class="muted sans" x="{left}" y="158" font-size="24">The right skill at each stage of your work. Free, set up with one prompt.</text>',
           ] + line(left, rail_y, 22, 20)
    out += [f'<path class="hair" d="M{left} 346H{w - left}"/>',
            f'<text class="muted sans" x="{left}" y="390" font-size="20">Each task ends with a line like this one:</text>',
            f'<text class="ink mono" x="{left}" y="428" font-size="22">{escape(REPORT)}</text>',
            "</svg>"]
    return "\n".join(out)


def diagram(t):
    top, row, w = 150, 62, 1280
    h = top + row * len(ROWS) + 70
    rail_x, stage_x, lead_x, fb_x = 94, 125, 420, 915
    ys = [top + i * row for i in range(len(ROWS))]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">',
           '<title id="t">How a task finds its skill</title>',
           '<desc id="d">' + escape("; ".join(f"{s}: {l}" + (f", fallback {f}" if f else "") for s, l, f in ROWS)) + '.</desc>',
           style(t), f'<rect class="bg" width="{w}" height="{h}"/>',
           '<text class="ink sans" x="80" y="62" font-size="36" font-weight="700">How a task finds its skill</text>',
           f'<text class="muted sans" x="{stage_x}" y="{top - 40}" font-size="18">Stage</text>',
           f'<text class="muted sans" x="{lead_x}" y="{top - 40}" font-size="18">Lead skill</text>',
           f'<text class="muted sans" x="{fb_x}" y="{top - 40}" font-size="18">If the lead isn\'t installed</text>',
           f'<path class="rail" d="M{rail_x} {ys[0]}V{ys[-1]}"/>']
    for i, (stage, lead, fb) in enumerate(ROWS):
        y = ys[i]
        if i:
            out.append(f'<path class="hair" d="M{stage_x} {y - row / 2}H{w - 80}"/>')
        out.append(f'<circle class="stop" cx="{rail_x}" cy="{y}" r="9"/>')
        out.append(f'<text class="ink sans" x="{stage_x}" y="{y + 8}" font-size="22" font-weight="600">{escape(stage)}</text>')
        out.append(f'<text class="ink mono" x="{lead_x}" y="{y + 7}" font-size="19">{escape(lead)}</text>')
        if fb:
            out.append(f'<path class="dash" d="M{fb_x - 70} {y}H{fb_x - 12}"/>')
            out.append(f'<text class="muted mono" x="{fb_x}" y="{y + 7}" font-size="19">{escape(fb)}</text>')
    out.append(f'<text class="muted sans" x="80" y="{h - 30}" font-size="19">Only the lead for the current stage loads. A dashed line shows the fallback the rules use instead.</text>')
    out.append("</svg>")
    return "\n".join(out)


def social(t):
    """1280x640 card for GitHub's social preview (Settings > General). Content stays 80px from every edge."""
    w, h, left = 1280, 640, 80
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           style(t), f'<rect class="bg" width="{w}" height="{h}"/>',
           f'<text class="ink sans" x="{left - 4}" y="196" font-size="84" font-weight="700">Claude Starter Kit</text>',
           f'<text class="muted sans" x="{left}" y="256" font-size="32">The right skill at each stage of your work.</text>',
           ] + line(left, 404, 26, 22) + [
           f'<path class="hair" d="M{left} 492H{w - left}"/>',
           f'<text class="muted sans" x="{left}" y="552" font-size="26">Free, set up with one prompt. MIT license.</text>',
           "</svg>"]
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
