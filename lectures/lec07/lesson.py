"""Linear time-invariant systems and counterexamples."""

import numpy as np
import streamlit as st

from sp import theme
from sp.lesson import Lesson, Topic
from sp.quiz import Choice, Numeric

RULES = ("두 배", "제곱", "포화", "두 배 후 1 더하기")


def superposition(rule, a, b):
    def apply(x):
        return (2 * x, x**2, np.clip(x, -1, 1), 2 * x + 1)[RULES.index(rule)]

    u = np.array([0, 1, 2, 1, 0, -1, 0]) / 2
    v = np.array([0, 0, 1, 2, 1, 0, 0]) / 2
    return u, v, apply(a * u + b * v), a * apply(u) + b * apply(v)


def _compare(p, q, name1, name2, key):
    n = np.arange(len(p))
    fig = theme.figure(xtitle="표본 번호 n", ytitle="출력")
    theme.stems(fig, n, p, name1, theme.SIG, size=11)
    theme.dots(fig, n, q, name2, theme.OUT, size=7, symbol="diamond")
    theme.show(fig, key)
    i = int(np.argmax(np.abs(p - q)))
    gap = abs(p[i] - q[i])
    if gap > 1e-9:
        st.markdown(
            f"**반례를 찾았습니다.** $n={i}$에서 두 값은 {p[i]:g}와 {q[i]:g}입니다. 차이의 최댓값은 **{gap:g}**입니다."
        )
    else:
        st.markdown("**이 입력에서는 두 결과가 겹칩니다.** 모든 입력에서 성립하는지는 식으로 따져 보세요.")


def _linearity():
    rule = st.segmented_control(
        "출력 규칙", RULES, default="포화", required=True, key="l07a_rule", persist_state="session"
    )
    st.caption("포화는 입력이 1보다 크면 1로, −1보다 작으면 −1로 자릅니다.")
    c, d = st.columns(2)
    a = c.slider("첫 입력의 계수 a", -2.0, 2.0, 1.0, 0.25, key="l07a_a", persist_state="session")
    b = d.slider("둘째 입력의 계수 b", -2.0, 2.0, 1.0, 0.25, key="l07a_b", persist_state="session")
    u, v, p, q = superposition(rule, a, b)
    st.dataframe(
        {"n": np.arange(len(u)), "u": u, "v": v, "a·u + b·v": a * u + b * v, "합친 뒤 처리": p, "처리한 뒤 합치기": q},
        hide_index=True,
    )
    _compare(p, q, "합친 뒤 처리", "처리한 뒤 합치기", "l07a_graph")
    st.caption(
        {
            "두 배": "분배법칙으로 두 결과가 항상 같습니다.",
            "두 배 후 1 더하기": "두 상수항의 차이는 1−a−b입니다. a+b=1이면 이 반례를 놓칩니다.",
            "제곱": "a=b=1일 때 두 입력이 겹치면 교차항 2uv가 생깁니다.",
            "포화": "a=b=0.25에서는 어떤 값도 한계를 넘지 않습니다. a=b=1도 시험해 보세요.",
        }[rule]
    )


def shifted_pair(rule, d):
    n = np.arange(12)
    x = np.array([0, 1, -2, 1, 2, 0, 0, 0, 0, 0, 0, 0])

    def apply(u):
        return (2 * u, u**2, n * u)[rule]

    def delay(u):
        return np.pad(u, (d, 0))[: len(u)]

    return apply(delay(x)), delay(apply(x))


def _invariance():
    rules = ["2x[n]", "x[n]²", "n·x[n]"]
    rule = st.radio("출력 규칙", rules, index=2, horizontal=True, key="l07b_rule", persist_state="session")
    d = st.slider("지연시킬 표본 수 d", 0, 6, 2, key="l07b_d", persist_state="session")
    st.caption("입력은 n=1, 2, 3, 4에서 각각 1, −2, 1, 2이며 나머지 시각에는 0입니다.")
    p, q = shifted_pair(rules.index(rule), d)
    _compare(p, q, "지연 → 처리", "처리 → 지연", "l07b_graph")
    if rule == rules[2]:
        st.markdown(
            f"두 경로의 차이는 $d\\,x[n-d]$입니다. 입력의 절댓값이 최대 2이므로 가장 큰 차이는 $2\\times {d}={2 * d}$입니다."
        )
    else:
        st.markdown("같은 표본을 같은 규칙으로 바꿉니다. 제곱도 시불변입니다. 앞의 선형성 실험과 비교해 보세요.")


