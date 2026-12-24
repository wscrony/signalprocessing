"""Lecture 1, section 0: the whole lecture on one screen."""

from __future__ import annotations

import numpy as np
import streamlit as st

from lectures.lec01 import common as cm
from sp import diagram as dg
from sp import dsp, theme, ui


def _concept_map() -> None:
    b = ""
    b += dg.box(10, 44, 160, 64, "세상의 물리량", "온도, 소리, 빛, 전압")
    b += dg.arrow(170, 76, 248, 76, "측정")
    b += dg.box(250, 44, 140, 64, "Signal", "x(t), x[n], f[m, n]")
    b += dg.arrow(390, 76, 438, 76)
    b += '<rect x="440" y="20" width="270" height="112" rx="6" class="bx-accent"/>'
    b += dg.text(575, 44, "Signal processing", "t-strong")
    b += dg.text(575, 68, "① Noise 제거", "t-sub")
    b += dg.text(575, 90, "② Distortion 보정", "t-sub")
    b += dg.text(575, 112, "③ 정보 추출", "t-sub")
    b += dg.arrow(710, 76, 758, 76)
    b += dg.box(760, 44, 190, 64, "원하는 결과", "깨끗한 signal, 숨은 정보")
    b += dg.box(440, 186, 270, 56, "Model", "사전 지식: 물리, 생물학")
    b += dg.arrow(575, 186, 575, 134)
    b += dg.text(586, 164, "무엇이 signal이고 무엇이 noise인지 정해 준다", "t-sub", anchor="start")
    b += '<rect x="10" y="270" width="940" height="42" rx="6" class="bx-ghost"/>'
    b += dg.text(
        480,
        296,
        "이 모든 것을 적는 언어는 수학: linear algebra (inner product), calculus, probability & statistics",
        "t-sub",
    )
    dg.render(
        b,
        960,
        322,
        "물리량을 측정한 signal이 signal processing을 거쳐 원하는 결과가 되고, "
        "model이 그 처리를 이끌며, 전체가 수학으로 기술된다는 개념도",
        max_width=960,
    )


def _mini_noise() -> None:
    t, s, x, _ = cm.ecg_case(sigma=0.12, seed=3, duration=1.9)
    y = dsp.moving_average(x, 7)
    fig = theme.figure(height=250, xtitle="시간 (s)")
    theme.line(fig, t, x, "측정한 ECG", theme.RAW, width=1, unit="mV")
    theme.line(fig, t, y, "처리 결과", theme.OUT, unit="mV")
    theme.show(fig, "ov_noise")


def _mini_distortion() -> None:
    f, g = cm.blur_case("gaussian", 1.6, 0.002, 1)
    fh = cm.restore_case("gaussian", 1.6, 0.002, 1, 1.6, 3e-4)
    crop = np.s_[0:92, 50:270]
    st.image(np.clip(g[crop], 0, 1), caption="관측한 image", width="stretch")
    st.image(np.clip(fh[crop], 0, 1), caption="복원 결과", width="stretch")


def _mini_extraction() -> None:
    case = cm.radar_case(60_000.0, 1.0, seed=5)
    us = 1e6
    fig = theme.figure(height=270, rows=2, xtitle="시간 (µs)", vertical_spacing=0.16)
    theme.line(fig, case["t"] * us, case["r"], "수신한 signal", theme.RAW, width=1, row=1, fmt=".2f")
    theme.line(fig, case["lag"] * us, case["c"], "송신 pulse와 닮은 정도", theme.OUT, row=2, fmt=".1f")
    theme.ref_vline(fig, case["tau_hat"] * us, f"거리 {case['range_hat'] / 1000:.1f} km", row=2, position="top right")
    fig.update_yaxes(showticklabels=False)
    theme.show(fig, "ov_extract")


