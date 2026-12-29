"""Use the structured effects with plain rules instead of a language model.

Start: any forecast from history only. Every effect is then written into it. Levels are in "history units":
0 = lowest history value, 100 = highest. The effects come from the real future, so this is not real forecasting.
"""
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Strength:
    """How far each rule moves the forecast: 0 = off, 1 = fully to the value that the effect names."""
    clip: bool = True        # cut everything outside the range. Cannot hurt: the truth lies inside
    shift: float = 0.0       # move the interval to the new level of a mean shift
    bump: float = 0.0        # draw a single peak, trough or plateau
    season: float = 0.0      # scale the cycles to the named height
    stretch: float = 0.0     # stretch the whole forecast to the named range


def units(level, history):
    low, high = np.nanmin(history), np.nanmax(history)
    return low + np.asarray(level, dtype=float) / 100 * (high - low)


def span(effect, horizon):
    return max(int(effect["start"]), 0), min(int(effect["end"]) + 1, horizon)


def apply(base, history, macro, micro, s):
    y, horizon = np.array(base, dtype=float), len(base)
    known = [e for e in micro if e.get("intensity") is not None]
    for e in known:
        a, b = span(e, horizon)
        if s.shift and e["family"] == "mean_shift" and b > a:
            y[a:b] += s.shift * (units(e["intensity"], history) - np.median(y[a:b]))
    for e in known:
        a, b = span(e, horizon)
        if s.season and e["family"] == "seasonal_change" and e["subtype"] in ("amplitude", "onset") and b - a > 2:
            now = np.ptp(y[a:b])
            want = e["intensity"] / 100 * (np.nanmax(history) - np.nanmin(history))
            if now > 0:
                middle = np.median(y[a:b])
                y[a:b] = middle + (y[a:b] - middle) * (1 + s.season * (np.clip(want / now, 0, 5) - 1))
    for e in known:
        a, b = span(e, horizon)
        if s.bump and e["family"] == "excursion" and e["subtype"] in ("impulse", "sustained") and b - a > 1:
            place = np.linspace(0, 1, b - a)                 # start and end are the last normal points around it
            shape = np.sin(np.pi * place) ** (1.0 if e["subtype"] == "impulse" else 0.5)
            y[a:b] += s.bump * shape * (units(e["intensity"], history) - y[a:b])
    low, high = units(macro["level_range"], history)
    if s.stretch and np.ptp(y) > 0:
        full = low + (y - y.min()) / np.ptp(y) * (high - low)
        y += s.stretch * (full - y)
    return np.clip(y, low, high) if s.clip else y
