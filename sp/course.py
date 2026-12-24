"""Course outline.

The order follows Barry Van Veen's public lecture series "Introduction and
Background" (AllSignalProcessing.com).  A lecture appears in the navigation
once ``page`` points at its script.
"""

from __future__ import annotations

from dataclasses import dataclass

PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr"
REPO_URL = "https://github.com/wscrony/signalprocessing"
SITE_URL = "https://sigprocessing.streamlit.app"


@dataclass(frozen=True)
class Lecture:
    number: int
    title: str
    video_length: str
    short: str = ""  # short name for the navigation menu
    topics: str = ""  # filled in when the lecture page is written
    page: str | None = None  # path of the page script, relative to the repo root
    video_url: str | None = None

    @property
    def url_path(self) -> str:
        return f"lecture-{self.number:02d}"

    @property
    def ready(self) -> bool:
        return self.page is not None


LECTURES: tuple[Lecture, ...] = (
    Lecture(
        1,
        "Introduction to Signal Processing",
        "12:59",
        short="Introduction",
        topics="Signal의 정의, signal processing의 세 가지 문제, model, 수학이라는 언어",
        page="lectures/lec01/page.py",
        video_url="https://www.youtube.com/watch?v=YmSvQe2FDKs&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(2, "Brief History of Signal Processing", "6:13"),
    Lecture(3, "Signal Processing Framework", "13:17"),
    Lecture(4, "Notation and Basic Signal Properties", "21:40"),
    Lecture(5, "Sinusoidal Signals", "20:27"),
    Lecture(6, "Exponential, Step, and Impulse Signals", "13:29"),
    Lecture(7, "Review of Linear Time Invariant Systems", "19:08"),
    Lecture(8, "Properties of Fourier Transforms", "13:57"),
    Lecture(9, "Introduction to Linear Time Invariant System Descriptions", "12:08"),
    Lecture(10, "Difference Equation Descriptions for Systems", "11:55"),
    Lecture(11, "Impulse Response Descriptions for Systems", "15:09"),
    Lecture(12, "Frequency Response Descriptions for LTI Systems", "15:17"),
    Lecture(13, "Introduction to Poles, Zeros, and the System Function", "13:32"),
    Lecture(14, "Signal Representation Using Bases", "13:02"),
)


def lecture(number: int) -> Lecture:
    return LECTURES[number - 1]
