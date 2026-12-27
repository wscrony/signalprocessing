"""Printable course materials shared by the lecture and walkthrough pages."""

from pathlib import Path

import streamlit as st

from sp.course import Lecture

_PDF_DIR = Path(__file__).resolve().parents[1] / "output" / "pdf"


def lecture_downloads(lecture: Lecture) -> None:
    """Offer the same handouts in the interactive lesson and its video guide."""
    materials = (
        ("notes", "강의 노트 PDF", "강의를 들으며 빈칸을 채우고 마지막에 연습문제를 풀어 보세요."),
        ("solutions", "정답과 풀이 PDF", "문제를 먼저 푼 뒤 계산 과정과 답을 확인하세요."),
    )
    with st.container(key="lecture-downloads", horizontal=True, gap="xsmall", width="content"):
        for suffix, label, hint in materials:
            path = _PDF_DIR / f"{lecture.url_path}-{suffix}.pdf"
            if path.is_file():
                st.download_button(
                    label,
                    path.read_bytes(),
                    file_name=path.name,
                    mime="application/pdf",
                    icon=":material/download:",
                    help=hint,
                    on_click="ignore",
                )
    st.page_link(
        "lectures/source_lab.py",
        label=f"{lecture.number}강 원본 대조 · 보충 영상과 실습",
        icon=":material/ondemand_video:",
        query_params={"n": str(lecture.number)},
    )


def course_downloads() -> None:
    """Offer the two collected editions together with the combined NumPy lab."""
    from sp.series import demo_book

    with st.container(horizontal=True, gap="xsmall"):
        for kind, label in (("notes", "전체 강의 노트"), ("solutions", "전체 정답과 풀이")):
            path = _PDF_DIR / f"signal-processing-{kind}.pdf"
            if path.is_file():
                st.download_button(
                    label + " PDF",
                    path.read_bytes(),
                    file_name=path.name,
                    mime="application/pdf",
                    on_click="ignore",
                    icon=":material/download:",
                )
        st.download_button(
            "2~14강 실습 노트북",
            demo_book(),
            file_name="signal-processing-practice.ipynb",
            mime="application/x-ipynb+json",
            on_click="ignore",
            icon=":material/code:",
        )
    st.page_link(
        "lectures/source_lab.py",
        label="1~14강 원본 대조 · 보충 노트, 영상, Python",
        icon=":material/ondemand_video:",
    )
