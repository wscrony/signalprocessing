"""Lecture 11. An LTI system viewed through its impulse response."""

import numpy as np
import streamlit as st

from sp import quiz, theme
from sp.lesson import Lesson, Topic


def echo_response(n, delay, gain):
    return (n == 0).astype(float) + gain * (n == delay)


def echo_lab():
    delay = st.slider("메아리 지연 D (표본)", 1, 5, 3, key="l11a_d", persist_state="session")
    gain = st.slider("메아리 계수 b", -1.0, 1.0, 0.5, 0.25, key="l11a_b", persist_state="session")
    at = st.slider("두 번째 박수 시점 m", 1, 5, 3, key="l11a_m", persist_state="session")
    n = np.arange(11)
    first, second = echo_response(n, delay, gain), echo_response(n - at, delay, gain)
    y = first + second
    fig = theme.figure(height=425, rows=3, row_titles=["첫 박수", "둘째 박수", "합계"], xtitle="표본 번호 n")
    theme.stems(fig, n, first, "h[n]", theme.SIG, row=1)
    theme.stems(fig, n, second, "h[n−m]", theme.AUX, row=2)
    theme.stems(fig, n, y, "y[n]", theme.OUT, row=3)
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(range=[-1.25, 2.25])
    theme.show(fig, "l11a_chart", table=lambda: {"n": n, "첫 박수": first, "둘째 박수": second, "합계": y})
    st.markdown(
        f"**n = {at}**에서 첫 박수의 기여는 **{first[at]:g}**, 둘째 박수의 기여는 **1**입니다. "
        f"두 값을 더하면 **{y[at]:g}**입니다."
    )
    if at == delay:
        if gain == -1:
            st.info("두 번째 박수가 정확히 상쇄됩니다. 출력이 0이어도 이 시각에 입력이 있었습니다.")
        elif gain:
            st.caption(
                "첫 메아리가 둘째 박수와 동시에 도착합니다. 계수의 부호에 따라 두 번째 봉우리가 커지거나 작아집니다."
            )
        else:
            st.caption("메아리 계수가 0이므로 박수만 남습니다.")
    else:
        st.caption(f"첫 메아리의 도착 시점은 n = {delay}입니다. 두 번째 박수와 {abs(delay - at)}칸 떨어져 있습니다.")


def aligned_terms(x, h, n):
    """Values of h[n-k] for k = 0, ..., len(x)-1, with zeros outside h."""
    shifted = n - np.arange(len(x))
    valid = (shifted >= 0) & (shifted < len(h))
    weights = np.zeros(len(x))
    weights[valid] = h[shifted[valid]]
    return weights, x * weights


def convolution_lab():
    x, h = np.array([1, 2, -1, 3]), np.array([2, 1, -1])
    n = st.slider("계산할 출력 번호 n", 0, len(x) + len(h) - 2, 2, key="l11b_n", persist_state="session")
    k = np.arange(len(x))
    w, terms = aligned_terms(x, h, n)
    y = np.convolve(x, h)
    st.markdown("입력은 **[1, 2, −1, 3]**, 임펄스 응답은 **[2, 1, −1]**입니다. 두 배열 모두 0번부터 시작합니다.")
    fig = theme.figure(height=350, rows=2, row_titles=["크기", "곱"], xtitle="입력 번호 k")
    theme.stems(fig, k, x, "입력 x[k]", theme.SIG, row=1)
    theme.dots(fig, k, w, "뒤집어 옮긴 h[n−k]", theme.AUX, symbol="diamond", size=11, row=1)
    theme.stems(fig, k, terms, "각 항의 기여", theme.OUT, row=2)
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(range=[-1.5, 3.5], row=1, col=1)
    fig.update_yaxes(range=[-3.5, 6.5], row=2, col=1)
    theme.show(fig, "l11b_alignment")
    st.dataframe({"k": k, "n−k": n - k, "x[k]": x, "h[n−k]": w, "곱": terms}, hide_index=True)
    expr = " + ".join(f"({v:g})" if v < 0 else f"{v:g}" for v in terms)
    st.markdown(f"**y[{n}] = {expr} = {terms.sum():g}**")
    out = theme.figure(height=210, xtitle="출력 번호 n", ytitle="y[n]")
    theme.stems(out, np.arange(y.size), y, "전체 출력", theme.RAW)
    theme.dots(out, [n], [terms.sum()], "지금 계산한 값", theme.OUT, size=13)
    out.update_xaxes(dtick=1)
    theme.show(out, "l11b_sum")


