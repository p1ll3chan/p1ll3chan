"""The handle, decoded left to right out of ASCII noise into Abril Fatface."""
import random
from .. import abril
from ..svg import row

RAMP = " .:-=+*oxOX#%@"
NOISE = "01<>/\\|=+-*#%&$?!:;[]{}xXoO@P1L3"


def render(text, w, cw=4.0, ch=6.4, n=48):
    cols = int(w / cw)
    size = w / abril.width(text, 1) * .995
    asc = size * .74
    rows = int(asc / ch) + 2
    cov = abril.coverage(text, size, cw, ch, cols, rows, asc + ch * .5)
    rnd = random.Random(1)
    lock = [c / cols * .72 for c in range(cols)]
    jit = [[rnd.uniform(0, .26) for _ in range(cols)] for _ in range(rows)]
    frames = []
    for f in range(n):
        t = f / (n - 1)
        out = []
        for r in range(rows):
            solid, noise = [], []
            for c in range(cols):
                k = cov[r][c]
                if t >= lock[c] + jit[r][c] or f == n - 1:
                    solid.append(RAMP[min(13, int(k * 13.99))] if k > .06 else " ")
                    noise.append(" ")
                else:
                    solid.append(" ")
                    # noise floods the block first, then thins out towards the glyph shapes
                    near = max(0.0, 1 - max(0.0, lock[c] - t) * 2.2)
                    p = .72 if k > .3 else .55 * (1 - near) + .12
                    noise.append(rnd.choice(NOISE) if rnd.random() < p else " ")
            y = round((r + .85) * ch, 2)
            out.append(row(0, y, [("", "".join(solid))], cw, ' class="hs"'))
            out.append(row(0, y, [("", "".join(noise))], cw, ' class="hn"'))
        frames.append("".join(out))
    css = f".hs{{font-size:{cw / .6:.2f}px;font-weight:700;fill:url(#hero)}}.hn{{font-size:{cw / .6:.2f}px;fill:#6b3a2a}}"
    return css, frames, rows * ch
