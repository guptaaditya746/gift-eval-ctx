"""Cross-source effect reliability study. Run from repository root with --data DIR."""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from rules_study import Examples, Strength, apply, load_scores, source
from gift_eval_ctx.scoring import bootstrap, leaderboard


def mismatches(index, seed):
    rng = np.random.default_rng(seed)
    other = np.arange(len(index))
    for ids in index.to_frame(index=False).groupby(list(index.names[:2])).indices.values():
        if len(ids) < 2:
            raise ValueError("singleton corruption group")
        order = rng.permutation(ids)
        other[order] = np.roll(order, 1)
    return other


def features(history, base, candidate, macro, micro):
    """Inference sees only the supplied hint, history and original prediction."""
    scale = max(np.nanstd(history), 1e-6)
    delta = np.abs(candidate - base) / scale
    return [np.nanmean(delta), np.nanmax(delta), np.nanstd(candidate) / scale,
            np.nanstd(base) / scale, abs(np.nanmean(candidate) - np.nanmean(history)) / scale,
            len(micro), len(base), np.ptp(macro["level_range"])]


def collect(ex, strength, seed):
    import torch
    rows = []
    for pick in (np.arange(len(ex.data)), mismatches(ex.data.index, seed)):
        x, target, costs = [], [], []
        for i, j in enumerate(pick):
            row = ex.data.iloc[i]
            base = np.asarray(row[next(k for k in row.index if k.endswith("average_forecast"))], float)
            pred = apply(base, row.history, ex.macro[j], ex.micro[j], strength)
            x.append(features(row.history, base, pred, ex.macro[j], ex.micro[j]))
            truth = np.asarray(row.future, float)
            target.append(np.nanmean(abs(base - truth)) > np.nanmean(abs(pred - truth)))
            costs.append([np.nanmean(abs(y - truth)) / ex.scale[i] for y in (base, pred)])
        rows.append((np.log1p(x), target, costs))
    X, labels, losses = (np.concatenate(pair) for pair in zip(*rows))
    if not np.isfinite(X).all() or not np.isfinite(losses).all():
        raise ValueError("invalid features or MASE")
    return torch.tensor(X, dtype=torch.float32), torch.tensor(labels, dtype=torch.float32), losses


def fit(train, test, width, seed):
    import torch
    from torch import nn
    torch.manual_seed(seed)
    x, y = train[:2]
    std, mean = torch.std_mean(x, dim=0)
    x = (x - mean) / std.clamp_min(1e-5)
    net = nn.Sequential(nn.Linear(x.size(1), width), nn.SiLU(), nn.Linear(width, 1))
    opt = torch.optim.AdamW(net.parameters(), lr=0.01)
    for _ in range(300):
        opt.zero_grad()
        loss = nn.functional.binary_cross_entropy_with_logits(net(x).flatten(), y)
        loss.backward()
        opt.step()
    with torch.no_grad():
        return net((test[0] - mean) / std.clamp_min(1e-5)).flatten().sigmoid().numpy()


def study(folder):
    config = json.loads(Path("results/rules_chosen.json").read_text())
    dev, test = config["development_sources"], config["untouched_sources"]
    assert set(dev).isdisjoint(test)
    scores, _ = load_scores(folder)
    assert scores.index.is_unique
    strength = Strength(**config["chosen"])
    train = Examples(folder, scores, dev)
    held = Examples(folder, scores, test)
    assert set(map(source, train.data.index.get_level_values(0))).isdisjoint(test)
    for ex in (train, held):
        counts = ex.naive.groupby(level=[0, 1]).transform("size")
        keep = (counts > 1).to_numpy()
        ex.data = ex.data.iloc[keep]
        ex.naive = ex.naive.iloc[keep]
        ex.scale = ex.scale[keep]
        ex.macro = [v for v, ok in zip(ex.macro, keep) if ok]
        ex.micro = [v for v, ok in zip(ex.micro, keep) if ok]
    train_data = collect(train, strength, 17)
    test_data = collect(held, strength, 31)
    n = len(held.data)
    probabilities = {}
    for width in (8, 32, 64):
        probabilities[f"gate{width}"] = np.mean([fit(train_data, test_data, width, s) for s in range(5)], axis=0)
    out = {"train": len(train.data), "held": n, "conditions": {}}
    for name, ids in [("clean", np.arange(n)), ("wrong", np.arange(n, 2*n))]:
        frame = pd.DataFrame({"seasonal_naive": held.naive})
        base, rules = test_data[2][ids].T
        frame["history"], frame["always"] = base, rules
        for model, prob in probabilities.items():
            frame[model] = np.where(prob[ids] > .5, rules, base)
        scores = leaderboard(frame)
        draws = bootstrap(frame, draws=5000, seed=7)
        delta = draws.gate32 - draws.always
        groups = {}
        for src, subset in frame.groupby(frame.index.get_level_values(0).map(source)):
            groups[src] = leaderboard(subset).to_dict()
        out["conditions"][name] = dict(scores=scores.to_dict(), by_source=groups,
            accept=float((probabilities["gate32"][ids] > .5).mean()),
            paired_gate32_minus_always=np.quantile(delta, [.025,.975]).tolist())
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    args = parser.parse_args()
    start = time.monotonic()
    report = study(args.data)
    report["seconds"] = time.monotonic() - start
    path = Path("results/reliability.json")
    path.with_suffix(".tmp").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    path.with_suffix(".tmp").replace(path)
