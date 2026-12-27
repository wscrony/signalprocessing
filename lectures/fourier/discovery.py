"""A complete, chapter-synchronized Fourier lesson with private browser notes."""

import json
from base64 import b64encode
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import streamlit as st

from sp.captions import transcript

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / "lec01"
ASSETS = HERE.parents[1] / "assets" / "fourier" / "discovery"
TITLE = "푸리에 변환을 처음부터 발견하기"
VIDEO = "Fourier_Discovery_KO.mp4"
VTT = "Fourier_Discovery_KO.ko.vtt"
TIMELINE = json.loads((ASSETS / "timeline.json").read_text(encoding="utf-8"))
DIGEST = TIMELINE["digest"]


@st.cache_resource(show_spinner=False)
def recording(digest: str) -> bytes:
    """Join the numbered repository parts once. The player receives a single seekable MP4."""
    parts = [ASSETS / "media" / f"{VIDEO}.{i:03d}" for i in range(1, TIMELINE["parts"] + 1)]
    data = b"".join(part.read_bytes() for part in parts)
    if sha256(data).hexdigest() != digest:
        raise ValueError("영상 파일의 체크섬이 일치하지 않습니다.")
    return data


def player_html(sentences: str, cover: str) -> str:
    template = (SHARED / "guide.html").read_text(encoding="utf-8")
    return (
        template.replace("1강 영상", f"{TITLE} 영상")
        .replace("SIGNAL PROCESSING &nbsp; / &nbsp; __NUMBER__", "푸리에 변환")
        .replace("__NUMBER__", "discovery")
        .replace("image/svg+xml,__ART__", f"image/png;base64,{cover}")
        .replace("__COVER__", TITLE)
        .replace("__TRANSCRIPT__", sentences)
        .replace('aria-pressed="true" data-view="study"', 'aria-pressed="false" data-view="study"')
        .replace('aria-pressed="false" data-view="chapters"', 'aria-pressed="true" data-view="chapters"')
        .replace('class="guide-list study"', 'class="guide-list chapters"')
    )


def study_materials() -> tuple[str, str, int, int]:
    # Scene ids and workbook references stay stable when a new study page is inserted.
    scenes = json.loads((ASSETS / "chapters.json").read_text(encoding="utf-8"))
    steps = json.loads((ASSETS / "assumptions.json").read_text(encoding="utf-8"))
    pages = []
    sequence = []
    with ZipFile(ASSETS / "synced.zip") as slides, ZipFile(ASSETS / "assumptions.zip") as extras:
        for scene, chapter in enumerate(scenes, 1):
            for step, item in enumerate(steps, 1):
                if item["scene"] == scene:
                    sequence.append(dict(item, step=step, links=[]))
                    pages.append(extras.read(f"{step:02}.png"))
            sequence.append(dict(chapter, scene=scene))
            pages.append(slides.read(f"{scene:02}.png"))
    for ch, timing in zip(sequence, TIMELINE["pages"], strict=True):
        if (ch["scene"], ch.get("step")) != (timing["scene"], timing.get("step")):
            raise ValueError("영상과 슬라이드 연결을 확인해 주세요.")
        ch.update(timing)
    with ZipFile(ASSETS / "worked.zip") as examples:
        worked = [
            {"key": key, "title": title, "image": b64encode(examples.read(key + ".png")).decode()}
            for key, title in json.loads(examples.read("titles.json")).items()
        ]
    chapters = json.dumps(sequence, ensure_ascii=False).replace("<", r"\u003c")
    html = (HERE / "discovery.html").read_text(encoding="utf-8")
    html = html.replace("__SAMPLING__", (HERE / "sampling.html").read_text(encoding="utf-8"))
    html = html.replace("__LAB_SCRIPT__", (HERE / "sampling.js").read_text(encoding="utf-8"))
    images = "".join(f'<span data-extra="{item.pop("image")}"></span>' for item in worked)
    html = html.replace("__WORKED__", json.dumps(worked, ensure_ascii=False).replace("<", r"\u003c"))
    html = html.replace("__SENSOR__", (HERE / "sensor.html").read_text())
    html = html.replace("__SENSOR_JS__", (HERE / "sensor.js").read_text())
    items = "".join(f'<span data-png="{b64encode(data).decode()}"></span>' for data in pages)
    html = html.replace("__STEP_COUNT__", str(len(steps))).replace("__COUNT__", str(len(pages)))
    return (
        b64encode(pages[0]).decode(),
        html.replace("__CHAPTERS__", chapters).replace("__PAGES__", items + images),
        len(scenes),
        len(steps),
    )


