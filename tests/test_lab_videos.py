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
    stem = player.LESSONS / f"{number:02}"
    with stem.with_suffix(".mp4").open("rb") as clip:
        assert clip.read(8)[4:] == b"ftyp"
    source = (player.FILES / f"{number:02}.py.txt").read_text(encoding="utf-8")
    compile(source, key, "exec")
    vtt = stem.with_suffix(".ko.vtt").read_text(encoding="utf-8")
    assert vtt.startswith("WEBVTT") and "\nNOTE Python" in vtt
    times = [[seconds(t) for t in line.split(" --> ")] for line in vtt.splitlines() if " --> " in line]
    assert times and all(0 <= start < end for start, end in times)
    assert [line.split()[1] for line in vtt.splitlines() if line.startswith("NOTE ")] == [
        "Simulator",
        "예제에서",
        "Python",
        "강의",
        "그래프에서",
    ]
    assert times[0][0] == 0 and times[-1][1] > 240
    assert all(left[1] <= right[0] for left, right in zip(times, times[1:]))

    app = open_page(player.VIDEOS, key)
    assert len(app.get("video")) == 1
    assert lab.LABS[key] in app.get("video")[0].proto.alt
    links = [item.proto for item in app.get("page_link")]
    choices = [link for link in links if link.page == FOURIER_VIDEOS_PATH]
    assert any(link.query_string == f"lab={key}&mode=review" for link in choices)
    others = [link for link in choices if link.query_string.startswith("lab=") and "mode=" not in link.query_string]
    assert any(link.query_string == f"solve=p{number:02}" for link in choices)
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
    assert "빈칸마다 멈춤" in markup and "필기 시작" in markup
    prompts = [p for p in vtt.splitlines() if p.startswith(f"노트 {number:02} · 빈칸 ")]
    assert len(prompts) == (2, 3, 2, 2, 3, 4, 2, 3, 3, 4, 2, 2, 2, 2, 2, 3, 3, 2, 3)[number - 1]
    assert markup.count('data-write="true"') == len(prompts)
    for i, prompt in enumerate(prompts, 1):
        assert f"빈칸 {i}/{len(prompts)}" in prompt
    assert markup.count("<h3><button") == vtt.count("\nNOTE ")
    assert 'data-view="python"' in markup
    lines = [line for line in source.splitlines() if line.strip()]
    assert lines and markup.count('class="lab-statement"') == len(lines)
    assert markup.count('data-explain="true"') == len(lines)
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


@pytest.mark.parametrize("key", ["clock", "code", "image", "quiz"])
def test_review_keeps_short_walkthrough_and_returns_to_same_lab(monkeypatch, key):
    monkeypatch.chdir(ROOT)
    app = open_page(player.VIDEOS, key)
    video = app.get("video")[0].proto.url
    app.query_params["mode"] = "review"
    app.run()
    assert not app.exception and app.get("video")[0].proto.url != video
    html = "".join(row.proto.body for row in app.get("html"))
    assert "짧은 복습" in html and "빈칸마다 멈춤" not in html
    assert any(
        link.proto.query_string == f"lab={key}" and link.proto.label == "상세 강의로" for link in app.get("page_link")
    )
    app.query_params.pop("mode")
    app.run()
    assert app.get("video")[0].proto.url == video


@pytest.mark.parametrize("number", range(1, 30))
def test_hand_calculation_page(monkeypatch, number):
    from lectures.fourier.problems import EXERCISES

    monkeypatch.chdir(ROOT)
    key = list(EXERCISES)[number - 1]
    ex = EXERCISES[key]
    stem = player.FILES / "solutions" / key
    with stem.with_suffix(".mp4").open("rb") as clip:
        assert clip.read(8)[4:] == b"ftyp"
    vtt = stem.with_suffix(".ko.vtt").read_text(encoding="utf-8")
    assert vtt.count("\nNOTE ") == 5
    times = [[seconds(t) for t in line.split(" --> ")] for line in vtt.splitlines() if " --> " in line]
    assert len(times) == 13 and times[0][0] == 0
    assert all(start < end for start, end in times)
    assert all(a[1] == b[0] for a, b in zip(times, times[1:]))
    assert times[5][1] - times[5][0] == pytest.approx(8)
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=30).run()
    app.switch_page(player.VIDEOS)
    app.query_params["solve"] = key
    app.run()
    assert not app.exception
    assert len(app.get("video")) == 1
    assert ex.problem.title in app.get("video")[0].proto.alt
    assert ex.problem.prompt in [el.value for el in app.text]
    markup = "".join(el.proto.body for el in app.get("html"))
    assert f"노트 {ex.page}쪽" in markup
    assert markup.count('data-write="true"') == 1
    assert "손계산 전 멈춤" in markup and "먼저 풀기" in markup
    assert "빈칸마다 멈춤" not in markup and 'data-view="python">' not in markup
    links = [el.proto for el in app.get("page_link")]
    solutions = [l for l in links if l.page == FOURIER_VIDEOS_PATH and l.query_string.startswith("solve=")]
    assert {l.query_string for l in solutions} == {f"solve={k}" for k in EXERCISES}
    assert [l.query_string for l in solutions if l.disabled] == [f"solve={key}"]
    assert any(l.label == "이전" for l in solutions) == (number > 1)
    assert any(l.label == "다음" for l in solutions) == (number < 29)
    assert any(l.query_string == f"lab={list(lab.LABS)[ex.topic - 1]}" for l in links)
    assert {btn.proto.label for btn in app.get("download_button")} == {
        "한국어 자막 받기",
        "강의 노트 PDF",
        "정답과 풀이 PDF",
    }
