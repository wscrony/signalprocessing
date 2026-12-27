"""Navigation and learning sequence for lectures 2 through 14."""

from html import escape
from pathlib import Path

import streamlit as st

from sp import course, quiz, series_ui, ui
from sp.lesson import Lesson, Topic
from sp.series import Episode, module
from sp.source_topics import TOPICS

_CSS = Path(__file__).resolve().parents[1] / "lectures/lec01/lesson.css"

# Keep /?part=1..4 and existing teaching links stable.
_ORDER = (0, 1, 2, 3, 5, 4)
_ROUTE = {0: "overview", 1: "1", 2: "2", 3: "3", 5: "summary", 4: "4"}


def _jump(part: int):
    st.query_params["part"] = _ROUTE[part]
    st.session_state["_sp_scroll_top"] = True


def _link(n: int):
    lec = course.lecture(n)
    st.page_link(
        lec.page, label=f"{n}강 · {lec.short}", icon=":material/article:",
        query_params={"part": "overview"} if n > 1 else {},
    )


def _sidebar(lesson: Lesson, titles: dict[int, str], active: int):
    n = lesson.number
    with st.sidebar:
        st.page_link("lectures/home.py", label="전체 강의", icon=":material/arrow_back:")
        st.html(f'<div class="l1-brand"><span>{n:02}</span>{escape(course.lecture(n).short)}</div>')
        groups = {0: "시작하기", 1: "주제별 실험", 5: "정리와 확인"}
        icons = {0: "space_dashboard", 5: "menu_book", 4: "fact_check"}
        for i in _ORDER:
            if i in groups:
                st.html(f'<div class="l1-group">{groups[i]}</div>')
            st.button(
                titles[i] if i in icons else f"{i:02}　{titles[i]}",
                icon=f":material/{icons[i]}:" if i in icons else None,
                key=f"l1-nav-{n:02}-{i}",
                type="primary" if i == active else "tertiary",
                on_click=_jump,
                args=(i,),
                width="stretch",
            )
        st.html('<div class="l1-group">이어 공부하기</div>')
        _link(n - 1)
        if n < len(course.LECTURES):
            _link(n + 1)
        if n in (2, 5, 8, 12, 14):
            st.page_link("lectures/fourier/page.py", label="푸리에 변환 실험실", icon=":material/graphic_eq:")


def _header(lesson: Lesson, title: str, part: int):
    lec = course.lecture(lesson.number)
    url = lec.video_url or course.PLAYLIST_URL
    label = "원 강의" if lec.video_url else "원 강의 목록"
    duration = lec.video_length if lec.video_url else f"{lec.number}번째"
    if 1 <= part <= 3 and lec.video_url:
        sec = TOPICS[lec.number][part - 1][0]
        url += f"&t={sec}s"
        duration = f"{sec // 60}:{sec % 60:02d}부터"
    jump = st.session_state.pop("_sp_scroll_top", False)
    # Attach the effect to the changing title. Two identical script-only blocks
    # on consecutive page changes would otherwise be reused by Streamlit.
    effect = (
        """
    <script>
    requestAnimationFrame(() => {
      const main = document.querySelector('[data-testid="stMain"]');
      if (main) main.scrollTo({top:0,behavior:"instant"});
      if (matchMedia('(max-width: 768px)').matches) {
        const close = document.querySelector('[data-testid="stSidebarCollapseButton"] button');
        if (close && close.getBoundingClientRect().right > 0) close.click();
      }
    });
    </script>"""
        if jump
        else ""
    )
    st.html(
        f'<div class="l1-head sp-html"><div class="l1-meta"><div><strong>LECTURE {lec.number:02}</strong>'
        f"<span>{_ORDER.index(part) + 1:02} / {len(_ORDER):02}</span></div>"
        f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer" title="{escape(lec.title)}">'
        f"<i></i>{label}<small>{duration}</small></a></div>"
        f"<h1>{escape(lesson.title if part == 0 else title)}</h1></div>{effect}",
        unsafe_allow_javascript=jump,
    )
    if part == 0:
        st.markdown(lesson.lead)
    series_ui.downloads(lec.number)


@st.fragment
def _lab(topic: Topic, key: str):
    with ui.sim(topic.lab_title, key):
        topic.lab()


