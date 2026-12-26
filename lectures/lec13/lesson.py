"""Lecture 13. Pole-zero geometry, convergence and notch filters."""

import numpy as np
import streamlit as st

from sp import quiz, theme
from sp.lesson import Lesson, Topic


def unit_circle():
    theta = np.linspace(0, 2 * np.pi, 361)
    fig = theme.figure(height=375, xtitle="실수부", ytitle="허수부", hover="closest")
    theme.line(fig, np.cos(theta), np.sin(theta), "단위원", theme.RAW, dash="dot")
    fig.update_xaxes(range=[-1.35, 1.35], dtick=0.5)
    fig.update_yaxes(range=[-1.35, 1.35], dtick=0.5, scaleanchor="x", scaleratio=1)
    return fig


def geometry_lab():
    p = st.slider("극점 후보 p", -0.9, 0.9, 0.7, 0.1, key="l13a_p", persist_state="session")
    b = st.slider("영점 후보 b", -1.0, 1.0, -1.0, 0.1, key="l13a_b", persist_state="session")
    ratio = st.slider("단위원 위 각도 ω/π", 0.0, 1.0, 0.5, 0.05, key="l13a_angle", persist_state="session")
    z = np.exp(1j * np.pi * ratio)
    fig = unit_circle()
    if p != b:
        for point, name, color, symbol in [(p, "극점", theme.OUT, "x"), (b, "영점", theme.SIG, "circle-open")]:
            theme.line(fig, [point, z.real], [0, z.imag], name + " 거리", color, showlegend=False)
            theme.dots(fig, [point], [0], name, color, size=14, symbol=symbol)
    theme.dots(fig, [z.real], [z.imag], "평가점", theme.AUX, size=10)
    theme.show(fig, "l13a_geometry")
    if p == b:
        st.info("같은 인수가 약분되어 H(z) = 1입니다. 약분한 입출력 전달함수에는 이 극점과 영점이 남지 않습니다.")
    else:
        st.markdown(
            f"**영점 거리 ÷ 극점 거리** = {abs(z - b):.3f} ÷ {abs(z - p):.3f} ≈ **{abs(z - b) / abs(z - p):.3f}**"
        )
    u = np.linspace(0, 1, 401)
    points = np.exp(1j * np.pi * u)
    gain = abs((points - b) / (points - p))
    fig = theme.figure(height=235, xtitle="각주파수 ω/π", ytitle="진폭 배율")
    theme.line(fig, u, gain, "주파수 응답의 크기", theme.SIG)
    theme.dots(fig, [ratio], [abs((z - b) / (z - p))], "거리의 비", theme.OUT, size=12)
    fig.update_yaxes(rangemode="tozero")
    theme.show(fig, "l13a_gain")


def bilateral_impulse(a, n, right):
    """Two possible sequences for z/(z-a), a nonzero."""
    return np.where(n >= 0, a**n, 0.0) if right else np.where(n < 0, -(a**n), 0.0)


def roc_lab():
    a = st.select_slider("극점 a", [0.6, 0.8, 1.0, 1.2, 1.4], value=1.2, key="l13b_a", persist_state="session")
    side = st.radio(
        "응답의 방향",
        ["오른쪽 (0번부터)", "왼쪽 (−1번까지)"],
        horizontal=True,
        key="l13b_side",
        persist_state="session",
    )
    right = side.startswith("오른쪽")
    n = np.arange(-10, 11)
    h = bilateral_impulse(a, n, right)
    fig = theme.figure(height=245, xtitle="표본 번호 n", ytitle="h[n]", legend=False)
    theme.stems(fig, n, h, "임펄스 응답", theme.SIG)
    theme.show(fig, "l13b_response", table=lambda: {"n": n, "h[n]": h})
    st.caption("양쪽 끝 바깥의 값도 식에 따라 계속 이어집니다. 그래프의 세로축은 응답에 맞춰 바뀝니다.")
    fig = theme.figure(height=155, xtitle="반지름 |z|", legend=False, hover=False)
    lo, hi = (a, 1.8) if right else (0, a)
    theme.band(fig, lo, hi, color=theme.AUX, opacity=0.25)
    theme.line(fig, [lo, hi], [0, 0], "수렴 구간", theme.AUX, width=5)
    theme.dots(fig, [a], [0], "제외한 경계", theme.OUT, size=12, symbol="x")
    theme.dots(fig, [1], [0.32], "단위원", theme.SIG, size=10)
    fig.add_annotation(x=1, y=0.32, text="단위원", showarrow=False, yshift=16)
    fig.update_xaxes(range=[0, 1.8], dtick=0.2)
    fig.update_yaxes(visible=False, range=[-0.3, 0.95])
    theme.show(fig, "l13b_roc")
    stable = a < 1 if right else a > 1
    relation = f"|z| > {a:g}" if right else f"|z| < {a:g}"
    st.markdown(
        f"수렴 영역은 **{relation}**입니다. " + ("오른쪽으로 무한히 이어집니다." if right else "원점을 포함합니다.")
    )
    if stable:
        st.success(f"단위원을 포함하므로 BIBO 안정입니다. 응답의 절댓값 합은 {1 / abs(1 - a):.3f}입니다.")
    else:
        st.warning("단위원을 포함하지 않아 BIBO 불안정입니다. 극점이 놓인 경계는 수렴 영역에 들어가지 않습니다.")