st.html(SHARED / "guide.css")
st.html(HERE / "discovery.css")
with st.container(key="guide-nav", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
    st.page_link("lectures/home.py", label="홈", icon=":material/home:")
    st.page_link("lectures/fourier/page.py", label="시뮬레이터", icon=":material/graphic_eq:")
    st.page_link("lectures/fourier/explorer.py", label="실험실", icon=":material/waves:")
    st.page_link("lectures/fourier/guide.py", label="원에 감아 보기", icon=":material/play_circle:")

vtt = (ASSETS / VTT).read_text(encoding="utf-8")
sentences, duration = transcript(vtt)
cover, notebook, scene_count, step_count = study_materials()
film = recording(DIGEST)
st.html(
    f'<div class="guide-title"><h1>{TITLE}</h1>'
    f"<p>{duration} &nbsp;·&nbsp; 한국어 AI 해설과 자막 &nbsp;·&nbsp; 영상과 필기노트 {scene_count + step_count}개 장면</p></div>"
)
with st.container(key="walkthrough-discovery"):
    st.html(
        '<div class="fd-intro"><div><strong data-fd-topic>강의의 출발점</strong>'
        "<span data-fd-summary>한 줄의 센서 기록에서 어떤 진동이 얼마나 섞였는지 찾고, 다시 더해 원래 파형과 비교합니다.</span></div>"
        '<button type="button" data-fd-sensor>봉우리 5개 실험</button>'
        '<button type="button" data-fd-area>21쪽 측정 실험</button>'
        '<button type="button" data-fd-open>전체 흐름 한눈에 보기</button></div>'
    )
    screen, transcript_panel = st.columns([2.1, 1], gap="medium")
    with screen:
        # The movie already includes Korean captions. Keep the VTT in the companion panel.
        st.video(film, alt=f"{TITLE} 강의 영상")
        st.html(
            '<div class="guide-tools"><button data-rewind>↶ 5초 전</button>'
            "<button data-repeat>문장 다시 듣기</button>"
            "<button data-to-note>멈추고 필기</button>"
            '<label>재생 속도 <select aria-label="재생 속도">'
            '<option value="0.75">0.75×</option><option value="1" selected>1×</option>'
            '<option value="1.25">1.25×</option><option value="1.5">1.5×</option>'
            '<option value="2">2×</option></select></label></div>'
        )
    with transcript_panel:
        st.html(player_html(sentences, cover), unsafe_allow_javascript=True)

with st.container(key="discovery-files", horizontal=True, gap="small"):
    for label, name, mime in [
        ("손계산 포함 106장", "Fourier_Guided_KO.pdf", "application/pdf"),
        ("필기노트·풀이 100쪽", "Fourier_Workbook_KO.pdf", "application/pdf"),
        (f"슬라이드 {scene_count + step_count}장", "Fourier_Slides_KO.pdf", "application/pdf"),
        ("강의 영상 MP4", VIDEO, "video/mp4"),
        ("한국어 자막 VTT", VTT, "text/vtt"),
    ]:
        st.download_button(
            label,
            film if name == VIDEO else (ASSETS / name).read_bytes(),
            file_name=name,
            mime=mime,
            icon=":material/download:",
            on_click="ignore",
            type="primary" if name == "Fourier_Workbook_KO.pdf" else "secondary",
        )
st.html(notebook, unsafe_allow_javascript=True)
