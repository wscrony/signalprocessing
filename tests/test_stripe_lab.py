"""The stripe lab must show the values produced by the displayed average."""

from streamlit.testing.v1 import AppTest

from lectures.lec01.stripe_lab import _ROWS, _WEIGHTS, _blur


def test_blur_preserves_mean_but_can_erase_fine_stripes():
    broad, fine, gray = (row for _, _, row in _ROWS)
    for weights in _WEIGHTS.values():
        for row in (broad, fine, gray):
            assert sum(_blur(row, weights)) == sum(row) == 8
        assert _blur(gray, weights) == gray
    assert _blur(fine, _WEIGHTS["없음"]) == fine
    assert _blur(fine, _WEIGHTS["약하게"]) == (0.25, 0.75) * 8
    assert _blur(fine, _WEIGHTS["강하게"]) == gray
    assert _blur(broad, _WEIGHTS["강하게"]) == (0.25, 0, 0, 0.25, 0.75, 1, 1, 0.75) * 2


def test_selected_position_and_blur_update_the_worked_example():
    app = AppTest.from_string("from lectures.lec01.stripe_lab import render\nrender()").run()

    def panel():
        assert not app.exception
        return next(el.proto.body for el in app.markdown if 'class="l1-stripes"' in el.proto.body)

    assert "(0 + 6 × 1 + 0) ÷ 8 = <b>0.75</b>" in panel()
    assert "대비 1 → <b>0.5</b>" in panel()
    app.segmented_control(key="stripe_blur").set_value("강하게").run()
    assert "(1 + 2 × 1 + 1) ÷ 4 = <b>1</b>" in panel()
    assert "대비 1 → <b>0</b>" in panel()
    app.slider(key="stripe_position").set_value(5).run()
    assert "(0 + 2 × 1 + 1) ÷ 4 = <b>0.75</b>" in panel()
    assert "(1 + 2 × 0 + 1) ÷ 4 = <b>0.5</b>" in panel()
    app.segmented_control(key="stripe_blur").set_value("없음").run()
    assert panel().count("대비 1 → <b>1</b>") == 2
