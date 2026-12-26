"""Discrete exponentials, windows and impulse expansions."""

import numpy as np
import pandas as pd
import streamlit as st

from sp import quiz, theme
from sp.lesson import Lesson, Topic


def _exp():
    a, b = st.columns(2)
    ratio = a.select_slider(
        "한 칸의 배율 a",
        options=[-1.1, -1.0, -0.8, -0.5, 0.0, 0.5, 0.8, 1.0, 1.1],
        value=0.8,
        key="l06a_ratio",
        persist_state="session",
    )
    n0 = b.slider("강조할 번호 n", 0, 11, 3, key="l06a_n", persist_state="session")
    n = np.arange(13)
    x = np.power(ratio, n)
    t = np.linspace(0, 12, 601)
    fig = theme.figure(xtitle="시간 (초) · 1초 간격으로 읽은 표본 번호 n", ytitle="크기", hover="closest")
    if ratio > 0:
        theme.line(fig, t, np.exp(np.log(ratio) * t), "연속 지수", theme.SIG)
    elif ratio < 0:
        theme.line(fig, t, abs(ratio) ** t, "절댓값의 윤곽", theme.SIG, dash="dash")
        theme.line(fig, t, -(abs(ratio) ** t), "아래 윤곽", theme.SIG, dash="dash", showlegend=False)
    theme.stems(fig, n, x, "수열", theme.OUT, size=8)
    theme.dots(fig, [n0, n0 + 1], x[n0 : n0 + 2], "한 단계", theme.AUX, size=13)
    fig.update_xaxes(dtick=1)
    theme.show(fig, "l06a_plot", table=lambda: pd.DataFrame({"n": n, "x[n]": x, "절댓값": abs(x)}))
    direction = "작아집니다" if abs(ratio) < 1 else "커집니다" if abs(ratio) > 1 else "일정합니다"
    st.markdown(f"**x[{n0 + 1}] = {ratio:g} × ({x[n0]:.5g}) = {x[n0 + 1]:.5g}**")
    if ratio == 0:
        st.caption("초깃값을 1로 두고 계속 0을 곱하면 0번 표본만 남습니다. 나중에 살펴볼 단위 임펄스와 같습니다.")
    elif ratio < 0:
        st.caption(
            f"부호가 매번 바뀌고 절댓값은 {direction}. 파란 점선은 크기의 범위를 보여 줍니다. 양의 초깃값을 가진 실수 지수 하나로는 부호 반전을 만들 수 없습니다."
        )
    else:
        st.caption(
            f"절댓값이 {direction}. 1초 간격에서 같은 배율을 만드는 연속 지수의 계수는 ln({ratio:g}) = {np.log(ratio):.4f}입니다."
        )


def _step(n):
    return (np.asarray(n) >= 0).astype(int)


def _window(n, start, length):
    return _step(n - start) - _step(n - (start + length))


def _gate():
    a, b, c = st.columns(3)
    start = a.slider("시작 번호 k", -3, 4, 1, key="l06b_k", persist_state="session")
    length = b.slider("길이 L", 1, 7, 4, key="l06b_length", persist_state="session")
    scale = c.slider("높이 A", -2.0, 2.0, 1.0, 0.5, key="l06b_amp", persist_state="session")
    n = np.arange(-5, 14)
    on, off = _step(n - start), _step(n - start - length)
    out = scale * _window(n, start, length)
    fig = theme.figure(rows=2, height=390, xtitle="표본 번호 n", row_titles=["두 계단", "출력"])
    theme.dots(fig, n, on, "첫 계단", theme.SIG, size=12, row=1)
    theme.dots(fig, n, off, "둘째 계단", theme.AUX, size=7, symbol="diamond", row=1)
    theme.stems(fig, n, out, "차이 × 높이", theme.OUT, row=2)
    theme.band(fig, start - 0.45, start + length - 0.55, color=theme.OUT, row=2)
    fig.update_xaxes(dtick=2)
    fig.update_yaxes(range=[-0.25, 1.3], row=1, col=1)
    fig.update_yaxes(range=[-2.3, 2.3], row=2, col=1)
    theme.show(fig, "l06b_plot", table=lambda: pd.DataFrame({"n": n, "첫 계단": on, "둘째 계단": off, "출력": out}))
    st.markdown(
        f"**{start}번부터 {start + length - 1}번까지 {length}칸** · {start + length}번부터 두 계단의 값이 같아집니다. 모든 출력의 합은 {scale * length:g}입니다."
    )
    if scale == 0:
        st.caption("높이가 0이면 창의 길이와 관계없이 출력도 모두 0입니다.")
    elif length == 1:
        st.caption("양쪽 경계가 한 칸 차이여서 표본 하나만 남습니다. 높이 1에서 이동한 단위 임펄스가 됩니다.")


