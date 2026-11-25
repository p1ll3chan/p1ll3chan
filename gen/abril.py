"""Abril Fatface (the portfolio's display font) as outlines, plus a tiny rasteriser."""
import json
import re
from pathlib import Path

_D = json.loads((Path(__file__).parent / "data" / "abril.json").read_text("utf-8"))
UPM, GLYPHS = _D["upm"], _D["glyphs"]


def width(text, size):
    return sum(GLYPHS[c][0] for c in text) * size / UPM


def path(text, x, y, size, attr=""):
    """One <path> for the whole string (so gradients span it), baseline at (x, y)."""
    k, out, pen = size / UPM, [], 0
    for c in text:
        adv, d = GLYPHS[c]
        out.append(_shift(d, pen))
        pen += adv
    return f'<path transform="translate({x:g} {y:g}) scale({k:g} {-k:g})"{attr} d="{"".join(out)}"/>'


def _shift(d, dx):
    out = []
    for cmd, args in re.findall(r"([MLHVQCZ])([^MLHVQCZ]*)", d):
        v = [int(n) for n in re.findall(r"-?\d+", args)]
        if cmd == "H":
            v = [n + dx for n in v]
        elif cmd != "V":
            v = [n + dx * (i % 2 == 0) for i, n in enumerate(v)]
        out.append(cmd + " ".join(map(str, v)))
    return "".join(out)


def _edges(d, ox):
    """Flatten a glyph path into directed line segments."""
    segs, x, y, sx, sy = [], 0, 0, 0, 0
    for cmd, args in re.findall(r"([MLHVQCZ])([^MLHVQCZ]*)", d):
        v = [float(n) for n in re.findall(r"-?\d+\.?\d*", args)]
        if cmd == "M":
            x, y = sx, sy = v[0], v[1]
            pts = list(zip(v[2::2], v[3::2]))
        elif cmd == "L":
            pts = list(zip(v[::2], v[1::2]))
        elif cmd == "H":
            pts = [(a, y) for a in v]
        elif cmd == "V":
            pts = [(x, a) for a in v]
        elif cmd == "Q":
            pts, px, py = [], x, y
            for i in range(0, len(v), 4):
                cx, cy, ex, ey = v[i:i + 4]
                for s in range(1, 7):
                    t = s / 6
                    pts.append(((1 - t) ** 2 * px + 2 * t * (1 - t) * cx + t * t * ex,
                                (1 - t) ** 2 * py + 2 * t * (1 - t) * cy + t * t * ey))
                px, py = ex, ey
        else:
            pts = [(sx, sy)]
        for nx, ny in pts:
            segs.append((x + ox, y, nx + ox, ny))
            x, y = nx, ny
    return segs


def coverage(text, size, cw, ch, cols, rows, baseline, ss=4):
    """Antialiased glyph coverage on a cols*rows cell grid (non-zero winding)."""
    segs, pen = [], 0
    for c in text:
        segs += _edges(GLYPHS[c][1], pen)
        pen += GLYPHS[c][0]
    k = UPM / size
    grid = [[0.0] * cols for _ in range(rows)]
    for sy in range(rows * ss):
        fy = (baseline - (sy + 0.5) * ch / ss) * k
        hits = []
        for x0, y0, x1, y1 in segs:
            if (y0 <= fy) != (y1 <= fy):
                hits.append((x0 + (fy - y0) * (x1 - x0) / (y1 - y0), 1 if y1 > y0 else -1))
        hits.sort()
        wind, j = 0, 0
        for sx in range(cols * ss):
            fx = (sx + 0.5) * cw / ss * k
            while j < len(hits) and hits[j][0] <= fx:
                wind += hits[j][1]
                j += 1
            if wind:
                grid[sy // ss][sx // ss] += 1 / (ss * ss)
    return grid
