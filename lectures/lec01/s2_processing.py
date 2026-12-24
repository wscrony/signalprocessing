"""Lecture 1, section 2: what signal processing is."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from sp import diagram as dg
from sp import dsp, quiz, signals, theme, ui

SYSTEMS = ["Gain", "Time shift", "Moving average", "First difference", "Echo"]


def _system_diagram() -> None:
    b = dg.text(34, 51, "x[n]", "t-math")
    b += dg.arrow(62, 46, 148, 46, "input")
    b += dg.box(150, 16, 190, 60, "System", "규칙 T{ · }", kind="bx-accent")
    b += dg.arrow(340, 46, 426, 46, "output")
    b += dg.text(456, 51, "y[n]", "t-math")
    dg.render(b, 500, 92, "input signal x[n]이 system을 지나 output signal y[n]이 되는 block diagram", max_width=560)


def _chain_diagram() -> None:
    y = 22
    b = dg.box(4, y, 132, 60, "물리 signal", "소리, 빛, 전압")
    b += dg.arrow(136, y + 30, 168, y + 30)
    b += dg.box(170, y, 96, 60, "Sensor", "전압으로")
    b += dg.arrow(266, y + 30, 298, y + 30)
    b += dg.box(300, y, 96, 60, "ADC", "숫자로")
    b += dg.arrow(396, y + 30, 448, y + 30, "x[n]", label_cls="t-math")
    b += dg.box(450, y, 190, 60, "Digital processor", "algorithm (프로그램)", kind="bx-accent")
    b += dg.arrow(640, y + 30, 692, y + 30, "y[n]", label_cls="t-math")
    b += dg.box(694, y, 96, 60, "DAC", "전압으로")
    b += dg.arrow(790, y + 30, 822, y + 30)
    b += dg.box(824, y, 132, 60, "출력", "스피커, 화면")
    b += dg.text(545, 108, "이 강의 시리즈가 다루는 부분", "t-sub")
    dg.render(
        b,
        960,
        118,
        "물리 signal이 sensor와 ADC를 거쳐 숫자열이 되고, digital processor가 처리한 뒤 "
        "DAC를 거쳐 다시 물리 signal로 나가는 흐름도",
        max_width=960,
    )


@st.fragment
def _systems() -> None:
    with ui.sim("System 맛보기: 규칙 하나가 signal을 어떻게 바꾸는가", "systems"):
        c1, c2 = st.columns([1, 2])
        source = c1.segmented_control(
            "Input signal",
            ["Test pattern", "ECG"],
            default="Test pattern",
            key="sys_src",
            required=True,
            persist_state="session",
        )
        system = c2.segmented_control(
            "System", SYSTEMS, default="Moving average", key="sys_kind", required=True, persist_state="session"
        )
        if source == "ECG":
            _, x, _ = signals.ecg(duration=2.0)
            n = np.arange(x.size)
            big = True
        else:
            n, x = signals.test_pattern()
            big = False

        p1, p2 = st.columns(2)
        if system == "Gain":
            a = p1.slider("배율 a", -2.0, 3.0, 2.0, 0.25, key="sys_gain", persist_state="session")
            y = a * x
            latex = rf"y[n] = a\,x[n], \qquad a = {a:g}"
            what = (
                "모든 값에 같은 수를 곱합니다. 소리라면 음량 조절입니다. $a$가 음수이면 위아래가 뒤집힙니다. "
                "모양은 그대로이고 크기만 바뀝니다."
            )
        elif system == "Time shift":
            n0 = p1.slider(
                "지연 n₀ (sample)",
                0,
                200 if big else 40,
                60 if big else 10,
                key=f"sys_delay_{big}",
                persist_state="session",
            )
            y = dsp.delay(x, n0)
            latex = rf"y[n] = x[n - n_0], \qquad n_0 = {n0}"
            what = (
                "모양은 그대로이고 $n_0$ sample만큼 늦게 나옵니다. Radar echo가 늦게 돌아오는 것이 바로 이 "
                "system입니다. 지연 시간이 곧 정보가 됩니다."
            )
        elif system == "Moving average":
            M = p1.slider(
                "평균 길이 M (sample)",
                1,
                41 if big else 15,
                9 if big else 5,
                key=f"sys_ma_{big}",
                persist_state="session",
            )
            y = dsp.causal_moving_average(x, M)
            latex = rf"y[n] = \frac{{1}}{{M}}\sum_{{k=0}}^{{M-1}} x[n-k], \qquad M = {M}"
            what = (
                "지금 값과 바로 앞 $M-1$개 값의 평균입니다. 급한 변화가 무뎌지고 뾰족한 spike가 낮아집니다. "
                "Noise 제거 section의 주인공입니다."
            )
        elif system == "First difference":
            y = dsp.first_difference(x)
            latex = r"y[n] = x[n] - x[n-1]"
            what = (
                "바로 앞 값과의 차이, 즉 변화량입니다. 값이 일정한 곳은 0이 되고 변하는 순간만 남습니다. "
                "'언제 변했는가'라는 정보를 꺼내는 system입니다."
            )
        else:
            D = p1.slider(
                "Echo 지연 D (sample)",
                30 if big else 5,
                250 if big else 40,
                120 if big else 20,
                key=f"sys_echo_d_{big}",
                persist_state="session",
            )
            a = p2.slider("Echo 세기 a", 0.1, 0.9, 0.6, 0.1, key="sys_echo_a", persist_state="session")
            y = dsp.add_echo(x, a, D)
            latex = rf"y[n] = x[n] + a\,x[n - D], \qquad a = {a:g},\ D = {D}"
            what = (
                "원래 signal에 늦고 약해진 복사본이 더해집니다. 통화할 때 내 목소리가 메아리로 들리는 것이 "
                "이것입니다. Distortion 보정 section에서 이 system을 거꾸로 되돌려 봅니다."
            )

        st.latex(latex)
        fig = theme.figure(
            height=420,
            rows=2,
            legend=False,
            xtitle="Sample 번호 n",
            row_titles=["Input x[n]", "Output y[n]"],
            vertical_spacing=0.1,
        )
        if big:
            theme.line(fig, n, x, "x[n]", theme.SIG, row=1)
            theme.line(fig, n, y, "y[n]", theme.OUT, row=2)
        else:
            theme.stems(fig, n, x, "x[n]", theme.SIG, row=1, size=6)
            theme.stems(fig, n, y, "y[n]", theme.OUT, row=2, size=6)
        theme.show(
            fig, "sys_plot", table=lambda: pd.DataFrame({"n": n, "x[n]": np.round(x, 4), "y[n]": np.round(y, 4)})
        )
        st.markdown(what)
    ui.try_it(
        [
            "Test pattern에 **Moving average**를 걸고 $M$을 키워 보세요. 계단의 모서리가 비탈이 되고, 하나뿐인 "
            "spike는 높이가 $1/M$배로 낮아지면서 옆으로 퍼집니다.",
            "**First difference**로 바꿔 보세요. 평평한 구간은 사라지고, 값이 바뀌는 순간에만 output이 생깁니다.",
            "Input을 ECG로 바꾸고 다시 First difference를 보세요. 가파른 R peak만 크게 남습니다. 심박수를 세는 "
            "장치가 이 성질을 이용합니다.",
        ],
        key="systems",
    )


Q_MA = quiz.Numeric(
    qid="l1_proc_ma",
    prompt="$x[n] = \\{3,\\ 0,\\ 6,\\ 9\\}$ ($n = 0, 1, 2, 3$)를 system "
    "$y[n] = \\frac{1}{3}\\big(x[n] + x[n-1] + x[n-2]\\big)$에 넣었습니다. $y[3]$은 얼마입니까?",
    answer=5.0,
    tol=0.01,
    step=0.5,
    fmt="%.2f",
    explain="$y[3] = \\frac{1}{3}(x[3] + x[2] + x[1]) = \\frac{1}{3}(9 + 6 + 0) = 5$입니다.",
    hint="$n = 3$을 식에 그대로 넣으면 필요한 값은 $x[3], x[2], x[1]$입니다.",
)
Q_PURPOSE = quiz.Choice(
    qid="l1_proc_purpose",
    prompt="Signal processing의 목적은 'signal의 특성을 바꾸는 것'과 'signal에서 정보를 꺼내는 것' 두 가지로 "
    "나눌 수 있습니다. 다음 중 **정보를 꺼내는 것**에 가장 가까운 일은 무엇입니까?",
    options=(
        "음악의 저음을 키우는 equalizer",
        "통화 음성에서 주변 소음을 줄이는 기능",
        "흐리게 찍힌 사진을 선명하게 만드는 기능",
        "ECG에서 1분당 심박수를 계산하는 기능",
    ),
    answer=3,
    explain="앞의 셋은 결과물이 여전히 소리나 image입니다. Signal의 특성을 바꾼 것입니다. 심박수 계산은 signal을 "
    "숫자 하나(72 bpm)로 바꿉니다. Signal 자체가 아니라 그 안에 담긴 정보가 결과물입니다.",
    hint="결과물이 여전히 signal인지, 아니면 signal에서 뽑아낸 값인지 생각해 보세요.",
)


def render() -> None:
    ui.key_idea(
        "**Signal processing은 signal을 조작해서 (1) 그 특성을 바꾸거나 (2) 그 안에 담긴 정보를 꺼내는 일입니다.** "
        "조작하는 규칙을 **system**이라 부르고, 요즘은 대부분 프로그램을 바꿔 끼울 수 있는 digital 장치가 그 일을 합니다.",
        key="proc",
    )

    ui.heading("System: signal을 넣으면 signal이 나오는 규칙", "개념")
    st.markdown(
        "Signal을 '조작한다'는 말을 그림으로 그리면 상자 하나가 됩니다. 왼쪽으로 **input** signal $x[n]$이 들어가고, "
        "상자 안의 규칙에 따라 계산된 **output** signal $y[n]$이 오른쪽으로 나옵니다."
    )
    _system_diagram()
    ui.formula(
        r"y[n] = T\{x[n]\}",
        key="system",
        symbols={
            "x[n]": "input signal",
            "y[n]": "output signal",
            r"T\{\cdot\}": "system. Input 전체를 받아 output을 만드는 규칙",
        },
    )
    st.markdown(
        "규칙은 간단한 식 하나일 수도 있고 긴 프로그램일 수도 있습니다. 아래에서 가장 기본적인 system 다섯 가지를 "
        "직접 걸어 보세요. 뒤 section들에서 쓰는 방법은 모두 이것들의 조합입니다."
    )
    _systems()

    ui.heading("누가 계산하는가: analog 회로에서 프로그램으로", "개념")
    st.markdown(
        "이런 조작은 세 가지 장치가 할 수 있습니다.\n\n"
        "- **Analog 전기 회로**: 저항, capacitor, 증폭기로 전압을 직접 다룹니다. 빠르지만 하는 일을 바꾸려면 "
        "회로를 다시 만들어야 합니다.\n"
        "- **전용 integrated circuit**: Signal processing 계산에 맞춰 설계한 chip입니다.\n"
        "- **컴퓨터**: 범용 processor에서 프로그램으로 계산합니다.\n\n"
        "뒤의 둘은 **프로그램을 바꿀 수 있다**는 것이 큰 장점입니다. 같은 장치가 상황에 따라 다른 algorithm을 "
        "돌릴 수 있습니다. 그러려면 signal을 먼저 숫자로 바꿔야 합니다."
    )
    _chain_diagram()
    st.markdown(
        "Sensor가 물리량을 전압으로 바꾸고, analog-to-digital converter(ADC)가 그 전압을 sampling해서 숫자열 "
        "$x[n]$으로 만듭니다. 그다음은 전부 숫자 계산입니다. 결과 $y[n]$이 소리나 화면으로 나가야 하면 "
        "digital-to-analog converter(DAC)가 다시 전압으로 바꿉니다. 거리나 속도 같은 정보가 목적이면 숫자인 채로 끝납니다."
    )

    ui.heading("어디에 쓰이는가", "개념")
    st.markdown(
        "Signal의 종류만큼 응용도 다양합니다. 눈에 띄지 않을 뿐, 거의 모든 전자 기기 안에서 돌아가고 있습니다.\n\n"
        "| 분야 | 예 | Signal processing이 하는 일 |\n|---|---|---|\n"
        "| Consumer electronics | 휴대전화 | 음성을 압축하고, 잡음을 줄이고, 전파에서 data를 되찾는다 |\n"
        "| Transportation | GPS, 항공기 추적 | 전파가 도착한 시간으로 위치를 계산한다 |\n"
        "| Medical | 영상 장비, ECG와 EEG monitoring | 측정값으로 몸속 image를 만들고, 심장과 뇌의 전기 활동을 살핀다 |\n"
        "| Military | Radar | 반사된 전파로 항공기나 미사일을 찾고 거리와 속도를 잰다 |\n"
        "| Remote sensing | 천문 관측 | 관측한 data로 image를 만들고 해석한다 |"
    )
    st.markdown(
        "이 많은 응용이 풀려는 문제는 크게 세 종류로 묶입니다. **Noise 제거**, **distortion 보정**, **정보 추출**입니다. "
        "다음 세 section에서 하나씩 직접 풀어 봅니다."
    )

    ui.heading("예제", "예제")
    with ui.example("예제. 세 가지 system의 output을 손으로 계산하기", expanded=True):
        x = np.array([1.0, 3.0, 2.0, 5.0, 4.0])
        d1 = dsp.delay(x, 1)
        df = dsp.first_difference(x)
        ma = dsp.causal_moving_average(x, 3)
        st.markdown(
            "$x[n] = \\{1,\\ 3,\\ 2,\\ 5,\\ 4\\}$ ($n = 0, \\dots, 4$)이고 $n < 0$에서는 $x[n] = 0$이라 합시다. "
            "세 system의 output을 구해 보세요."
        )
        table = pd.DataFrame(
            {
                "n": np.arange(5),
                "x[n]": x.astype(int),
                "Time shift: x[n−1]": d1.astype(int),
                "First difference: x[n] − x[n−1]": df.astype(int),
                "Moving average (M = 3)": [f"{v:.3f}".rstrip("0").rstrip(".") for v in ma],
            }
        )
        st.dataframe(table, hide_index=True)
        st.markdown(
            "**푸는 법.** 식에 $n$을 하나씩 넣습니다. 예를 들어 moving average의 $n = 3$은\n"
            f"$y[3] = \\tfrac{{1}}{{3}}(x[3] + x[2] + x[1]) = \\tfrac{{1}}{{3}}(5 + 2 + 3) = {ma[3]:.3f}$ 이고, "
            f"$n = 0$은 앞의 두 값이 0이므로 $y[0] = \\tfrac{{1}}{{3}}(1 + 0 + 0) = {ma[0]:.3f}$ 입니다. "
            "First difference의 $n = 2$는 $x[2] - x[1] = 2 - 3 = -1$로, 값이 줄어든 곳에서 음수가 나옵니다."
        )

    ui.heading("확인 문제", "확인")
    quiz.ask(Q_MA)
    quiz.ask(Q_PURPOSE)
