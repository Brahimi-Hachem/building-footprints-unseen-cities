"""Draw the label curve from results/curve_final.json (or curve_dev.json)."""

import json
import sys

from footprints.paths import OUTPUTS, RESULTS, ROOT

import matplotlib.pyplot as plt

zone = sys.argv[1] if len(sys.argv) > 1 else "final"
result = json.loads((RESULTS / f"curve_{zone}.json").read_text(encoding="utf-8"))
points = result["points"]
sizes = [int(name) for name in points if name != "part_b"]
BLUE, GREY = "#1f6f8b", "#777777"

fig, ax = plt.subplots(figsize=(8, 5))
for size in sizes:
    facts = points[str(size)]
    low, high = facts["interval_95"]
    ax.plot([size, size], [low, high], color=BLUE, lw=2, solid_capstyle="butt")
    if len(facts["f1_per_draw"]) > 1:
        draws = facts["f1_per_draw"]
        ax.scatter([size + 2] * len(draws), draws, s=16, color=BLUE, alpha=0.45, lw=0)
    ax.annotate(
        f"{facts['f1']:.2f}", (size, facts["f1"]), (-8, 8), textcoords="offset points", ha="right"
    )
ax.plot(sizes, [points[str(size)]["f1"] for size in sizes], "o-", color=BLUE, ms=7)

before = points["part_b"]
low, high = before["interval_95"]
ax.plot([-3, -3], [low, high], color=GREY, lw=2, solid_capstyle="butt")
ax.plot(-3, before["f1"], "o", color=GREY, mfc="white", ms=7)
ax.annotate(
    f"first model {before['f1']:.2f}",
    (-3, before["f1"]),
    (14, -14),
    textcoords="offset points",
    color=GREY,
)
ax.set_xticks(sizes)
ax.set_xlim(-12, max(sizes) + 8)
ax.set_ylim(0, None)
ax.set_xlabel("labelled Khartoum tiles used for training")
ax.set_ylabel("F1 per building")
name = "locked Khartoum tiles" if zone == "final" else "DEV tiles"
ax.set_title(f"What local labels are worth, on {result['tiles']} {name}", loc="left")
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
fig.text(
    0.125,
    -0.04,
    "Lines: 95% intervals over blocks and draws. Small dots: single draws of tiles.\n"
    "Images and labels: SpaceNet 2, CC BY-SA 4.0.",
    fontsize=8,
    color=GREY,
)
out = ROOT / "docs" / "label_curve.png" if zone == "final" else OUTPUTS / "label_curve_dev.png"
fig.savefig(out, dpi=130, bbox_inches="tight")
print("saved", out.relative_to(ROOT).as_posix())
