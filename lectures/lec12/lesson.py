"""Lecture 12. Frequency response of discrete-time LTI systems."""

import numpy as np
import streamlit as st

from sp import quiz, theme
from sp.lesson import Lesson, Topic


def fir_response(taps, omega):
    """Evaluate the finite DTFT at scalar or array-valued angles."""
    return np.exp(-1j * np.asarray(omega)[..., None] * np.arange(len(taps))) @ np.asarray(taps)


def delay_lab():
    f = st.slider("입력 주파수 (Hz)", 1, 7, 2, key="l12a_f", persist_state="session")
    d = st.slider("지연 D (표본)", 0, 16, 2, key="l12a_d", persist_state="session")
    st.caption("표본화 주파수는 16 Hz입니다. 입력은 관찰 전부터 계속 진동합니다.")
    n = np.arange(25)
    w = 2 * np.pi * f / 16
    x = np.cos(w * n)
    y = np.cos(w * (n - d))
    pred = np.real(np.exp(-1j * w * d) * np.exp(1j * w * n))
    fig = theme.figure(height=300, xtitle="표본 번호 n", ytitle="진폭")
    theme.line(fig, n, x, "입력", theme.SIG)
    theme.line(fig, n, y, "직접 지연한 출력", theme.OUT, width=3)
    theme.dots(fig, n, pred, "위상으로 예측", theme.AUX, size=7)
    theme.show(fig, "l12a_delay", table=lambda: {"n": n, "입력": x, "지연": y, "예측": pred})
    angle = -360 * f * d / 16
    st.markdown(
        f"실제 지연은 **{d / 16:g}초**, 누적 위상 변화는 **{angle:g}°**입니다. "
        f"주황색 선의 표본과 청록색 점의 최대 차이는 **{abs(y - pred).max():.2e}**입니다."
    )
    if d and (f * d) % 16 == 0:
        st.info("지연이 한 주기의 정수배입니다. 이 주파수 하나만 관찰하면 지연된 출력과 입력을 구별할 수 없습니다.")
    elif (f * d) % 16 == 8:
        st.info("반 주기의 홀수배만큼 늦었습니다. 모든 표본에서 출력의 부호가 입력과 반대입니다.")
    else:
        st.caption("선은 이산 표본 사이의 위치를 비교하기 위한 보조선입니다. 진폭 배율은 1입니다.")


def phasor_lab():
    ratio = st.slider("정규화한 각주파수 ω/π", 0.0, 1.0, 0.5, 0.05, key="l12b_w", persist_state="session")
    b = st.select_slider(
        "두 번째 항의 계수 b", [-1.0, -0.5, 0.0, 0.5, 1.0], value=1.0, key="l12b_b", persist_state="session"
    )
    w = np.pi * ratio
    result = fir_response([1, b], w)
    fig = theme.figure(height=315, xtitle="실수부", ytitle="허수부", hover="closest")
    for start, end, name, c, dash in [
        (0, 1, "직접음", theme.SIG, None),
        (1, result, "한 칸 지연", theme.AUX, None),
        (0, result, "두 항의 합", theme.OUT, "dash"),
    ]:
        theme.line(fig, [start.real, end.real], [start.imag, end.imag], name, c, width=3, dash=dash)
    theme.dots(fig, [result.real], [result.imag], "H", theme.OUT, size=10, showlegend=False)
    fig.update_xaxes(range=[-0.35, 2.35])
    fig.update_yaxes(range=[-1.15, 1.15], scaleanchor="x", scaleratio=1)
    theme.show(fig, "l12b_vector")
    phase = f"{np.angle(result, deg=True):.1f}°" if abs(result) > 1e-12 else "정의되지 않음"
    st.markdown(f"출력 진폭 배율은 **{abs(result):.3f}**, 위상 변화는 **{phase}**입니다.")
    u = np.linspace(0, 1, 401)
    spectrum = abs(fir_response([1, b], np.pi * u))
    fig = theme.figure(height=235, xtitle="각주파수 ω/π", ytitle="|H|")
    theme.line(fig, u, spectrum, "전체 주파수", theme.SIG)
    theme.dots(fig, [ratio], [abs(result)], "선택한 주파수", theme.OUT, size=11)
    fig.update_yaxes(range=[-0.08, 2.08])
    theme.show(fig, "l12b_sweep")
    if abs(result) < 1e-12:
        st.info("두 항의 길이가 같고 방향이 반대입니다. 합이 0이므로 남은 파형의 위상을 정할 수 없습니다.")
    else:
        st.caption("위 그림에서 원점부터 합의 끝점까지 잰 거리가 아래 주황색 점의 높이입니다.")


