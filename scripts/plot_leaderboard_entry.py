"""Chart for results/leaderboard_entry.json -> docs/figures/leaderboard_entry.png

  python scripts/plot_leaderboard_entry.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
ARMS = [("moirai_2", "No hints (Moirai-2 alone)", "#f47230"),
        ("moirai_2+cut", "Only cut to the range", "#00b894"),
        ("moirai_2+rules", "Our frozen rules", "#257de0"),
        ("moirai_2+rules_wrong", "Same rules, wrong hints", "#f2a600")]
SCOPES = [("short", "Short"), ("medium", "Medium"), ("long", "Long"), ("all", "Overall")]


def main():
    d = json.loads((ROOT / "results/leaderboard_entry.json").read_text())
    paper = d["paper_reference"]["moirai_2_plus_rules"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(15, 6.6), gridspec_kw={"width_ratios": [1.1, 1]})

    width, x = 0.19, np.arange(len(SCOPES))
    for k, (arm, label, colour) in enumerate(ARMS):
        values = [d["results"][s]["moirai_2"]["score"][arm] for s, _ in SCOPES]
        mid = np.array([v["value"] for v in values])
        low = mid - np.array([v["ci95"][0] for v in values])
        high = np.array([v["ci95"][1] for v in values]) - mid
        pos = x + (k - 1.5) * width
        left.bar(pos, mid, width - 0.02, color=colour, label=label, zorder=2)
        left.errorbar(pos, mid, yerr=[low, high], fmt="none", ecolor=SOFT, elinewidth=1, capsize=2, zorder=3)
        if arm == "moirai_2+rules":
            for p, m in zip(pos, mid):
                left.text(p, 0.03, f"{m:.3f}", ha="center", va="bottom", fontsize=8.5, color="white", rotation=90, zorder=4)
    paper_y = [paper["overall" if s == "all" else s] for s, _ in SCOPES]
    left.scatter(x + 0.5 * width, paper_y, marker="_", s=420, linewidths=2.5, color=INK, zorder=5,
                 label="Paper's 'Moirai-2 + Rules' (no interval published)")
    left.axhline(1, color=SOFT, lw=1, ls="--", zorder=1)
    left.text(-0.5, 0.985, "naive = 1", ha="left", va="top", fontsize=9, color=SOFT)
    left.set_xticks(x, [f"{n}\n{d['results'][s]['moirai_2']['examples']:,} examples" for s, n in SCOPES])
    left.set_ylabel("Relative MASE (lower is better)")
    left.set_ylim(0, 1.45)
    left.set_title("All 10,000 examples, start = Moirai-2 forecast\nbars: 95% interval over whole data sources",
                   fontsize=11, color=INK, loc="left")
    left.legend(loc="upper left", fontsize=8.5, frameon=False, ncol=2)

    board = d["official_leaderboard_with_our_entries"]
    names, values = list(board), list(board.values())
    ours = set(d["submission"])
    colours = ["#257de0" if n in ours else ("#b8b8b8" if d["entry_inputs"][n] == "History" else "#7a7a7a") for n in names]
    y = np.arange(len(names))[::-1]
    right.barh(y, values, color=colours, height=0.72, zorder=2)
    for yy, n, v in zip(y, names, values):
        right.text(v + 0.01, yy, f"{v:.3f}", va="center", fontsize=8, color=INK if n in ours else SOFT,
                   fontweight="bold" if n in ours else "normal")
    right.set_yticks(y, [n.replace("_", " ") for n in names], fontsize=8)
    for tick, n in zip(right.get_yticklabels(), names):
        if n in ours:
            tick.set_fontweight("bold")
    right.axvline(1, color=SOFT, lw=1, ls="--", zorder=1)
    right.set_xlim(0, 1.25)
    right.set_xlabel("Relative MASE, all examples (official Space code)")
    right.set_title("Leaderboard with our two entries (blue)\ndark grey: uses hints, light grey: history only",
                    fontsize=11, color=INK, loc="left")

    for ax in (left, right):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="x" if ax is right else "y", color=GRID, zorder=0)
    fig.text(0.01, 0.01, "Hints are made from the real future: this measures hint use, not real forecasting. "
             "Rule strengths were tuned on 10 of the 20 sources (see results/leaderboard_entry.json).",
             fontsize=8.5, color=SOFT)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    out = ROOT / "docs/figures/leaderboard_entry.png"
    fig.savefig(out, dpi=130)
    print("wrote", out)


if __name__ == "__main__":
    main()
