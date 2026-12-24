"""Lecture 1: Introduction to Signal Processing."""

from lectures.lec01 import common as cm
from lectures.lec01 import (
    s0_overview,
    s1_signal,
    s2_processing,
    s3_noise,
    s4_distortion,
    s5_extraction,
    s6_models,
    s7_math,
    s8_summary,
    s9_quiz,
)
from sp import course, ui

LEC = course.lecture(1)

ui.lecture_header(
    "1강",
    LEC.title,
    "Signal이 무엇인지, signal processing이 어떤 문제를 푸는지, 그 밑에 어떤 생각과 어떤 수학이 있는지를 "
    "한 번에 훑어보는 강의입니다. 읽고 끝내지 않고, 모든 개념을 simulator로 직접 확인합니다.",
    facts=[
        "10개 section, 약 90분",
        f'원 강의: <a href="{LEC.video_url}" target="_blank" rel="noopener">Barry Van Veen, '
        f"Introduction to Signal Processing ({LEC.video_length})</a>",
    ],
)

ui.sections(
    cm.KEY,
    [
        (cm.OVERVIEW, s0_overview.render),
        (cm.SIGNAL, s1_signal.render),
        (cm.PROCESSING, s2_processing.render),
        (cm.NOISE, s3_noise.render),
        (cm.DISTORTION, s4_distortion.render),
        (cm.EXTRACTION, s5_extraction.render),
        (cm.MODEL, s6_models.render),
        (cm.MATH, s7_math.render),
        (cm.SUMMARY, s8_summary.render),
        (cm.QUIZ, s9_quiz.render),
    ],
)

ui.footer(
    "이 페이지의 설명, 예제, simulator는 강의의 주제를 직접 실험하며 공부할 수 있도록 새로 구성한 것입니다. "
    f'강의 순서는 Barry Van Veen 교수의 공개 강의 시리즈 <a href="{course.PLAYLIST_URL}" target="_blank" '
    'rel="noopener">Introduction and Background</a>를 따릅니다. '
    "그림과 소리에 쓰인 signal은 따로 밝힌 것(sunspot 기록)을 빼면 모두 합성한 데이터입니다."
)
