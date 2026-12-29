"""Can plain rules use the effects? Settings are chosen on half of the sources, the other half is used once.

  python scripts/rules_study.py --data FOLDER                 # choose settings on the development sources
  python scripts/rules_study.py --data FOLDER --final         # score the untouched sources, write results/rules.json
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gift_eval_ctx.rules import Strength, apply
from gift_eval_ctx.scoring import KEYS, bootstrap, leaderboard, load_scores

GRID = {"shift": (0, 0.5, 0.75, 1), "bump": (0, 0.5, 0.75, 1), "season": (0, 0.5, 1), "stretch": (0, 0.25, 0.5, 0.75, 1)}


def source(dataset):
    return dataset.split("/")[0]


def split(datasets):
    order = sorted({source(d) for d in datasets}, key=lambda x: hashlib.sha256(f"gift-ctx:{x}".encode()).hexdigest())
    return order[:(len(order) + 1) // 2], order[(len(order) + 1) // 2:]


class Examples:
    def __init__(self, folder, scores, sources):
        data = pd.read_parquet(Path(folder, "data/structured_effects.parquet"))
        self.data = data[data["dataset"].map(source).isin(sources)].set_index(KEYS)
        self.naive = scores["seasonal_naive"].loc[self.data.index]
        self.macro = [json.loads(m) for m in self.data["macro"]]
        self.micro = [json.loads(m) if m else [] for m in self.data["micro"]]
        naive_file = next(Path(folder, "eval/seasonal_naive").glob("*.parquet"))
        naive = pd.read_parquet(naive_file).set_index(KEYS)["forecast"].loc[self.data.index]
        error = [np.nanmean(np.abs(np.asarray(f, float) - np.asarray(y, float))) for f, y in zip(naive, self.data["future"])]
        self.scale = np.array(error) / self.naive.to_numpy()     # MASE = error / scale; the scale follows from a published score
        wrong = np.random.default_rng(0)
        self.other = np.arange(len(self.data))                   # effects of another example of the same dataset and term
        for rows in self.data.reset_index().groupby(["dataset", "term"]).indices.values():
            order = wrong.permutation(rows)
            self.other[order] = np.roll(order, 1)

    def mase(self, strength, swapped=False):
        pick = self.other if swapped else range(len(self.data))
        out = []
        for i, (j, base, history, future) in enumerate(zip(pick, self.data["tsfm_average_forecast"], self.data["history"], self.data["future"])):
            y = np.asarray(base, float) if strength is None else apply(base, history, self.macro[j], self.micro[j], strength)
            out.append(np.nanmean(np.abs(y - np.asarray(future, float))) / self.scale[i])
        return pd.Series(out, index=self.data.index)

    def number(self, column):
        return float(leaderboard(pd.DataFrame({"seasonal_naive": self.naive, "x": column}))["x"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--final", action="store_true")
    args = parser.parse_args()
    scores, _ = load_scores(args.data)
    dev, untouched = split(scores.index.get_level_values("dataset"))
    chosen_file = ROOT / "results/rules_chosen.json"
    if not args.final:
        examples, best = Examples(args.data, scores, dev), Strength()
        print("sources for development:", dev, len(examples.data), "examples")
        print(f"average of standard models: {examples.number(examples.mase(None)):.4f}; + cut to range: {examples.number(examples.mase(best)):.4f}")
        for name, values in GRID.items():                        # one rule after the other, never all combinations
            tried = {v: examples.number(examples.mase(Strength(**{**vars(best), name: v}))) for v in values}
            best = Strength(**{**vars(best), name: min(tried, key=tried.get)})
            print(name, {k: round(v, 4) for k, v in tried.items()})
        chosen_file.write_text(json.dumps({"development_sources": dev, "untouched_sources": untouched, "chosen": vars(best)}, indent=1) + "\n")
        return
    chosen = Strength(**json.loads(chosen_file.read_text())["chosen"])
    examples = Examples(args.data, scores, untouched)
    table = scores.loc[examples.data.index].copy()
    table["average"], table["average_cut"] = examples.mase(None), examples.mase(Strength())
    table["rules"], table["rules_wrong_effects"] = examples.mase(chosen), examples.mase(chosen, swapped=True)
    value, draws = leaderboard(table), bootstrap(table)

    def interval(x):
        return [round(float(q), 4) for q in np.quantile(x, [0.025, 0.975])]
    out = {"what": "untouched sources only, relative MASE, lower is better", "examples": len(table), "sources": untouched, "chosen": vars(chosen),
           "score": {m: {"value": round(float(value[m]), 4), "ci95": interval(draws[m])} for m in value.sort_values().index},
           "rules_minus": {m: {"value": round(float(value["rules"] - value[m]), 4), "ci95": interval(draws["rules"] - draws[m])}
                           for m in value.index if m != "rules"}}
    (ROOT / "results/rules.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
