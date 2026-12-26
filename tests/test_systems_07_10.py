"""Compare the equations, counterexamples, labs and quiz answers in lectures 07–10."""

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from lectures.lec07 import lesson as l7
from lectures.lec08 import lesson as l8
from lectures.lec09 import lesson as l9
from lectures.lec10 import lesson as l10
from sp.quiz import Numeric


def test_linearity_tests_can_miss_a_nonlinearity():
    for a in (-2, -0.5, 0, 1, 2):
        for b in (-2, -0.5, 0, 1, 2):
            _, _, p, q = l7.superposition("두 배", a, b)
            np.testing.assert_allclose(p, q)
            _, _, p, q = l7.superposition("두 배 후 1 더하기", a, b)
            np.testing.assert_allclose(p - q, 1 - a - b)
    _, _, p, q = l7.superposition("포화", 0.25, 0.25)
    np.testing.assert_allclose(p, q)
    u, v, p, q = l7.superposition("포화", 1, 1)
    assert max(abs(p - q)) == 0.5
    _, _, p, q = l7.superposition("제곱", 1, 1)
    np.testing.assert_allclose(p - q, 2 * u * v)


def test_time_invariance_is_separate_from_linearity():
    for delay in range(7):
        for rule in (0, 1):
            p, q = l7.shifted_pair(rule, delay)
            np.testing.assert_array_equal(p, q)
        p, q = l7.shifted_pair(2, delay)
        assert max(abs(p - q)) == 2 * delay


def test_dtft_delay_including_zero_magnitude_bins():
    for delay in range(7):
        w, X, Y = l8.shift_spectra(delay)
        reference = (1 + np.exp(-1j * w)) ** 2
        np.testing.assert_allclose(X, reference, atol=1e-14)
        np.testing.assert_allclose(Y, reference * np.exp(-1j * w * delay), atol=1e-14)
        assert abs(X[0]) < 1e-10 and abs(X[-1]) < 1e-10


def test_dft_modulation_is_a_circular_shift():
    for m in range(16):
        X, complex_result = l8.modulated(m, False)
        np.testing.assert_allclose(complex_result, np.roll(X, m), atol=1e-13)
        _, real_result = l8.modulated(m, True)
        np.testing.assert_allclose(real_result, (np.roll(X, m) + np.roll(X, -m)) / 2, atol=1e-13)


def test_short_dft_folds_the_tail_onto_the_start():
    for n in range(4, 10):
        full, circular = l8.convolve_fft(n)
        np.testing.assert_equal(full, [1, 1, 0, 5, -1, 2])
        expected = np.zeros(n)
        for i, value in enumerate(full):
            expected[i % n] += value
        np.testing.assert_allclose(circular, expected, atol=1e-12)


def test_probes_and_two_path_model_agree():
    for kind in ("한 점", "교대 신호", "상수"):
        n, x, y, z = l9.probe_pair(kind)
        if kind == "한 점":
            np.testing.assert_array_equal(n[y != z], [1, 3])
            np.testing.assert_allclose(y, l9.echo(x, 0.5, 1)[: len(n)])
            np.testing.assert_allclose(z, l9.echo(x, 0.5, 3)[: len(n)])
        else:
            np.testing.assert_allclose(y, z)
    for gain in (-1, 0, 0.75, 1):
        for delay in range(1, 6):
            w = 2 * np.pi * np.arange(24) / 24
            impulse = l9.echo(np.array([1.0]), gain, delay)
            np.testing.assert_allclose(l9.echo_response(w, gain, delay), np.fft.fft(impulse, 24), atol=1e-14)


def test_first_order_recurrence_matches_closed_form():
    x = np.array([1.0, -0.5, 0.0, 2.0, 0.0, 0.0, 0.0])
    for a in (-1.2, -1, 0, 0.5, 1, 1.2):
        c = -2.0
        expected = [a ** (n + 1) * c + sum(x[k] * a ** (n - k) for k in range(n + 1)) for n in range(len(x))]
        np.testing.assert_allclose(l10.recurrence(x, a, c), expected, atol=1e-14)
    np.testing.assert_allclose(l10.recurrence([1, -1, 1, -1], -1), [1, -2, 3, -4])


def test_second_order_response_and_full_period_gain():
    n = np.arange(33)
    for p in range(3, 17):
        w = 2 * np.pi / p
        for r in (0.5, 0.9, 1.0, 1.1):
            y = l10.recurrence(n == 0, 2 * r * np.cos(w), b=-(r**2))
            np.testing.assert_allclose(y, r**n * np.sin((n + 1) * w) / np.sin(w), atol=1e-12)
            np.testing.assert_allclose(y[p:], r**p * y[:-p], atol=1e-12)


def test_numeric_question_keys_match_independent_solutions():
    expected = {
        "l07_ca": 3 * 0 - 2,
        "l07_q1": 3 * 2 - 2 * (-1),
        "l07_q4": 3 * 2 - 2 * (-2),
        "l08_ca": -3 / 6,
        "l08_cb": (12 + 7) % 16,
        "l08_cc": 5 + 4 - 1,
        "l08_q2": 40 / 8,
        "l08_q4": abs((2 + 1j) + (1 - 1j)),
        "l08_q6": 1 + 5,
        "l09_ca": 24 / 8000 * 1000,
        "l09_cc": abs(1 + 0.25 * np.exp(-1j * np.pi)),
        "l09_q1": 4 - 0.5 * (-2),
        "l09_q3": 2 * (1 - 0.4),
        "l09_q5": 1 / 4,
        "l10_ca": (4 + 2 * 3) / 4,
        "l10_cb": 8 * 0.5**3,
        "l10_q1": 2 * 0.25**2,
        "l10_q3": 1 / (1 - 0.8),
        "l10_q5": 0.5 * (1 + 0.5 * 2) - 0.25 * 2,
        "l10_q6": 0.5**6,
    }
    actual = {q.qid: q.answer for mod in (l7, l8, l9, l10) for q in mod.LESSON.problems if isinstance(q, Numeric)}
    assert actual == pytest.approx(expected)


@pytest.mark.parametrize(
    ("lecture", "topic", "changes"),
    [
        (7, 0, {"l07a_a": 0.25, "l07a_b": 0.25}),
        (7, 1, {"l07b_d": 6, "l07b_rule": "x[n]²"}),
        (7, 2, {"l07c_rule": "누적합", "l07c_k": 16}),
        (8, 0, {"l08a_d": 6}),
        (8, 1, {"l08b_real": True, "l08b_m": 2}),
        (8, 2, {"l08c_n": 9}),
        (9, 0, {"l09a_delay": 5, "l09a_gain": -1.0}),
        (9, 1, {"l09b_probe": "한 점"}),
        (9, 2, {"l09c_k": 0, "l09c_gain": -1.0}),
        (10, 0, {"l10a_a": -1.0, "l10a_k": 0}),
        (10, 1, {"l10b_a": -1.0, "l10b_pulse": False}),
        (10, 2, {"l10c_r": 1.0, "l10c_period": 4}),
    ],
)
def test_all_labs_survive_parameter_changes(lecture, topic, changes):
    src = f"from lectures.lec{lecture:02d}.lesson import LESSON\nLESSON.topics[{topic}].lab()"
    at = AppTest.from_string(src, default_timeout=20).run()
    assert not at.exception
    for key, value in changes.items():
        at.get_by_key(key).set_value(value)
    at.run()
    assert not at.exception
    assert at.get("plotly_chart")
