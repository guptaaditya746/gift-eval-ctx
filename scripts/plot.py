"""Draw the charts. `scores.png` needs only results/rules.json; `example.png` also needs the benchmark data.

  python scripts/plot.py [--data FOLDER]
"""
import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
GREY, BLUE, ORANGE, RED = "#b8bec6", "#2a6fbb", "#d9822b", "#b03a3a"
SHOWN = [("gpt_6_3_astra_hist_macro_micro", "GPT-6.3 Astra + effects (best published)", ORANGE),
         ("claude_opus_5_5_hist_macro_micro", "Claude Opus 5.5 + effects", ORANGE),
         ("rules", "Our rules + effects, no AI reads them", BLUE),
         ("gpt_5_6_sol_hist_macro_micro", "GPT-5.6 Sol + effects", ORANGE),
         ("average_cut", "Average of standard models, cut to the range", BLUE),
         ("tafsut_gift", "Tafsut (best published, history only)", GREY),
         ("average", "Average of standard models, history only", GREY),
         ("gpt_6_3_astra_hist_only", "GPT-6.3 Astra, history only", GREY),
         ("seasonal_naive", "Seasonal naive (repeat the last season)", GREY),
         ("rules_wrong_effects", "Our rules, effects of ANOTHER example", RED)]


def clean(ax):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#cccccc")
    ax.tick_params(length=0)


def scores():
    result = json.loads((ROOT / "results/rules.json").read_text())
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    for y, (key, _, colour) in enumerate(SHOWN):
        row = result["score"][key]
        ax.plot(row["ci95"], [y, y], color=colour, lw=3, alpha=0.45, solid_capstyle="round")
        ax.scatter(row["value"], y, s=70, color=colour, zorder=3)
        ax.text(1.58, y, f"{row['value']:.2f}", va="center", ha="right", fontsize=10.5, weight="bold" if colour == BLUE else None)
    ax.axvline(1, color="#999999", lw=1, ls=":")
    ax.set_yticks(range(len(SHOWN)), [label for _, label, _ in SHOWN], fontsize=10.5)
    ax.invert_yaxis()
    ax.set(xlim=(0.2, 1.59), xlabel="error relative to the seasonal naive forecast (lower is better)")
    ax.set_title(f"Ten untouched data sources, {result['examples']:,} examples", loc="left", fontsize=12.5, weight="bold")
    clean(ax)
    fig.text(0.01, 0.01, "Lines: 95% intervals over data sources. The effects are made from the real future, so no bar with effects is a real forecast.",
             fontsize=8.5, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(ROOT / "docs/figures/scores.png", dpi=150)


def example(folder):
    import numpy as np
    import pandas as pd

    from gift_eval_ctx.rules import Strength, apply, units

    chosen = json.loads((ROOT / "results/rules_chosen.json").read_text())
    data = pd.read_parquet(Path(folder, "data/structured_effects.parquet"))
    data = data[data["dataset"].str.split("/").str[0].isin(chosen["development_sources"]) & (data["n_horizon"] <= 60)]
    for _, row in data.iterrows():                               # the first example with one shift and one peak
        micro = json.loads(row["micro"]) if row["micro"] else []
        kinds = sorted(e["family"] for e in micro)
        if kinds == ["excursion", "mean_shift"] and not np.isnan(np.asarray(row["future"], float)).any():
            break
    macro = json.loads(row["macro"])
    history, future, base = (np.asarray(row[c], float) for c in ("history", "future", "tsfm_average_forecast"))
    after = apply(base, history, macro, micro, Strength(**chosen["chosen"]))
    tail, t = min(len(history), 60), np.arange(len(future))
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    errors = [np.abs(y - future).mean() for y in (base, after)]
    for ax, y, colour, title, error in zip(axes, (base, after), (GREY, BLUE), ("Before: history only", "After: effects written in by rules"), errors):
        ax.plot(np.arange(-tail, 0), history[-tail:], color="#888888", lw=1)
        ax.plot(t, future, color="#222222", lw=1.6, label="what really happened")
        ax.plot(t, y, color=colour, lw=2.4, label="forecast")
        ax.axvline(-0.5, color="#cccccc", lw=1)
        ax.set_title(f"{title}   (average error {error:.3g})", loc="left", fontsize=11.5, weight="bold")
        ax.set_xlabel("steps after the forecast starts")
        clean(ax)
    axes[1].axhspan(*units(macro["level_range"], history), color=BLUE, alpha=0.07, lw=0, label="named range")
    for e in micro:
        axes[1].axvspan(e["start"], e["end"], ymax=0.03, color=ORANGE, lw=0, alpha=0.9 if e["family"] == "excursion" else 0.45)
    axes[1].legend(frameon=False, fontsize=9)
    fig.text(0.01, 0.01, f"{row['dataset']}, a development source: the first short example with exactly one level shift and one peak or trough. "
             "Orange marks: where the effects apply.", fontsize=8.5, color="#666666")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(ROOT / "docs/figures/example.png", dpi=150)
    print(row["dataset"], row["term"], "errors", [round(float(e), 4) for e in errors], json.dumps(micro))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path)
    args = parser.parse_args()
    scores()
    if args.data:
        example(args.data)
