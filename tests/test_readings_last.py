"""Checks for the simulator readings used on Lecture 1 workbook pages 8–11."""

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from lectures.lec01.s7_math import _DRIVES, _exact_motion


def _simulator(module, name):
    script = f"from lectures.lec01.{module} import {name}\n{name}()"
    app = AppTest.from_string(script, default_timeout=20).run()
    assert not app.exception
    return app


def test_noiseless_radar_has_neighboring_lags():
    app = _simulator("s5_extraction", "_range_sim")
    assert not app.dataframe
    app.session_state["rd_plot__table"] = True
    app.slider(key="rd_sigma").set_value(0.0)
    app.slider(key="rd_range").set_value(45.0).run()
    assert not app.exception
    table = app.dataframe[0].value
    assert table["Lag ℓ"].tolist() == [598, 599, 600, 601, 602]
    assert table["Delay (µs)"].tolist() == [299.0, 299.5, 300.0, 300.5, 301.0]
    assert table.loc[table["Score c[ℓ]"].idxmax(), "Lag ℓ"] == 600
    assert any(m.label == "오차" and m.value == "0 m" for m in app.metric)


def test_model_settings_restore_same_measurements_for_both_fits():
    app = _simulator("s6_models", "_complexity")

    def readings():
        return next(m.value for m in app.markdown if "Degree p | Data RMSE" in m.value)

    original = readings()
    assert "| 5 | 0.126 | 0.097 |" in original
    assert "| 15 | 0.114 | 0.103 |" in original
    app.button(key="md_new").click().run()
    assert readings() != original
    app.slider(key="md_n").set_value(44)
    app.slider(key="md_sigma").set_value(0.30).run()
    app.button(key="md_reset").click().run()
    assert not app.exception
    assert app.slider(key="md_n").value == 30
    assert app.slider(key="md_sigma").value == pytest.approx(0.15)
    assert readings() == original
    assert not any(b.key == "md_reset" for b in app.button)


def test_vector_sliders_allow_workbook_coordinates():
    app = _simulator("s7_math", "_vector_demo")
    assert app.slider(key="vec_y1").max >= 6.0
    app.slider(key="vec_y1").set_value(6.0)
    app.slider(key="vec_y0").set_value(-2.0).run()
    assert not app.exception
    assert any(m.label == "θ" and m.value == "90.0°" for m in app.metric)


def test_exact_motion_includes_coasting_and_braking():
    t = np.array([0, 2, 4, 6, 8, 20, 24, 28, 30])
    velocity, distance = _exact_motion(t, _DRIVES["가속, 정속, 제동"])
    np.testing.assert_allclose(velocity, [0, 5, 10, 15, 20, 20, 10, 0, 0])
    np.testing.assert_allclose(distance, [0, 5, 20, 45, 80, 320, 380, 400, 400])


def test_distance_uses_left_endpoints_and_exact_reference():
    app = _simulator("s7_math", "_car_demo")
    app.session_state["car_plot__table"] = True
    app.select_slider(key="car_dt").set_value(2.0).run()
    assert not app.exception
    table = app.dataframe[0].value
    assert table["거리 (누적 합)"].tolist()[:5] == [0, 0, 10, 30, 60]
    for dt, expected in [(2.0, "20.0 m"), (5.0, "100.0 m"), (0.1, "1.0 m")]:
        app.select_slider(key="car_dt").set_value(dt).run()
        assert not app.exception
        assert any(m.label == "도중의 최대 오차" and m.value == expected for m in app.metric)


def test_uncertainty_slider_covers_all_candidate_counts():
    app = _simulator("s7_math", "_stats_demo")
    assert app.select_slider(key="st_n").value == 16
    for count in (8, 32, 64):
        app.select_slider(key="st_n").set_value(count).run()
        assert not app.exception
        assert any(m.label == "식이 말하는 값 σ/√N" and m.value == f"{10 / np.sqrt(count):.2f} m/s" for m in app.metric)
