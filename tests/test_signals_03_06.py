"""Numerical and interface regression checks for the four signal lessons."""

from math import gcd

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from lectures.lec03 import lesson as adc
from lectures.lec04 import lesson as coordinates
from lectures.lec05 import lesson as sinusoid
from lectures.lec06 import lesson as building


@pytest.mark.parametrize("number", range(3, 7))
@pytest.mark.parametrize("topic", range(3))
def test_signal_lab(number, topic):
    script = f"from lectures.lec{number:02d}.lesson import LESSON\nLESSON.topics[{topic}].lab()"
    app = AppTest.from_string(script, default_timeout=20).run()
    assert not app.exception
    assert app.get("plotly_chart")
    for slider in app.slider:
        slider.set_value(slider.max)
    for toggle in app.toggle:
        toggle.set_value(True)
    app.run()
    assert not app.exception


def test_nine_hz_folds_and_pre_filter_preserves_only_target():
    for fs in range(10, 18):
        t = np.arange(fs + 1) / fs
        target = 0.6 * np.cos(2 * np.pi * 2 * t)
        np.testing.assert_allclose(adc._sensor(t, True), target, atol=1e-14)
        np.testing.assert_allclose(adc._sensor(t), target + 0.3 * np.cos(2 * np.pi * (fs - 9) * t), atol=1e-14)


def test_quantizer_bound_and_overload():
    x = np.linspace(-1, 1, 4097)
    for b in range(1, 9):
        codes, levels = adc._quantize(x, b)
        assert (codes[0], codes[-1]) == (0, 2**b - 1)
        assert abs(levels - x).max() <= 2 ** (-b)
    np.testing.assert_array_equal(adc._quantize([0.4, 1.4], 2)[1], [0.25, 0.75])


def test_alarm_threshold_and_detection_latency():
    for d in range(1, 10):
        for m in range(1, 10):
            _, _, y, hits = adc._alarm(d, m, 0.5)
            assert np.any(hits < 13) == (m <= 2)
            assert y[13 : 13 + d].max() == pytest.approx(0.8 * min(d, m) / m)
            responses = hits[(hits >= 13) & (hits < 13 + d)]
            delay = int(np.ceil(0.5 * m / 0.8)) - 1
            assert responses.tolist() == list(range(13 + delay, 13 + d))


def test_coordinate_examples_and_broken_period():
    n = np.arange(-4, 13)
    for fs in (4, 8, 12, 16):
        for d in range(-3, 4):
            assert n[np.argmax(coordinates._pulse((n - d) / fs))] == fs // 4 + d
    img = coordinates._image()
    assert img.shape == (6, 8)
    assert img[2, 4] == 124 and img[4, 2] == 42 and img[3].sum() == 568
    for d in range(1, 13):
        assert np.array_equal(coordinates._pattern(n), coordinates._pattern(n + d)) == (d % 4 == 0)
        assert not np.array_equal(coordinates._pattern(n, True), coordinates._pattern(n + d, True))


def test_rotation_and_alias_agree_on_every_sample():
    for fs in range(4, 17):
        for f in range(1, 8):
            for phase in (-90, 0, 45, 90, 180):
                p, signed, n, x, y = sinusoid._sampled(f, fs, phase)
                assert abs(signed) <= fs / 2
                assert p == fs // gcd(f, fs)
                np.testing.assert_allclose(x, y, rtol=0, atol=3e-14)
                np.testing.assert_allclose(x, np.cos(2 * np.pi * f * n / fs + np.deg2rad(phase)), atol=3e-14)
    assert abs(1 + sinusoid._phasor(1, 0, 0, 120)) == pytest.approx(1.0)
    assert abs(1 + sinusoid._phasor(1, 0, 0, 180)) < 1e-14


def test_step_boundaries_and_discrete_sifting():
    n = np.arange(-5, 14)
    for start in range(-3, 5):
        for length in range(1, 8):
            w = building._window(n, start, length)
            assert n[w == 1].tolist() == list(range(start, start + length))
    impulses = building._impulses([2, -1], n, [-1, 2])
    assert (impulses.sum(axis=0) * n).sum() == -4
    assert np.count_nonzero(impulses) == 2