def tail_lab():
    a = st.select_slider(
        "피드백 계수 a",
        [-1.1, -1.0, -0.8, -0.5, 0.0, 0.5, 0.8, 0.95, 1.0, 1.1],
        value=-0.8,
        key="l11c_a",
        persist_state="session",
    )
    end = st.slider("마지막으로 관찰할 번호 N", 4, 40, 12, key="l11c_N", persist_state="session")
    n = np.arange(end + 1)
    h = a**n
    total = np.cumsum(abs(h))
    fig = theme.figure(height=375, rows=2, row_titles=["h[n]", "절댓값 누적합"], xtitle="표본 번호 n")
    theme.stems(fig, n, h, "임펄스 응답", theme.SIG, row=1)
    theme.line(fig, n, total, "누적합", theme.OUT, row=2)
    if abs(a) < 1:
        limit = 1 / (1 - abs(a))
        theme.line(fig, [0, end], [limit, limit], "무한합", theme.AUX, dash="dash", row=2)
    theme.show(fig, "l11c_tail", table=lambda: {"n": n, "h[n]": h, "절댓값 누적합": total})
    st.markdown(f"0번부터 {end}번까지 부호를 살려 더하면 **{h.sum():.3f}**, 절댓값을 더하면 **{total[-1]:.3f}**입니다.")
    if abs(a) < 1:
        st.success(
            f"안정합니다. 절댓값의 무한합은 {limit:.3f}이고, 화면 밖에 남은 절댓값의 합은 {limit - total[-1]:.3f}입니다."
        )
    else:
        st.warning(
            "불안정합니다. 각 항의 절댓값이 1 이상이므로 누적합은 계속 커집니다. 관찰을 멈춰도 시스템은 계속 응답합니다."
        )


