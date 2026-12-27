"""Common inputs for lectures 10–12. The filters start at rest."""

import numpy as np


def compare_filters(signal, count=96):
    n = np.arange(count)
    x = {
        "Step at 20": (n >= 20).astype(float),
        "Low · π/8": np.cos(np.pi * n / 8),
        "High · 7π/8": np.cos(7 * np.pi * n / 8),
        "Impulse": (n == 0).astype(float),
    }[signal]
    average = np.convolve(x, np.ones(6) / 6)[:count]
    difference = np.convolve(x, (-1.0) ** np.arange(6) / 6)[:count]

    def feedback(r):
        previous = 0.0
        out = []
        for sample in x:
            previous = r * previous + 0.05 * sample
            out.append(previous)
        return np.array(out)

    return {
        "Input": x,
        "Average": average,
        "Difference": difference,
        "Recursive LP": feedback(0.95),
        "Recursive HP": feedback(-0.95),
    }
