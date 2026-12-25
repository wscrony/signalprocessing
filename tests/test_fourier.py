"""The Fourier simulator page, its narrated video page, and the links between them."""

import asyncio
from pathlib import Path
from urllib.parse import urljoin

from starlette.requests import Request
from streamlit.testing.v1 import AppTest

from lectures.fourier import __file__ as package
from sp.captions import seconds
from streamlit_app import FOURIER_GUIDE_PATH, FOURIER_PATH, fourier_redirect

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "assets" / "fourier"


def _page(monkeypatch, script: str) -> AppTest:
    monkeypatch.chdir(ROOT)
    at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=60).run()
    return at.switch_page(script).run()


def _links(at: AppTest) -> set[str]:
    return {link.proto.page for link in at.get("page_link")}


def test_simulator_page_embeds_the_whole_simulator(monkeypatch):
    at = _page(monkeypatch, "lectures/fourier/page.py")
    assert not at.exception
    frame = at.get("iframe")[0].proto
    source = (Path(package).parent / "simulator.html").read_text(encoding="utf-8")
    assert source.count("<section") == 14
    assert frame.srcdoc.count("<section") == 18
    for target in ("clock", "trace", "compare"):
        assert f'href="#{target}"' in frame.srcdoc and f'id="{target}"' in frame.srcdoc
    assert "__WIND_DATA__" not in frame.srcdoc
    assert "lecture-01-fourier" in _links(at)
    assert FOURIER_GUIDE_PATH in _links(at)


def test_video_page_has_video_and_every_caption(monkeypatch):
    at = _page(monkeypatch, "lectures/fourier/guide.py")
    assert not at.exception
    assert len(at.get("video")) == 1
    vtt = (MEDIA / "guide.ko.vtt").read_text(encoding="utf-8")
    markup = "".join(item.proto.body for item in at.get("html"))
    assert markup.count('class="sentence"') == vtt.count(" --> ")
    assert markup.count("<h3><button") == vtt.count("\nNOTE ")
    assert "__" not in markup.split("<script>")[0].split('class="guide-panel"')[1]
    assert FOURIER_PATH in _links(at)


def test_captions_run_without_gaps():
    vtt = (MEDIA / "guide.ko.vtt").read_text(encoding="utf-8")
    times = [[seconds(x) for x in line.split(" --> ")] for line in vtt.splitlines() if " --> " in line]
    assert times[0][0] == 0
    assert all(start < end for start, end in times)
    assert all(a[1] == b[0] for a, b in zip(times, times[1:]))


def test_home_links_to_simulator_and_video(monkeypatch):
    monkeypatch.chdir(ROOT)
    at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=60).run()
    assert {FOURIER_PATH, FOURIER_GUIDE_PATH} <= _links(at)


def test_subtitle_address_keeps_host_prefix_and_query():
    path = "/fourier/subtitle"
    request = Request({"type": "http", "path": path, "headers": [], "query_string": b"embed=true"})
    response = asyncio.run(fourier_redirect(request))
    for prefix in ("", "/~/+"):
        assert urljoin(prefix + path, response.headers["location"]) == f"{prefix}/{FOURIER_GUIDE_PATH}?embed=true"
