"""Execute difference equations with explicit initial conditions."""

import numpy as np
import streamlit as st

from sp import diagram, theme
from sp.lesson import Lesson, Topic
from sp.quiz import Choice, Numeric


def recurrence(x, a, initial=0.0, *, b=0.0):
    """y[n] = x[n] + a y[n-1] + b y[n-2], y[-2] = 0."""
    earlier, previous = 0.0, initial
    y = np.empty(len(x))
    for i, value in enumerate(x):
        y[i] = value + a * previous + b * earlier
        earlier, previous = previous, y[i]
    return y


def _trace():
    rules = ["한 점", "단위 계단", "세 점 펄스"]
    rule = st.radio("입력", rules, horizontal=True, key="l10a_rule", index=2, persist_state="session")
    a = st.slider("이전 출력에 곱할 a", -1.0, 1.0, 0.5, 0.125, key="l10a_a", persist_state="session")
    k = st.slider("계산할 표본 n", 0, 11, 3, key="l10a_k", persist_state="session")
    n = np.arange(12)
    x = (n < [1, len(n), 3][rules.index(rule)]).astype(float)
    y = recurrence(x, a)
    past = np.r_[0, y[:-1]]
    diagram.render(
        diagram.text(6, 43, f"x[{k}] = {x[k]:g}", anchor="start")
        + diagram.arrow(78, 39, 202, 39)
        + diagram.plus(214, 39)
        + diagram.arrow(226, 39, 410, 39)
        + diagram.text(420, 43, f"y[{k}] = {y[k]:.4g}", anchor="start")
        + diagram.arrow(368, 39, 368, 90)
        + diagram.box(307, 90, 122, 55, "한 칸 보관", f"이전 값 {past[k]:.4g}")
        + diagram.arrow(307, 117, 261, 117)
        + diagram.box(167, 90, 94, 55, f"× {a:g}", f"{a * past[k]:.4g}")
        + diagram.arrow(214, 90, 214, 51),
        551,
        156,
        "입력에 한 칸 전 출력의 a배를 더하고 새 출력을 다음 계산에 사용합니다.",
    )
    st.markdown(f"**{k}번 표본**  $y[{k}]={x[k]:g}+({a:g})({past[k]:.5g})\\approx {y[k]:.5g}$")
    fig = theme.figure(xtitle="표본 번호 n", ytitle="신호값", height=272)
    theme.stems(fig, n, x, "입력", theme.RAW, size=10)
    theme.stems(fig, n[: k + 1], y[: k + 1], "계산한 출력", theme.OUT, size=7)
    theme.band(fig, k - 0.25, k + 0.25, color=theme.AUX, opacity=0.3)
    fig.update_xaxes(range=[-0.5, 11.5], dtick=1)
    theme.show(fig, "l10a_plot")
    st.dataframe(
        {
            "n": n[: k + 1],
            "x[n]": x[: k + 1],
            "y[n−1]": past[: k + 1],
            "a·y[n−1]": a * past[: k + 1],
            "y[n]": y[: k + 1],
        },
        hide_index=True,
        height="content",
    )
    st.caption("계산은 y[−1] = 0에서 시작합니다. 표에는 현재 위치까지 계산한 값만 표시합니다.")