LESSON = Lesson(
    number=11,
    title="박수 한 번으로 알아내는 임펄스 응답",
    lead="빈 복도에서 박수를 두 번 칩니다. 첫 메아리와 두 번째 박수가 겹치는 순간의 소리를 한 번의 측정으로 예측해 봅니다.",
    topics=(
        Topic(
            title="박수 두 번과 메아리",
            idea="선형 시불변(LTI) 시스템에서 한 번의 단위 충격에 대한 응답을 알면, 시각과 크기가 다른 충격들의 응답도 구할 수 있습니다.",
            theory=r"초기 상태가 0인 이산 시간 시스템을 생각합니다. 단위 임펄스 $\delta[n]$은 0번에서만 1이고 나머지에서는 0입니다. "
            r"이 입력의 출력 $h[n]$을 **임펄스 응답**이라고 합니다. 복도의 소리를 단순화해 직접음과 한 번의 메아리만 남겨 봅시다. "
            r"입력이 $x[n]$이면 출력은 $x[n]+b\,x[n-D]$입니다. $D$는 지연 표본 수, $b$는 반사의 부호와 크기를 정합니다.",
            formula=r"h[n]=\delta[n]+b\delta[n-D],\qquad y[n]=h[n]+h[n-m]",
            symbols={
                r"h[n]": "박수 한 번에 대한 응답",
                r"m": "둘째 박수를 친 표본 번호",
                r"y[n]": "0번과 m번에 같은 세기로 친 두 박수의 출력",
            },
            steps=(
                r"입력에 $\delta[n]$을 대입합니다. 직접음은 0번에, 크기 $b$의 메아리는 $D$번에 옵니다.",
                r"시불변성에 따라 $m$칸 늦춘 둘째 박수에는 응답 전체가 $m$칸 이동합니다.",
                r"선형성에 따라 두 응답을 같은 시각끼리 더합니다. $D=m$이면 두 번째 박수 시점의 값은 $1+b$입니다.",
            ),
            example=r"$D=m=3$, $b=0.5$라면 첫 응답은 0번에 1, 3번에 0.5입니다. 둘째 응답은 3번에 1, 6번에 0.5입니다. 따라서 0번부터 출력은 $[1,0,0,1.5,0,0,0.5]$입니다.",
            lab_title="반사음과 다음 박수를 겹쳐 보세요",
            lab=echo_lab,
            tasks=(
                "지연과 두 번째 박수 시점을 모두 3으로 맞춘 뒤 계수를 0.5에서 −1로 바꾸세요. 어느 표본이 사라질까요?",
                "계수를 −1로 두고 두 번째 박수를 4번으로 옮겨 보세요. 서로 다른 시점의 값도 상쇄될까요?",
            ),
            check=quiz.Numeric(
                "l11_echo",
                r"0번과 2번에 크기 1의 박수를 칩니다. 각 원음에 두 칸 뒤 $-0.25$배의 메아리가 한 번 더해지면 $y[2]$는 얼마입니까?",
                0.75,
                0.001,
                "둘째 박수의 1에 첫 메아리의 −0.25를 더합니다.",
                hint="두 응답에서 2번 값만 찾아보세요.",
                fmt="%.3f",
            ),
        ),
        Topic(
            title="합성곱을 한 칸씩 계산하기",
            idea="출력 하나를 구할 때 각 입력 표본이 지금까지 몇 칸을 이동했는지 셉니다. 그 수가 임펄스 응답의 인덱스입니다.",
            theory=r"입력은 시점 $k$마다 놓인 임펄스들의 합 $\sum_k x[k]\delta[n-k]$입니다. 시스템을 통과한 뒤 각 임펄스는 시간 이동한 응답으로 바뀝니다. "
            r"모든 기여를 합한 연산을 **합성곱**(convolution)이라고 합니다. 여기서는 유한 길이 신호를 사용하고 범위 밖 값을 0으로 놓습니다.",
            formula=r"y[n]=(x*h)[n]=\sum_{k=-\infty}^{\infty}x[k]h[n-k]",
            symbols={
                r"n": "지금 계산하려는 출력 번호",
                r"k": "각 입력이 들어온 시점",
                r"n-k": "입력이 들어온 뒤 경과한 표본 수",
            },
            steps=(
                r"출력 번호 $n$을 고정합니다. $k$가 한 칸 커지면 $n-k$는 한 칸 작아져 $h$를 거꾸로 읽게 됩니다.",
                r"각 $x[k]$에 $h[n-k]$를 곱합니다. 시작 전과 끝난 뒤에 해당하는 항은 0입니다.",
                r"열마다 구한 곱을 더하고 $n$을 한 칸 옮겨 반복합니다. 길이가 $L,M$이면 마지막 가능한 번호는 $(L-1)+(M-1)$입니다.",
            ),
            example=r"$x=[1,2,-1,3]$, $h=[2,1,-1]$에서 2번 출력을 구합니다. $h[2-k]$를 늘어놓으면 $[-1,1,2,0]$입니다. 곱은 $[-1,2,-2,0]$이고 합은 $-1$입니다.",
            lab_title="뒤집은 응답을 옮기며 각 항의 기여를 확인하세요",
            lab=convolution_lab,
            tasks=(
                "출력 번호를 0에서 5까지 옮기세요. 범위 밖의 h가 언제 0으로 채워지는지 표에서 확인하세요.",
                "3번 출력을 먼저 손으로 계산한 뒤 아래 그래프의 주황색 점과 비교하세요.",
            ),
            check=quiz.Numeric(
                "l11_conv",
                r"0번부터 입력 $x=[2,1]$, 임펄스 응답 $h=[3,-1]$이고 나머지는 0입니다. 합성곱 $y[1]$을 구하세요.",
                1,
                0.001,
                r"$2(-1)+1(3)=1$입니다.",
                hint=r"$h[1]$과 $h[0]$의 순서를 확인하세요.",
            ),
        ),
        Topic(
            title="응답의 꼬리와 안정성",
            idea="유한한 크기의 모든 입력에 대해 출력도 유한한 크기 안에 머물려면 이산 시간 LTI 시스템의 임펄스 응답이 절대합 가능해야 합니다.",
            theory=r"미래 입력을 쓰지 않는 **인과적** 시스템은 $n<0$에서 $h[n]=0$입니다. 응답이 언젠가 완전히 끝나는 계통을 FIR, 무한히 이어지는 계통을 IIR이라고 합니다. "
            r"둘 다 안정할 수 있습니다. 예를 들어 $h[n]=a^n u[n]$은 현재와 과거 입력만 쓰며 $0<|a|<1$일 때 무한히 이어지면서 감쇠합니다.",
            formula=r"|x[n]|\le B\quad\Longrightarrow\quad |y[n]|\le B\sum_k |h[k]|",
            symbols={
                r"B": "모든 입력 표본의 크기를 제한하는 상수",
                r"u[n]": "0번부터 1인 단위 계단",
                r"\sum_k|h[k]|": "응답의 모든 절댓값을 더한 수",
            },
            steps=(
                r"앞 표에서는 입력 시점을 셌습니다. 이제 지연을 $k$로 세면 입력 시점은 $n-k$입니다. 예를 들어 5번 출력에서 지연이 2인 항은 $h[2]x[3]$입니다.",
                r"합성곱 $\sum_k h[k]x[n-k]$에서 각 곱의 절댓값은 $B|h[k]|$ 이하입니다. 전부 더하면 출력 크기의 상한을 얻습니다.",
                r"이제 입력이 0번 이전에도 존재할 수 있다고 합시다. $y[0]=h[0]x[0]+h[1]x[-1]+\cdots$입니다. 실수 응답에 대해 $x[-k]$를 $h[k]$의 부호와 같게 고르면 $y[0]$에서 모든 항이 양수 또는 0이 됩니다. 절댓값 합이 발산하면 이 유계 입력에서 유한한 출력을 보장할 수 없습니다.",
                r"등비수열 예에서 절댓값 합은 $1+|a|+|a|^2+\cdots$입니다. $|a|<1$일 때만 $1/(1-|a|)$로 수렴합니다.",
            ),
            example=r"$a=-1$이면 $h=[1,-1,1,-1,\ldots]$입니다. 앞의 네 항을 더하면 0이지만 절댓값 합은 4입니다. 입력 $x[n]=(-1)^nu[n]$을 넣으면 $y[n]=(n+1)(-1)^n$이 되어 크기가 끝없이 커집니다.",
            lab_title="화면이 끝난 뒤에도 응답이 남을까요?",
            lab=tail_lab,
            tasks=(
                "계수를 −0.8과 0.8로 바꿔 보세요. 어느 그래프가 그대로 남을까요?",
                "계수를 −1로 두고 마지막 번호를 늘리세요. 부호를 살린 합과 절댓값 합을 비교하세요.",
            ),
            check=quiz.Choice(
                "l11_stable",
                r"어느 임펄스 응답이 인과적이면서 BIBO 안정입니까?",
                (r"$u[n]$", r"$(0.5)^nu[n]$", r"$\delta[n+1]$", r"$(-1)^nu[n]$"),
                1,
                "두 번째 응답의 절댓값 합은 2입니다. 세 번째 응답은 −1번에 값이 있어 비인과적입니다.",
                hint="음수 번호와 절댓값 합을 차례로 점검하세요.",
            ),
        ),
    ),
    questions=(
        quiz.Choice(
            "l11_q1",
            r"$x[n]=2\delta[n-3]$일 때 LTI 시스템의 출력은 무엇입니까?",
            (r"$h[2n-3]$", r"$2h[n+3]$", r"$2h[n-3]$", r"$h[n]-3$"),
            2,
            "선형성이 크기 2를, 시불변성이 3칸 지연을 보존합니다.",
            hint="입력의 크기와 시점을 분리하세요.",
        ),
        quiz.Numeric(
            "l11_q2",
            "길이 7과 5인 두 배열의 선형 합성곱을 끝까지 계산합니다. 양 끝의 0도 포함한 배열 길이는 얼마입니까?",
            11,
            0.001,
            "마지막 번호가 6+4=10이므로 0번까지 포함하면 11개입니다.",
            unit="개",
            hint="마지막 번호에 1을 더하세요.",
        ),
        quiz.Numeric(
            "l11_q3",
            r"0번부터 입력 $x=[1,2,3]$, 임펄스 응답 $h=[1,-1]$이고 나머지는 0입니다. 합성곱 $y[3]$은 얼마입니까?",
            -3,
            0.001,
            "입력의 마지막 값 3에 응답의 마지막 값 −1을 곱한 항만 남습니다.",
            hint="입력 범위 밖은 0입니다.",
        ),
        quiz.Choice(
            "l11_q4",
            "0번에만 단위 충격을 넣습니다. LTI 시스템이 비인과적임을 보이는 관측은 무엇입니까?",
            ("응답이 무한히 이어진다", "응답에 음수가 있다", "응답이 0번에서 0이다", "응답이 −2번에서 1이다"),
            3,
            "입력이 들어오기 전에 응답이 있으면 미래 입력이 필요합니다.",
            hint="값의 부호와 시점의 부호를 구별하세요.",
        ),
        quiz.Numeric(
            "l11_q5",
            r"$h[n]=(-0.75)^nu[n]$이고 음수 시각을 포함한 모든 정수 $n$에서 입력을 자유롭게 고를 수 있습니다. $|x[n]|\le 2$입니다. 가능한 $|y[0]|$의 최댓값은 얼마입니까?",
            8,
            0.001,
            r"$2/(1-0.75)=8$입니다. $k\ge0$에서 $x[-k]=2(-1)^k$로 고르면 이 상한에 도달합니다.",
            level="상",
            hint="항마다 부호를 맞출 수 있습니다.",
        ),
        quiz.Choice(
            "l11_q6",
            r"인과적 LTI 시스템의 단위 계단 응답이 $s[n]$이면 $h[n]$을 어떻게 구합니까?",
            (r"$s[n]-s[n-1]$", r"$s[n]+s[n-1]$", r"$s[n-1]$", r"$s[n]^2$"),
            0,
            r"$\delta[n]=u[n]-u[n-1]$입니다. 두 입력에 대한 출력을 같은 방식으로 빼면 됩니다.",
            level="상",
            hint="단위 계단 두 개로 임펄스를 만드세요.",
        ),
    ),
    summary=(
        "단위 임펄스 응답을 옮기고 크기를 바꾸어 더하면 모든 유한 길이 입력의 출력을 구할 수 있습니다.",
        "입력 시점과 지연을 더하면 출력 시점입니다. 어느 쪽을 기준으로 세어도 합성곱은 같은 곱을 더합니다.",
        "인과성은 응답이 시작되는 시각으로, BIBO 안정성은 절댓값의 무한합으로 판단합니다.",
    ),
    references=(
        (
            "MIT OpenCourseWare · Signals and Systems, Lecture 4. Convolution",
            "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/resources/lecture-4-convolution/",
        ),
    ),
)
