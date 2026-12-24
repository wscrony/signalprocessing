"""Video order, corresponding lecture sections, and printed workbook pages."""

from dataclasses import dataclass
from pathlib import Path

from lectures.lec01 import common as cm

MEDIA = Path(__file__).resolve().parents[2] / "assets" / "lecture01"
GUIDE = "lectures/lec01/guide.py"


@dataclass(frozen=True)
class Episode:
    topic: str
    title: str
    cover: str
    section: str
    reading: str

    @property
    def art(self) -> str:
        return {
            "intro": "ecg",
            "01": "ecg",
            "02": "sample",
            "03": "window",
            "04": "ecg",
            "05": "echo",
            "06": "radar",
            "07": "curve",
            "08": "vector",
        }.get(self.topic, "paper")

    @property
    def stem(self) -> Path:
        return MEDIA / "guide" if self.topic == "intro" else MEDIA / "topics" / self.topic

    @property
    def video(self) -> Path:
        return self.stem.with_suffix(".mp4")

    @property
    def subtitles(self) -> Path:
        return self.stem.with_suffix(".ko.vtt")


PREVIEW = Episode("intro", "1강 미리보기", "심전도부터\n레이더까지", cm.OVERVIEW, "")
SERIES = (
    Episode("01", "Introduction", "ECG에서\n박동 찾기", cm.OVERVIEW, "노트 1쪽"),
    Episode("02", "Signal & Sampling", "몇 초마다\n읽어야 할까?", cm.SIGNAL, "노트 2~3쪽"),
    Episode("03", "System & Moving Average", "세 숫자가\n한 점이 되는 과정", cm.PROCESSING, "노트 4쪽"),
    Episode("04", "Noise Reduction", "Noise를 줄이면\n무엇이 남을까?", cm.NOISE, "노트 5쪽"),
    Episode("05", "Distortion & Echo", "흐릿한 글자와\n겹친 소리", cm.DISTORTION, "노트 06A~07쪽"),
    Episode("06", "Radar & Doppler", "비행기는 지금\n어디에 있을까?", cm.EXTRACTION, "노트 8쪽"),
    Episode("07", "Model Selection", "어떤 곡선이\n더 나을까?", cm.MODEL, "노트 9쪽"),
    Episode("08", "Inner Product & Calculus", "화살표에서\n자동차까지", cm.MATH, "노트 10~11쪽"),
    Episode("09", "Review", "식으로 예측하고\n화면에서 확인하기", cm.SUMMARY, "노트 12쪽"),
    Episode("10", "Quiz", "사이트 문제\n함께 풀기", cm.QUIZ, "사이트 1~16번"),
    Episode("11", "Multiple Choice", "노트 문제 풀이\n객관식 1~6번", cm.QUIZ, "노트 13~14쪽"),
    Episode("12", "Short Answer", "노트 문제 풀이\n단답형 7~12번", cm.QUIZ, "노트 15~16쪽"),
    Episode("13", "Written Response", "노트 문제 풀이\n주관식 13~16번", cm.QUIZ, "노트 17~18쪽"),
)