def notch(omega, center, radius):
    """Unnormalised second-order notch with conjugate unit-circle zeros."""
    delay = np.exp(-1j * np.asarray(omega))
    return (1 - 2 * np.cos(center) * delay + delay**2) / (
        1 - 2 * radius * np.cos(center) * delay + (radius * delay) ** 2
    )


def notch_lab():
    f = st.slider("제거할 주파수 (Hz)", 10, 90, 50, 5, key="l13c_f", persist_state="session")
    r = st.select_slider(
        "극점 반지름 r", [0.5, 0.7, 0.85, 0.95, 0.99], value=0.85, key="l13c_r", persist_state="session"
    )
    w0 = 2 * np.pi * f / 200
    z = np.exp(1j * np.array([w0, -w0]))
    fig = unit_circle()
    for radius, name, color, symbol in [(1, "영점", theme.SIG, "circle-open"), (r, "극점", theme.OUT, "x")]:
        theme.dots(fig, radius * z.real, radius * z.imag, name, color, size=16 if radius == 1 else 10, symbol=symbol)
    theme.show(fig, "l13c_poles")
    freq = np.linspace(0, 100, 2001)
    curve = abs(notch(2 * np.pi * freq / 200, w0, r))
    marks = np.array([f, f + 5])
    levels = abs(notch(2 * np.pi * marks / 200, w0, r))
    fig = theme.figure(height=245, xtitle="주파수 (Hz)", ytitle="진폭 배율")
    theme.line(fig, freq, curve, "필터 응답", theme.SIG)
    theme.dots(fig, marks, levels, "두 시험 주파수", theme.OUT, size=10)
    theme.show(fig, "l13c_notch")
    st.markdown(
        f"**{f} Hz**의 배율은 **{levels[0]:.3f}**, 불과 5 Hz 떨어진 **{f + 5} Hz**의 배율은 **{levels[1]:.3f}**입니다."
    )
    st.caption(
        f"표본화 주파수는 200 Hz입니다. 통과 대역의 이득을 1로 따로 맞추지 않았습니다. "
        f"극점의 반지름을 기준으로 진동의 감쇠 포락선이 1%로 줄어들기까지 약 {np.log(0.01) / np.log(r):.1f}표본이 걸립니다."
    )


