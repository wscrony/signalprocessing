"""Entry point: page frame and navigation for the Signal Processing study site."""

import streamlit as st
from starlette.requests import Request
from starlette.responses import RedirectResponse
from starlette.routing import Route

from sp import course, ui

GUIDE_PATH = "lecture-01-subtitle"
FOURIER_PATH = "fourier"
FOURIER_GUIDE_PATH = "fourier-subtitle"
FOURIER_VIDEOS_PATH = "fourier-videos"


def _beside(request: Request, path: str) -> RedirectResponse:
    # A relative Location keeps Community Cloud's iframe prefix intact.
    query = f"?{request.url.query}" if request.url.query else ""
    return RedirectResponse(f"../{path}{query}")


async def guide_redirect(request: Request) -> RedirectResponse:
    return _beside(request, GUIDE_PATH)


async def fourier_redirect(request: Request) -> RedirectResponse:
    return _beside(request, FOURIER_GUIDE_PATH)


def main() -> None:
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
        "": [
            st.Page("lectures/home.py", title="Signal Processing", icon=":material/home:", default=True),
            st.Page("lectures/lec01/guide.py", title="1강 영상 해설", url_path=GUIDE_PATH, visibility="hidden"),
            st.Page(
                "lectures/lec01/fourier.py", title="Fourier Lab", url_path="lecture-01-fourier", visibility="hidden"
            ),
            st.Page(
                "lectures/fourier/videos.py",
                title="Fourier Lab 영상",
                url_path=FOURIER_VIDEOS_PATH,
                visibility="hidden",
            ),
            st.Page(
                "lectures/fourier/guide.py",
                title="퓨리에 변환 영상 해설",
                url_path=FOURIER_GUIDE_PATH,
                visibility="hidden",
            ),
        ],
        "Introduction and Background": [
            st.Page(
                lec.page,
                title=f"{lec.number}강 {lec.short or lec.title}",
                url_path=lec.url_path,
                icon=":material/article:",
            )
            for lec in course.LECTURES
            if lec.ready
        ],
        "원본 대조와 실습": [
            st.Page("lectures/source_lab.py", title="1~14강 보충편", url_path="source-lab", icon=":material/ondemand_video:"),
        ],
        "특별 시뮬레이터": [
            st.Page(
                "lectures/fourier/discovery.py",
                title="푸리에 변환을 처음부터 발견하기",
                url_path="fourier-discovery",
                icon=":material/school:",
            ),
            st.Page(
                "lectures/fourier/page.py",
                title="퓨리에 변환",
                url_path=FOURIER_PATH,
                icon=":material/graphic_eq:",
            ),
            st.Page(
                "lectures/fourier/explorer.py",
                title="푸리에 변환 실험실",
                url_path="fourier-explorer",
                icon=":material/waves:",
            ),
        ],
    }
    st.navigation(pages).run()


if __name__ == "__main__":
    main()
else:
    # The CLI discovers the ASGI app on import. The script itself is executed
    # as __main__ on each rerun, just as it is by Streamlit's AppTest.
    app = st.App(
        __file__,
        routes=[
            Route("/lecture-01/subtitle", guide_redirect),
            Route("/fourier/subtitle", fourier_redirect),
        ],
    )