def mixture_lab():
    m = st.slider("평균에 넣을 표본 수 M", 1, 12, 4, key="l12c_m", persist_state="session")
    startup = st.toggle("0번 표본부터 입력 시작", value=True, key="l12c_start", persist_state="session")
    n = np.arange(33)
    taps = np.ones(m) / m
    w = np.array([np.pi / 8, np.pi / 2])
    gains = fir_response(taps, w)

    def input_at(k):
        return np.cos(k * w[0]) + np.cos(k * w[1])

    x = input_at(n)
    history = np.arange(-m + 1, len(n))
    full = input_at(history)
    if startup:
        full[history < 0] = 0
    y = np.convolve(full, taps, "valid")
    steady = np.real(np.exp(1j * np.outer(n, w)) @ gains)
    fig = theme.figure(height=360, rows=2, row_titles=["입력", "출력"], xtitle="표본 번호 n")
    theme.stems(fig, n, x, "두 진동의 합", theme.SIG, row=1)
    theme.line(fig, n, steady, "정상상태 예측", theme.AUX, row=2)
    theme.dots(fig, n, y, "실제 평균", theme.OUT, row=2)
    if startup and m > 1:
        theme.band(fig, -0.5, m - 1.5, color=theme.OUT, row=2)
    theme.show(fig, "l12c_mixture", table=lambda: {"n": n, "입력": x, "실제 평균": y, "정상상태": steady})
    st.markdown(
        f"주기 16인 성분은 원래 진폭의 **{abs(gains[0]):.3f}배**, 주기 4인 성분은 **{abs(gains[1]):.3f}배**가 됩니다."
    )
    first = m - 1 if startup else 0
    st.caption(
        f"{first}번부터는 모든 평균 창이 실제 입력으로 채워집니다. 이후 예측과 계산의 최대 차이는 {abs(y[first:] - steady[first:]).max():.2e}입니다."
    )
    if startup and m > 1:
        st.info("색칠한 구간에서는 0번 이전의 값이 0입니다. 오래전부터 진동한 경우의 예측과 달라질 수 있습니다.")


