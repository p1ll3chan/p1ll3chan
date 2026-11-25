"""Lays every scene out on one canvas."""
from .. import abril
from ..svg import CW, FG, GOLD, EMBER, BG, row, filmstrip, page
from . import backdrop, beam, galaxy, hero, panels


def render(st, cfg):
    W, X = 840, 28
    IW = W - 2 * X
    css, defs, body = [], [], []

    def add(c, b):
        css.append(c)
        body.append(b)

    # header ---------------------------------------------------------------
    body.append(f'<text x="{X}" y="50" style="font-size:11px;letter-spacing:4px" class="g">{cfg["eyebrow"]}</text>')
    body.append(panels.disc(W - X - 19, 45, 19))
    y = 80
    c, frames, h = hero.render(cfg["hero"], IW)
    css.append(c)
    defs.append(f'<linearGradient id="hero" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{IW}" y2="0">'
                f'<stop offset="0" stop-color="#cf2f1d"/><stop offset=".42" stop-color="{EMBER}"/><stop offset="1" stop-color="{GOLD}"/></linearGradient>')
    add(*filmstrip("hr", frames, X, y, IW, h, 3.2, loop=False, delay=.4))
    y += h + 48

    # left: who ------------------------------------------------------------
    top = y
    a, b = cfg["name"]
    body.append(abril.path(a, X, y, 40, f' fill="{FG}"'))
    body.append(abril.path(b, X + abril.width(a, 40), y, 40, ' fill="url(#ember2)"'))
    y += 32
    for line in cfg["about"]:
        body.append(row(X, y, [("m", line)]))
        y += 19
    y += 20
    qx = X
    for i, part in enumerate(cfg["quote"]):
        body.append(abril.path(part, qx, y, 20, f' fill="{EMBER if i == 1 else GOLD}"'))
        qx += abril.width(part, 20)
    y += 40
    body.append(row(X, y, [("d", "LEVELS  "), ("m", "bytes of code across public repos")]))
    y += 24
    c, b_, h = panels.levels(X, y, st["langs"])
    add(c, b_)
    y += h

    # right: galaxy ----------------------------------------------------------
    gf, gw, gh = galaxy.render()
    gx, gy = W - X - gw + 6, top - 22
    add(*filmstrip("gx", gf, gx, gy, gw, gh, 10))
    css.append(".ping{animation:ping 2.6s ease-out infinite;transform-box:fill-box;transform-origin:center}"
               "@keyframes ping{from{opacity:.9;transform:scale(.4)}to{opacity:0;transform:scale(2.4)}}")
    spots = [(.22, .2, "start"), (.80, .17, "start"), (.87, .66, "end"), (.60, .92, "start"), (.10, .80, "start")]
    for i, (name, (u, v, _)) in enumerate(zip(cfg["galaxies"], spots)):
        px, py = gx + u * gw, gy + v * gh
        tw = len(name) * CW
        tx = min(max(px - tw / 2, gx), W - X - tw)
        ty = py - 12 if v < .5 else py + 21
        body.append(f'<circle class="ping" cx="{px:.1f}" cy="{py:.1f}" r="5" fill="none" stroke="{GOLD}" style="animation-delay:-{i * .5:.1f}s"/>'
                    f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2" fill="{GOLD}"/>')
        body.append(f'<text x="{tx:.1f}" y="{ty:.1f}" textLength="{tw:.1f}" class="f" stroke="{BG}" stroke-width="4" '
                    f'paint-order="stroke">{name.replace("&", "&amp;")}</text>')
    y = max(y, gy + gh) + 34

    # projects -------------------------------------------------------------
    body.append(panels.prompt(X, y, cfg["login"], "ls -t cargo-bay/ | head"))
    y += 26
    b_, h = panels.tracks(X, y, st["repos"][:cfg["tracks"]])
    body.append(b_)
    y += h + 26

    # contributions --------------------------------------------------------
    body.append(panels.prompt(X, y, cfg["login"], "plot --field contributions --last 1y"))
    body.append(panels.legend(W - X + 46, y))
    y += 24
    body.append(row(X, y, [("f", str(st["contribs"])), ("m", " contributions   "), ("f", str(st["commits"])), ("m", " commits   "),
                           ("f", str(st["prs"])), ("m", " pull requests   best streak "), ("f", f'{st["best"]}d'),
                           ("m", "   "), ("f", str(st["repo_count"])), ("m", " repos")]))
    y += 24
    c, b_, h = panels.field(X, y, IW, st)
    add(c, b_)
    y += h + 34

    # beam -----------------------------------------------------------------
    bf, bh, info = beam.render()
    body.append(panels.prompt(X, y, cfg["login"], "fem solve cantilever.inp --plot mises"))
    y += 24
    body.append(row(X, y, [("f", str(info["elems"])), ("m", " Q4 elements   "), ("f", str(info["dof"])), ("m", " dof   tip "),
                           ("f", f'{info["tip"] * 1e3:.2f} mm'), ("m", "   max von Mises "), ("e", f'{info["max"] / 1e6:.0f} MPa'),
                           ("m", "   10 kN tip load, steel")]))
    y += 8
    add(*filmstrip("bm", bf, X, y, IW, bh, 5))
    y += bh + 18
    foot = f'rendered {st["generated"]} · refreshed daily · no javascript, just svg'
    body.append(row(X, y, [("d", foot)]))
    body.append(f'<rect class="cur" x="{X + (len(foot) + 1) * CW:.1f}" y="{y - 10.5:.1f}" width="7" height="13" fill="{GOLD}"/>')
    H = round(y + 26)

    bc, bd, bb = backdrop.render(W, H)
    return page(W, H, bc + "".join(css), bd + "".join(defs), bb + "\n" + "\n".join(body),
                f'{"".join(cfg["name"])} ({cfg["login"]}) animated profile')
