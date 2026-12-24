"""The guide link must work both locally and behind the Cloud iframe prefix."""

import asyncio
from pathlib import Path
from urllib.parse import parse_qs, urljoin

import pytest
from starlette.requests import Request
from streamlit.web.server.app_discovery import discover_asgi_app

from lectures.lec01 import common as cm
from lectures.lec01.videos import GUIDE, PREVIEW, SERIES
from streamlit_app import guide_redirect


def test_guide_route_discovered_by_streamlit_cli():
    script = Path(__file__).resolve().parents[1] / "streamlit_app.py"
    assert discover_asgi_app(script).import_string == "streamlit_app:app"


def test_guide_redirect_preserves_host_prefix_and_query():
    path = "/lecture-01/subtitle"
    request = Request({"type": "http", "path": path, "headers": [], "query_string": b"embed=true&topic=08&t=42"})
    response = asyncio.run(guide_redirect(request))
    assert response.status_code == 307
    for prefix in ("", "/~/+"):
        assert (
            urljoin(prefix + path, response.headers["location"])
            == prefix + "/lecture-01-subtitle?embed=true&topic=08&t=42"
        )


@pytest.mark.parametrize("topic", [None, "intro", "03", "10", "13", "../guide"])
def test_video_and_timed_transcript_render(monkeypatch, topic):
    from streamlit.testing.v1 import AppTest

    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root)
    at = AppTest.from_file(str(root / "streamlit_app.py"), default_timeout=30).run()
    at.switch_page(GUIDE)
    if topic is not None:
        at.query_params["topic"] = topic
    at.run()
    episodes = {ep.topic: ep for ep in (PREVIEW, *SERIES)}
    current = episodes.get(topic, SERIES[0])
    assert not at.exception
    assert len(at.get("video")) == 1
    assert current.title in at.get("video")[0].proto.alt
    links = [item.proto for item in at.get("page_link")]
    back = next(link for link in links if link.page == "lecture-01")
    assert parse_qs(back.query_string).get(cm.KEY, [cm.OVERVIEW]) == [current.section]
    playlist = {link.query_string for link in links if link.page == "lecture-01-subtitle"}
    assert playlist == {f"topic={identifier}" for identifier in episodes}
    assert [link.query_string for link in links if link.disabled] == [f"topic={current.topic}"]
    downloads = {item.label: item.proto for item in at.get("download_button")}
    assert downloads["한국어 자막 받기"].url.endswith(".vtt")
    assert downloads["강의 노트 PDF"].url.endswith(".pdf")
    assert downloads["정답과 풀이 PDF"].url.endswith(".pdf")
    assert all(item.ignore_rerun for item in downloads.values())
    markup = "".join(item.proto.body for item in at.get("html"))
    subtitles = current.subtitles.read_text(encoding="utf-8")
    assert markup.count('class="sentence"') == subtitles.count(" --> ")
    assert markup.count("<h3><button") == subtitles.count("\nNOTE ")
    assert "__TRANSCRIPT__" not in markup


def test_subtitles_are_contiguous_and_cover_the_full_video():
    path = Path(__file__).resolve().parents[1] / "assets" / "lecture01" / "guide.ko.vtt"
    captions = path.read_text(encoding="utf-8")
    assert captions.startswith("WEBVTT\n\n")
    times = [line.split(" --> ") for line in captions.splitlines() if " --> " in line]
    assert times[0][0] == "00:00:00.000"
    assert times[-1][1] == "00:05:20.300"
    assert all(start < end for start, end in times)
    assert all(a[1] == b[0] for a, b in zip(times, times[1:]))


@pytest.mark.parametrize("episode", SERIES, ids=lambda ep: ep.topic)
def test_each_topic_has_a_video_and_ordered_chaptered_captions(episode):
    assert episode.video.stat().st_size > 0
    vtt = episode.subtitles.read_text(encoding="utf-8")
    assert vtt.startswith("WEBVTT\n\nNOTE ")
    times = [line.split(" --> ") for line in vtt.splitlines() if " --> " in line]
    assert times and all(start < end for start, end in times)
    assert all(first[1] <= second[0] for first, second in zip(times, times[1:]))