def _initial():
    a = st.slider("피드백 계수 a", -1.2, 1.2, 0.8, 0.1, key="l10b_a", persist_state="session")
    init = st.slider("시작 직전의 출력 y[−1]", -3.0, 3.0, 2.0, 0.5, key="l10b_initial", persist_state="session")
    pulse = st.toggle("입력도 넣기", value=True, key="l10b_pulse", persist_state="session")
    n = np.arange(17)
    inputs = {"세 점 펄스": (n < 3).astype(float), "단위 계단": np.ones(n.size), "부호 교대": (-1.0) ** n}
    kind = st.radio(
        "입력 모양", list(inputs), horizontal=True, disabled=not pulse, key="l10b_kind", persist_state="session"
    )
    x = inputs[kind] if pulse else np.zeros(n.size)
    forced = recurrence(x, a)
    natural = init * a ** (n + 1)
    actual = recurrence(x, a, init)
    fig = theme.figure(xtitle="표본 번호 n", ytitle="출력")
    if pulse:
        theme.line(fig, n, x, "입력 x", theme.RAW, dash="dash", shape="hv", width=1)
    theme.line(fig, n, forced, "입력의 효과", theme.SIG)
    theme.line(fig, n, natural, "초기값의 효과", theme.AUX, dash="dot")
    theme.dots(fig, n, actual, "둘을 합한 출력", theme.OUT)
    theme.show(fig, "l10b_plot")
    st.markdown(
        f"**0번**에서는 {forced[0]:g} + ({natural[0]:.3g}) = {actual[0]:.3g}입니다. "
        f"**16번**에 남은 초기값 효과는 {natural[-1]:.4g}입니다."
    )
    st.caption(
        "세 점 펄스는 0~2번만 1입니다. 단위 계단은 계속 1이고 부호 교대는 1부터 시작해 매번 부호가 바뀝니다. 선은 표본을 잇는 보조선입니다."
    )
    if init == 0 or a == 0:
        st.markdown("현재 초기값은 0번 이후의 출력에 영향을 주지 않습니다.")
    elif abs(a) < 1:
        st.markdown("초기값이 남긴 차이는 매번 절댓값이 작아집니다. a가 음수이면 부호도 바뀝니다.")
    elif abs(a) == 1:
        st.markdown(
            "초기값의 효과가 사라지지 않습니다. aⁿ 형태의 유계 입력을 0번부터 계속 넣으면 같은 위상으로 누적되어 출력의 크기가 커집니다."
        )
    else:
        st.markdown("초기값의 효과가 점점 커집니다. 입력을 꺼서 이 성분만 남겨 보세요.")
    if pulse and abs(a) == 1:
        resonant = "단위 계단" if a == 1 else "부호 교대"
        if kind == resonant:
            st.markdown(
                r"**입력과 되먹임의 부호가 매번 맞습니다.** 초기값을 0으로 둔 출력은 "
                r"$y[n]=(n+1)a^n$이므로 입력의 크기는 1이어도 출력의 크기는 제한 없이 커집니다."
            )
        else:
            st.markdown(
                f"지금은 출력이 제한됩니다. **{resonant}**를 선택해 같은 장치의 출력이 계속 커질 수 있는지 확인하세요."
            )


def _second_order():
    r = st.slider("진폭을 결정하는 반지름 r", 0.5, 1.1, 0.9, 0.05, key="l10c_r", persist_state="session")
    period = st.slider("진동 주기 P (표본)", 3, 16, 8, key="l10c_period", persist_state="session")
    w = 2 * np.pi / period
    a, b = 2 * r * np.cos(w), -(r**2)
    n = np.arange(33)
    y = recurrence((n == 0).astype(float), a, b=b)
    envelope = r**n / np.sin(w)
    predicted = envelope * np.sin((n + 1) * w)
    st.latex(rf"y[n]=x[n]+({a:.4f})y[n-1]-{r**2:.4f}y[n-2]")
    fig = theme.figure(xtitle="표본 번호 n", ytitle="단위 임펄스에 대한 출력")
    theme.line(fig, n, envelope, "크기 상한", theme.RAW, dash="dot")
    theme.line(fig, n, -envelope, "하한", theme.RAW, dash="dot", showlegend=False)
    theme.stems(fig, n, y, "반복 계산", theme.SIG, size=11)
    theme.dots(fig, n, predicted, "일반식", theme.OUT, size=7, symbol="diamond")
    theme.show(fig, "l10c_graph")
    st.markdown(
        f"첫 값은 1, 한 주기 뒤의 값은 **{y[period]:.5g}**입니다. 한 주기마다 **{r**period:.5g}배**가 됩니다. "
        f"두 계산 방식의 최대 차이는 {np.max(abs(y - predicted)):.1e}입니다."
    )
    st.caption(
        "처음 두 저장값은 0이고 0번 입력만 1입니다. 위의 계수는 반올림해 표시하며, 그래프는 반올림하기 전 값으로 계산합니다."
    )
    if r == 1:
        st.markdown(
            "r=1이면 이 임펄스 응답은 계속 진동합니다. 같은 주파수로 계속 힘을 주면 공진하므로 유계 입력에도 출력이 한없이 커질 수 있습니다."
        )


