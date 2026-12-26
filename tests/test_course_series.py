"""Integration tests using the same pages, inputs and readouts as a student."""

import re
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from lectures.lec02 import lesson as history
from sp import course, quiz

ROOT = Path(__file__).resolve().parents[1]
LESSONS = {i: import_module(f"lectures.lec{i:02}.lesson").LESSON for i in range(2, 15)}


def test_series_has_distinct_labs_and_gradable_questions():
    assert len(course.LECTURES) == 14 and all(l.ready for l in course.LECTURES)
    assert len({t.lab for lesson in LESSONS.values() for t in lesson.topics}) == 39
    questions = [q for lesson in LESSONS.values() for q in lesson.problems]
    assert len({q.qid for q in questions}) == len(questions) == 117
    for q in questions:
        assert q.prompt and q.explain and q.hint
        assert quiz.is_correct(q, q.answer)
        assert not quiz.is_correct(q, None)
        if isinstance(q, quiz.Choice):
            assert len(set(q.options)) == len(q.options) and 0 <= q.answer < len(q.options)
        else:
            assert q.tol > 0
            assert not quiz.is_correct(q, q.answer + 2 * q.tol)


@pytest.mark.parametrize("n", LESSONS)
def test_student_can_visit_each_part_and_get_materials(monkeypatch, n):
    monkeypatch.chdir(ROOT)
    lesson = LESSONS[n]
    assert lesson.number == n and len(lesson.topics) == 3 and len(lesson.questions) == 6
    page = course.lecture(n).page
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=30).run().switch_page(page).run()
    for topic in lesson.topics:
        assert not app.exception
        assert app.get("plotly_chart")
        assert len(app.get("download_button")) == 3
        assert any(item.value == topic.check.prompt for item in app.markdown)
        assert app.button(key=f"quiz_btn_{topic.check.qid}").disabled
        app.button(key=f"lec{n:02}_next").click().run()
    assert not app.exception
    assert all(app.button(key=f"quiz_btn_{q.qid}").disabled for q in lesson.questions)
    app.button(key=f"lec{n:02}_previous").click().run()
    assert not app.exception
    assert any(item.value == lesson.topics[-1].check.prompt for item in app.markdown)


def test_score_tracks_edits_and_reset():
    src = "from lectures.lec02.lesson import LESSON\nfrom sp.quiz import quiz\nquiz(LESSON.questions,'test')"
    app = AppTest.from_string(src, default_timeout=20).run()
    assert not app.exception

    def score(text):
        assert not app.exception
        assert any(text in m.value for m in app.markdown)

    app.radio(key="quiz_in_l02_1").set_value(1).run()
    app.button(key="quiz_btn_l02_1").click().run()
    score("1문제 채점, 1문제 정답")
    app.radio(key="quiz_in_l02_1").set_value(0).run()
    score("0문제 채점, 0문제 정답")
    app.button(key="quiz_btn_l02_1").click().run()
    score("1문제 채점, 0문제 정답")
    app.number_input(key="quiz_in_l02_2").set_value(0.111).run()
    app.button(key="quiz_btn_l02_2").click().run()
    score("2문제 채점, 1문제 정답")
    app.button(key="test_reset").click().run()
    score("0문제 채점, 0문제 정답")
    assert all(w.value is None for w in [*app.radio, *app.number_input])


def test_history_samples_and_counts():
    t, slow, fast = history.observed_pair(4)
    np.testing.assert_array_equal(t, [0, 0.25, 0.5, 0.75])
    np.testing.assert_allclose(slow, [1, 0, -1, 0], atol=1e-12)
    np.testing.assert_allclose(slow, fast, atol=1e-12)
    for fs in (6, 8, 12):
        t, slow, fast = history.observed_pair(fs)
        assert slow[1] != pytest.approx(fast[1])
    np.testing.assert_allclose(
        history.harmonics(np.array([0.25, 0.5]), 2).sum(axis=0), [8 / (3 * np.pi), 0], atol=1e-12
    )
    assert history.products(5) == (32**2, 16 * 5)


@pytest.mark.parametrize(
    ("func", "key", "value"),
    [
        ("synthesis", "l02a_count", 15),
        ("sampling", "l02b_fs", 8),
        ("compute", "l02c_stages", 4),
    ],
)
def test_history_labs(func, key, value):
    app = AppTest.from_string(f"from lectures.lec02.lesson import {func}\n{func}()", default_timeout=20).run()
    assert not app.exception
    app.get_by_key(key).set_value(value).run()
    assert not app.exception
    table = app.dataframe[0].value
    if func == "synthesis":
        assert len(table) == 15
        app.select_slider[0].set_value(0.5).run()
        assert app.info and not app.exception
    elif func == "sampling":
        assert len(table) == 8 and table.iloc[1, -1] == pytest.approx(np.sqrt(2), abs=1e-4)
    else:
        assert table["단계별 곱셈"].tolist() == [8] * 4
        assert app.metric[1].value == "32"


def test_second_order_display_matches_recurrence_and_formula():
    app = AppTest.from_string(
        "from lectures.lec10.lesson import _second_order\n_second_order()", default_timeout=20
    ).run()
    for r, period in ((0.9, 8), (0.5, 4), (1.0, 3), (1.1, 16)):
        if (r, period) != (0.9, 8):
            app.slider(key="l10c_r").set_value(r)
            app.slider(key="l10c_period").set_value(period)
            app.run()
        assert not app.exception
        readout = next(v.value for v in app.markdown if "한 주기 뒤" in v.value)
        assert f"한 주기 뒤의 값은 **{r**period:.5g}**" in readout
        assert float(re.search(r"최대 차이는 ([0-9.e+-]+)입니다", readout)[1]) < 1e-11


def test_open_transfer_and_collected_downloads(monkeypatch):
    from sp.transfer import ITEMS

    monkeypatch.chdir(ROOT)
    assert set(ITEMS) == set(range(1, 15))
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=30).run()
    assert len(app.get("download_button")) == 3
    assert all(q and a for q, a in ITEMS.values())
    app.switch_page(course.lecture(14).page).run()
    app.button(key="l1-nav-14-4").click().run()
    assert not app.exception
    assert all(text in [m.value for m in app.markdown] for text in ITEMS[14])


def test_history_preserves_settings_and_checked_answers(monkeypatch):
    monkeypatch.chdir(ROOT)
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=30).run()
    app.switch_page(course.lecture(2).page).run()
    app.slider(key="l02a_count").set_value(5).run()
    app.number_input(key="quiz_in_l02_a").set_value(7.0).run()
    app.button(key="quiz_btn_l02_a").click().run()
    assert app.success
    app.button(key="lec02_next").click().run()
    app.button(key="lec02_previous").click().run()
    assert not app.exception
    assert app.slider(key="l02a_count").value == 5
    assert app.number_input(key="quiz_in_l02_a").value == 7
    assert app.success