LESSON = Lesson(
    number=12,
    title="어떤 주파수가 살아남을까?",
    lead="같은 필터를 통과해도 느린 진동은 남고 빠른 진동은 사라질 수 있습니다. 한 번에 한 주파수씩 넣어 그 이유를 찾습니다.",
    topics=(
        Topic(
            title="지연을 위상으로 읽기",
            idea="LTI 시스템에 오래전부터 이어진 복소 지수 신호를 넣으면 같은 주파수의 신호에 복소수 하나를 곱한 결과가 나옵니다.",
            theory=r"복소 지수 $e^{j\omega n}$은 단위원을 매 표본마다 $\omega$라디안만큼 회전하는 점입니다. 실수부는 코사인입니다. **직류(DC)**는 $\omega=0$에서 각도가 변하지 않는 상수 입력입니다. 이때 모든 지연의 회전 인자는 1이어서 계수를 더한 값의 절댓값이 진폭 배율입니다. 나이퀴스트 주파수는 $\omega=\pi$로 한 칸마다 반 바퀴 돕니다. "
            r"안정한 이산 시간 LTI 시스템에서 이 점에 곱해지는 복소수를 **주파수 응답**이라 부릅니다. 순수 지연에서는 회전 각도만 달라집니다.",
            formula=r"H(e^{j\omega})=e^{-j\omega D},\qquad \omega=2\pi f/f_s",
            symbols={
                r"D": "지연 표본 수",
                r"f,\,f_s": "입력 주파수와 표본화 주파수 (Hz)",
                r"\omega": "한 표본당 각도 (rad/표본)",
                r"j": r"제곱하면 $-1$인 허수 단위",
            },
            steps=(
                r"입력을 $D$칸 늦추면 $e^{j\omega(n-D)}$입니다.",
                r"지수 법칙으로 $e^{-j\omega D}e^{j\omega n}$을 얻습니다. 앞의 인수는 시각과 무관합니다.",
                r"실수부를 취하면 $\cos(\omega n-\omega D)$입니다. 위상 변화는 $-\omega D$이고 진폭은 그대로입니다.",
            ),
            example=r"$f_s=16$ Hz, $f=2$ Hz라면 한 표본당 각도는 $\pi/4$입니다. 두 칸 늦추면 위상이 $-\pi/2$만큼 바뀝니다. 0번 표본은 원래 1에서 0으로 바뀝니다.",
            lab_title="시간을 늦춘 값과 위상으로 예측한 값을 겹쳐 보세요",
            lab=delay_lab,
            tasks=(
                "2 Hz에서 지연을 0, 4, 8로 바꾸며 부호가 뒤집히는 때와 파형이 겹치는 때를 찾으세요.",
                "지연을 8로 유지하고 주파수를 3 Hz로 바꾸세요. 같은 지연인데 왜 결과가 달라질까요?",
            ),
            check=quiz.Numeric(
                "l12_delay",
                "표본화 주파수가 24 Hz입니다. 2 Hz 신호를 3표본 늦추면 누적 위상 변화는 몇 도입니까? 부호까지 쓰세요.",
                -90,
                0.01,
                "표본마다 30°씩 회전하므로 3칸 지연은 −90°입니다.",
                unit="도",
                hint="한 주기의 지연은 −360°입니다.",
            ),
        ),
        Topic(
            title="두 벡터가 만드는 주파수 응답",
            idea="임펄스 응답의 각 항을 회전하는 벡터로 그립니다. 벡터를 합한 뒤 그 길이를 재면 진폭 배율을 알 수 있습니다.",
            theory=r"일반적인 LTI 시스템은 크기와 지연이 다른 응답들을 더합니다. $h$가 절대합 가능하면 아래 급수가 수렴합니다. "
            r"실수 계수에 대해 진폭 $A$의 코사인은 출력에서 진폭 $A|H|$, 위상 변화 $\arg H$를 갖습니다. 단, $H=0$에서는 위상을 정의할 수 없습니다.",
            formula=r"H(e^{j\omega})=\sum_k h[k]e^{-j\omega k}",
            symbols={
                r"h[k]": "k칸 늦은 입력에 곱할 계수",
                r"|H|": "진폭 배율",
                r"\arg H": "합 벡터가 실수축과 이루는 각",
            },
            steps=(
                r"합성곱 $\sum_k h[k]x[n-k]$에 $x[n]=e^{j\omega n}$을 대입합니다.",
                r"모든 항에서 $e^{j\omega n}$을 꺼냅니다. 남는 합은 임펄스 응답의 이산 시간 푸리에 변환입니다.",
                r"$h=[1,b]$이면 $H=1+be^{-j\omega}$입니다. 실수부와 허수부를 제곱해 더하면 $|H|^2=1+b^2+2b\cos\omega$입니다.",
            ),
            example=r"$b=1$, $\omega=\pi/2$로 두면 $H=1-j$입니다. 길이는 $\sqrt{2}$, 각은 $-45^\circ$입니다. $\omega=\pi$에서는 $1+(-1)=0$입니다.",
            lab_title="지연된 벡터가 돌아갈 때 합의 길이를 추적하세요",
            lab=phasor_lab,
            tasks=(
                "b를 1로 놓고 각주파수를 0에서 π까지 움직이세요. 주황색 점이 0에 도달하는 순간을 찾으세요.",
                "b를 −1로 바꾸고 양 끝을 비교하세요. 이제 일정한 입력은 어떻게 될까요?",
            ),
            check=quiz.Numeric(
                "l12_gain",
                r"0번부터 임펄스 응답이 $h=[1,-0.5]$이고 나머지는 0입니다. $\omega=\pi$에서 진폭 배율은 얼마입니까?",
                1.5,
                0.001,
                r"$1-0.5e^{-j\pi}=1.5$입니다.",
                hint=r"$e^{-j\pi}=-1$입니다.",
                fmt="%.3f",
            ),
        ),
        Topic(
            title="두 주파수와 시작 구간",
            idea="주파수마다 진폭과 위상을 바꾼 뒤 더하면 정상상태 출력을 구합니다. 입력을 켠 직후에는 필터가 기억하는 과거가 다를 수 있습니다.",
            theory=r"현재와 직전 $M-1$개 표본의 평균을 내는 필터를 사용합니다. 주기가 4인 진동과 16인 진동을 함께 넣으면 한 창 안에 든 회전 수가 다릅니다. "
            "창에 정수 개의 완전한 주기가 들어가는 진동은 평균에서 사라집니다. 여기서는 평균이 0인 두 코사인을 사용합니다.",
            formula=r"H_M(e^{j\omega})=\frac1M\sum_{k=0}^{M-1}e^{-j\omega k}",
            symbols={r"M": "평균에 쓰는 표본 수", r"H_M": "길이 M인 이동평균의 주파수 응답"},
            steps=(
                r"각 탭의 가중치가 $1/M$이므로 길이가 같은 벡터 $M$개를 더합니다.",
                r"$e^{-j\omega}\ne1$일 때 등비합은 $(1-e^{-jM\omega})/[M(1-e^{-j\omega})]$입니다. 분모와 분자가 모두 0이면 원래 합에서 직접 1을 얻습니다.",
                r"0번부터 입력을 켜면 처음 $M-1$개 출력에 0번 이전의 0이 쓰입니다. $n\ge M-1$부터 두 코사인의 정상상태 계산과 일치합니다.",
            ),
            example=r"$M=4$이고 $\omega=\pi/2$이면 벡터 합은 $(1-j-1+j)/4=0$입니다. 이 코사인 하나만 0번부터 켜면 첫 출력은 $(1+0+0+0)/4=0.25$이고 3번부터 0입니다. 영상 실험에서는 코사인 두 개를 함께 켭니다. 첫 입력이 $1+1=2$이므로 같은 네 칸 평균의 첫 출력도 $2/4=0.5$로 달라집니다.",
            lab_title="짧은 주기를 지우고 시작 부분의 차이를 찾으세요",
            lab=mixture_lab,
            tasks=(
                "M을 3, 4, 8로 바꾸며 주기 4인 진동이 사라지는 설정을 찾으세요.",
                "M을 8로 놓고 입력 시작 스위치를 바꾸세요. 주황색 점이 예측과 달라질 수 있는 구간을 세어 보세요.",
            ),
            check=quiz.Numeric(
                "l12_start",
                "길이 9의 인과적 이동평균에 0번부터 입력을 켭니다. 음수 번호의 표본을 처음으로 전혀 쓰지 않는 출력 번호는 얼마입니까?",
                8,
                0.001,
                "8번 창은 0번부터 8번까지를 사용합니다.",
                hint="현재 표본도 창에 들어갑니다.",
            ),
        ),
    ),
    questions=(
        quiz.Numeric(
            "l12_q1",
            r"800 Hz로 표본화한 100 Hz 진동의 $\omega/\pi$는 얼마입니까?",
            0.25,
            0.001,
            "2×100/800=0.25입니다.",
            hint="표본당 회전 수에 2를 곱하세요.",
            fmt="%.3f",
        ),
        quiz.Choice(
            "l12_q2",
            "한 표본 순수 지연의 진폭 응답은 어느 것입니까?",
            ("주파수와 함께 증가", "모든 주파수에서 1", "DC에서 0", "나이퀴스트에서 0"),
            1,
            r"$|e^{-j\omega}|=1$입니다.",
            hint="복소평면에서 지연된 벡터의 길이를 보세요.",
        ),
        quiz.Numeric(
            "l12_q3",
            r"$h=[1,2,1]$일 때 DC 진폭 배율은 얼마입니까?",
            4,
            0.001,
            "모든 회전 인수가 1이므로 1+2+1=4입니다.",
            hint="DC는 각주파수 0입니다.",
        ),
        quiz.Choice(
            "l12_q4",
            "주파수 응답이 정확히 0인 주파수에서 위상 변화는 어떻게 됩니까?",
            ("항상 0도", "항상 90도", "정의할 수 없다", "항상 180도"),
            2,
            "길이 0인 벡터에는 방향이 없습니다.",
            hint="합 벡터의 끝이 원점입니다.",
        ),
        quiz.Numeric(
            "l12_q5",
            r"$h=[1,0,1]$입니다. $0<\omega\le\pi$에서 처음으로 진폭 응답이 0이 되는 $\omega/\pi$는 얼마입니까?",
            0.5,
            0.001,
            r"$1+e^{-2j\omega}=0$이려면 첫 양의 해는 $2\omega=\pi$입니다.",
            level="상",
            hint="가운데 0 때문에 두 번째 유효 항은 두 칸 지연됩니다.",
            fmt="%.3f",
        ),
        quiz.Numeric(
            "l12_q6",
            "기본 주기가 각각 4표본과 6표본인 두 단위 코사인을 모두 정상상태에서 제거하는 가장 짧은 이동평균의 길이는 얼마입니까?",
            12,
            0.001,
            "창 길이가 4와 6의 공배수여야 합니다. 가장 작은 값은 12입니다.",
            level="상",
            unit="표본",
            hint="두 회전이 모두 닫히는 첫 창을 찾으세요.",
        ),
    ),
    summary=(
        "진폭은 주파수 응답의 크기로, 위상 변화는 각도로 읽습니다. 크기가 0이면 위상은 정의되지 않습니다.",
        "임펄스 응답의 각 항에 지연에 따른 회전을 적용하고 더하면 주파수 응답을 얻습니다.",
        "작동 초기에는 입력의 과거 이력이 정상상태 예측과 다를 수 있습니다.",
    ),
    references=(
        (
            "MIT OpenCourseWare · Signals and Systems, Lecture 9. Frequency Response",
            "https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/resources/lecture-9-frequency-response/",
        ),
    ),
)
