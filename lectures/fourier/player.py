"""Shared playback, transcripts and downloads for the Fourier introduction and labs."""

import re
from html import escape
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import quote

import streamlit as st

from lectures.fourier import episodes
from lectures.lec01 import fourier_lab as lab
from sp.captions import seconds, transcript

if TYPE_CHECKING:
    from .problems import Exercise

HERE = Path(__file__).parent
SHARED = HERE.parent / "lec01"
MEDIA = HERE.parents[1] / "assets" / "fourier"
FILES = MEDIA / "lab"
LESSONS = FILES / "lessons"
VIDEOS = "lectures/fourier/videos.py"
GROUPS = {0: "시계에서 코드로", 4: "회전에서 수식으로", 9: "시간과 크기", 14: "계산과 응용"}


def video_link(topic: str = "clock", *, label: str) -> None:
    st.page_link(VIDEOS, label=label, icon=":material/playlist_play:", query_params={"lab": topic})


def problem_link(code: str, label: str, icon: str = "edit_note") -> None:
    st.page_link(VIDEOS, label=label, query_params={"solve": code}, icon=f":material/{icon}:")


def materials(number: int) -> None:
    """Match the shared workbook and solution sheet to the currently selected topic."""
    exercise_page = 20 + (number - 1) // 3
    extra = "　Quiz 27–28쪽" if number == len(lab.LABS) else ""
    st.caption(f"필기 {number}쪽　연습문제 {number}번은 {exercise_page}쪽{extra}")
    with st.container(horizontal=True, vertical_alignment="center", gap="small"):
        problem_link(f"p{number:02}", f"연습문제 {number:02} 풀이 영상")
        if number == 18:
            problem_link("p20", "종합 20 풀이")
        if number == 9:
            problem_link("p21", "종합 21 풀이")
        problem_link("q01", "Quiz 풀이 8편", icon="quiz")
    downloads(number)


def downloads(number: int | None = None) -> None:
    files = [
        ("notes.pdf", "강의 노트 PDF", "application/pdf"),
        ("solutions.pdf", "정답과 풀이 PDF", "application/pdf"),
    ]
    if number is not None:
        files.append((f"{number:02}.py.txt", "영상 예제 .py", "text/x-python"))
    with st.container(horizontal=True, gap="xsmall", key="lecture-downloads"):
        for name, label, mime in files:
            path = FILES / name
            if path.is_file():
                st.download_button(
                    label,
                    path.read_bytes(),
                    file_name=f"fourier-lab-{name.removesuffix('.txt')}",
                    mime=mime,
                    icon=":material/download:",
                    on_click="ignore",
                )


def styles() -> None:
    st.html(SHARED / "guide.css")
    st.html(HERE / "guide.css")


def code_transcript(vtt: str, sentences: str, source: str) -> str:
    """Each Python chapter cue explains one executable line. Keep its original seek button."""
    anchors = []
    recording = False
    for block in vtt.strip().split("\n\n"):
        if block.startswith("NOTE "):
            recording = block.startswith("NOTE Python")
        elif recording:
            stamp = block.partition(" --> ")[0]
            anchors.append(f'<button class="sentence" data-time="{seconds(stamp)}"><time>{stamp[3:8]}</time>')
    lines = [line for line in source.splitlines() if line.strip()]
    # The full-length lab pairs the execution with a second cue tracing the graph.
    if len(anchors) == 2 * len(lines):
        if any(anchor not in sentences for anchor in anchors):
            return sentences
        for detail in anchors[1::2]:
            sentences = sentences.replace(detail, detail.replace("<button ", '<button data-explain="true" '), 1)
        anchors = anchors[::2]
    if len(lines) != len(anchors) or any(anchor not in sentences for anchor in anchors):
        return sentences  # Don't suggest incorrect timestamps for a partially updated episode.
    for i, (anchor, line) in enumerate(zip(anchors, lines), 1):
        code = f'<code class="lab-statement" data-line="{i}">{escape(line)}</code>'
        sentences = sentences.replace(anchor, anchor + code, 1)
    return sentences


def mark_prompts(sentences: str) -> str:
    """Keep each handwritten checkpoint on the same clock as the Korean subtitles."""
    return re.sub(
        r'(<button class="sentence" data-time="[\d.]+")(?=><time>[^<]+</time><span>(?:노트 \d+ · 빈칸 |직접 계산 · ))',
        r'\1 data-write="true"',
        sentences,
    )


