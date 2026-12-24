"""Follow the two passes through the clap from lecture notes p. 7."""

from xml.etree import ElementTree

from streamlit.testing.v1 import AppTest

from lectures.lec01.guided import CHECKS


def _walk():
    return AppTest.from_string(
        "from lectures.lec01 import checkpoint, echo_steps\ncheckpoint.ask(7)\necho_steps.render()",
        default_timeout=20,
    ).run()


def _rows(app):
    assert not app.exception
    html = next(item.proto.body for item in app.get("html") if 'class="ec-time"' in item.proto.body)
    table = ElementTree.fromstring(html[html.index("<table") :])
    return [[cell.text for cell in row.findall("td")] for row in table.findall("tbody/tr")]


def test_clap_is_recorded_once_and_returns_two_samples_later():
    app = _walk()
    assert app.button(key="ec_walk_back").disabled
    assert all(r"\hat{x}" not in formula.value for formula in app.latex)
    for n in range(5):
        original, echo, recorded = _rows(app)
        pending = ["·"] * (4 - n)
        assert original == ["1", "0", "0", "0", "0"]
        assert echo == ["0", "0", "0.6", "0", "0"][: n + 1] + pending
        assert recorded == ["1", "0", "0.6", "0", "0"][: n + 1] + pending
        app.button(key="ec_walk_next").click().run()
    assert _rows(app)[2] == ["1", "·", "·", "·", "·"]
    app.button(key="ec_walk_back").click().run()
    assert _rows(app)[2] == recorded


def test_inverse_uses_prior_estimates_and_keeps_last_step_for_the_reader():
    app = _walk()
    app.button(key="ec_walk_jump").click().run()
    for n in range(4):
        assert _rows(app)[2] == ["1"] + ["0"] * n + ["·"] * (4 - n)
        app.button(key="ec_walk_next").click().run()
    assert app.button(key="ec_walk_next").disabled
    assert _rows(app)[2] == ["1", "0", "0", "0", "?"]
    correct = CHECKS[7].correct
    app.radio(key="note_choice_7").set_value((correct + 1) % 3).run()
    app.button(key="note_submit_7").click().run()
    app.radio(key="note_choice_7").set_value(correct).run()
    assert _rows(app)[1][-1] == _rows(app)[2][-1] == "?"
    assert "0.36" not in "".join(formula.value for formula in app.latex)
    app.button(key="note_submit_7").click().run()
    assert _rows(app)[1][-1] == _rows(app)[2][-1] == "0"
    app.button(key="ec_walk_jump").click().run()
    assert app.button(key="ec_walk_back").disabled
