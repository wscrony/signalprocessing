"""Shared assets for the Fourier experiments in Lecture 1."""

import json
from inspect import getsource
from pathlib import Path

import streamlit as st

from .wind import wind

HERE = Path(__file__).parent
PAGE = "lectures/lec01/fourier.py"
NOTEBOOK = HERE.parents[2] / "assets" / "lecture01" / "fourier.ipynb"

LABS = {
    "clock": "Clock & Winding",
    "code": "Python · 한 줄씩 실행",
    "compare": "2 Hz vs. 3 Hz",
    "sweep": "Frequency Sweep",
    "euler": "Euler’s Formula",
    "formula": "Fourier Transform",
    "why": "Frequency Matching",
    "offset": "DC Offset",
    "linear": "Linearity",
    "sum": "Sum & Mean",
    "time": "Observation Time",
    "phase": "Phase",
    "limit": "Infinite Interval",
    "inverse": "Inverse Transform",
    "dft": "DFT & FFT · NumPy",
    "mix": "Signal Mixing",
    "edit": "Frequency Filter",
    "image": "2D Image · NumPy",
    "quiz": "Quiz",
}


def fragment(key: str, *, include_example: bool = True) -> str:
    """Build the shared markup for a chapter or the full-length simulator."""
    if key not in LABS or key == "image":
        raise ValueError(key)
    body = (HERE / f"{key}.html").read_text(encoding="utf-8")
    if key == "code":
        payload = {
            "source": getsource(wind).splitlines(),
            "traces": {str(f): wind(f) for f in (3, 2, 2.5)},
        }
        body = body.replace("__WIND_DATA__", json.dumps(payload).replace("<", r"\u003c"))
    example = HERE / f"{key}.py.txt"
    if include_example and example.is_file():
        template = json.dumps(example.read_text(encoding="utf-8")).replace("<", r"\u003c")
        body += (HERE / "snippet.html").read_text(encoding="utf-8").replace("__TEMPLATE__", template)
    return body


def assets(*, scoped: bool = False) -> str:
    css = "\n".join((HERE / name).read_text(encoding="utf-8") for name in ("base.css", "lab.css"))
    if scoped:
        css = "#guided {" + css + "}"
    js = (HERE / "base.js").read_text(encoding="utf-8")
    return f"<style>{css}</style><script>{js}</script>"


def document(key: str, theme: str | None = None) -> str:
    """Serve the chosen experiment, with native MathML and no remote scripts."""
    mode = f' data-theme="{theme}"' if theme in ("light", "dark") else ""
    return (
        f'<!doctype html><html lang="ko"{mode}><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"{assets()}</head><body>{fragment(key)}</body></html>"
    )


def display(key: str) -> None:
    st.iframe(document(key, st.context.theme.type), height="content", alt=f"Fourier Lab · {LABS[key]}")


def link(key: str = "code", label: str = "Fourier Lab · Python 실습") -> None:
    st.page_link(PAGE, label=label, icon=":material/code:", query_params={"lab": key})


def downloads(*, script: bool = False) -> None:
    if script:
        st.download_button(
            "wind.py",
            (HERE / "wind.py").read_bytes(),
            file_name="wind.py",
            icon=":material/download:",
            mime="text/x-python",
            on_click="ignore",
        )
    st.download_button(
        "실습 Notebook",
        NOTEBOOK.read_bytes(),
        file_name=NOTEBOOK.name,
        icon=":material/download:",
        mime="application/x-ipynb+json",
        on_click="ignore",
    )
