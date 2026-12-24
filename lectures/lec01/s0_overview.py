"""Try a filter on the same ECG used later in the noise simulator."""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from lectures.lec01 import common as cm
from sp import dsp, ui

HERE = Path(__file__).parent
LABS = (
    ("noise", "잡음 제거", "심전도의 잔떨림을 줄입니다.", "파형 비교하기", cm.NOISE),
    ("dist", "왜곡 보정", "흐려진 글자를 선명하게 만듭니다.", "이미지 복원하기", cm.DISTORTION),
    ("ext", "정보 추출", "반사파로 거리를 알아냅니다.", "레이더 실험하기", cm.EXTRACTION),
)


def _ecg_data() -> str:
    # Score all six seconds as in s3. Send just the visible waveform and
    # margins, so all 21 slider positions work without a server round trip.
    t, clean, x, beats = cm.ecg_case(0.12, seed=0)
    first = round(beats[0] * cm.ECG_FS)
    sl = slice(cm.ECG_MARGIN, -cm.ECG_MARGIN)
    scores = [dsp.snr_db(clean[sl], dsp.moving_average(x, m)[sl]) for m in cm.MA_SIZES]
    start = cm.ECG_MARGIN
    count = int(cm.ECG_FS * 4) + 1
    return json.dumps(
        dict(
            samples=x[: count + 2 * start].round(6).tolist(),
            start=start,
            count=count,
            readings=[
                dict(n=i, time=f"{t[i]:.4f}", measured=f"{x[i]:.3f}", clean=f"{clean[i]:.3f}")
                for i in range(first - 2, first + 3)
            ],
            scores=[round(float(score), 2) for score in scores],
        ),
        separators=(",", ":"),
    )


def _lab_cards() -> None:
    st.html('<h2 class="l1-heading">신호 처리로 풀 수 있는 세 가지 문제</h2>')
    with st.container(key="l1-labs"):
        for col, (key, title, text, action, target) in zip(st.columns(3, gap="medium"), LABS):
            with col.container(key=f"l1-card-{key}"):
                svg = (HERE / f"{key}.svg").read_text(encoding="utf-8").replace("\n", " ")
                st.markdown(
                    f'<div class="l1-illustration">{svg}</div><div class="l1-description">'
                    f"<h3>{title}</h3><p>{text}</p></div>",
                    unsafe_allow_html=True,
                )
                st.button(
                    action,
                    key=f"ov_go_{key}",
                    on_click=ui._goto,
                    args=(cm.KEY, target),
                    icon=":material/arrow_forward:",
                    icon_position="right",
                    type="tertiary",
                )


def render() -> None:
    template = (HERE / "ecg.html").read_text(encoding="utf-8")
    st.html(template.replace("__DATA__", _ecg_data()), unsafe_allow_javascript=True)
    _lab_cards()
    with st.container(key="l1-path"):
        ui.heading("공부하는 순서")
        st.markdown(
            "**01　신호를 읽습니다.** 시간에 따라 변하는 전압이나 위치마다 다른 밝기를 함수로 나타냅니다. "
            "연속된 곡선에서 일정한 간격으로 값을 읽고, 그 숫자들을 평균 내 봅니다.\n\n"
            "**02　세 가지 문제를 풉니다.** 심전도의 잡음, 흐려진 사진, 레이더의 반사파를 다룹니다. "
            "슬라이더를 움직인 뒤 무엇이 좋아지고 무엇이 사라졌는지 비교해 보세요.\n\n"
            "**03　결과를 설명합니다.** 신호가 어떻게 생겼는지에 대한 가정을 **모델**이라고 합니다. "
            "가정을 바꾸면 결과가 어떻게 달라지는지 살펴보고, 내적과 미적분, 확률로 원리를 정리합니다. "
            "마지막에는 16문제로 확인합니다."
        )
