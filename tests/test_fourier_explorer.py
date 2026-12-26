"""The additional Fourier page must coexist with the simulator and Python lab."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def test_explorer_is_linked_and_embedded(monkeypatch):
    monkeypatch.chdir(ROOT)
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=60).run()
    assert not app.exception
    assert "fourier-explorer" in {link.proto.page for link in app.get("page_link")}
    app.switch_page("lectures/fourier/explorer.py").run()
    assert not app.exception
    assert {"fourier", "lecture-01-fourier"} <= {link.proto.page for link in app.get("page_link")}
    doc = app.get("iframe")[0].proto.srcdoc
    assert "푸리에 변환 실험실" in doc
    assert "<script src=" not in doc
    for lab in ("mixLab", "rotationLab", "windLab", "steppingLab", "pairLab", "windowLab", "filterLab", "drawingLab"):
        assert f"function {lab}(" in doc



def test_explorer_video_and_stepper(monkeypatch):
    monkeypatch.chdir(ROOT)
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=60).run()
    app.switch_page("lectures/fourier/explorer.py").run()
    next(button for button in app.button if button.label == "입문 영상").click().run()
    assert not app.exception
    assert len(app.get("video")) == 1
    assert len(app.get("download_button")) >= 2
    next(button for button in app.button if button.label == "표본 8개로 직접 계산하기").click().run()
    assert not app.exception
    assert '<body data-start="steps">' in app.get("iframe")[0].proto.srcdoc