def _impulses(x, n, k):
    return (np.asarray(n)[None, :] == np.asarray(k)[:, None]).astype(int) * np.asarray(x)[:, None]


def _sift():
    k = np.arange(-2, 3)
    x = np.array([2, -1, 3, 0, -2])
    n = np.arange(-3, 4)
    pick = st.slider("더할 마지막 임펄스의 위치 k", -2, 2, 0, key="l06c_k", persist_state="session")
    parts = _impulses(x, n, k)
    partial = parts[k <= pick].sum(axis=0)
    current = parts[k == pick][0]
    fig = theme.figure(rows=2, height=375, xtitle="표본 번호 n", row_titles=["이번 항", "누적합"])
    theme.stems(fig, n, current, "선택한 항", theme.AUX, row=1)
    theme.dots(fig, n, parts.sum(axis=0), "원본", theme.SIG, row=2, size=14)
    theme.stems(fig, n, partial, "더한 결과", theme.OUT, row=2, size=7)
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(range=[-2.6, 3.6])
    theme.show(
        fig,
        "l06c_plot",
        table=lambda: pd.DataFrame({"n": n, "원본": parts.sum(axis=0), "이번 항": current, "누적합": partial}),
    )
    st.markdown(
        f"**k = {pick}** · 가중치 x[{pick}] = {x[pick + 2]} · 원본과 다른 위치가 **{np.count_nonzero(partial - parts.sum(axis=0))}개** 남았습니다."
    )
    st.caption(
        "파란 원 안에 주황색 점이 모두 들어가면 복원이 끝납니다. k = 1의 가중치는 0이라 그 항을 더해도 변화가 없습니다."
    )
    with st.expander("연속 시간에서는 왜 높이 대신 면적을 볼까요?"):
        width = st.select_slider(
            "직사각형 폭 (초)", options=[0.05, 0.1, 0.2, 0.5, 1.0], value=0.5, key="l06c_width", persist_state="session"
        )
        st.markdown(
            r"**심화** 연속 함수 $g$에 대해 $\int g(t)\delta(t-t_0)\,dt=g(t_0)$입니다. 적분 구간은 $t_0$를 내부에 포함합니다."
        )
        h = 1 / width
        fig = theme.figure(xtitle="시간 (초)", ytitle="높이", height=245, legend=False)
        theme.line(
            fig,
            [-0.7, -width / 2, -width / 2, width / 2, width / 2, 0.7],
            [0, 0, h, h, 0, 0],
            "면적 1",
            theme.OUT,
            fill="tozeroy",
        )
        fig.update_yaxes(range=[0, 21])
        theme.show(
            fig,
            "l06c_pulse",
            caption=f"폭 {width:g}초 × 높이 {h:g} = 면적 1. 폭을 줄이면 높이가 커집니다. 유한한 폭의 직사각형은 연속 시간 임펄스를 근사합니다.",
        )


