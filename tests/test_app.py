"""Smoke tests: every page and every section tab renders without an exception."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from lectures.lec01 import common as cm
from lectures.lec01.videos import SERIES
from sp import theme

# section label -> a phrase that only that section's body contains
SECTIONS = {
    cm.OVERVIEW: "공부하는 순서",
    cm.SIGNAL: "Signal은 함수입니다",
    cm.PROCESSING: "누가 계산하는가",
    cm.NOISE: "들쭉날쭉한 ECG",
    cm.DISTORTION: "echo를 식으로 지우기",
    cm.EXTRACTION: "항공기는 어디에 있고",
    cm.MODEL: "세 문제에 숨어 있던 model",
    cm.MATH: "세 가지 수학과 그 쓰임",
    cm.SUMMARY: "핵심 식 한눈에 보기",
    cm.QUIZ: "16문제 중",
}


ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def _run_from_repo_root(monkeypatch):
    monkeypatch.chdir(ROOT)  # the app refers to assets and pages relative to the repository root


def _app() -> AppTest:
    return AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=120)


def test_home_renders():
    at = _app().run()
    assert not at.exception
    assert any("강의 목록" in m.value for m in at.markdown)


def test_river_readings_match_the_workbook_without_hover():
    at = _app().run()
    at.session_state[cm.KEY] = cm.SIGNAL
    at.switch_page("lectures/lec01/page.py").run()

    def check(n, clock, value):
        assert not at.exception
        assert at.number_input(key="river_index").value == n
        panel = next(item.proto.body for item in at.get("html") if 'class="river-reading"' in item.proto.body)
        assert clock in panel
        assert f"x[{n}] = {value} °C" in panel

    check(120, "Day 2 · 06:00", "13.49")
    at.button(key="river_A").click().run()
    check(60, "Day 1 · 15:00", "17.71")
    at.number_input(key="river_index").set_value(0).run()
    check(0, "Day 1 · 00:00", "13.24")
    at.button(key="river_B").click().run()
    check(120, "Day 2 · 06:00", "13.49")


@pytest.mark.parametrize("label", SECTIONS)
def test_lecture1_section_renders(label):
    at = _app().run()
    at.session_state[cm.KEY] = label
    at.switch_page("lectures/lec01/page.py").run()
    assert not at.exception, [e.value for e in at.exception]
    episode = SERIES[list(SECTIONS).index(label)]
    assert episode.section == label
    video_links = [link.proto.query_string for link in at.get("page_link") if link.proto.page == "lecture-01-subtitle"]
    assert video_links[0] == f"topic={episode.topic}"
    if label == cm.OVERVIEW:
        assert "topic=intro" in video_links
    if label == cm.QUIZ:
        assert "topic=11" in video_links
    downloads = [item.proto for item in at.get("download_button")]
    assert [item.label for item in downloads] == ["강의 노트 PDF", "정답과 풀이 PDF"]
    assert all(item.url.endswith(".pdf") and item.ignore_rerun for item in downloads)
    text = "\n".join(m.value for m in at.markdown)
    assert SECTIONS[label] in text
    # only the open tab is rendered: no other section's body is present
    others = [phrase for other, phrase in SECTIONS.items() if other != label]
    assert not any(phrase in text for phrase in others)


def test_colour_placeholders_match_streamlit():
    """theme.py relies on Streamlit's Plotly placeholder colours; fail loudly if they change."""
    from streamlit.elements.lib import streamlit_plotly_theme as spt

    assert theme.SIG == spt.CATEGORY_0 and theme.OUT == spt.CATEGORY_1 and theme.AUX == spt.CATEGORY_2
    assert theme.RAW == spt.CATEGORY_8 and theme.REF == spt.CATEGORY_9
    assert theme.SURFACE == spt.BG_COLOR
    assert [c for _, c in theme.SEQUENTIAL] == [getattr(spt, f"SEQUENTIAL_{i}") for i in range(10)]
