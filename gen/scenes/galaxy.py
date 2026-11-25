"""A tilted two-armed spiral galaxy; half a turn loops seamlessly."""
import math
import random
from ..svg import CW, LH, row, cells

RAMP = " .,:;-=+*oO#%@"


def _tables(nr=40, nt=64):
    rnd = random.Random(9)
    return [[rnd.random() for _ in range(nt)] for _ in range(nr)], nr, nt


def render(cols=50, rows=22, n=72):
    tab, nr, nt = _tables()
    rx, tilt, roll = cols * CW / 2, .66, math.radians(-16)
    cr, sr = math.cos(roll), math.sin(roll)
    geo = []
    for y in range(rows):
        for x in range(cols):
            px, py = (x - cols / 2 + .5) * CW / rx, (y - rows / 2 + .5) * LH / rx
            u, v = px * cr + py * sr, (-px * sr + py * cr) / tilt
            geo.append((math.hypot(u, v), math.atan2(v, u)))
    frames = []
    for f in range(n):
        rot, out, i = math.pi * f / n, [], 0
        for y in range(rows):
            ch, cl = [], []
            for x in range(cols):
                r, th = geo[i]
                i += 1
                a = th - rot
                q = tab[min(nr - 1, int(r * nr * .95))][int((a % math.pi) / math.pi * nt) % nt]
                arm = (.5 + .5 * math.cos(2 * (a - 2.7 * math.log(r + .06)))) ** 2.2
                d = math.exp(-(r / .17) ** 2) * 1.2 + math.exp(-(r / .72) ** 2) * (.07 + .95 * arm) * (.45 + .75 * q)
                if r > 1:
                    d = 0
                if d < .035:
                    ch.append(" "); cl.append(None)
                else:
                    ch.append(RAMP[min(13, 1 + int(d ** .7 * 13))])
                    star = .22 if q > .93 and arm > .3 else 0
                    heat = max(0, 1 - r * 1.25) * .62 + min(1, d) * .3 + star
                    cl.append(f"s{min(8, int(heat * 9))}")
            out.append(row(0, round((y + .78) * LH, 1), cells(ch, cl)))
        frames.append("".join(out))
    return frames, cols * CW, rows * LH