def render() -> None:
    ui.key_idea(
        "1. **Signal**은 어떤 물리량이 시간이나 공간에 따라 변하는 모습이고, 수학에서는 함수로 다룹니다.\n"
        "2. **Signal processing**은 signal을 조작해서 그 특성을 바꾸거나 그 안의 정보를 꺼내는 일입니다. "
        "대표 문제는 noise 제거, distortion 보정, 정보 추출 세 가지입니다.\n"
        "3. 세 문제 모두 **model**에서 출발합니다. 무엇이 signal이고 무엇이 noise인지는 데이터가 아니라 "
        "우리가 가진 사전 지식이 정합니다.\n"
        "4. 이 모든 것을 적는 언어가 **수학**입니다. Linear algebra(특히 inner product), calculus, "
        "probability & statistics가 쓰입니다.",
        key="ov",
        label="이 강의의 결론 4가지",
    )

    ui.heading("전체 구조")
    _concept_map()
    st.markdown(
        "그림을 왼쪽에서 오른쪽으로 읽으면 이 강의의 순서와 같습니다. 먼저 signal이 무엇인지 정하고, "
        "그것을 처리해서 풀려는 문제 세 가지를 차례로 본 다음, 그 처리를 이끄는 model과 수학을 살펴봅니다."
    )

    ui.heading("Signal processing이 푸는 세 가지 문제")
    st.markdown(
        "아래 세 그림은 각 section의 simulator가 실제로 계산한 결과입니다. "
        "지금은 무슨 일이 일어나는지만 보고, 어떻게 하는지는 해당 section에서 직접 만져 보며 확인합니다."
    )
    c1, c2, c3 = st.columns(3, gap="large")
    with c1:
        st.markdown("#### ① Noise 제거")
        st.markdown("들쭉날쭉한 측정값에서 심장의 실제 전기 활동(ECG)만 남깁니다.")
        _mini_noise()
        ui.jump_button("Noise 제거로 가기", cm.KEY, cm.NOISE, "ov_go_noise")
    with c2:
        st.markdown("#### ② Distortion 보정")
        st.markdown("흐려진 image를, blur가 어떻게 생기는지 아는 지식으로 되돌립니다.")
        _mini_distortion()
        ui.jump_button("Distortion 보정으로 가기", cm.KEY, cm.DISTORTION, "ov_go_dist")
    with c3:
        st.markdown("#### ③ 정보 추출")
        st.markdown("Noise에 묻혀 보이지 않는 radar echo에서 비행기까지의 거리를 알아냅니다.")
        _mini_extraction()
        ui.jump_button("정보 추출로 가기", cm.KEY, cm.EXTRACTION, "ov_go_ext")
    ui.data_note("ECG, image, radar 신호는 모두 이 사이트가 만든 합성(simulated) 데이터입니다.")

    ui.heading("공부하는 순서")
    st.markdown(
        "| Section | 다루는 질문 | 끝나면 할 수 있는 것 |\n"
        "|---|---|---|\n"
        f"| {cm.SIGNAL} | Signal이란 무엇인가 | 주어진 signal의 독립 변수와 차원을 말하고 sample 수를 계산한다 |\n"
        f"| {cm.PROCESSING} | Signal processing이란 무엇인가 | 간단한 system의 output을 손으로 계산한다 |\n"
        f"| {cm.NOISE} | Noise를 어떻게 줄이나 | Moving average의 효과를 $\\sigma^2/M$과 SNR로 설명한다 |\n"
        f"| {cm.DISTORTION} | Distortion을 어떻게 되돌리나 | Echo를 식으로 제거하고, 역필터가 noise에 약한 이유를 말한다 |\n"
        f"| {cm.EXTRACTION} | 숨은 정보를 어떻게 꺼내나 | Time delay와 Doppler shift에서 거리와 속도를 계산한다 |\n"
        f"| {cm.MODEL} | 왜 model이 철학인가 | 복잡한 model이 항상 좋지는 않은 이유를 설명한다 |\n"
        f"| {cm.MATH} | 어떤 수학이 쓰이나 | Inner product를 계산하고 그 의미를 말한다 |\n"
        f"| {cm.SUMMARY}, {cm.QUIZ} | 제대로 이해했나 | 핵심 식을 정리하고 문제로 확인한다 |"
    )
    st.markdown(
        "각 section은 **개념 → 수식 → simulator → 예제 → 확인 문제** 순서로 되어 있습니다. "
        "Simulator는 slider를 움직이는 즉시 다시 계산하므로, 식을 읽은 뒤에는 꼭 값을 바꿔 가며 "
        "식이 말하는 대로 되는지 확인해 보세요."
    )
