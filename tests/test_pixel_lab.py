"""Numerical checks for the same pixel in the three 8 × 8 views."""

import numpy as np
from streamlit.testing.v1 import AppTest

from lectures.lec01.pixel_lab import images


def test_image_model_blurs_both_axes_and_wraps_at_the_edges():
    f, b, w, g = images()
    assert f.shape == b.shape == w.shape == g.shape == (8, 8)
    m, n = np.indices(f.shape)
    np.testing.assert_allclose(
        f,
        0.5 + 0.3 * np.cos(n * np.pi / 2) + 0.1 * np.cos(m * np.pi / 2) + 0.1 * np.cos((m + n) * np.pi / 2),
    )
    expected = f
    for axis in (0, 1):
        expected = (np.roll(expected, -1, axis) + 2 * expected + np.roll(expected, 1, axis)) / 4
    np.testing.assert_allclose(b, expected)
    np.testing.assert_allclose(w, 0.01 * np.cos(n * np.pi / 2), atol=1e-15)
    np.testing.assert_allclose(g, b + w)
    np.testing.assert_allclose([a[4, 4] for a in (f, b, w, g)], [1, 0.725, 0.01, 0.735])


def test_move_the_selected_pixel_between_positive_negative_and_zero_noise():
    app = AppTest.from_string("from lectures.lec01.pixel_lab import render\nrender()").run()

    def panel():
        assert not app.exception
        return next(el.proto.body for el in app.markdown if 'class="l1-pixels"' in el.proto.body)

    assert "(2.6 + 6.4 + 2.6) ÷ 16 = <b>0.725</b>" in panel()
    assert "g[4, 4] = 0.725 + 0.010 = <b>0.735</b>" in panel()
    app.slider(key="pixel_n").set_value(6).run()
    assert "w[4, 6] = <b>−0.010</b>" in panel()
    assert "g[4, 6] = 0.375 − 0.010 = <b>0.365</b>" in panel()
    app.slider(key="pixel_m").set_value(0)
    app.slider(key="pixel_n").set_value(7).run()
    assert "w[0, 7] = <b>0.000</b>" in panel()
    assert 'scope="row">m=7</th>' in panel()
    assert 'scope="col">n=0</th>' in panel()
