"""Shared moving-window visualization for centered means and radar correlation."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import streamlit as st


def animate(key: str, signal: np.ndarray, width: int, *, pulse: np.ndarray | None = None) -> None:
    """Send only complete windows. A mean is indexed by its center, a match by its start."""
    windows = np.lib.stride_tricks.sliding_window_view(signal, width)
    values = windows.mean(axis=1) if pulse is None else windows @ pulse
    data = dict(
        x=signal.tolist(),
        width=int(width),
        y=values.tolist(),
        pulse=pulse.tolist() if pulse is not None else None,
    )
    template = Path(__file__).with_name("window.html").read_text(encoding="utf-8")
    with st.container(key=key):
        st.html(template.replace("__DATA__", json.dumps(data)), unsafe_allow_javascript=True)
