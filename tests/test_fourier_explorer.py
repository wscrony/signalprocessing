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
    next(button for button in app.button if button.label == "영상 목록").click().run()
    app.selectbox(key="explorer_film").select(3).run()
    assert not app.exception
    assert len(app.get("video")) == 1
    assert len(app.get("download_button")) >= 2
    next(button for button in app.button if button.label == "표본 8개로 직접 계산하기").click().run()
    assert not app.exception
    assert '<body data-start="steps" ' in app.get("iframe")[0].proto.srcdoc


def test_all_explorer_episodes(monkeypatch):
    from lectures.fourier import episodes

    monkeypatch.chdir(ROOT)
    doc = (ROOT / "lectures/fourier/explorer.html").read_text(encoding="utf-8")
    assert len(episodes.FILES) == 21
    for name, (path, _) in episodes.FILES.items():
        assert path.stat().st_size > 100
        assert name in doc
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=60).run()
    app.switch_page("lectures/fourier/explorer.py").run()
    next(b for b in app.button if b.label == "영상 목록").click().run()
    for i in range(1, len(episodes.TITLES) + 1):
        app.selectbox(key="explorer_film").select(i).run()
        assert not app.exception
        assert len(app.get("video")) == 1
        assert len(app.get("download_button")) >= 2
        assert app.selectbox(key="explorer_film").value == i
        assert (episodes.MEDIA / (episodes.stem(i) + ".ko.vtt")).read_text().count("NOTE ") >= 6


def test_individual_chapter_downloads(monkeypatch):
    import json
    import re
    from html import unescape

    from lectures.fourier import episodes

    monkeypatch.chdir(ROOT)
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=60).run()
    app.switch_page("lectures/fourier/explorer.py").run()
    assert not app.exception
    doc = app.get("iframe")[0].proto.srcdoc
    media = json.loads(unescape(re.search(r'data-media="([^"]+)"', doc)[1]))
    assert set(media) == set(episodes.FILES)
    assert len(set(media.values())) == 21
    assert all(value.startswith("./mock/media/") for value in media.values())
    assert all(media[name].endswith(".mp4") for name in media if name.endswith(".mp4"))
