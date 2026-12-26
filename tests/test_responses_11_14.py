"""Independent checks of the examples, boundary cases and lab controls."""

from importlib import import_module
from itertools import combinations
from math import lcm

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from lectures.lec11.lesson import aligned_terms, echo_response
from lectures.lec12.lesson import fir_response
from lectures.lec13.lesson import bilateral_impulse, notch
from lectures.lec14.lesson import best_k, haar_basis, oblique_coordinates, project
from sp.quiz import Numeric


def test_echo_cancellation_and_convolution_alignment():
    n = np.arange(11)
    y = echo_response(n, 3, -1) + echo_response(n - 3, 3, -1)
    np.testing.assert_array_equal(y, [1, 0, 0, 0, 0, 0, -1, 0, 0, 0, 0])
    x, h = np.array([1, 2, -1, 3]), np.array([2, 1, -1])
    np.testing.assert_array_equal(aligned_terms(x, h, 2)[0], [-1, 1, 2, 0])
    samples = [aligned_terms(x, h, i)[1].sum() for i in range(6)]
    np.testing.assert_array_equal(samples, np.convolve(x, h))
    np.testing.assert_array_equal(aligned_terms(x, h, -1)[1], 0)
    np.testing.assert_array_equal(aligned_terms(x, h, 6)[1], 0)


def test_frequency_response_matches_filter_after_startup():
    w = np.array([np.pi / 8, np.pi / 2])
    n = np.arange(33)
    x = np.cos(np.outer(n, w)).sum(axis=1)
    for m in range(1, 13):
        h = np.ones(m) / m
        prediction = (np.exp(1j * np.outer(n, w)) @ fir_response(h, w)).real
        y = np.convolve(h, x)[: len(x)]
        np.testing.assert_allclose(prediction[m - 1 :], y[m - 1 :], atol=1e-13)
        assert (abs(fir_response(h, np.pi / 2)) < 1e-12) == (m % 4 == 0)
    assert abs(fir_response([1, 1], np.pi)) < 1e-12


@pytest.mark.parametrize("a,right,z", [(1.2, True, 2.4j), (1.2, False, 0.6j), (0.8, True, 1j), (0.8, False, 0.5j)])
def test_roc_series_and_recurrence(a, right, z):
    n = np.arange(-200, 201)
    h = bilateral_impulse(a, n, right)
    assert np.sum(h * z ** (-n)) == pytest.approx(z / (z - a), abs=1e-12)
    # Use a short interval to avoid magnifying roundoff in growing tails.
    t = np.arange(-10, 11)
    g = bilateral_impulse(a, t, right)
    np.testing.assert_allclose(g[1:] - a * g[:-1], t[1:] == 0, atol=1e-12)


def test_notch_response_against_conjugate_pole_distances():
    omega = np.linspace(0, np.pi, 101)
    points = np.exp(1j * omega)
    for f in range(10, 91, 5):
        center = np.pi * f / 100
        z = np.exp(1j * center)
        for r in [0.5, 0.85, 0.99]:
            distances = (
                abs(points - z) * abs(points - z.conjugate()) / (abs(points - r * z) * abs(points - r * z.conjugate()))
            )
            actual = abs(notch(omega, center, r))
            assert actual[f] < 1e-12
            np.testing.assert_allclose(actual, distances, atol=1e-12)


def test_oblique_and_projection():
    x = np.array([2.0, 1.0])
    assert oblique_coordinates(0, x)[1] is None
    b, c = oblique_coordinates(45, x)
    np.testing.assert_allclose(c, [1, np.sqrt(2)])
    np.testing.assert_allclose(b @ c, x)
    for d in [[1, 1, 1, 1], [1, 1, -1, -1], [1, -1, 1, -1]]:
        signal, u = np.array([4.0, 2.0, 1.0, 1.0]), np.array(d)
        c, estimate = project(signal, u)
        assert u @ (signal - estimate) == pytest.approx(0.0)
        for delta in (-1.0, 0.5):
            expected = np.sum((signal - estimate) ** 2) + 4 * delta**2
            assert np.sum((signal - (c + delta) * u) ** 2) == pytest.approx(expected)


