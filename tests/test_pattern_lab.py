"""A convolution in two dimensions must match the hand-worked pattern sum."""

import numpy as np

from lectures.lec01 import pattern_lab as lab
from lectures.lec01.pixel_lab import images


def test_all_directions_and_noise_settings():
    f, blurred, w, g = images()
    np.testing.assert_allclose(lab.compose(lab.F), f, atol=1e-15)
    for name, axes in (("없음", ()), ("가로", (1,)), ("세로", (0,)), ("둘 다", (0, 1))):
        mixed = f
        for axis in axes:
            mixed = (np.roll(mixed, 1, axis) + 2 * mixed + np.roll(mixed, -1, axis)) / 4
        coeffs = lab.response(name) * lab.F
        np.testing.assert_allclose(lab.compose(coeffs), mixed, atol=1e-15)
        np.testing.assert_allclose(lab.compose(coeffs + lab.W), mixed + w, atol=1e-15)
    np.testing.assert_allclose(mixed, blurred)
    np.testing.assert_allclose(coeffs + lab.W, [0.32, 0.10, 0.05])
    np.testing.assert_allclose([g[4, 4], g[4, 6]], [0.735, 0.365])
    np.testing.assert_allclose(g.mean(axis=0), [0.66, 0.50, 0.34, 0.50] * 2)


def test_actual_transform_of_the_same_photograph():
    f, _, w, g = images()
    h = np.zeros_like(f)
    h[np.ix_([7, 0, 1], [7, 0, 1])] = np.outer([1, 2, 1], [1, 2, 1]) / 16
    H = np.fft.fft2(h)
    np.testing.assert_allclose(np.fft.fft2(g), H * np.fft.fft2(f) + np.fft.fft2(w), atol=1e-14)
    for i, (u, v) in enumerate(lab.MODES):
        # Each real cosine spreads its amplitude over two bins. Contrast = 2 × amplitude.
        np.testing.assert_allclose(4 * np.fft.fft2(f)[v, u] / f.size, lab.F[i])
        np.testing.assert_allclose(H[v, u], lab.response("둘 다")[i])
        np.testing.assert_allclose(4 * np.fft.fft2(w)[v, u] / f.size, lab.W[i], atol=1e-14)
