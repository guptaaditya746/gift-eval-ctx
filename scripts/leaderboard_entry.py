"""A complete, leaderboard-comparable score for the frozen rules (ideas-log "To try" 1, steps 1 and 4).

  python scripts/leaderboard_entry.py --data FOLDER --space SPACE_CHECKOUT --out SUBMISSION_FOLDER

- All 10,000 examples, the official MASE (ported from the official code) and the official aggregation.
- Rule strengths are read from results/rules_chosen.json and never changed (no tuning here).
- Start forecasts: the history-only forecasts that the dataset ships (no model is run).
- Controls on the same examples: no hints (the start forecast alone), cut-to-range only, and wrong hints
  (the effects of another example from the same dataset and term).
- Intervals: 2,000 draws of whole data sources (scoring.bootstrap).
- Checks: our MASE port reproduces the shipped `mase` column of all 24 entries; our aggregation equals the
  official Space code for all 24 entries; the new entries, written in the official eval/<id>/ format, get the same
  number from the official Space code as from ours.
Writes results/leaderboard_entry.json and, outside the repo, SUBMISSION_FOLDER/eval/<id>/{<id>.parquet, config.json}.
The effects come from the real future: this measures hint use, not real forecasting.
"""
import argparse
import hashlib
import json
import platform
import re
import subprocess
import sys
import tempfile
import time
from functools import cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from gift_eval_ctx.rules import Strength, apply
from gift_eval_ctx.scoring import KEYS, bootstrap, leaderboard, relative
from rules_study import source

TERMS = ("short", "medium", "long")
STARTS = ("tsfm_average", "moirai_2", "chronos_2", "toto_2_0_313m", "timesfm_3")   # all shipped with the dataset
ENTRIES = {"tsfm_average": "rules_frozen_tsfm_average", "moirai_2": "rules_frozen_moirai_2"}
DECISION = ("Fixed before scoring: on all 10,000 examples, rules minus no-hints and rules minus wrong-hints must both have a "
            "95% interval over whole sources below zero, for every start forecast. The comparison with the paper's "
            "'Moirai-2 + Rules' (0.608) is described only, with no claim fixed in advance.")
PAPER = {"source": "arXiv 2610.17794 v2, Table 1 (relative MASE; short / medium / long / overall)",
         "moirai_2_plus_rules": {"short": 0.519, "medium": 0.692, "long": 0.725, "overall": 0.608},
         "moirai_2": {"short": 0.740, "medium": 0.798, "long": 0.852, "overall": 0.782},
         "note": "Read from the paper, not computed here. The paper releases no code or forecasts for its rules."}

# ---- the official metric, ported line by line from gift_eval_ctx/metrics.py (Apache-2.0) ----
_SEASONALITIES = {"S": 3600, "MIN": 1440, "H": 24, "D": 1, "W": 1, "M": 12, "B": 5, "Q": 4}
_ALIASES = {"S": "s", "T": "min", "H": "h", "M": "ME", "Q": "QE", "Y": "YE"}


@cache
def seasonality(frequency):
    from pandas.tseries.frequencies import to_offset
    multiple, unit, anchor = re.fullmatch(r"(\d*)([A-Za-z]+)(-.*)?", frequency).groups()
    offset = to_offset(f"{multiple}{_ALIASES.get(unit, unit)}{anchor or ''}")
    base = offset.name.split("-")[0].upper()
    if len(base) > 1 and base.endswith(("S", "E")) and base not in {"MS", "US", "NS"}:
        base = base[:-1]
    if offset.name.split("-")[0] == "MS":
        base = "M"
    lag, remainder = divmod(_SEASONALITIES.get(base, 1), offset.n)
    return int(lag) if remainder == 0 else 1


def scale(history, season, epsilon=1e-8):
    values = np.asarray(history, dtype=float)
    values = values[~np.isnan(values)]
    lag = season if season < len(values) else 1
    if len(values) <= lag:
        return epsilon
    return max(float(np.mean(np.abs(values[lag:] - values[:-lag]))), epsilon)