def watch(
    title: str,
    *,
    number: int | None = None,
    question: str = "",
    review: bool = False,
    winding: bool = False,
    experiment: int | None = None,
    exercise: "Exercise | None" = None,
) -> None:
    """Load only this episode. The video contains captions, with a separate clickable WebVTT transcript."""
    folder = FILES if review else LESSONS
    stem = MEDIA / "guide" if number is None else folder / f"{number:02}"
    if experiment:
        stem = MEDIA / episodes.stem(experiment)
    elif winding:
        stem = MEDIA / "fourier-winding"
    if exercise:
        stem = FILES / "solutions" / exercise.key
    video = stem.with_suffix(".mp4")
    subtitles = stem.with_suffix(".ko.vtt")
    if not video.is_file() or not subtitles.is_file():
        st.warning("영상 또는 자막을 찾지 못했습니다. 잠시 후 다시 열어 주세요.")
        if number:
            materials(number)
        return
    vtt = subtitles.read_text(encoding="utf-8")
    sentences, duration = transcript(vtt)
    if exercise:
        tag, prefix = f"lab-solve-{exercise.key}", f"<span>{exercise.key.upper()}</span>"
        kicker = f"{exercise.title}  /  노트 {exercise.page}쪽  /  {exercise.problem.kind}"
        cover = escape(title).replace(" · ", "<br>")
        filename = f"fourier-{exercise.key}.ko.vtt"
        duration = f"손계산 풀이 · 노트 {exercise.page}쪽 · {duration}"
    elif experiment:
        tag, kicker, prefix = f"lab-explorer-{experiment}", f"FOURIER LAB &nbsp; / &nbsp; 실험 {experiment:02}", ""
        cover = escape(title)
        filename = subtitles.name
    elif winding:
        tag, kicker, prefix = "lab-winding", "FOURIER LAB &nbsp; / &nbsp; PYTHON", ""
        cover, filename = "표본 여덟 개로<br>푸리에 변환 시작하기", "fourier-winding.ko.vtt"
    elif number is None:
        tag, kicker, prefix = "fourier", "특별 시뮬레이터", ""
        cover, filename = "퓨리에 변환,<br>원에 감아 보기", "fourier.ko.vtt"
    else:
        tag, prefix = f"lab-{number:02}", f"<span>{number:02}</span>"
        kicker = f"FOURIER LAB &nbsp; / &nbsp; {number:02} of {len(lab.LABS)}"
        cover = escape(question or title).replace("\n", "<br>")
        filename = f"fourier-lab-{number:02}.ko.vtt"
        if not review:
            tag += "-lesson"
            filename = f"fourier-lab-{number:02}-lesson.ko.vtt"
        source = FILES / f"{number:02}.py.txt"
        if source.is_file():
            sentences = code_transcript(vtt, sentences, source.read_text(encoding="utf-8"))
    if number:
        duration = ("짧은 복습" if review else "상세 강의") + " · " + duration
    st.html(
        f'<div class="guide-title"><h1>{prefix}{escape(title)}</h1>'
        f"<p>{duration} &nbsp;·&nbsp; 한국어 AI 해설과 자막</p></div>"
    )

    guided = bool(exercise or (number and not review))
    if guided:
        sentences = mark_prompts(sentences)
    with st.container(key=f"walkthrough-{tag}"):
        screen, panel = st.columns([2.1, 1], gap="medium")
        with screen:
            st.video(video, alt=f"{title} 영상 해설")
            st.html(
                '<div class="guide-tools"><button data-rewind>↶ 5초 전</button>'
                "<button data-repeat>이 문장 다시 듣기</button>"
                '<label>재생 속도 <select aria-label="재생 속도">'
                '<option value="0.75">0.75×</option><option value="1" selected>1×</option>'
                '<option value="1.25">1.25×</option><option value="1.5">1.5×</option>'
                "</select></label>"
                + (
                    '<label class="write-stop"><input type="checkbox" data-stop> 손계산 전 멈춤</label>'
                    '<button type="button" data-write-next data-solve>먼저 풀기</button>'
                    if exercise
                    else '<label class="write-stop"><input type="checkbox" data-stop> 빈칸마다 멈춤</label>'
                    '<button type="button" data-write-next>필기 시작</button>'
                    if guided
                    else ""
                )
                + "</div>"
            )
        with panel:
            html = (SHARED / "guide.html").read_text(encoding="utf-8")
            if 'class="lab-statement"' in sentences:
                html = html.replace(
                    '<button aria-pressed="false" data-view="chapters">',
                    '<button aria-pressed="false" data-view="python" title="코드 한 줄을 누르면 설명을 재생합니다">Python</button>'
                    '<button aria-pressed="false" data-view="chapters">',
                )
            if guided:
                html = html.replace("</script>", (HERE / "writing.js").read_text(encoding="utf-8") + "</script>")
            art = (HERE / "wound.svg").read_text(encoding="utf-8")
            if number or exercise or winding or experiment:
                art = art.replace("#1b1730", "#66f4d9").replace("#c78f00", "#779ed3")
            st.html(
                html.replace("1강 영상", f"{escape(title)} 영상")
                .replace("SIGNAL PROCESSING &nbsp; / &nbsp; __NUMBER__", kicker)
                .replace("__NUMBER__", tag)
                .replace("__ART__", quote(art))
                .replace("__COVER__", cover)
                .replace("__TRANSCRIPT__", sentences),
                unsafe_allow_javascript=True,
            )
            st.download_button(
                "한국어 자막 받기",
                vtt.encode(),
                file_name=filename,
                mime="text/vtt",
                icon=":material/download:",
                on_click="ignore",
                width="stretch",
            )
    if number:
        materials(number)