LESSON = Lesson(
    number=6,
    title="감쇠와 스위치, 한 점의 신호",
    lead="사라지는 울림을 표현하고, 원하는 부분만 잘라 내고, 표본 하나씩 신호를 다시 조립합니다. 세 가지 기본 신호가 어떤 역할을 맡는지 살펴봅니다.",
    topics=(
        Topic(
            title="지수 신호",
            idea="한 칸 움직일 때마다 같은 수를 곱하면 지수 수열이 됩니다. 곱하는 수의 절댓값이 크기의 변화를, 부호가 방향의 변화를 정합니다.",
            theory=r"연속 시간의 $x_a(t)=Ae^{\alpha t}$에서 실수 $\alpha$가 음수이면 크기가 줄고 양수이면 커집니다. 이 신호를 일정 간격으로 읽으면 앞 항과 다음 항의 배율이 일정합니다. 이산 시간에서는 이 배율 자체를 음수로 정할 수도 있습니다.",
            formula=r"x[0]=A,\quad x[n+1]=a x[n],\quad x[n]=Aa^n\quad (n\ge 0)",
            symbols={
                "A": "0번의 초깃값",
                "a": "표본 한 칸마다 곱하는 실수",
                r"\alpha": "연속 시간에서 초 단위의 성장률 또는 감쇠율",
            },
            steps=(
                r"초깃값 A에서 시작해 한 번 곱하면 $Aa$, 두 번 곱하면 $Aa^2$입니다. n번 곱하면 $Aa^n$입니다.",
                r"표본 간격이 $T_s$라면 $x_a(nT_s)=A(e^{\alpha T_s})^n$이므로 배율은 $a=e^{\alpha T_s}$입니다. 실수 지수에서 이 배율은 양수입니다.",
                r"0이 아닌 초깃값에서 $|a|<1$이면 크기가 0으로 가고, $|a|=1$이면 유지되며, $|a|>1$이면 커집니다. a가 음수이면 부호가 번갈아 바뀝니다.",
            ),
            example=r"처음 값이 8이고 매번 −0.5를 곱하면 8, −4, 2, −1, 0.5가 됩니다. 네 번째 표본인 $x[3]=8(-0.5)^3=-1$입니다. 부호는 바뀌지만 절댓값은 한 칸마다 절반으로 줄어듭니다.",
            lab_title="같은 배율을 반복해서 곱하기",
            lab=_exp,
            tasks=(
                "배율을 0.8과 −0.8로 설정하세요. 같은 번호에서 값과 절댓값을 비교하세요.",
                "−1과 −1.1에서 열두 번째와 열세 번째 표본을 비교하세요. 어느 쪽의 크기가 일정합니까?",
            ),
            check=quiz.Numeric(
                "l06_a",
                "x[0]이 16이고 한 칸의 배율이 −0.5입니다. x[3]은 얼마입니까?",
                -2,
                0.001,
                "16에서 세 번 곱해 −8, 4, −2가 됩니다.",
                hint="0번에서 3번까지 세 칸입니다.",
            ),
        ),
        Topic(
            title="계단으로 구간 만들기",
            idea="처음 계단이 켜진 뒤 두 번째 계단을 빼면 원하는 길이만 남습니다. 두 번째 계단이 켜지는 표본은 구간에서 빠집니다.",
            theory=r"단위 계단 $u[n]$은 n이 음수이면 0, 0 이상이면 1입니다. $u[n-k]$는 k번부터 켜집니다. 연속 시간에서도 $u(t-t_0)$로 특정 시각부터 켜지는 신호를 표현할 수 있습니다. 이산 시간에서는 특히 경계 표본의 포함 여부를 정해야 합니다.",
            formula=r"w[n]=u[n-k]-u[n-k-L],\qquad p[n]=A w[n]",
            symbols={
                "k": "시작 표본 번호",
                "L": "남길 표본 수인 양의 정수",
                "A": "출력 높이",
                r"w[n]": "구간 안에서는 1, 밖에서는 0인 창",
            },
            steps=(
                r"$n<k$이면 두 계단이 모두 0입니다.",
                r"$k\le n<k+L$이면 첫 계단만 1이므로 출력은 A입니다. 같은 창에 임의의 수열을 곱하면 그 구간만 남길 수 있습니다.",
                r"$n\ge k+L$이면 두 계단이 모두 1이 되어 차이는 0입니다. 마지막 포함 번호는 $k+L-1$입니다.",
            ),
            example=r"−2번부터 2번까지 높이 3을 남기려면 $L=2-(-2)+1=5$입니다. 따라서 $3(u[n+2]-u[n-3])$을 씁니다. 2번에서는 3이고 3번부터 0입니다. 전체 합은 15입니다.",
            lab_title="창의 양 끝에서 어떤 표본이 남을까요?",
            lab=_gate,
            tasks=(
                "시작 −2, 길이 5, 높이 1.5로 맞추고 마지막으로 남은 번호를 확인하세요.",
                "길이를 1로 바꾼 뒤 시작 번호만 바꾸세요. 남는 표본 수와 위치가 어떻게 변하나요?",
            ),
            check=quiz.Numeric(
                "l06_b",
                "u[n]은 0번부터 1이고 그 전은 0입니다. u[n−3] − u[n−9]의 값이 1인 표본은 몇 개입니까?",
                6,
                0.001,
                "3번부터 8번까지 여섯 표본입니다. 9번에서는 두 항이 같습니다.",
                unit="개",
                hint="두 번째 계단이 1이 되는 위치를 제외하세요.",
            ),
        ),
        Topic(
            title="임펄스와 신호의 조립",
            idea="이산 시간 단위 임펄스는 0번에서만 1입니다. 이를 옮기고 높이를 바꿔 더하면 어떤 수열이든 한 점씩 만들 수 있습니다.",
            theory=r"두 계단이 한 칸 차이면 $\delta[n]=u[n]-u[n-1]$입니다. 이산 임펄스는 표본값의 **합**이 1입니다. 연속 시간 디랙 델타는 **면적**이 1입니다. 폭 0.5초, 높이 2인 직사각형을 폭 0.05초로 좁히면 높이를 20으로 키워야 같은 면적입니다. 델타는 이런 극한으로 이해하며 한 점의 높이를 1로 정하지 않습니다.",
            formula=r"x[n]=\sum_{k=-\infty}^{\infty}x[k]\,\delta[n-k]",
            symbols={
                "k": "더하는 항의 위치",
                "n": "복원 결과를 읽을 위치",
                r"\delta[n-k]": "n과 k가 같을 때만 1인 단위 임펄스",
                r"x[k]": "k번 임펄스에 곱할 높이",
            },
            steps=(
                r"원하는 번호 n을 하나 고정합니다. 모든 k를 살펴보면 $n-k=0$인 경우는 $k=n$뿐입니다.",
                r"그 항은 $x[n]\times1$이고 나머지는 모두 0입니다. 각 n에서 합이 원본과 같습니다.",
                r"반대로 $u[n]=\sum_{k=-\infty}^{n}\delta[k]$입니다. 계단을 한 칸 차분하면 임펄스가 되고 임펄스를 누적하면 계단이 됩니다.",
            ),
            example=r"0번에 2, 1번에 −3, 3번에 1이고 나머지는 0이면 $x[n]=2\delta[n]-3\delta[n-1]+\delta[n-3]$입니다. n = 1에서 세 항의 값은 차례로 0, −3, 0입니다. n = 2에서는 모두 0입니다.",
            lab_title="가중치를 붙인 임펄스를 차례로 더하기",
            lab=_sift,
            tasks=(
                "k를 −2부터 2까지 늘리세요. k = 1에서는 왜 누적합 그래프가 바뀌지 않을까요?",
                "연속 시간 실험을 펼치고 폭을 0.5초에서 0.05초로 줄이세요. 면적 1을 유지하려면 높이는 몇 배가 되어야 하나요?",
            ),
            check=quiz.Numeric(
                "l06_c",
                r"$\sum_{k=-3}^{3}(2k+1)\delta[k+2]$의 값은?",
                -3,
                0.001,
                "k + 2 = 0을 만족하는 k = −2에서만 남습니다. 2 × (−2) + 1 = −3입니다.",
                hint="델타의 괄호 안을 0으로 만드세요.",
                level="상",
            ),
        ),
    ),
    questions=(
        quiz.Numeric(
            "l06_q1",
            "x[0] = 3, x[n+1] = −2x[n]입니다. x[4]는 얼마입니까?",
            48,
            0.001,
            "3에 −2를 네 번 곱해 48을 얻습니다.",
            hint="네 번 곱하면 부호가 두 번씩 돌아옵니다.",
        ),
        quiz.Choice(
            "l06_q2",
            "연속 신호를 1초마다 읽으면 매번 0.25배가 됩니다. 같은 실수 지수 신호를 0.5초마다 읽을 때 배율은?",
            ("0.125", "0.25", "0.5", "0.75"),
            2,
            "반 초의 배율을 두 번 곱하면 0.25입니다. 실수 지수의 배율은 양수이므로 0.5입니다.",
            hint="1초에 두 칸입니다.",
            level="상",
        ),
        quiz.Choice(
            "l06_q3",
            "u[n]은 0번부터 1이고 그 전은 0입니다. 2번부터 5번까지 1이고 나머지는 0인 수열은?",
            ("u[n−2] − u[n−5]", "u[n−2] − u[n−6]", "u[n+2] − u[n+6]", "u[n−3] − u[n−6]"),
            1,
            "첫 계단은 2번에서, 둘째는 6번에서 켭니다.",
            hint="5번을 포함하세요.",
        ),
        quiz.Numeric(
            "l06_q4",
            "높이가 −2이고 길이가 5인 직사각형 수열이 있습니다. 모든 표본의 제곱을 더한 값은?",
            20,
            0.001,
            "각각의 제곱은 4입니다. 5개를 더하면 20입니다.",
            hint="값을 먼저 제곱합니다.",
        ),
        quiz.Choice(
            "l06_q5",
            r"$u[n]$은 0번부터 1이고 그 전은 0입니다. $u[n+3]-u[n+2]$가 1인 위치는?",
            ("−3", "−2", "2", "3"),
            0,
            "첫 계단이 켜지는 −3번에서만 1이고 −2번부터 두 항은 같습니다.",
            hint="두 계단을 켜는 표본을 각각 구하세요.",
        ),
        quiz.Numeric(
            "l06_q6",
            r"$\delta[n]$은 0번에서만 1이고 나머지는 0입니다. $x[n]=2\delta[n+1]-\delta[n-2]$일 때 $\sum_{n=-3}^{3}n x[n]$은?",
            -4,
            0.001,
            "−1번과 2번에서만 남습니다. (−1) × 2 + 2 × (−1) = −4입니다.",
            hint="각 임펄스에 표본 번호를 곱하세요.",
            level="상",
        ),
    ),
    summary=(
        "배율의 절댓값과 부호를 나누어 보면 수열의 크기와 방향을 예측할 수 있습니다.",
        "두 계단의 차이는 끝점 하나를 제외한 구간을 선택합니다.",
        "이산 임펄스를 이동하고 가중합하면 수열을 복원할 수 있습니다. 연속 시간의 델타는 면적으로 다룹니다.",
    ),
    references=(
        (
            "MIT OpenCourseWare · Signals and Systems, Part I",
            "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/defeabeacb2b0ffecfbda27d7cc0b1dd_MITRES_6_007S11_lec02.pdf",
        ),
        (
            "Michael D. Adams · Signals and Systems",
            "https://www.ece.uvic.ca/~frodo/sigsysbook/downloads/signals_and_systems-4.0.pdf",
        ),
    ),
)
