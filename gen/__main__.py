import json
from pathlib import Path
from . import stats
from .scenes import screen

ROOT = Path(__file__).resolve().parent
cfg = json.loads((ROOT / "config.json").read_text("utf-8"))
out = ROOT.parent / "assets" / "screen.svg"
out.parent.mkdir(exist_ok=True)
out.write_text(screen.render(stats.fetch(cfg), cfg), "utf-8")
print(f"{out.relative_to(ROOT.parent)}  {out.stat().st_size / 1e6:.2f} MB")
