"""Two drifting nebulae and a warp starfield, after the portfolio's canvas."""
import random
from ..svg import EMBER, NEBULA, GOLD, FG


def render(w, h, n=110):
    rnd = random.Random(68)
    css = (".neb{animation:neb 24s ease-in-out infinite alternate}.neb2{animation-duration:31s;animation-direction:alternate-reverse}"
           "@keyframes neb{from{transform:translate(-40px,-30px)}to{transform:translate(50px,40px)}}"
           ".star{stroke-linecap:round;opacity:0;animation:warp linear infinite}"
           "@keyframes warp{0%{transform:translateX(20px) scaleX(.2);opacity:0}25%{opacity:.45}90%{opacity:.8}"
           f"100%{{transform:translateX({max(w, h) * .62:.0f}px) scaleX(2.4);opacity:0}}}}")
    defs = "".join(f'<radialGradient id="{i}"><stop offset="0" stop-color="{c}" stop-opacity="{o}"/>'
                   f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                   for i, c, o in (("nbe", EMBER, .2), ("nbn", NEBULA, .24)))
    body = [f'<circle class="neb" cx="{w * .25:.0f}" cy="{h * .14:.0f}" r="{w * .55:.0f}" fill="url(#nbe)"/>',
            f'<circle class="neb neb2" cx="{w * .85:.0f}" cy="{h * .45:.0f}" r="{w * .55:.0f}" fill="url(#nbn)"/>',
            f'<circle class="neb" cx="{w * .2:.0f}" cy="{h * .92:.0f}" r="{w * .5:.0f}" fill="url(#nbn)"/>',
            f'<g transform="translate({w / 2:g} {h / 2:g})">']
    for _ in range(n):
        col = GOLD if rnd.random() < .08 else EMBER if rnd.random() < .09 else FG
        dur = rnd.uniform(5, 12)
        body.append(f'<g transform="rotate({rnd.uniform(0, 360):.1f})"><path class="star" d="M0 0h{rnd.uniform(2, 6):.1f}" '
                    f'stroke="{col}" stroke-width="{rnd.uniform(.5, 1.4):.1f}" '
                    f'style="animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s"/></g>')
    body.append("</g>")
    return css, defs, "\n".join(body)
