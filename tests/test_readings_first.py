"""Workbook inputs and reveal controls for the first ECG experiments."""

import json

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from lectures.lec01 import common as cm
from lectures.lec01.s0_overview import _ecg_data
from sp import dsp


def test_overview_candidates_and_origin_match_first_beat():
    data = json.loads(_ecg_data())
    t, clean, measured, _ = cm.ecg_case(0.12, seed=0)
    assert [row["n"] for row in data["readings"]] == [160, 161, 162, 163, 164]
    for row in data["readings"]:
        i = row["n"]
        assert row["time"] == f"{t[i]:.4f}"
        assert row["measured"] == f"{measured[i]:.3f}"
        assert row["clean"] == f"{clean[i]:.3f}"
    a = next(r for r in data["readings"] if r["time"] == "0.4500")
    assert float(a["measured"]) - float(a["clean"]) == pytest.approx(-0.064)
    # The left edge reflects the first few samples without shifting t = 0.
    for m in (1, 7, 41):
        samples = np.pad(data["samples"], (m // 2, 0), mode="reflect")
        trace = np.convolve(samples, np.ones(m) / m, mode="valid")[: data["count"]]
        np.testing.assert_allclose(trace, dsp.moving_average(measured, m)[: data["count"]], atol=1e-6)


def test_noise_readings_reveal_and_reset():
    app = AppTest.from_string("from lectures.lec01.s3_noise import _denoise\n_denoise()", default_timeout=20).run()
    assert not app.exception

    def table(header):
        return next(m.value for m in app.markdown if m.value.startswith(header))

    def retention():
        return next(m.value for m in app.metric if m.label == "Peak Retention")

    samples = table("| n |")
    assert "| 158 | 0.323 |" in samples and "| 166 | 0.452 |" in samples
    values = [float(row.split("|")[2]) for row in samples.splitlines()[3:-1]]
    assert len(values) == 7
    assert round(np.mean(values), 3) == 0.814
    heights = table("| M |")
    assert all(row in heights for row in ("| 1 | 6.963 |", "| 7 | 40.748 |", "| 9 | 47.109 |", "| 41 | 36.996 |"))
    assert retention() == "? %"
    app.checkbox(key="nz_reveal").check().run()
    assert retention() == "84%"
    app.slider(key="nz_m").set_value(41).run()
    assert retention() == "13%"
    app.slider(key="nz_sigma").set_value(0.30)
    app.toggle(key="nz_true").set_value(False)
    app.button(key="nz_new").click().run()
    assert table("| n |") != samples
    assert table("| M |") == heights
    app.button(key="nz_reset").click().run()
    assert not app.exception
    assert app.slider(key="nz_m").value == 7
    assert app.slider(key="nz_sigma").value == pytest.approx(0.12)
    assert app.toggle(key="nz_true").value
    assert retention() == "? %"
    assert table("| n |") == samples