LESSON = Lesson(
    number=10,
    title="차분방정식으로 다음 출력 계산하기",
    lead="센서 입력이 이미 0인데 출력에 흔적이 남습니다. 장치가 이전 출력을 어디에 저장하고 언제 다시 읽는지 한 칸씩 따라갑니다.",
    topics=(
        Topic(
            title="이전 출력을 다시 쓰는 계산",
            idea="차분방정식은 여러 시각의 입력과 출력을 연결합니다. 현재 출력 항을 왼쪽에 두면 실행 순서가 보입니다.",
            theory=r"과거 입력만 저장할 수도 있고, 과거 출력까지 저장해 되먹임(피드백)을 만들 수도 있습니다. 현재 출력의 계수가 0이 아니면 식 전체를 그 값으로 나누어 현재 출력을 구합니다. 여기서는 계수가 고정되고 미래를 읽지 않는 경우를 다룹니다.",
            formula=r"y[n]=x[n]+a\,y[n-1]",
            symbols={
                "x[n]": "새로 도착한 입력",
                "y[n-1]": "한 칸 전에 저장한 출력",
                "a": "이전 출력이 현재에 미치는 비율",
            },
            steps=(
                r"$2y[n]-y[n-1]=2x[n]$에서 이전 출력을 우변으로 넘기고 2로 나누면 $a=0.5$인 식이 됩니다.",
                r"$y[-1]$을 준비하고 $y[0]=x[0]+a y[-1]$을 계산합니다.",
                r"계산이 끝나면 $y[0]$을 저장합니다. 다음에는 $y[1]=x[1]+a y[0]$입니다. 같은 순서를 반복합니다.",
            ),
            example=r"입력이 $[1,1,1,0]$이고 $a=0.5$, $y[-1]=0$입니다. 출력은 순서대로 $1$, $1+0.5=1.5$, $1+0.75=1.75$, $0+0.875=0.875$입니다. 입력이 꺼진 뒤에도 직전 출력이 남습니다.",
            lab_title="한 칸씩 전진하며 저장값 확인하기",
            lab=_trace,
            tasks=(
                "세 점 펄스에서 3번 출력이 0이 될지 먼저 예상해 보세요.",
                "a를 −0.5로 바꾸고 3번부터 부호가 어떻게 바뀌는지 확인하세요.",
            ),
            check=Numeric(
                "l10_ca",
                r"$4y[n]-2y[n-1]=x[n]$입니다. 현재 입력이 4, 직전 출력이 3이면 현재 출력은?",
                2.5,
                0.001,
                "(4+2×3)/4=2.5입니다.",
                hint="우변으로 넘기면 부호가 바뀝니다.",
                fmt="%.3f",
            ),
        ),
        Topic(
            title="초기값이 만든 응답 분리하기",
            idea="같은 차분식에 같은 입력을 주어도 저장된 값이 다르면 출력이 달라집니다.",
            theory=r"입력을 끄고 초기값만 남긴 응답을 영입력 응답, 저장값을 모두 0으로 하고 신호만 넣은 응답을 영상태 응답이라고 부릅니다. 선형 차분식에서 전체 응답은 둘의 합입니다. 0이 아닌 초기 상태를 고정하면 입력에서 전체 출력으로 가는 관계가 선형성을 잃을 수 있습니다.",
            formula=r"y[n]=a^{n+1}c+\sum_{k=0}^n a^{n-k}x[k]",
            symbols={"c": "시작 직전 출력 y[−1]", "n": "0부터 세는 현재 번호", "k": "입력이 들어온 번호"},
            steps=(
                r"두 번 대입하면 $y[1]=a^2c+ax[0]+x[1]$입니다. 초기값에는 0번부터 이미 a가 한 번 곱해졌습니다.",
                r"n번까지 반복하면 초기값에는 $a^{n+1}$, k번 입력에는 $a^{n-k}$가 곱해집니다.",
                r"$|a|<1$이면 초기값 영향은 사라집니다. 입력의 크기가 B 이하이면 영상태 출력의 크기는 기하급수 합에 의해 $B/(1-|a|)$ 이하입니다.",
            ),
            example=r"$a=-0.5$, $c=2$, $x[0]=1$, $x[1]=0$입니다. 1번의 초기값 효과는 $0.25(2)=0.5$, 입력 효과는 $-0.5$로 서로 지워집니다. 직접 계산해도 $y[0]=0$, $y[1]=0$입니다.",
            lab_title="입력과 초기 상태를 따로 켜고 끄기",
            lab=_initial,
            tasks=(
                "입력을 끄고 a=−0.8과 a=0.8에서 차이의 크기와 부호를 비교하세요.",
                "a=1에서 입력을 켜 보세요. 세 점 펄스와 영원히 지속되는 계단 입력을 구별하세요.",
            ),
            check=Numeric(
                "l10_cb",
                r"$y[n]=x[n]+0.5y[n-1]$에서 두 입력이 같고 $y[-1]$의 차이가 8이면 2번 출력의 차이는?",
                1,
                0.001,
                r"$8(0.5)^3=1$입니다.",
                hint="0, 1, 2번까지 계수가 세 번 곱해집니다.",
            ),
        ),
        Topic(
            title="두 칸의 기억으로 진동 만들기",
            idea="2차 차분식에서는 진동 간격과 감쇠 속도를 따로 바꿀 수 있습니다.",
            theory=r"두 과거 출력을 쓰는 식에는 두 초기값이 필요합니다. $y[-1]=y[-2]=0$에서 0번에만 1을 넣습니다. 아래 식에서 $0<\theta<\pi$, $r>0$이라 두 진동 모드는 서로 다른 복소켤레입니다.",
            formula=r"y[n]=x[n]+2r\cos\theta\,y[n-1]-r^2 y[n-2]",
            symbols={
                "r": "진폭을 한 표본마다 조절하는 비율",
                r"\theta": "한 표본에 진행하는 각도 2π/P",
                "P": "사인파 한 주기의 표본 수",
            },
            steps=(
                r"입력이 사라진 구간에 $y[n]=\lambda^n$을 넣어 $\lambda^2-2r\cos\theta\,\lambda+r^2=0$을 얻습니다.",
                r"두 근 $r e^{\pm j\theta}$를 오일러 공식으로 풀면 실수 출력은 $r^n(A\cos(n\theta)+B\sin(n\theta))$ 꼴입니다. $y[0]=1$을 대입하면 $A=1$입니다.",
                r"$y[1]=2r\cos\theta$이므로 $\cos\theta+B\sin\theta=2\cos\theta$입니다. 따라서 $B=\cos\theta/\sin\theta$입니다.",
                r"두 항을 통분하고 사인의 덧셈 공식을 쓰면 분자는 $\sin\theta\cos(n\theta)+\cos\theta\sin(n\theta)=\sin((n+1)\theta)$입니다. 한 칸 더한 각도는 여기서 나옵니다.",
                r"따라서 $y[n]=r^n\sin((n+1)\theta)/\sin\theta$입니다. 이 실험에서 $P>2$는 정수이고 $\theta=2\pi/P$입니다. $P$칸 뒤에 위상이 한 바퀴 돌아 $y[n+P]=r^P y[n]$이 됩니다. $r$이 1과 다르면 진폭은 달라집니다.",
            ),
            example=r"$P=4$, $r=0.5$이면 $\cos(\pi/2)=0$입니다. 0번 이후에는 두 칸 전 값에 −0.25를 곱합니다. 처음 다섯 값은 $1,0,-0.25,0,0.0625$입니다. 반면 $r=1$에서 $1,0,-1,0$을 계속 반복해 넣으면 $y[n]=x[n]-y[n-2]$이므로 $1,0,-2,0,3,\ldots$로 커집니다. 한 번만 건드린 결과와 계속 힘을 준 결과가 다릅니다.",
            lab_title="반복식과 진동의 일반식 겹치기",
            lab=_second_order,
            tasks=(
                "P=4와 r=0.5로 시작해 짝수 번째 값만 손으로 계산하세요.",
                "P를 고정하고 r을 0.9에서 1.1까지 올리세요. 진동 간격과 크기 중 무엇이 변합니까?",
            ),
            check=Choice(
                "l10_cc",
                "이 실험에서 r=1인 임펄스 응답이 계속 진동합니다. 옳은 판단은?",
                (
                    "항상 안정이다",
                    "주기가 두 배가 된다",
                    "같은 주파수의 지속 입력에서 출력이 커질 수 있다",
                    "초기값이 필요 없다",
                ),
                2,
                "크기가 제한된 한 시험 신호에 대한 출력만으로는 안정성을 보장하지 못합니다. 이 경우 공진이 가능합니다.",
                hint="진동과 같은 박자로 힘을 계속 가한다고 상상하세요.",
                level="상",
            ),
        ),
    ),
    questions=(
        Numeric(
            "l10_q1",
            r"$y[n]=0.25y[n-1]+2x[n]$입니다. 초기값은 0이고 0번 입력만 1입니다. $y[2]$는?",
            0.125,
            0.0001,
            "2, 0.5, 0.125 순입니다.",
            hint="입력의 계수 2는 한 번만 적용됩니다.",
            fmt="%.4f",
        ),
        Choice(
            "l10_q2",
            r"$y[n]=x[n]-0.4y[n-1]$에서 $y[-1]=2$로 고정했습니다. 입력에 대한 선형성이 깨지는 직접적인 근거는?",
            ("입력이 실수이다", "계수가 음수다", "저장소가 한 칸이다", "0 입력에서 첫 출력이 −0.8이다"),
            3,
            "선형 장치는 0 입력에 0 출력을 내야 합니다.",
            hint="처음 입력에 0을 넣으세요.",
        ),
        Numeric(
            "l10_q3",
            r"$y[n]=x[n]+0.8y[n-1]$에 0번부터 계속 1을 넣고 초기값을 0으로 둡니다. 출력의 극한은?",
            5,
            0.001,
            r"기하급수의 합은 $1/(1-0.8)=5$입니다.",
            hint="초기값 영향이 사라지면 연속한 두 값은 같은 극한에 접근합니다.",
        ),
        Choice(
            "l10_q4",
            r"초기값 0에서 $y[n]=x[n]-y[n-1]$의 출력 크기가 한없이 커지는 입력은? 모두 0번부터 시작합니다.",
            ("한 점짜리 임펄스", "1과 −1의 무한 반복", "모든 입력 0", "계속 1"),
            1,
            "교대로 넣으면 1, −2, 3, −4 순으로 자랍니다. 상수 1은 1과 0을 반복합니다.",
            hint="앞의 네 값을 써 보세요.",
            level="상",
        ),
        Numeric(
            "l10_q5",
            r"$y[n]=x[n]+0.5y[n-1]-0.25y[n-2]$에서 두 초기값은 0입니다. 처음 세 입력이 2, 1, 0이면 $y[2]$는?",
            0.5,
            0.001,
            "y[0]=2, y[1]=2이므로 세 번째 결과는 1−0.5=0.5입니다.",
            hint="두 칸 전 출력도 저장하세요.",
            fmt="%.3f",
        ),
        Numeric(
            "l10_q6",
            r"2차 진동 실험에서 0번에만 1을 넣고 두 초기값은 0입니다. $r=0.5$, $P=6$이면 한 주기 뒤인 6번 출력은?",
            1 / 64,
            0.00001,
            r"$0.5^6=1/64=0.015625$입니다.",
            hint="한 주기 뒤 사인 부분은 원래 값과 같습니다.",
            level="상",
            fmt="%.6f",
            step=0.000001,
        ),
    ),
    summary=(
        "현재 출력을 계산한 뒤 저장값을 갱신합니다.",
        "초기값 효과와 입력 효과를 나누면 같은 식으로 서로 다른 결과가 나오는 이유를 설명할 수 있습니다.",
        "진동의 반복 간격은 근의 각도에서, 감쇠와 증폭은 근의 크기에서 읽습니다.",
    ),
    references=(
        (
            "MIT OCW · 미분방정식과 차분방정식",
            "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/resources/lecture-6-systems-represented-by-differential-equations/",
        ),
        (
            "MIT OCW · 피드백과 기본 모드",
            "https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/resources/lecture-3-feedback-poles-and-fundamental-modes/",
        ),
    ),
)