def mase(future, forecast, denominator):
    actual, predicted = np.asarray(future, dtype=float), np.asarray(forecast, dtype=float)
    if actual.shape != predicted.shape:
        raise ValueError("forecast length differs from the horizon")
    valid = ~np.isnan(actual) & ~np.isnan(predicted)
    return float(np.mean(np.abs(actual[valid] - predicted[valid]))) / denominator


# ---- helpers ----
def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def wrong_partner(frame):
    """Same shuffle as rules_study.py: inside each (dataset, term) group, every example takes the effects of another."""
    other, rng = np.arange(len(frame)), np.random.default_rng(0)
    for rows in frame.reset_index().groupby(["dataset", "term"]).indices.values():
        order = rng.permutation(rows)
        other[order] = np.roll(order, 1)
    return other


def interval(x):
    return [round(float(q), 4) for q in np.quantile(x, [0.025, 0.975])]


def summarise(table, columns, pairs):
    """Leaderboard value + interval for each column, and paired differences, on the rows given."""
    used = table[["seasonal_naive", *columns]]                  # the naive forecast is the divisor of every group
    value, draws = leaderboard(used), bootstrap(used)
    out = {"examples": len(table), "sources": int(table.index.get_level_values("dataset").map(source).nunique()),
           "groups": int(len(relative(used))),
           "score": {c: {"value": round(float(value[c]), 4), "ci95": interval(draws[c])} for c in columns}}
    out["differences"] = {f"{a} minus {b}": {"value": round(float(value[a] - value[b]), 4), "ci95": interval(draws[a] - draws[b])}
                          for a, b in pairs}
    return out