def _teach(lesson: Lesson, part: int):
    n = lesson.number
    key = f"l{n:02}-p{part}"
    topic = lesson.topics[part - 1]
    extra = module(n, "extras")
    series_ui.reading(n, part)
    ui.key_idea(topic.idea, key)
    st.markdown(topic.theory)
    ui.try_it(topic.tasks, key, "결과를 예상하고 확인해 보세요")
    with st.expander("실험 전에 예측하기", icon=":material/lightbulb:"):
        quiz.ask(extra.PREDICT[part - 1])
    _lab(topic, key)
    ui.heading("식으로 확인하기", "수식")
    for i, line in enumerate(topic.steps, 1):
        st.markdown(f"**{i}.** {line}")
    ui.formula(topic.formula, key, symbols=topic.symbols)
    with ui.example("직접 계산해 보기", expanded=True):
        st.markdown(topic.example)
    series_ui.example(n, part)
    quiz.ask(topic.check)
    series_ui.links(n, part)
    with st.expander("조건을 바꿔 한 번 더 풀기"):
        quiz.quiz(extra.CHECKS[part - 1], f"extra_{n}_{part}", practice=True)


def _final_questions(lesson: Lesson):
    return (*lesson.questions, *module(lesson.number, "extras").FINAL)


def _progress(lesson: Lesson):
    extra = module(lesson.number, "extras")
    groups = []
    for i, topic in enumerate(lesson.topics):
        groups.append((topic.title, (extra.PREDICT[i], topic.check, *extra.CHECKS[i]), i + 1))
    groups.append(("연습 문제", _final_questions(lesson), 4))
    total = sum(len(qs) for _, qs, _ in groups)
    scores = [quiz.score(qs) for _, qs, _ in groups]
    done = sum(d for d, _ in scores)
    right = sum(r for _, r in scores)
    st.progress(done / total, text=f"자동 채점 {done} / {total}문제　·　정답 {right}개")
    st.caption("현재 탭에서 채점한 답을 집계합니다. 노트 필기와 서술형은 별도로 확인하세요.")
    if done:
        for (title, questions, part), (graded, correct) in zip(groups, scores, strict=True):
            if graded < len(questions) or graded != correct:
                st.button(
                    f"{title}　·　다시 풀기 {graded - correct}　·　미채점 {len(questions) - graded}",
                    key=f"review-{lesson.number}-{part}", on_click=_jump, args=(part,), type="tertiary",
                )


def _overview(lesson: Lesson):
    n = lesson.number
    extra = module(n, "extras")
    ui.key_idea(extra.PRIMER, f"start-{n}", label="먼저 떠올려 보세요")
    with st.container(horizontal=True, vertical_alignment="center"):
        series_ui.playlist(n)
        st.caption("실험 3편과 손계산 풀이 10편에 한국어 자막이 있습니다.")
    ui.heading("이번 강의에서 할 일")
    for i, topic in enumerate(lesson.topics, 1):
        with st.container(border=True):
            st.markdown(f"**{i:02}　{topic.title}**")
            st.markdown(extra.GOALS[i - 1])
            with st.container(horizontal=True, vertical_alignment="center"):
                st.button("실험 열기", key=f"open-{n}-{i}", on_click=_jump, args=(i,))
                series_ui.video_link(Episode(n, i), f"영상으로 따라 하기 · 노트 {i}쪽")
    with st.expander("첫 실험 미리 해 보기", icon=":material/preview:"):
        first = lesson.topics[0]
        st.markdown(first.idea)
        st.markdown(first.tasks[0])
        _lab(first, f"l{n:02}-p1")
    with st.expander("주요 용어 · 한국어와 영어"):
        series_ui.glossary(n)
    ui.heading("나의 학습 기록")
    _progress(lesson)
    st.caption("각 실험에서 결과를 예측하고 확인 문제를 푼 뒤, 핵심 정리에서 식과 기호를 복습하세요.")
    if n == 2:
        st.page_link(
            course.lecture(1).page, label="1강의 4 Hz 표본화 실험 다시 보기",
            query_params={"lec01": "Signal"}, icon=":material/arrow_back:",
        )


