"""The Fourier Lab routes, linked downloads, subtitles and line-by-line seek targets."""

from html import escape
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from lectures.fourier import player
from lectures.lec01 import fourier_lab as lab
from sp.captions import seconds
from streamlit_app import FOURIER_VIDEOS_PATH

ROOT = Path(__file__).resolve().parents[1]


def open_page(script: str, key: str | None = None) -> AppTest:
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=30).run()
    app.switch_page(script)
    if key:
        app.query_params["lab"] = key
    app.run()
    assert not app.exception, [e.value for e in app.exception]
    return app


@pytest.mark.parametrize("key", list(lab.LABS))
def test_each_video_matches_its_lab_and_workbook(monkeypatch, key):
    monkeypatch.chdir(ROOT)
    number = list(lab.LABS).index(key) + 1
    stem = player.FILES / f"{number:02}"
    with stem.with_suffix(".mp4").open("rb") as clip:
        assert clip.read(8)[4:] == b"ftyp"
    source = stem.with_suffix(".py.txt").read_text(encoding="utf-8")
    compile(source, key, "exec")
    vtt = stem.with_suffix(".ko.vtt").read_text(encoding="utf-8")
    assert vtt.startswith("WEBVTT") and "\nNOTE Python" in vtt
    times = [[seconds(t) for t in line.split(" --> ")] for line in vtt.splitlines() if " --> " in line]
    assert times and all(0 <= start < end for start, end in times)
    assert all(left[1] <= right[0] for left, right in zip(times, times[1:]))

    app = open_page(player.VIDEOS, key)
    assert len(app.get("video")) == 1
    assert lab.LABS[key] in app.get("video")[0].proto.alt
    links = [item.proto for item in app.get("page_link")]
    others = [link for link in links if link.page == FOURIER_VIDEOS_PATH]
    assert {link.query_string for link in others} == {f"lab={name}" for name in lab.LABS}
    assert [link.query_string for link in others if link.disabled] == [f"lab={key}"]
    assert any(link.page == "lecture-01-fourier" and link.query_string == f"lab={key}" for link in links)
    assert any(link.label == "이전" for link in others) == (number > 1)
    assert any(link.label == "다음" for link in others) == (number < len(lab.LABS))
    assert any(f"필기 {number}쪽" in item.value for item in app.caption)

    downloads = {item.proto.label: item.proto for item in app.get("download_button")}
    assert downloads["한국어 자막 받기"].url.endswith(".vtt")
    assert downloads["강의 노트 PDF"].url.endswith(".pdf")
    assert downloads["정답과 풀이 PDF"].url.endswith(".pdf")
    assert downloads["영상 예제 .py"].url.endswith(".py")
    assert all(btn.ignore_rerun for btn in downloads.values())

    markup = "".join(item.proto.body for item in app.get("html"))
    assert markup.count('class="sentence"') == len(times)
    assert markup.count("<h3><button") == vtt.count("\nNOTE ")
    assert 'data-view="python"' in markup
    lines = [line for line in source.splitlines() if line.strip()]
    assert lines and markup.count('class="lab-statement"') == len(lines)
    for i, line in enumerate(lines, 1):
        assert f'data-line="{i}">{escape(line)}</code>' in markup


@pytest.mark.parametrize("key", ["clock", "code", "image", "quiz"])
def test_practice_opens_same_video(monkeypatch, key):
    monkeypatch.chdir(ROOT)
    app = open_page(lab.PAGE, key)
    links = [item.proto for item in app.get("page_link")]
    assert any(link.page == FOURIER_VIDEOS_PATH and link.query_string == f"lab={key}" for link in links)
    labels = {btn.proto.label for btn in app.get("download_button")}
    assert {"강의 노트 PDF", "정답과 풀이 PDF", "영상 예제 .py"} <= labels


def test_intro_and_simulator_keep_their_original_content_and_link_to_videos(monkeypatch):
    monkeypatch.chdir(ROOT)
    for script in ("lectures/fourier/page.py", "lectures/fourier/guide.py"):
        app = open_page(script)
        assert any(btn.proto.page == FOURIER_VIDEOS_PATH for btn in app.get("page_link"))


@pytest.mark.parametrize("key", [None, "../invalid"])
def test_video_falls_back_to_first_topic(monkeypatch, key):
    monkeypatch.chdir(ROOT)
    app = open_page(player.VIDEOS, key)
    assert lab.LABS["clock"] in app.get("video")[0].proto.alt


def test_no_mismatched_code_when_source_and_subtitles_disagree():
    vtt = "WEBVTT\n\nNOTE Python\n\n00:00:00.000 --> 00:00:01.000\n시작합니다."
    cue = '<button class="sentence" data-time="0.0"><time>00:00</time>시작합니다.</button>'
    assert player.code_transcript(vtt, cue, "a = 1\nprint(a)") == cue
    assert "a &lt; b" in player.code_transcript(vtt, cue, "print(a < b)")