def _causality():
    k = st.slider("현재 시각 k", 1, 16, 5, key="l07c_k", persist_state="session")
    rules = ["두 점 평균", "한 칸 앞서 읽기", "누적합"]
    rule = st.radio("출력 규칙", rules, horizontal=True, index=1, key="l07c_rule", persist_state="session")
    n = np.arange(19)
    x = np.ones_like(n, dtype=float)
    z = np.where(n <= k, 1.0, -1.0)

    def process(v):
        if rule == rules[0]:
            return (v[1:-1] + v[:-2]) / 2
        if rule == rules[1]:
            return v[2:]
        return np.cumsum(v)[1:-1]

    y, w = process(x), process(z)
    fig = theme.figure(rows=2, height=420, xtitle="표본 번호 n", row_titles=["입력", "출력"])
    theme.line(fig, n, x, "입력 A", theme.SIG, row=1, shape="hv")
    theme.dots(fig, n, z, "입력 B", theme.OUT, row=1)
    theme.line(fig, n[1:-1], y, "출력 A", theme.SIG, row=2, shape="hv")
    theme.dots(fig, n[1:-1], w, "출력 B", theme.OUT, row=2)
    for row in (1, 2):
        theme.band(fig, k - 0.25, k + 0.25, row=row, color=theme.AUX, opacity=0.28)
    theme.show(fig, "l07c_graph")
    st.markdown(f"두 입력은 **{k}번까지** 같습니다. 이때 출력 A는 **{y[k - 1]:g}**, B는 **{w[k - 1]:g}**입니다.")
    st.caption(
        [
            "평균은 현재와 직전 값만 읽습니다. 입력을 ±1 이내로 제한하면 출력도 그 범위 안에 있습니다.",
            "미래 입력만 바꿔도 현재 출력이 달라집니다. 실시간으로 이 값을 내려면 한 표본을 기다려야 합니다.",
            "누적합은 미래를 읽지 않습니다. 입력 A를 계속 1로 유지하면 출력은 k+1로 한없이 커집니다.",
        ][rules.index(rule)]
    )
    st.caption("두 입력 모두 0번 이전에는 0입니다. 앞뒤 표본이 필요한 규칙을 위해 출력은 1~17번만 표시합니다.")


