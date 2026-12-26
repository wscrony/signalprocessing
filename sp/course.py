"""Course outline.

The order follows Barry Van Veen's public lecture series "Introduction and
Background" (AllSignalProcessing.com).  A lecture appears in the navigation
once ``page`` points at its script.
"""

from __future__ import annotations

from dataclasses import dataclass

PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr"
REPO_URL = "https://github.com/wscrony/signalprocessing"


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
    Lecture(
        2,
        "Brief History of Signal Processing",
        "6:13",
        short="신호 처리의 역사",
        topics="열 분포와 사각파, 표본화 정리, FFT 연산량",
        page="lectures/lec02/page.py",
        video_url="https://www.youtube.com/watch?v=6Fw8K9LKRN4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(
        3,
        "Signal Processing Framework",
        "13:17",
        short="신호 처리의 과정",
        topics="센서와 필터, 양자화 오차, 경보의 기준",
        page="lectures/lec03/page.py",
        video_url="https://www.youtube.com/watch?v=vGMIFqbXLjI&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(
        4,
        "Notation and Basic Signal Properties",
        "21:40",
        short="신호의 표기와 성질",
        topics="시간과 표본 번호, 영상 좌표, 주기성",
        page="lectures/lec04/page.py",
        video_url="https://www.youtube.com/watch?v=2_Pl25nFhr4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(
        5,
        "Sinusoidal Signals",
        "20:27",
        short="정현파",
        topics="진폭과 시작 위상, 각주파수, 이산 시간의 주기",
        page="lectures/lec05/page.py",
        video_url="https://www.youtube.com/watch?v=fCAZ7jcO-vc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(
        6,
        "Exponential, Step, and Impulse Signals",
        "13:29",
        short="지수와 계단, 임펄스",
        topics="감쇠와 성장, 스위치, 한 칸의 충격",
        page="lectures/lec06/page.py",
        video_url="https://www.youtube.com/watch?v=josvb9JUGzk&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(
        7,
        "Review of Linear Time Invariant Systems",
        "19:08",
        short="선형 시불변 시스템",
        topics="중첩, 지연, 인과성과 안정성",
        page="lectures/lec07/page.py",
        video_url="https://www.youtube.com/watch?v=PD6jLrOGZbY&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(
        8,
        "Properties of Fourier Transforms",
        "13:57",
        short="푸리에 변환의 성질",
        topics="시간 이동과 위상, 변조, 순환 합성곱",
        page="lectures/lec08/page.py",
        video_url="https://www.youtube.com/watch?v=84NMeosnj5c&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(
        9,
        "Introduction to Linear Time Invariant System Descriptions",
        "12:08",
        short="시스템을 표현하는 방법",
        topics="하나의 장치를 식과 응답으로 나타내기",
        page="lectures/lec09/page.py",
        video_url="https://www.youtube.com/watch?v=m0EQT_ivOek&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(
        10,
        "Difference Equation Descriptions for Systems",
        "11:55",
        short="차분 방정식",
        topics="한 칸씩 계산하는 규칙, 초기 상태, 되먹임",
        page="lectures/lec10/page.py",
        video_url="https://www.youtube.com/watch?v=MtHpbGUIGaA&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(
        11,
        "Impulse Response Descriptions for Systems",
        "15:09",
        short="임펄스 응답",
        topics="메아리, 합성곱 계산, 절대합과 안정성",
        page="lectures/lec11/page.py",
        video_url="https://www.youtube.com/watch?v=TsLvC_pQBa4&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(
        12,
        "Frequency Response Descriptions for LTI Systems",
        "15:17",
        short="주파수 응답",
        topics="위상 지연, 벡터 합과 필터의 진폭 배율",
        page="lectures/lec12/page.py",
        video_url="https://www.youtube.com/watch?v=E3QfYXscsCc&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(
        13,
        "Introduction to Poles, Zeros, and the System Function",
        "13:32",
        short="극점과 영점",
        topics="시스템 함수, 극점과 영점, 수렴 영역",
        page="lectures/lec13/page.py",
        video_url="https://www.youtube.com/watch?v=DUYL6Gl8G9E&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
    Lecture(
        14,
        "Signal Representation Using Bases",
        "13:02",
        short="기저와 신호 표현",
        topics="좌표와 기저, 직교 투영, 근사 오차",
        page="lectures/lec14/page.py",
        video_url="https://www.youtube.com/watch?v=a4Atmssz8-A&list=PLGI7M8vwfrFPtrWL_o6CluZYkshj-hqUr",
    ),
)


def lecture(number: int) -> Lecture:
    return LECTURES[number - 1]
