<!-- One animated SVG, rendered by `python -m gen` and refreshed daily by .github/workflows/render.yml -->

<p align="center">
  <a href="https://abhijith-r-pillai.vercel.app/"><img src="assets/screen.svg" width="100%" alt="Abhijith R Pillai (P1LL3CHAN), Mechanical Engineering student building software for the mechanical world. Animated ASCII profile with a spiral galaxy of skills, languages, recent projects, contributions and a finite element beam."></a>
</p>

<p align="center">
  <a href="https://abhijith-r-pillai.vercel.app/"><code>portfolio</code></a> ·
  <a href="https://drive.google.com/file/d/1RWJN794JNNzqHO17Jx7juTTTseyqi5Ly/view?usp=drive_link"><code>resume</code></a> ·
  <a href="https://www.linkedin.com/in/abhijith-r-pillai/"><code>linkedin</code></a> ·
  <a href="https://codeforces.com/profile/p1ll3chan"><code>codeforces</code></a> ·
  <a href="https://www.codechef.com/users/starlord_arp68"><code>codechef</code></a> ·
  <a href="https://atcoder.jp/users/p1ll3chan"><code>atcoder</code></a> ·
  <a href="https://leetcode.com/u/starlord_arp68/"><code>leetcode</code></a> ·
  <a href="mailto:abhijithrpillai2023@gmail.com"><code>mail</code></a>
</p>

<details>
<summary><code>$ cat HOW_IT_WORKS</code></summary>

- `gen/scenes/hero.py` rasterises the handle from Abril Fatface outlines and decodes it out of ASCII noise.
- `gen/scenes/galaxy.py` draws a tilted two-armed spiral, with one marker per skill galaxy on my portfolio.
- `gen/scenes/panels.py` turns languages into VU meters, recent repos into a tracklist and the contribution calendar into a stress field.
- `gen/scenes/beam.py` is a real plane-stress FEM solve in plain Python: Q4 elements, 2x2 Gauss points, banded elimination. The colours are the computed von Mises stress.
- `gen/svg.py` stacks the frames of each scene into a filmstrip and slides it with one CSS `steps()` animation, so there is no JavaScript.
- `gen/config.json` holds all the text. Colours come from my portfolio.

Idea inspired by [saharshbaiju](https://github.com/saharshbaiju/saharshbaiju); the code here is written from scratch. Abril Fatface is used under the SIL Open Font License (`gen/data/abril-OFL.txt`).

</details>
