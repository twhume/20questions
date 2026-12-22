"""Margins of error. The unit passed in is always the game."""
import numpy as np


def wilson(k, n, z=1.96):
    """95% interval for a share of games."""
    if n == 0:
        return None, None
    p = k / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, float(mid - half)) if k else 0.0, min(1.0, float(mid + half)) if k < n else 1.0


def boot_mean(xs, reps=5000, seed=0):
    """Mean over games, with a 95% interval from resampling games."""
    xs = np.asarray(xs, float)
    rng = np.random.default_rng(seed)
    means = xs[rng.integers(0, len(xs), (reps, len(xs)))].mean(1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(xs.mean()), float(lo), float(hi)