LESSON = Lesson(
    number=7,
    title="선형성과 시불변성을 따로 검사하기",
    lead="두 사람이 함께 말한 녹음과 각자 녹음한 뒤 더한 소리가 다르다면, 녹음기에서 어떤 일이 일어났을까요?",
    topics=(
        Topic(
            title="선형성의 두 조건",
            idea="먼저 섞고 처리한 결과와 각각 처리한 뒤 같은 비율로 섞은 결과를 비교합니다.",
            theory=r"시스템 $T$는 입력 신호 전체를 받아 출력 신호로 바꾸는 규칙입니다. 선형이면 입력의 합을 보존하고, 입력의 크기를 바꾼 만큼 출력도 바뀝니다. 두 조건을 **중첩 원리**로 묶을 수 있습니다.",
            formula=r"T(au+bv)=aT(u)+bT(v)",
            symbols={
                "u,v": "임의의 두 입력 신호",
                "a,b": "임의의 실수 계수",
                "T": "두 경로에 공통으로 적용한 시스템",
            },
            steps=(
                r"$a=b=1$을 넣으면 가법성 $T(u+v)=T(u)+T(v)$를 얻습니다.",
                r"$b=0$이면 동차성 $T(au)=aT(u)$입니다. 따라서 선형이면 $T(0)=0$입니다.",
                r"역으로 가법성을 먼저 쓰고 두 항에 동차성을 적용하면 중첩식이 나옵니다. 한 번이라도 어긋나면 선형이 아닙니다.",
            ),
            example=r"제곱 장치에 한 시각의 값 1과 2를 넣습니다. 합친 뒤 제곱하면 $3^2=9$, 각각 제곱해 더하면 $1+4=5$입니다. 0을 넣으면 0이 나와도 이 장치는 비선형입니다.",
            lab_title="포화된 녹음에서 덧셈 순서 바꾸기",
            lab=_linearity,
            tasks=(
                "포화에서 두 계수를 0.25로 줄인 뒤, 각각 1로 올릴 때 어느 점부터 달라질지 예측하세요.",
                "두 배 후 1 더하기에서 계수 합이 1일 때와 2일 때를 비교하세요.",
            ),
            check=Numeric(
                "l07_ca",
                r"$T(x)=3x-2$에서 입력이 모두 0일 때 출력값은?",
                -2,
                0.001,
                "입력 항은 0이지만 상수항 −2가 남아 선형성을 깨뜨립니다.",
                hint="x에 0을 대입하세요.",
            ),
        ),
        Topic(
            title="시계를 옮겨 보는 실험",
            idea="입력을 늦춰도 출력이 같은 모양으로 똑같이 늦어져야 시불변입니다.",
            theory=r"입력 지연과 시스템 처리를 수행하는 순서를 바꿔 봅니다. 모든 입력과 모든 정수 지연에서 일치하면 시불변입니다. 선형성과 시불변성을 모두 만족하는 시스템을 **LTI**라고 부릅니다. 시간 반전 $y[n]=x[-n]$은 2번 값을 −2번으로 보냅니다. 먼저 지연한 $z[n]=x[n-d]$를 뒤집으면 $z[-n]=x[-n-d]$이고, 반전 뒤 지연하면 $y[n-d]=x[-(n-d)]$입니다. 0번에 있던 한 점은 두 경로에서 각각 −d번과 d번으로 갑니다.",
            formula=r"T(D_d x)[n]=(D_d T(x))[n]",
            symbols={"D_d": "신호를 d칸 미루는 연산자", "D_dx[n]": "시각 n에서 읽는 원래 값 x[n−d]"},
            steps=(
                r"입력을 미루면 $x[n-d]$가 됩니다. 이 신호를 장치에 넣어 첫 출력을 계산합니다.",
                r"이번에는 $y[n]=T(x)[n]$을 먼저 구하고 $y[n-d]$를 읽습니다.",
                r"규칙이 $nx[n]$이면 두 경로의 값은 각각 $nx[n-d]$, $(n-d)x[n-d]$입니다. 차이는 $dx[n-d]$입니다.",
            ),
            example=r"$x[1]=1$이고 $d=2$입니다. $n=3$에서 입력을 늦춘 뒤 시각을 곱하면 $3\times1=3$, 먼저 시각을 곱한 뒤 늦추면 $1\times1=1$입니다.",
            lab_title="지연과 장치의 순서 교환하기",
            lab=_invariance,
            tasks=(
                "n·x[n]에서 d를 0에서 2로 바꾸세요. 0만 시험하면 무엇을 놓칠까요?",
                "제곱으로 바꾸고 d를 늘리세요. 비선형이어도 두 결과가 겹치는지 확인하세요.",
            ),
            check=Choice(
                "l07_cb",
                r"$y[n]=n x[n]$을 분류하면?",
                ("선형·시불변", "선형·시변", "비선형·시불변", "비선형·시변"),
                1,
                "n은 입력과 무관한 계수이므로 중첩은 되지만, 지연하면 계수가 달라집니다.",
                hint="입력의 두 배와 입력의 지연을 따로 검사하세요.",
            ),
        ),
        Topic(
            title="실시간 계산과 안정성",
            idea="미래를 읽는지와 출력이 끝없이 커질 수 있는지는 별개의 질문입니다.",
            theory=r"현재까지 같은 두 입력이 현재까지 같은 출력을 내면 **인과적**입니다. 크기가 제한된 모든 입력에 대해 출력도 제한되면 **BIBO 안정**입니다. LTI라는 사실만으로 어느 쪽도 보장되지 않습니다.",
            formula=r"\sup_n |x[n]|<\infty\ \Rightarrow\ \sup_n |y[n]|<\infty",
            symbols={r"\sup": "전체 시각에서 값의 최소 상계", "x[n],y[n]": "입력과 출력"},
            steps=(
                r"미래 한 점을 읽는 $y[n]=x[n+1]$에서 내일의 입력만 바꾸면 오늘의 출력이 바뀝니다. 하지만 출력의 크기는 입력의 상계를 넘지 않습니다.",
                r"반대로 $y[n]=\sum_{m=-\infty}^n x[m]$은 과거와 현재만 읽습니다. 여기서는 0번 이전에 입력이 0이라고 둡니다.",
                r"입력을 0번부터 계속 1로 두면 $y[n]=n+1$입니다. 유한한 창에서 관찰한 증가 추세를 일반식으로 확인해야 불안정성이 증명됩니다.",
            ),
            example=r"$|x[n]|\le3$이면 두 점 평균에 대해 $|y[n]|\le (|x[n]|+|x[n-1]|)/2\le3$입니다. 과거와 현재 값만 사용하므로 인과적이기도 합니다.",
            lab_title="미래만 다른 두 입력 비교하기",
            lab=_causality,
            tasks=(
                "한 칸 앞서 읽기에서 음영으로 표시한 현재 시각의 두 출력이 같은지 보세요.",
                "누적합에서 현재 시각을 옮겨 입력 A와 출력 A의 변화량을 비교하세요.",
            ),
            check=Choice(
                "l07_cc",
                r"$y[n]=x[n+2]-x[n]$의 성질은?",
                ("인과적이고 안정", "인과적이고 불안정", "비인과적이고 안정", "비인과적이고 불안정"),
                2,
                "미래 입력이 필요합니다. 입력의 크기가 B 이하면 출력의 크기는 2B 이하입니다.",
                hint="시각과 최댓값을 따로 봅니다.",
            ),
        ),
    ),
    questions=(
        Numeric(
            "l07_q1",
            r"선형 시스템에서 $T(u)[3]=2$, $T(v)[3]=-1$일 때 $T(3u-2v)[3]$은?",
            8,
            0.001,
            r"$3(2)-2(-1)=8$입니다.",
            hint="계수를 출력으로 옮기세요.",
        ),
        Choice(
            "l07_q2",
            r"$T(x)[n]=|x[n]|$에서 실패하는 검사는?",
            ("영입력", "시불변성", "인과성", "음수 계수에 대한 동차성"),
            3,
            r"1과 −1의 절댓값이 같아서 $T(-x)=-T(x)$가 일반적으로 성립하지 않습니다.",
            hint="입력 부호를 바꿔 보세요.",
        ),
        Choice(
            "l07_q3",
            r"시불변 장치가 $x[n]$에 대해 $y[n]$을 냅니다. $x[n+3]$의 출력은?",
            (r"$y[n+3]$", r"$y[n-3]$", r"$3y[n]$", r"$y[3n]$"),
            0,
            "입력과 출력이 모두 3칸 앞당겨집니다.",
            hint="지연 d를 음수로 놓으세요.",
        ),
        Numeric(
            "l07_q4",
            r"$|x[n]|\le 2$일 때 $|3x[n]-2x[n-1]|$의 가능한 최댓값은?",
            10,
            0.001,
            "삼각 부등식으로 10이 상계입니다. 연속 두 값이 −2, 2이면 실제로 10입니다.",
            hint="부호가 반대인 두 값을 고르세요.",
            level="상",
        ),
        Choice(
            "l07_q5",
            "한 녹음에서 두 입력의 합을 보존했습니다. 내릴 수 있는 결론은?",
            ("선형이다", "시불변이다", "그 입력 쌍에 대한 가법성을 확인했다", "모든 입력에 대해 가법적이다"),
            2,
            "포화 장치도 작은 두 신호에 대해서는 덧셈을 보존할 수 있습니다.",
            hint="검사하지 않은 입력을 생각하세요.",
        ),
        Choice(
            "l07_q6",
            r"$y[n]=x[-n]$은 어떤 시스템입니까?",
            ("선형·시불변", "선형·시변", "비선형·시불변", "비선형·시변"),
            1,
            r"시간 반전은 합을 보존합니다. 두 지연 검사의 결과는 $x[-n-d]$와 $x[-n+d]$입니다.",
            hint="반전과 지연의 순서를 바꿔 보세요.",
            level="상",
        ),
    ),
    summary=(
        "중첩은 입력을 섞는 순서로, 시불변성은 시계를 옮기는 순서로 검사합니다.",
        "하나의 반례면 성질을 기각할 수 있습니다. 성립을 증명하려면 모든 입력을 다뤄야 합니다.",
        "인과성은 미래 입력의 필요성, 안정성은 출력의 상계에 관한 조건입니다.",
    ),
    references=(
        (
            "MIT OCW · 시스템의 성질",
            "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/resources/lecture-3-signals-and-systems-part-ii/",
        ),
    ),
)