def _summary(lesson: Lesson):
    n = lesson.number
    ui.key_idea(
        "\n".join(f"{i}. {line}" for i, line in enumerate(lesson.summary, 1)),
        f"summary-{n}", label="세 문장으로 복습하기",
    )
    ui.heading("핵심 식과 기호")
    for i, topic in enumerate(lesson.topics, 1):
        ui.formula(topic.formula, f"recap-{n}-{i}", topic.symbols, topic.title)
        with st.expander(f"{i}. 숫자를 넣어 확인하기"):
            st.markdown(topic.example)
            st.button("이 주제의 실험 열기", key=f"again-{n}-{i}", on_click=_jump, args=(i,))
    with st.expander("용어 다시 보기 · 한국어와 영어"):
        series_ui.glossary(n)
    ui.heading("친구에게 설명해 보세요")
    question, answer = module(n, "extras").RECALL
    st.markdown(question)
    with st.expander("내 설명과 비교하기"):
        st.markdown(answer)
    ui.heading("다시 확인할 문제")
    _progress(lesson)
    series_ui.playlist(n)


def _review(lesson: Lesson):
    n = lesson.number
    questions = _final_questions(lesson)
    ui.key_idea(
        "먼저 답을 입력하고 **채점하기**를 누르세요. 답을 바꾼 뒤에는 다시 채점하세요. "
        "1~6번은 노트 4~5쪽의 문제입니다. 7~16번은 조건을 바꾼 추가 문제입니다. "
        "마지막 서술형은 노트 6쪽에 자신의 설명을 적고 예시 답안과 비교하세요.",
        f"quiz-{n}", label=f"자동 채점 {len(questions)}문제와 서술형 1문제",
    )
    series_ui.links(n, 4)
    quiz.quiz(questions, f"lec{n:02}_quiz")
    quiz.application(n)
    st.caption("채점 결과는 현재 브라우저 탭에서만 유지됩니다.")


def render(lesson: Lesson):
    n = lesson.number
    choice = st.query_params.get("watch")
    if choice in {str(i) for i in range(1, 14)}:
        series_ui.watch(lesson, int(choice))
        return
    titles = {0: "강의 개요", 5: "핵심 정리", 4: "연습 문제"}
    titles.update({i: topic.title for i, topic in enumerate(lesson.topics, 1)})
    requested = st.query_params.get("part")
    active = next((i for i, route in _ROUTE.items() if route == requested), 1)
    st.html(_CSS)
    st.html(
        '<style>[class*="st-key-l1-nav-"] button{height:auto;min-height:2.65rem;padding-block:.4rem}'
        '[class*="st-key-l1-nav-"] button p{white-space:normal;word-break:keep-all;text-align:left}</style>'
    )
    _sidebar(lesson, titles, active)
    _header(lesson, titles[active], active)
    if active == 0:
        _overview(lesson)
    elif active == 5:
        _summary(lesson)
    elif active == 4:
        _review(lesson)
    else:
        _teach(lesson, active)

    with st.container(key="l1-pager", horizontal=True, horizontal_alignment="distribute"):
        if active:
            previous = 3 if active == 5 else active - 1
            st.button(
                titles[previous], icon=":material/arrow_back:", key=f"lec{n:02}_previous",
                on_click=_jump, args=(previous,),
            )
        else:
            _link(n - 1)
        if active in (3, 4):
            st.button(
                titles[5], icon=":material/menu_book:", key=f"lec{n:02}_summary",
                type="primary" if active == 3 else "secondary", on_click=_jump, args=(5,),
            )
        if active != 4:
            following = 4 if active == 5 else active + 1
            st.button(
                titles[following], icon=":material/arrow_forward:", icon_position="right",
                type="secondary" if active == 3 else "primary", key=f"lec{n:02}_next",
                on_click=_jump, args=(following,),
            )
        elif n < len(course.LECTURES):
            _link(n + 1)
        else:
            st.page_link("lectures/home.py", label="전체 강의로", icon=":material/home:")
    with st.expander("참고 자료", icon=":material/menu_book:"):
        st.caption("원 강의의 주제 순서에 따라 구성한 한국어 수업입니다. 실험에는 학습용 데이터를 사용합니다.")
        for label, url in lesson.references:
            st.markdown(f"- [{label}]({url})")
