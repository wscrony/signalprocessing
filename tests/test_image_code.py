"""The standalone NumPy download and camera should agree at all 64 pixels."""

import subprocess
import sys

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from lectures.lec01 import image_code as code
from lectures.lec01 import pattern_lab, pixel_lab


@pytest.mark.parametrize("axis", ("없음", "가로", "세로", "둘 다"))
@pytest.mark.parametrize("noisy", (False, True))
def test_pixel_convolution_winding_and_fft(axis, noisy):
    f, w = code.make_image(noisy)
    lab_f, _, lab_w, _ = pixel_lab.images()
    np.testing.assert_allclose(f, lab_f)
    np.testing.assert_allclose(w, lab_w * noisy)
    weights, h, pixels = code.mix_pixels(f, w, axis)
    assert weights.sum() == 16
    F, H, W, G, observed = code.by_frequency(f, h, w)
    expected_h = pattern_lab.response(axis)
    expected_g = pattern_lab.F * expected_h + pattern_lab.W * noisy
    np.testing.assert_allclose(pixels, pattern_lab.compose(expected_g), atol=1e-14)
    np.testing.assert_allclose(observed, pixels, atol=1e-14)
    for v, u in np.ndindex((8, 8)):
        np.testing.assert_allclose(code.wind(pixels, u, v), G[v, u], atol=1e-12)
    for i, (u, v) in enumerate(pattern_lab.MODES):
        np.testing.assert_allclose(H[v, u], expected_h[i], atol=1e-14)
        for actual, expected in ((F, pattern_lab.F), (W, pattern_lab.W * noisy), (G, expected_g)):
            np.testing.assert_allclose(4 * actual[v, u] / f.size, expected[i], atol=1e-14)


def test_standalone_download(tmp_path):
    file = tmp_path / "image_fourier.py"
    file.write_text(code.source("가로", False, 0, 2), encoding="utf-8")
    out = subprocess.check_output([sys.executable, str(file)], text=True, cwd=tmp_path)
    assert "H 1.0" in out and "G 0.2" in out and "W 0.0" in out


def test_change_mode():
    app = AppTest.from_string("from lectures.lec01.image_code import render\nrender('둘 다', True)").run()
    assert not app.exception
    assert any("G[0, 2]" in v.value and "5.12" in v.value for v in app.markdown)
    app.segmented_control(key="image_code_mode").set_value("사선").run()
    assert not app.exception
    assert any("G[2, 2]" in v.value and "0.80" in v.value for v in app.markdown)
    assert any("0.25 × 0.20 + 0.00 = **0.05**" in v.value for v in app.markdown)
    app.toggle(key="image_code_all").set_value(True).run()
    assert not app.exception
    assert len(app.code) == 1
    assert app.code[0].value.strip() == code.source("둘 다", True, 2, 2).strip()
