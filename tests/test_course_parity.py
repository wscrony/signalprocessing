"""Check the student-facing links, workbooks, gradebook and sampling demo."""

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from lectures.lec01 import s1_signal
from sp import course
from sp.series import ROOT, module


def start(monkeypatch, n, **params):
    monkeypatch.chdir(ROOT)
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=45).run()
    app.switch_page(course.lecture(n).page)
    for key, value in params.items():
        app.query_params[key] = value
    app.run()
    assert not app.exception
    return app


@pytest.mark.parametrize("n", range(2, 15))
def test_begin_review_and_grade(monkeypatch, n):
    lesson = module(n, "lesson").LESSON
    extra = module(n, "extras")
    app = start(monkeypatch, n, part="overview")
    assert len(app.get("download_button")) == 3
    assert all(goal in [item.value for item in app.markdown] for goal in extra.GOALS)
    for i in (1, 2, 3):
        assert app.button(key=f"open-{n}-{i}").label == "실험 열기"
    app.button(key=f"open-{n}-1").click().run()
    assert not app.exception
    assert app.button(key=f"paper-submit-{n}-1").disabled
    assert not any(x.label == "계산 과정과 정답 확인" for x in app.expander)
    app.radio(key=f"paper-{n}-1").set_value(0).run()
    assert not any(x.label == "계산 과정과 정답 확인" for x in app.expander)
    app.button(key=f"paper-submit-{n}-1").click().run()
    assert any(x.label == "계산 과정과 정답 확인" for x in app.expander)
    app.button(key=f"l1-nav-{n:02}-5").click().run()
    assert not app.exception
    assert app.query_params["part"] == "summary"
    assert all(line in [item.value for item in app.markdown] for line in extra.RECALL)
    app.button(key=f"lec{n:02}_next").click().run()
    assert not app.exception
    final = (*lesson.questions, *extra.FINAL)
    assert len(final) == 16
    assert all(app.button(key=f"quiz_btn_{q.qid}").disabled for q in final)
    assert any("16문제 중 0문제 채점" in item.value for item in app.markdown)


def test_syllabus_and_grade_persistence(monkeypatch):
    app = start(monkeypatch, 1, lec01="정리")
    assert any(link.proto.page == "lecture-02" and link.proto.query_string == "part=overview"
               for link in app.get("page_link"))
    assert not any("준비 중" in m.value for m in app.markdown)
    app = start(monkeypatch, 2, part="4")
    app.radio(key="quiz_in_l02_1").set_value(1).run()
    app.button(key="quiz_btn_l02_1").click().run()
    app.button(key="lec02_summary").click().run()
    assert not app.exception
    assert any("1 / 30문제" in bar.proto.text for bar in app.get("progress"))
    app.button(key="lec02_next").click().run()
    assert any("1문제 채점, 1문제 정답" in m.value for m in app.markdown)


def test_alias_is_a_different_continuous_signal(monkeypatch):
    t = np.arange(9) / 4
    np.testing.assert_allclose(s1_signal._analog(t), s1_signal._alias_4hz(t), atol=1e-12, rtol=0)
    assert abs(s1_signal._analog(0.375) - s1_signal._alias_4hz(0.375)) > 0.9
    app = start(monkeypatch, 1, lec01="Signal")
    app.button(key="smp_compare").click().run()
    assert not app.exception
    assert app.slider(key="smp_fs").value == 4
    assert any('"comparison":' in item.proto.body for item in app.get("html"))
    app.button(key="smp_compare").click().run()
    assert app.slider(key="smp_fs").value == 12
    assert not any('"comparison":' in item.proto.body for item in app.get("html"))