def main():
    began = time.time()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--space", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="folder for the submission files, outside the repo")
    parser.add_argument("--limit", type=int, default=0, help="smoke test: first N examples per (dataset, term) group")
    args = parser.parse_args()
    chosen_file = json.loads((ROOT / "results/rules_chosen.json").read_text())
    strength, dev, other_sources = Strength(**chosen_file["chosen"]), chosen_file["development_sources"], chosen_file["untouched_sources"]

    data = pd.read_parquet(args.data / "data/structured_effects.parquet")
    data["window_id"] = data["window_id"].astype("int64")
    if args.limit:
        data = data.groupby(["dataset", "term"], sort=False).head(args.limit)
    data = data.set_index(KEYS)
    macro = [json.loads(m) for m in data["macro"]]
    micro = [json.loads(m) if m else [] for m in data["micro"]]
    denominators = np.array([scale(h, seasonality(f)) for h, f in zip(data["history"], data["frequency"])])

    # 1. shipped entries: our MASE port must reproduce their `mase` column
    shipped, forecasts, port_check = {}, {}, {}
    for config_path in sorted(args.data.glob("eval/*/config.json")):
        method = json.loads(config_path.read_text())["id"]
        frame = pd.read_parquet(next(config_path.parent.glob("*.parquet"))).set_index(KEYS).loc[data.index]
        ours = np.array([mase(y, f, d) for y, f, d in zip(data["future"], frame["forecast"], denominators)])
        gap = np.abs(ours - frame["mase"].to_numpy()) / np.maximum(frame["mase"].to_numpy(), 1e-12)
        port_check[method] = float(gap.max())
        shipped[method] = frame["mase"].astype(float)
        forecasts[method] = frame["forecast"]
    forecasts["tsfm_average"] = data["tsfm_average_forecast"]
    published = pd.DataFrame(shipped)

    # 2. our aggregation versus the official Space code, all shipped entries
    official = json.loads(subprocess.run([sys.executable, "-I", str(ROOT / "scripts/official_leaderboard.py"), "--space", str(args.space),
                                          "--data", str(args.data)], check=True, capture_output=True, text=True).stdout)
    ours_lb = {"overall": leaderboard(published)}
    for term in TERMS:
        ours_lb[term] = leaderboard(published[published.index.get_level_values("term") == term])
    match = max(abs(float(ours_lb[t][m]) - official["summaries"][t][m]) for t in ours_lb for m in published) if not args.limit else None

    # 3. the frozen rules on every start, with the controls
    partner = wrong_partner(data)
    table = published.copy()
    finished = {}
    for start in STARTS:
        base = forecasts[start]
        arms = {start: [], f"{start}+cut": [], f"{start}+rules": [], f"{start}+rules_wrong": []}
        outputs = []
        for i, (b, history, future) in enumerate(zip(base, data["history"], data["future"])):
            j = partner[i]
            ruled = apply(b, history, macro[i], micro[i], strength)
            outputs.append(ruled)
            arms[start].append(mase(future, np.asarray(b, float), denominators[i]))
            arms[f"{start}+cut"].append(mase(future, apply(b, history, macro[i], micro[i], Strength()), denominators[i]))
            arms[f"{start}+rules"].append(mase(future, ruled, denominators[i]))
            arms[f"{start}+rules_wrong"].append(mase(future, apply(b, history, macro[j], micro[j], strength), denominators[i]))
        for name, values in arms.items():
            table[name] = values
        if not all(np.isfinite(o).all() for o in outputs):
            raise ValueError(f"{start}: rules produced a non-finite forecast")
        finished[start] = outputs
        print(start, "done", round(time.time() - began), "s", flush=True)
    names = table.index.get_level_values("dataset").map(source)
    terms = table.index.get_level_values("term")

    def report(rows):
        out = {}
        for start in STARTS:
            cols = [f"{start}+rules", start, f"{start}+cut", f"{start}+rules_wrong"]
            out[start] = summarise(table.loc[rows], cols, [(cols[0], cols[1]), (cols[0], cols[3]), (cols[0], cols[2])])
        return out

    scopes = {"all": np.ones(len(table), bool), "development_sources": names.isin(dev), "other_sources": names.isin(other_sources)}
    for term in TERMS:
        scopes[term] = np.asarray(terms == term)
        scopes[f"{term}_development_sources"] = np.asarray((terms == term) & names.isin(dev))
        scopes[f"{term}_other_sources"] = np.asarray((terms == term) & names.isin(other_sources))
    results = {scope: report(rows) for scope, rows in scopes.items() if rows.any()}

    # 4. does this reproduce results/rules.json on the untouched sources? (same shuffle, computed on that subset only)
    reproduce = None
    if not args.limit:
        sub = data[names.isin(other_sources)]
        sub_partner, rows = wrong_partner(sub), np.flatnonzero(names.isin(other_sources))
        own = table.iloc[rows][["seasonal_naive", "tsfm_average", "tsfm_average+rules"]].copy()
        own["tsfm_average+rules_wrong"] = [mase(sub["future"].iloc[k], apply(sub["tsfm_average_forecast"].iloc[k], sub["history"].iloc[k],
                                                macro[rows[sub_partner[k]]], micro[rows[sub_partner[k]]], strength), denominators[rows[k]])
                                           for k in range(len(sub))]
        value = leaderboard(own)
        earlier = json.loads((ROOT / "results/rules.json").read_text())["score"]
        reproduce = {"now": {c: round(float(value[c]), 4) for c in own.columns if c != "seasonal_naive"},
                     "rules.json": {"tsfm_average": earlier["average"]["value"], "tsfm_average+rules": earlier["rules"]["value"],
                                    "tsfm_average+rules_wrong": earlier["rules_wrong_effects"]["value"]}}

    # 5. published entries with and without hints, all data
    published_all = {m: round(float(ours_lb["overall"][m]), 4) for m in published}
    published_terms = {t: {m: round(float(ours_lb[t][m]), 4) for m in published} for t in TERMS}

    # 6. official file format, then the official Space code on the shipped entries plus ours
    entries = {}
    if not args.limit:
        for start, entry in ENTRIES.items():
            folder = args.out / "eval" / entry
            folder.mkdir(parents=True, exist_ok=True)
            frame = data.reset_index()[KEYS].copy()
            frame["forecast"] = [np.asarray(o, dtype=float) for o in finished[start]]
            frame["mase"] = table[f"{start}+rules"].to_numpy()
            frame.to_parquet(folder / f"{entry}.parquet", index=False)
            starting = "the mean of Chronos-2 and Toto-2 shipped in the data" if start == "tsfm_average" else "Moirai-2 forecasts shipped in the data"
            config = {"id": entry, "name": f"Frozen rules on {starting}", "category": "Rules", "input": "History + Macro + Micro",
                      "replication_code": "Yes"}
            (folder / "config.json").write_text(json.dumps(config, indent=2) + "\n")
            entries[entry] = {"start": start, "config": config, "parquet_sha256": sha256(folder / f"{entry}.parquet")}
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "eval").mkdir()
            for folder in [*args.data.glob("eval/*"), *(args.out / "eval").glob("*")]:
                (Path(tmp) / "eval" / folder.name).symlink_to(folder.resolve())
            board = json.loads(subprocess.run([sys.executable, "-I", str(ROOT / "scripts/official_leaderboard.py"), "--space", str(args.space),
                                               "--data", tmp], check=True, capture_output=True, text=True).stdout)
        for entry, info in entries.items():
            info["official_space_code"] = {t: round(board["summaries"][t][entry], 4) for t in ("overall", *TERMS)}
            info["ours"] = {t: results["all" if t == "overall" else t][info["start"]]["score"][f"{info['start']}+rules"]["value"]
                            for t in ("overall", *TERMS)}
            ranking = sorted(board["summaries"]["overall"].items(), key=lambda kv: kv[1])
            info["rank_among_all_entries"] = [i + 1 for i, (m, _) in enumerate(ranking) if m == entry][0]
            info["entries_ranked"] = len(ranking)
        inputs = {m["id"]: m["input"] for m in board["methods"]}
        rank_table = {m: round(v, 4) for m, v in sorted(board["summaries"]["overall"].items(), key=lambda kv: kv[1])}

    out = {
        "what": "Frozen rules scored on ALL examples of GIFT-Eval-CTX with the official MASE and aggregation. Relative MASE, lower is better. "
                "Effects come from the real future: hint use, not real forecasting.",
        "decision_rule": DECISION,
        "smoke_test_limit_per_group": args.limit or None,
        "chosen_strengths_frozen": vars(strength),
        "tuning": {"development_sources (strengths chosen here, 29 Dec 2026)": dev,
                   "other_sources (scored once before for rules.json, so not fresh)": other_sources,
                   "tuned_on_start": "tsfm_average only; the other starts reuse the same strengths untuned"},
        "controls": {"no hints": "the start forecast alone", "cut": "only cut to the named level range (no setting)",
                     "rules_wrong": "same rules, effects of another example of the same dataset and term (rng 0)",
                     "examples_without_partner (singleton groups keep their own effects)": int((partner == np.arange(len(partner))).sum())},
        "interval": "2.5% and 97.5% quantiles over 2,000 draws of whole data sources (seed 0), paired between columns",
        "checks": {"mase_port_max_relative_gap_vs_shipped_mase": port_check,
                   "aggregation_max_abs_gap_vs_official_space_code_24_entries": match,
                   "reproduce_rules_json_on_untouched_sources": reproduce},
        "results": results,
        "published_entries_overall": published_all,
        "published_entries_by_term": published_terms,
        "paper_reference": PAPER,
        "submission": entries,
        "official_leaderboard_with_our_entries": rank_table if not args.limit else None,
        "entry_inputs": inputs if not args.limit else None,
        "data": {"repo": "Salesforce/GiftEvalCTX", "revision": "3e687c3ef9d6e77a4bc53dff7e9b848931ec5119",
                 "structured_effects_sha256": sha256(args.data / "data/structured_effects.parquet"), "examples": len(data)},
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "hardware": "one CPU process, no GPU",
        "wall_seconds": round(time.time() - began, 1),
    }
    name = "leaderboard_entry_smoke.json" if args.limit else "leaderboard_entry.json"
    target = (Path(tempfile.gettempdir()) if args.limit else ROOT / "results") / name
    target.write_text(json.dumps(out, indent=1) + "\n")
    print("wrote", target)
    print(json.dumps({s: {k: v["value"] for k, v in results["all"][s]["score"].items()} for s in STARTS}, indent=1))


if __name__ == "__main__":
    main()
