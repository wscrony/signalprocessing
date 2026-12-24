"""Regression checks for the interactive first lecture."""

import json
from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from lectures.lec01 import common as cm
from lectures.lec01.s0_overview import _ecg_data
from sp import dsp

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def lesson(monkeypatch):
    monkeypatch.chdir(ROOT)
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=30).run()
    return app.switch_page("lectures/lec01/page.py").run()


def test_overview_card_navigation_and_back(lesson):
    lesson.button(key="ov_go_noise").click().run()
    assert not lesson.exception
    assert lesson.query_params[cm.KEY] == cm.NOISE
    assert lesson.slider(key="nz_m").value == 7
    lesson.button(key="lec01_prev_3").click().run()
    assert lesson.query_params[cm.KEY] == cm.PROCESSING
    lesson.button(key="l1-nav-0").click().run()
    assert cm.KEY not in lesson.query_params
    assert not lesson.exception


def test_zero_vector_has_no_angle(lesson):
    lesson.button(key="l1-nav-7").click().run()
    lesson.slider(key="vec_x0").set_value(0.0)
    lesson.slider(key="vec_x1").set_value(0.0)
    lesson.run()
    assert not lesson.exception
    assert any("각도는 정의되지 않습니다" in c.value for c in lesson.caption)
    assert not any(m.label == "θ" for m in lesson.metric)


def test_overview_trace_and_snr_match_noise_simulator():
    data = json.loads(_ecg_data())
    start, count = data["start"], data["count"]
    _, clean, x, _ = cm.ecg_case(0.12, 0)
    sl = slice(cm.ECG_MARGIN, -cm.ECG_MARGIN)
    assert count - 1 == 4 * cm.ECG_FS
    for m, score in zip(cm.MA_SIZES, data["scores"], strict=True):
        expected = dsp.moving_average(x, m)
        assert score == pytest.approx(dsp.snr_db(clean[sl], expected[sl]), abs=0.005)
        lo = start - m // 2
        values = data["samples"][lo : lo + count + m - 1]
        trace = np.convolve(values, np.ones(m) / m, mode="valid")
        np.testing.assert_allclose(trace, expected[start : start + count], atol=1e-6)