def test_haar_energy_and_best_k_against_every_subset():
    q = haar_basis()
    np.testing.assert_allclose(q.T @ q, np.eye(8), atol=1e-14)
    x = np.array([4.0, 4.0, 4.0, 4.0, 2.0, 2.0, 2.0, 2.0])
    np.testing.assert_allclose(best_k(x, q, 2)[2], x)
    signal = np.arange(1.0, 9.0)
    for k in range(1, 9):
        coeff, keep, recovered = best_k(signal, q, k)
        assert keep.sum() == k
        err = np.sum((signal - recovered) ** 2)
        assert err == pytest.approx(np.sum(coeff[~keep] ** 2))
        for group in combinations(range(8), k):
            columns = q[:, group]
            alternative = columns @ (columns.T @ signal)
            assert np.sum((signal - alternative) ** 2) >= err - 1e-12


@pytest.mark.parametrize(
    ("number", "index", "control", "key", "value", "status", "text"),
    [
        (11, 1, "slider", "l11b_n", 5, "markdown", "y[5]"),
        (12, 2, "toggle", "l12c_start", False, "caption", "0번부터"),
        (13, 2, "select_slider", "l13c_r", 0.99, "markdown", "55 Hz"),
        (14, 1, "slider", "l14b_delta", 1.0, "markdown", "10"),
        (11, 0, "slider", "l11a_b", -1.0, "info", "상쇄"),
        (11, 2, "select_slider", "l11c_a", -1.0, "warning", "불안정"),
        (12, 0, "slider", "l12a_d", 8, "info", "정수배"),
        (12, 1, "slider", "l12b_w", 1.0, "info", "방향이 반대"),
        (13, 0, "slider", "l13a_p", 0.5, "info", "약분"),
        (13, 1, "radio", "l13b_side", "왼쪽 (−1번까지)", "success", "안정"),
        (14, 0, "select_slider", "l14a_angle", 0, "warning", "만들 수 없습니다"),
        (14, 2, "radio", "l14c_x", "순간 충격", "markdown", "표준 기저 **0.000**"),
    ],
)
def test_lab_boundaries(number, index, control, key, value, status, text):
    app = AppTest.from_string(
        f"from lectures.lec{number}.lesson import LESSON\nLESSON.topics[{index}].lab()", default_timeout=15
    ).run()
    assert not app.exception
    if number == 13 and index == 0:
        app.slider(key="l13a_b").set_value(0.5)
    getattr(app, control)(key=key).set_value(value).run()
    assert not app.exception
    assert app.get("plotly_chart")
    assert any(text in m.value for m in getattr(app, status))


def test_all_numeric_answers_by_independent_calculation():
    expected = {
        "l11_echo": 1 - 0.25,
        "l11_conv": np.convolve([2, 1], [3, -1])[1],
        "l11_q2": len(np.convolve(np.ones(7), np.ones(5))),
        "l11_q3": np.convolve([1, 2, 3], [1, -1])[3],
        "l11_q5": 2 * np.sum(0.75 ** np.arange(200)),
        "l12_delay": -360 * 2 * 3 / 24,
        "l12_gain": abs(np.fft.fft([1, -0.5])[1]),
        "l12_start": 9 - 1,
        "l12_q1": 2 * 100 / 800,
        "l12_q3": abs(np.fft.fft([1, 2, 1])[0]),
        "l12_q5": np.flatnonzero(abs(np.fft.fft([1, 0, 1], 256)) < 1e-12)[0] / 128,
        "l12_q6": lcm(4, 6),
        "l13_distance": (1 + 0.5) / (1 - 0.5),
        "l13_notch": 2 * 60 / 400,
        "l13_q1": np.roots([1, -0.7])[0],
        "l13_q4": -(2 ** (-2)),
        "l13_q6": 2 / (1 + 0.5**2),
        "l14_coordinates": np.linalg.solve([[1, 1], [0, 1]], [5, 2])[0],
        "l14_projection": np.linalg.lstsq([[2], [0]], [3, 1], rcond=None)[0][0],
        "l14_energy": sum(sorted(v * v for v in [5, -4, 1, 2])[:2]),
        "l14_q2": np.dot([2, -1, 3], [1, 2, 0]),
        "l14_q4": np.var([1, 3, 5]) * 3,
        "l14_q5": 50 - 6**2 - 3**2,
    }
    actual = {
        q.qid: q.answer
        for n in range(11, 15)
        for q in import_module(f"lectures.lec{n}.lesson").LESSON.problems
        if isinstance(q, Numeric)
    }
    assert actual == pytest.approx(expected)
