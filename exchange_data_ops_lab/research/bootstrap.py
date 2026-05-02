from __future__ import annotations

import random
from statistics import mean


def bootstrap_mean_ci(values: list[float], *, samples: int = 1000, alpha: float = 0.05, seed: int = 7) -> tuple[float, float]:
    if not values:
        return 0.0, 0.0
    rng = random.Random(seed)
    estimates = []
    n = len(values)
    for _ in range(samples):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        estimates.append(mean(sample))
    estimates.sort()
    low_idx = max(0, int((alpha / 2.0) * samples) - 1)
    high_idx = min(samples - 1, int((1.0 - alpha / 2.0) * samples) - 1)
    return estimates[low_idx], estimates[high_idx]
