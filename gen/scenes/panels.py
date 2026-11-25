"""Levels, tracklist, contribution field and the spinning disc."""
import datetime as dt
import math
from ..svg import (CW, EMBER, GOLD, MAROON, ORANGE, BORDER, CARD, row, mix)

HOT = [MAROON, EMBER, ORANGE, GOLD]


def prompt(x, y, login, cmd):
    s = f"{login}@github"
    return row(x, y, [("g", s), ("d", ":"), ("e", "~"), ("d", "$ "), ("f", cmd)])


def disc(cx, cy, r):
    cols = ["#080606", "#3a302f", "#080606", EMBER, "#080606", "#3a302f", "#080606", EMBER]
    out, n = [], 48
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1.15) / n
        c = mix(cols + cols[:1], i / n)
        out.append(f'<path fill="{c}" d="M{cx} {cy}L{cx + r * math.cos(a):.2f} {cy + r * math.sin(a):.2f}'
                   f'A{r} {r} 0 0 1 {cx + r * math.cos(b):.2f} {cy + r * math.sin(b):.2f}Z"/>')
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r * k:.1f}" fill="none" stroke="#000" stroke-opacity=".35"/>'
                    for k in (.5, .62, .74, .86))
    return (f'<g class="spin">{"".join(out)}</g>{rings}'
            f'<circle cx="{cx}" cy="{cy}" r="{r * .3:.1f}" fill="{EMBER}"/><circle cx="{cx}" cy="{cy}" r="{r * .12:.1f}" fill="#080606"/>')


def levels(x, y, langs, segs=24):
    """Languages as a VU meter. Bars are relative to the top language."""
    css = ".vu{animation:vu 1.1s steps(1) infinite}@keyframes vu{0%{opacity:1}35%{opacity:.15}55%{opacity:1}80%{opacity:.35}}"
    out, top = [], (langs[0][1] if langs else 1)
    for i, (name, p) in enumerate(langs):
        yy = y + i * 19
        out.append(row(x, yy, [("m", f"{name[:10]:<10}")]))
        lit = max(1, round(p / top * segs))
        for s in range(segs):
            sx = x + 11 * CW + s * 8.4
            on = s < lit
            col = mix(HOT, s / (segs - 1)) if on else BORDER
            cls = f' class="vu" style="animation-delay:-{(i * .37 + s * .21) % 1.1:.2f}s"' if on and s >= lit - 2 and lit > 2 else ""
            op = "" if on else ' opacity=".55"'
            out.append(f'<rect x="{sx:.1f}" y="{yy - 9.5:.1f}" width="6" height="10" rx="1" fill="{col}"{op}{cls}/>')
        out.append(row(x + 11 * CW + segs * 8.4 + 6, yy, [("f", f"{p * 100:5.1f}%")]))
    return css, "".join(out), len(langs) * 19


def ago(d):
    return "today" if d == 0 else f"{d}d ago" if d < 60 else f"{d // 30}mo ago" if d < 730 else f"{d // 365}y ago"


def clip(s, n):
    return s if len(s) <= n else s[:n - 2].rstrip(" -_,.") + ".."


def tracks(x, y, repos):
    out = [row(x, y, [("d", f"{'TRK':<5}{'TITLE':<32}{'LANG':<12}{'PLAYED':<10}LINER NOTES")])]
    for i, r in enumerate(repos):
        yy = y + (i + 1) * 19
        title = "o" if i else "g"
        hot = "f" if r["days"] < 30 else "m"
        runs = [("g" if not i else "d", f" {i + 1:02d}  "), (title if not i else hot, f"{clip(r['name'], 30):<32}"),
                ("e", f"{r['lang'][:11]:<12}"), (hot, f"{ago(r['days']):<10}"), ("m", clip(r["text"], 41))]
        out.append(f'<g class="in" style="animation-delay:{.8 + i * .14:.2f}s">{row(x, yy, runs)}</g>')
        if not i:
            out.append(f'<path class="cur" d="M{x - 2} {yy - 9}l6 4.5l-6 4.5z" fill="{GOLD}"/>')
    return "".join(out), (len(repos) + 1) * 19


def field(x, y, w, st):
    """Contribution calendar drawn as a stress field, with a slow scan line."""
    weeks = st["weeks"]
    left = 4 * CW
    pitch = (w - left) / len(weeks)
    size = pitch - 2.6
    nz = sorted(d["contributionCount"] for wk in weeks for d in wk if d["contributionCount"])
    q = [nz[int(len(nz) * k)] for k in (.35, .65, .88)] if nz else [1, 2, 3]
    out, month, lastx = [], None, -99
    for i, wk in enumerate(weeks):
        m = dt.date.fromisoformat(wk[0]["date"]).strftime("%b")
        gx = x + left + i * pitch
        if m != month and gx - lastx > 34 and i < len(weeks) - 2:
            out.append(row(gx, y, [("d", m)]))
            lastx = gx
        month = m
        out.append(f'<g class="in" style="animation-delay:{1.2 + i * .025:.2f}s">')
        for d in wk:
            c = d["contributionCount"]
            lv = 0 if not c else 1 + sum(c > t for t in q)
            fill = CARD if not lv else mix(HOT, (lv - 1) / 3)
            stroke = f' stroke="{BORDER}" stroke-width=".7"' if not lv else ""
            out.append(f'<rect x="{gx:.1f}" y="{y + 8 + d["weekday"] * pitch:.1f}" width="{size:.1f}" height="{size:.1f}" rx="2" fill="{fill}"{stroke}/>')
        out.append("</g>")
    for wd, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(row(x, round(y + 8 + wd * pitch + size * .82, 1), [("d", lab)]))
    h = 8 + 7 * pitch
    css = f".scan{{animation:scan 7s linear infinite}}@keyframes scan{{0%{{transform:translateX(0);opacity:0}}8%,85%{{opacity:.8}}100%{{transform:translateX({w - left:.0f}px);opacity:0}}}}"
    out.append(f'<rect class="scan" x="{x + left:.1f}" y="{y + 4:.1f}" width="1.5" height="{h - 4:.1f}" fill="{GOLD}" opacity="0"/>')
    return css, "".join(out), h


def legend(xr, y):
    lx = xr - 178
    out = [row(lx, y, [("d", "low")])]
    for i in range(4):
        out.append(f'<rect x="{lx + 32 + i * 15}" y="{y - 10}" width="11.5" height="11.5" rx="2" fill="{mix(HOT, i / 3)}"/>')
    out.append(row(lx + 98, y, [("d", "high")]))
    return "".join(out)
