"""Drawing helpers shared by every scene.

ASCII animation is done with *filmstrips*: all frames of a scene are stacked
vertically inside one clipped <svg>, and a single CSS `steps()` animation slides
the strip one frame height at a time.  One animation per scene, no JavaScript,
and with animations disabled the strip simply rests on a sensible frame.
"""
from __future__ import annotations
from html import escape

# Colours of https://abhijith-r-pillai.vercel.app, converted from its OKLCH tokens.
BG, CARD, BORDER = "#060611", "#0f101f", "#2f3147"
FG, MUTED, DIM = "#f3ede7", "#9da5b1", "#5c6175"
GOLD, EMBER, MAROON, ORANGE, NEBULA = "#fad100", "#e5481e", "#90101a", "#fc9e47", "#3c68d9"

FONT = ("'JetBrains Mono','Cascadia Code','SF Mono',ui-monospace,Menlo,Consolas,"
        "'DejaVu Sans Mono','Liberation Mono',monospace")
FS, CW, LH = 13.0, 7.8, 15.0        # body font size, cell width, line height


def _rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def mix(stops, t):
    """Sample a list of hex colours at t in [0, 1]."""
    t = max(0.0, min(1.0, t)) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    a, b, f = _rgb(stops[i]), _rgb(stops[i + 1]), t - i
    return "#" + "".join(f"{round(x + (y - x) * f):02x}" for x, y in zip(a, b))


# Short class names keep the frame markup small.
HEAT = [mix(["#2a4391", NEBULA, MAROON, EMBER, ORANGE, GOLD], i / 8) for i in range(9)]   # stress map
GLXY = [mix(["#2b4596", NEBULA, "#8a4a7a", EMBER, ORANGE, GOLD, "#fff6c9"], i / 8) for i in range(9)]
CLASSES = {"f": FG, "m": MUTED, "d": DIM, "g": GOLD, "e": EMBER, "o": ORANGE, "n": NEBULA, "b": BORDER}
CLASSES.update({f"h{i}": c for i, c in enumerate(HEAT)})
CLASSES.update({f"s{i}": c for i, c in enumerate(GLXY)})


def row(x, y, runs, cw=CW, attr=""):
    """One line of monospace text from [(class, string), ...].

    textLength pins the width so columns line up whichever mono font is used.
    """
    s = "".join(t for _, t in runs)
    lead = len(s) - len(s.lstrip(" "))
    n = len(s.strip(" "))
    if n == 0:
        return ""
    out, pos, end = [], 0, lead + n
    for cls, t in runs:
        a, b = max(lead, pos), min(end, pos + len(t))
        if a < b:
            part = escape(t[a - pos:b - pos], quote=False)
            out.append(f'<tspan class="{cls}">{part}</tspan>' if cls else part)
        pos += len(t)
    # SVG text positions the last glyph's advance inside textLength, so n * cw.
    return f'<text x="{x + lead * cw:.1f}" y="{y:g}" textLength="{n * cw:.1f}"{attr}>{"".join(out)}</text>'


def cells(chars, classes):
    """Collapse parallel char / class lists into runs (spaces join any run)."""
    runs, cur, buf = [], None, []
    for c, k in zip(chars, classes):
        if c != " " and k != cur:
            if buf:
                runs.append((cur, "".join(buf)))
            buf, cur = [], k
        buf.append(c)
    if buf:
        runs.append((cur, "".join(buf)))
    return runs


def filmstrip(tag, frames, x, y, w, h, secs, loop=True, delay=0.0):
    """frames: list of SVG snippets drawn in a w*h box. Returns (css, body)."""
    n = len(frames)
    strip = "".join(f'<g transform="translate(0 {i * h:g})">{f}</g>' for i, f in enumerate(frames) if f)
    if loop:
        css = (f".{tag}{{animation:{tag} {secs}s steps({n}) infinite}}"
               f"@keyframes {tag}{{to{{transform:translateY({-n * h:g}px)}}}}")
    else:   # play once and rest on the last frame
        last = -(n - 1) * h
        css = (f".{tag}{{transform:translateY({last:g}px);animation:{tag} {secs}s steps({n - 1}) {delay}s backwards}}"
               f"@keyframes {tag}{{from{{transform:translateY(0)}}}}")
    return css, (f'<svg x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" overflow="hidden">'
                 f'<g class="{tag}">{strip}</g></svg>')


def page(w, h, css, defs, body, title):
    cl = "".join(f".{k}{{fill:{v}}}" for k, v in CLASSES.items())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<title>{escape(title)}</title>
<style>text{{font:{FS}px {FONT};font-variant-ligatures:none;white-space:pre;fill:{FG}}}{cl}
.in{{animation:in .5s ease-out backwards}}@keyframes in{{from{{opacity:0}}}}
.cur{{animation:cur 1s steps(1) infinite}}@keyframes cur{{50%{{opacity:0}}}}
.spin{{animation:spin 7s linear infinite;transform-box:fill-box;transform-origin:center}}@keyframes spin{{to{{transform:rotate(360deg)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.star{{display:none}}}}</style>
<defs>
<linearGradient id="ember2" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="{MAROON}"/><stop offset=".45" stop-color="{EMBER}"/><stop offset="1" stop-color="{GOLD}"/></linearGradient>
<clipPath id="card"><rect width="{w}" height="{h}" rx="14"/></clipPath>
{defs}</defs>
<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="{BG}"/>
{body}
</g><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="13.5" fill="none" stroke="{BORDER}"/>
</svg>
'''