LESSON = Lesson(
    number=13,
    title="극점과 영점으로 필터를 읽는 법",
    lead="50 Hz 간섭만 지우고 55 Hz 신호는 살릴 수 있을까요? 복소평면에 놓은 몇 개의 점으로 주파수 선택성과 안정성을 예측합니다.",
    topics=(
        Topic(
            title="단위원에서 두 거리 재기",
            idea="전달함수를 인수분해하면 단위원 위 한 점에서 영점까지의 거리와 극점까지의 거리로 진폭 배율을 읽을 수 있습니다.",
            theory=r"임펄스 응답의 양방향 Z 변환 $H(z)=\sum_n h[n]z^{-n}$을 **시스템 함수**라 합니다. "
            r"초기 상태가 0이고 변환이 수렴하는 곳에서 $Y(z)=H(z)X(z)$입니다. "
            r"공통인수를 약분한 유리식에서 분자의 근이 영점, 분모의 근이 극점입니다. 먼저 $|p|<1$인 인과적 시스템으로 단위원이 수렴 영역 안에 있다고 가정합니다.",
            formula=r"H(z)=\frac{z-b}{z-p},\qquad |H(e^{j\omega})|=\frac{|e^{j\omega}-b|}{|e^{j\omega}-p|}",
            symbols={
                r"z": "복소평면에서 값을 평가할 점",
                r"b,\,p": "서로 다른 경우 각각 영점과 극점",
                r"e^{j\omega}": "반지름이 1이고 각도가 ω인 점",
            },
            steps=(
                r"차분식 $y[n]-p\,y[n-1]=x[n]-b\,x[n-1]$을 Z 변환합니다. 한 칸 지연에는 $z^{-1}$이 곱해집니다.",
                r"양변을 정리하면 $H(z)=(1-bz^{-1})/(1-pz^{-1})$입니다. 분자와 분모에 $z$를 곱합니다.",
                r"$z=e^{j\omega}$를 넣고 절댓값을 취합니다. 복소수의 차에 절댓값을 씌우면 두 점 사이 거리입니다.",
            ),
            example=r"$p=0.5$, $b=-1$입니다. DC의 평가점은 $z=1$이므로 배율은 $2/0.5=4$입니다. $\omega=\pi$의 평가점은 $-1$이므로 영점까지의 거리가 0이고 배율도 0입니다.",
            lab_title="평가점을 움직여 거리와 진폭 배율을 비교하세요",
            lab=geometry_lab,
            tasks=(
                "p를 0.5, b를 −1로 두세요. 각도를 0에서 π까지 움직이며 배율이 0이 되는 위치를 찾으세요.",
                "p와 b를 모두 0.5로 바꾸세요. 약분한 뒤 아래 그래프에 봉우리가 남을까요?",
            ),
            check=quiz.Numeric(
                "l13_distance",
                r"$H(z)=(z+0.5)/(z-0.5)$이고 단위원이 수렴 영역에 포함됩니다. DC 배율은 얼마입니까?",
                3,
                0.001,
                "평가점 1에서 영점 거리는 1.5, 극점 거리는 0.5입니다.",
                hint="DC에서는 z = 1입니다.",
            ),
        ),
        Topic(
            title="같은 식에 서로 다른 응답",
            idea="시스템 함수의 분수식이 같아도 수렴 영역(ROC)이 다르면 시간축의 응답과 안정성이 달라질 수 있습니다.",
            theory=r"수렴 영역은 $\sum_n |h[n]z^{-n}|$이 유한한 복소수 $z$의 집합입니다. "
            r"예를 들어 $H(z)=z/(z-a)$, $a>0$에서 극점 반지름을 경계로 어느 쪽에서 합을 구하는지 결정해야 합니다. "
            r"이산 시간 LTI 시스템의 BIBO 안정 조건은 단위원 전체가 수렴 영역에 포함되는 것입니다. 극점이 여러 개면 각 항이 동시에 수렴해야 합니다. 약분되지 않는 극점 반지름이 0.4와 2라면 두 조건 $|z|>0.4$와 $|z|<2$를 동시에 만족하는 고리만 단위원을 담습니다. 극점 자체를 포함하는 범위는 제외하세요.",
            formula=r"h[n]=\begin{cases}a^nu[n]& |z|>a\\-a^nu[-n-1]& |z|<a\end{cases}",
            symbols={
                r"a": "양의 실수 극점",
                r"u[-n-1]": "−1번과 그 이전에서만 1인 계단",
                r"|z|": "평가점과 원점 사이의 거리",
            },
            steps=(
                r"$|z|>a$에서는 $1/(1-a/z)=1+a/z+(a/z)^2+\cdots$로 전개합니다. 0번 이후의 표본을 얻습니다.",
                r"$|z|<a$에서는 $-(z/a)/(1-z/a)=-(z/a)-(z/a)^2-\cdots$입니다. 첫 항은 $n=-1$에 해당합니다.",
                r"단위원에서는 $|z^{-n}|=1$이므로 절대수렴 조건이 $\sum_n|h[n]|<\infty$와 같습니다. 인과적인 유리 시스템에서는 약분 뒤 모든 극점이 단위원 내부에 있어야 안정합니다.",
            ),
            example=r"$a=1.2$인 오른쪽 응답은 $1,1.2,1.44,\ldots$로 자랍니다. 왼쪽 응답은 −1번부터 과거로 갈수록 $-1/1.2,-1/1.2^2,\ldots$로 줄어듭니다. 왼쪽 응답은 비인과적이지만 절댓값 합이 $1/(1.2-1)=5$라 안정합니다.",
            lab_title="극점은 그대로 두고 수렴 영역을 바꾸세요",
            lab=roc_lab,
            tasks=(
                "a를 1.2에 두고 방향만 바꾸세요. 반지름 1이 청록색 구간에 들어가는 경우를 찾으세요.",
                "a를 1로 바꾸세요. 어느 방향에서도 경계를 포함할 수 없는 이유를 각 항의 크기로 설명하세요.",
            ),
            check=quiz.Choice(
                "l13_roc",
                r"$H(z)=z/(z-0.8)$, $|z|<0.8$인 경우의 성질은 무엇입니까?",
                ("인과적이고 안정", "인과적이고 불안정", "비인과적이고 안정", "비인과적이고 불안정"),
                3,
                "극점 안쪽에서 수렴하므로 왼쪽 응답입니다. 단위원을 포함하지 않아 불안정합니다.",
                hint="응답의 방향과 단위원 포함 여부를 따로 판단하세요.",
                level="상",
            ),
        ),
        Topic(
            title="한 주파수만 골라 지우기",
            idea="단위원 위의 켤레 영점으로 특정 진동을 지우고, 같은 각도 안쪽의 극점으로 주변 주파수의 감쇠 폭을 조절합니다.",
            theory=r"**노치 필터**는 좁은 주파수 구간을 억제합니다. 실수 계수를 얻으려면 $e^{j\omega_0}$와 $e^{-j\omega_0}$를 쌍으로 둡니다. "
            r"극점 반지름 $r$을 1에 가깝게 하면 주변 주파수에 미치는 영향이 좁아지지만 시간축의 응답은 더 오래 지속됩니다.",
            formula=r"H(z)=\frac{1-2\cos(\omega_0)z^{-1}+z^{-2}}{1-2r\cos(\omega_0)z^{-1}+r^2z^{-2}}",
            symbols={r"\omega_0": "제거할 각주파수 (0과 π 사이)", r"r": "극점 반지름 (0보다 크고 1보다 작음)"},
            steps=(
                r"영점 쌍의 인수 $(1-e^{j\omega_0}z^{-1})(1-e^{-j\omega_0}z^{-1})$를 전개하면 분자가 됩니다.",
                r"두 점의 반지름을 $r$로 줄여 같은 방식으로 분모를 만듭니다. 인과적 실현에서 두 극점 모두 단위원 안에 있습니다.",
                r"목표 주파수에서는 분자만 0입니다. $r=1$이면 분모와 분자가 통째로 약분되어 제거 기능이 사라지므로 경계를 피합니다.",
            ),
            example=r"200 Hz 표본에서 50 Hz를 지우려면 $\omega_0=2\pi(50/200)=\pi/2$입니다. $r=0.9$이면 $H(z)=(1+z^{-2})/(1+0.81z^{-2})$입니다. $z=j$를 대입하면 $0/0.19=0$입니다.",
            lab_title="50 Hz 간섭과 가까운 55 Hz 신호를 분리하세요",
            lab=notch_lab,
            tasks=(
                "목표 주파수를 50 Hz로 고정하고 r을 0.5에서 0.99까지 바꾸세요. 55 Hz의 배율은 어떻게 변합니까?",
                "감쇠 포락선이 1%가 될 때까지의 표본 수도 비교하세요. 짧은 신호에 적용할 때 어떤 비용이 생길까요?",
            ),
            check=quiz.Numeric(
                "l13_notch",
                r"표본화 주파수가 400 Hz일 때 60 Hz를 지울 영점의 양의 각도 $\omega_0/\pi$는 얼마입니까?",
                0.3,
                0.001,
                "2×60/400=0.3입니다.",
                fmt="%.3f",
                hint="한 표본에 몇 회전하는지 구하세요.",
            ),
        ),
    ),
    questions=(
        quiz.Numeric(
            "l13_q1",
            r"$H(z)=(z+0.2)/(z-0.7)$의 극점은 실수축의 어느 값입니까?",
            0.7,
            0.001,
            "약분할 인수가 없으므로 분모의 근 0.7입니다.",
            hint="분모를 0으로 놓으세요.",
            fmt="%.3f",
        ),
        quiz.Choice(
            "l13_q2",
            r"안정한 LTI 시스템에 $z=-1$인 영점이 있습니다. 이 영점 때문에 제거되는 입력은 무엇입니까?",
            ("상수 1", r"$(-1)^n$", r"$\cos(\pi n/2)$", "모든 입력"),
            1,
            "−1은 각도 π이고 한 표본마다 부호가 반전됩니다.",
            hint="각도가 π인 점입니다.",
        ),
        quiz.Choice(
            "l13_q3",
            r"약분 후 극점이 0.4와 1.5입니다. 안정한 양방향 응답의 수렴 영역은 어느 것입니까?",
            (r"$|z|>1.5$", r"$|z|<0.4$", r"$0.4<|z|<1.5$", r"$|z|>0.4$"),
            2,
            "극점을 제외하면서 단위원을 담는 연속된 고리 영역을 택합니다.",
            level="상",
            hint="수렴 영역은 극점을 포함할 수 없습니다.",
        ),
        quiz.Numeric(
            "l13_q4",
            r"$H(z)=z/(z-2)$이고 $|z|<2$입니다. $h[-2]$의 값은 얼마입니까?",
            -0.25,
            0.001,
            r"왼쪽 응답이므로 $-2^{-2}=-0.25$입니다.",
            hint="왼쪽 응답의 앞에 붙은 음수를 확인하세요.",
            level="상",
            fmt="%.3f",
        ),
        quiz.Choice(
            "l13_q5",
            "인과적 노치 필터에서 영점은 단위원에 두고 같은 각도의 극점 반지름을 0.8에서 0.99로 높이면 어떻게 됩니까?",
            (
                "감쇠 폭이 좁아지고 응답이 길어진다",
                "감쇠 폭이 넓어지고 응답이 짧아진다",
                "영점이 원점으로 이동한다",
                "즉시 불안정해진다",
            ),
            0,
            "극점이 영점에 가까워지면서 주변 주파수의 감쇠가 줄고, 시간축의 감쇠는 느려집니다.",
            hint="반지름의 n제곱을 비교하세요.",
        ),
        quiz.Numeric(
            "l13_q6",
            r"$\omega_0=\pi/2$인 노치 필터의 함수는 $H(z)=(1+z^{-2})/(1+r^2z^{-2})$입니다. $r=0.5$일 때 DC($z=1$) 진폭 배율은 얼마입니까?",
            1.6,
            0.001,
            r"$z=1$에서 $z^{-2}=1$입니다. $(1+1)/(1+0.5^2)=2/1.25=1.6$입니다.",
            hint="분자와 분모에 z = 1을 대입하세요.",
            fmt="%.3f",
        ),
    ),
    summary=(
        "한 영점과 한 극점이 있으면 단위원 위에서 두 거리의 비로 진폭 배율을 구할 수 있습니다. 선행 계수가 있으면 그 절댓값도 곱합니다.",
        "수렴 영역이 단위원을 포함하는지 확인한 뒤 주파수 응답과 안정성을 판단합니다.",
        "노치 필터의 영점 각도는 제거할 주파수를, 극점 반지름은 감쇠 폭과 응답 지속 시간을 좌우합니다.",
    ),
    references=(
        (
            "MIT OpenCourseWare · Signals and Systems, Lecture 22. The z-transform",
            "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/b3b5ec728db307c90d13c1eb330434a0_MITRES_6_007S11_lec22.pdf",
        ),
    ),
)
