"""Small helpers in sp.ui and the hooks the stylesheet depends on."""

from pathlib import Path

import pytest

from sp import course, ui

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "sp" / "style.css").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("value", "digits", "expected"),
    [
        (1.9e8, 1, "1.9 × 10⁸"),
        (3.2e-5, 1, "3.2 × 10⁻⁵"),
        (-4.56e12, 2, "−4.56 × 10¹²"),
        (1.0, 1, "1.0 × 10⁰"),
        (9.96e9, 1, "1.0 × 10¹⁰"),
    ],
)
def test_sci_formats_powers_of_ten(value, digits, expected):
    assert ui.sci(value, digits) == expected


def test_fmt_db_and_num():
    assert ui.fmt_db(-3.21) == "−3.2 dB"
    assert ui.fmt_db(float("inf")) == "∞ dB"
    assert ui.num(1234567) == r"1\,234\,567"


def test_slug_is_stable_and_depends_on_the_labels():
    assert ui._slug("a", "b") == ui._slug("a", "b")
    assert ui._slug("a", "b") != ui._slug("a", "c")
    assert ui._slug("a", "b").isalnum() and len(ui._slug("a", "b")) == 8


@pytest.mark.parametrize(
    "hook",
    [
        "st-key-metrics-",
        "st-key-metrics-n3-",
        "st-key-metrics-n4-",
        "st-key-metrics-n5-",
        "st-key-metrics-n6-",
        "st-key-split-",
        "st-key-splitwide-",
        "st-key-hero",
        "st-key-keyidea-",
        "st-key-tryit-",
        "st-key-formula-",
        "st-key-step-",
        "st-key-sim-",
        "sp-diagram-wrap",
        "--sp-minw",
    ],
)
def test_stylesheet_has_the_hooks_the_helpers_emit(hook):
    """ui.py and diagram.py build these class names; the layout rules hang on them."""
    assert hook in CSS


def test_stylesheet_braces_balance():
    assert CSS.count("{") == CSS.count("}")


def test_readme_names_the_deployed_site():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert course.SITE_URL in readme
    assert "signalprocessing.streamlit.app" not in readme
