"""One active topic video and a synchronized, navigable transcript."""

from html import escape
from pathlib import Path
from urllib.parse import quote

import streamlit as st

from lectures.lec01 import common as cm
from lectures.lec01.videos import GUIDE, PREVIEW, SERIES, Episode
from sp import course
from sp.handouts import lecture_downloads

HERE = Path(__file__).parent


def seconds(stamp: str) -> float:
    h, m, s = stamp.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def transcript(vtt: str) -> tuple[str, str]:
    """Use the last cue's end time so only the chosen MP4 has to be loaded."""
    parts = []
    chapter = ""
    end = 0
    for block in vtt.strip().split("\n\n")[1:]:
        header, _, body = block.partition("\n")
        if header.startswith("NOTE "):
            chapter = escape(header[5:])
            continue
        start, _, finish = header.partition(" --> ")
        at = seconds(start)
        end = round(seconds(finish))
        clock = start[3:8]
        if chapter:
            parts.append(f'<h3><button data-time="{at}"><time>{clock}</time>{chapter}</button></h3>')
            chapter = ""
        sentence = escape(" ".join(body.splitlines()))
        parts.append(f'<button class="sentence" data-time="{at}"><time>{clock}</time><span>{sentence}</span></button>')
    return "\n".join(parts), f"{end // 60}:{end % 60:02d}"


def episode_link(ep: Episode, label: str, icon: str, *, forward: bool = False) -> None:
    st.page_link(
        GUIDE,
        label=label,
        query_params={"topic": ep.topic},
        icon=f":material/{icon}:",
        icon_position="right" if forward else "left",
        help=ep.title,
    )


def navigation(episodes: list[Episode], current: Episode) -> None:
    index = episodes.index(current)
    with st.container(key="guide-nav", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        st.page_link(
            "lectures/lec01/page.py",
            label="1강 본문",
            icon=":material/arrow_back:",
            query_params={cm.KEY: current.section} if current.section != cm.OVERVIEW else None,
        )
        with st.container(
            key="guide-switch", horizontal=True, width="content", vertical_alignment="center", gap="xsmall"
        ):
            if index:
                episode_link(episodes[index - 1], "이전", "chevron_left")
            with (
                st.popover(
                    f"영상 목록 · {len(episodes) - 1}편", icon=":material/playlist_play:", key=f"videos-{current.topic}"
                ),
                st.container(key="guide-playlist"),
            ):
                for ep in episodes:
                    if ep.topic in ("01", "10"):
                        st.caption("개념과 실험" if ep.topic == "01" else "문제 풀이")
                    label = ep.title if ep is PREVIEW else f"{ep.topic}　{ep.title}"
                    st.page_link(
                        GUIDE,
                        label=label,
                        icon=":material/volume_up:" if current == ep else ":material/play_circle:",
                        disabled=ep == current,
                        query_params={"topic": ep.topic},
                        width="stretch",
                    )
            if index + 1 < len(episodes):
                episode_link(episodes[index + 1], "다음", "chevron_right", forward=True)


episodes = [PREVIEW, *SERIES]
requested = st.query_params.get("topic", SERIES[0].topic)
current = next((ep for ep in episodes if ep.topic == requested), SERIES[0])
st.html(HERE / "guide.css")
navigation(episodes, current)
if not current.video.is_file() or not current.subtitles.is_file():
    st.warning("영상과 자막을 불러오지 못했습니다. 영상 목록에서 다른 강의를 선택해 주세요.")
    st.stop()
vtt = current.subtitles.read_text(encoding="utf-8")
sentences, duration = transcript(vtt)
number = "" if current is PREVIEW else f"<span>{current.topic}</span>"
meta = " &nbsp;·&nbsp; ".join(filter(None, (current.reading, duration, "한국어 AI 해설과 자막")))
st.html(f'<div class="guide-title"><h1>{number}{escape(current.title)}</h1><p>{meta}</p></div>')

# Scope the enhanced controls and transcript to the active video.
with st.container(key=f"walkthrough-{current.topic}"):
    player, panel = st.columns([2.1, 1], gap="medium")
    with player:
        st.video(current.video, alt=f"1강 {current.title} 영상 해설")
        st.html(
            '<div class="guide-tools"><button data-rewind>↶ 5초 전</button>'
            "<button data-repeat>이 문장 다시 듣기</button>"
            '<label>재생 속도 <select aria-label="재생 속도">'
            '<option value="0.75">0.75×</option><option value="1" selected>1×</option>'
            '<option value="1.25">1.25×</option><option value="1.5">1.5×</option>'
            "</select></label></div>"
        )
        lecture_downloads(course.lecture(1))
    with panel:
        html = (HERE / "guide.html").read_text(encoding="utf-8")
        poster = quote((HERE / "guide-art.svg").read_text(encoding="utf-8")) + "#" + current.art
        st.html(
            html.replace("__ART__", poster)
            .replace("__COVER__", escape(current.cover).replace("\n", "<br>"))
            .replace("__NUMBER__", "PREVIEW" if current is PREVIEW else current.topic)
            .replace("__TRANSCRIPT__", sentences),
            unsafe_allow_javascript=True,
        )
        st.download_button(
            "한국어 자막 받기",
            vtt.encode(),
            file_name="lecture-01.ko.vtt" if current is PREVIEW else f"lecture-01-{current.topic}.ko.vtt",
            mime="text/vtt",
            icon=":material/download:",
            on_click="ignore",
            width="stretch",
        )
