"""Keep the displayed Winding trace, downloads and Streamlit routes in sync."""

import json
import re
from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from lectures.lec01 import fourier_lab as lab

ROOT = Path(__file__).resolve().parents[1]


def test_trace_matches_download_and_notebook_conventions():
    match = re.search(r"const \{ source, traces \} = (.*);", lab.document("code"))
    payload = json.loads(match[1])
    assert "\n".join(payload["source"]) in (lab.HERE / "wind.py").read_text()
    # The UI highlights lines 4–12 for each sample.
    lines = payload["source"]
    assert len(lines) == 13 and "for k" in lines[3] and "points.append" in lines[11]
    assert [s.strip().split()[0] for s in lines[4:11]] == ["t", "r", "a", "x", "y", "sx", "sy"]
    np.testing.assert_allclose(payload["traces"]["3"][0][1][:5], [1 / 12, 1, np.pi / 2, 0, -1], atol=1e-12)
    for f, (points, mx, my) in payload["traces"].items():
        t = np.arange(12) / 12
        z = np.tile([2, 1, 0, 1], 3) * np.exp(-2j * np.pi * float(f) * t)
        np.testing.assert_allclose(np.array(points)[:, 3:5], np.c_[z.real, z.imag], atol=1e-12)
        np.testing.assert_allclose(np.array(points)[:, 5:7], np.c_[z.real, z.imag].cumsum(0), atol=1e-12)
        np.testing.assert_allclose(mx + 1j * my, z.mean(), atol=1e-12)


def test_examples_follow_sliders():
    for name in lab.LABS:
        if name == "image":
            continue
        body = lab.document(name)
        assert "__WIND_DATA__" not in body and "__TEMPLATE__" not in body
        assert "<script src=" not in body
        if name in ("quiz", "code", "dft", "compare"):
            continue
        template = (lab.HERE / (name + ".py.txt")).read_text()
        for key in re.findall(r"__(\w+)__", template):
            assert f'id="{key}"' in body or f"{key}:" in body
        assert "Python · 지금 설정으로 계산하기" in body


@pytest.mark.parametrize("key", ["image", "code", "dft", "clock", "unknown"])
def test_lab_route(key):
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=20).run()
    app.switch_page(lab.PAGE)
    app.query_params["lab"] = key
    app.run()
    assert not app.exception, [e.value for e in app.exception]
    downloads = [item.proto.label for item in app.get("download_button")]
    assert "실습 Notebook" in downloads
    if key == "image":
        assert "지금 설정으로 Python 코드 받기" in downloads
        assert any("64 / 64" in item.value for item in app.caption)
    else:
        assert len(app.get("iframe")) == 1
        assert ("wind.py" in downloads) == (key in ("code", "unknown"))
