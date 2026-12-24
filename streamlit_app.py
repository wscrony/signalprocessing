"""Entry point: page frame and navigation for the Signal Processing study site."""

import streamlit as st

from sp import course, ui

st.set_page_config(
    page_icon="assets/logo.svg",
    layout="wide",
    menu_items={
        "About": "Signal processing을 개념, 수식, 예제, simulator로 공부하는 학습 사이트입니다. "
        f"소스 코드: {course.REPO_URL}",
        "Report a bug": f"{course.REPO_URL}/issues",
    },
)
ui.inject_css()
st.logo("assets/logo.svg", size="large")

pages = {
    "": [st.Page("lectures/home.py", title="Signal Processing", icon=":material/home:", default=True)],
    "Introduction and Background": [
        st.Page(
            lec.page, title=f"{lec.number}강 {lec.short or lec.title}", url_path=lec.url_path, icon=":material/article:"
        )
        for lec in course.LECTURES
        if lec.ready
    ],
}
st.navigation(pages).run()
