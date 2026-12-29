from statistics import mean


def mase(history, targets, forecasts, season):
    if not targets or len(targets) != len(forecasts) or not 0 < season < len(history):
        raise ValueError("Check horizon and seasonal period")
    scale = mean(abs(history[i] - history[i - season]) for i in range(season, len(history)))
    if scale == 0:
        raise ValueError("Constant seasonal history has zero scale")
    return mean(abs(y - estimate) for y, estimate in zip(targets, forecasts)) / scale


def demo():
    return {"history_only": mase([1, 2, 3], [5, 6], [3, 3], 1), "with_context": mase([1, 2, 3], [5, 6], [4, 6], 1)}
