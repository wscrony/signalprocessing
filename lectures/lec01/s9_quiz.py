"""Lecture 1, section 9: self-test (intermediate and harder questions)."""

from __future__ import annotations

import streamlit as st

from sp import quiz, ui
from sp.quiz import Choice, Numeric

QUESTIONS: tuple[quiz.Question, ...] = (
    Choice(
        qid="l1_q01",
        prompt="다음 중 독립 변수가 **공간과 시간 모두**인 signal은 무엇입니까?",
        options=("마이크로 녹음한 목소리", "흑백 사진 한 장", "흑백 movie", "해마다 기록한 sunspot 수"),
        answer=2,
        explain="Movie는 frame 안의 위치 $(m, n)$와 frame 번호 $k$에 따라 값이 변하는 $f[m, n, k]$입니다. "
        "목소리와 sunspot 수는 시간만, 사진은 공간만 독립 변수입니다.",
        hint="각 signal에서 '무엇이 바뀌면 값이 바뀌는지'를 세어 보세요.",
    ),
    Numeric(
        qid="l1_q02",
        prompt="음성을 $f_s = 8$ kHz로 2.5초 동안 녹음했습니다 (mono). Sample은 모두 몇 개입니까?",
        answer=20000,
        tol=0.5,
        unit="개",
        step=1000.0,
        fmt="%.0f",
        explain="$8000\\ \\text{sample/s} \\times 2.5\\ \\text{s} = 20\\,000$개입니다.",
        hint="Sample 수 = sampling rate × 시간.",
    ),
    Numeric(
        qid="l1_q03",
        prompt="가로 100, 세로 100 pixel인 흑백 movie를 초당 20 frame으로 5초 동안 찍었습니다. "
        "저장해야 할 값은 모두 몇 개입니까?",
        answer=1_000_000,
        tol=0.5,
        unit="개",
        step=100000.0,
        fmt="%.0f",
        explain="Frame 하나에 $100 \\times 100 = 10\\,000$개, frame 수는 $20 \\times 5 = 100$장이므로 "
        "$10\\,000 \\times 100 = 1\\,000\\,000$개입니다.",
        hint="Frame 하나의 pixel 수에 frame 수를 곱합니다.",
        level="상",
    ),
    Numeric(
        qid="l1_q04",
        prompt="$x[n] = \\{4,\\ 1,\\ 4,\\ 3,\\ 0\\}$ ($n = 0, \\dots, 4$)에 3-point moving average "
        "$y[n] = \\frac{1}{3}(x[n-1] + x[n] + x[n+1])$를 적용했습니다. $y[2]$를 소수 둘째 자리까지 구하세요.",
        answer=8 / 3,
        tol=0.006,
        step=0.01,
        fmt="%.2f",
        explain="$y[2] = \\frac{1}{3}(x[1] + x[2] + x[3]) = \\frac{1}{3}(1 + 4 + 3) = 2.67$입니다.",
        hint="$n = 2$를 넣으면 필요한 값은 $x[1], x[2], x[3]$입니다.",
    ),
    Numeric(
        qid="l1_q05",
        prompt="표준편차가 $\\sigma = 0.3$ mV인 white noise를 9-point moving average에 넣으면 output noise의 "
        "표준편차는 몇 mV가 됩니까?",
        answer=0.1,
        tol=0.001,
        unit="mV",
        step=0.01,
        fmt="%.3f",
        explain="$\\sigma/\\sqrt{M} = 0.3/\\sqrt{9} = 0.1$ mV입니다.",
        hint="분산은 $M$배, 표준편차는 $\\sqrt{M}$배 줄어듭니다.",
    ),
    Numeric(
        qid="l1_q06",
        prompt="Moving average로 white noise의 표준편차를 **5분의 1**로 줄이고 싶습니다. Sample을 몇 개 평균 내야 "
        "합니까?",
        answer=25,
        tol=0.5,
        unit="개",
        step=1.0,
        fmt="%.0f",
        explain="$\\sigma/\\sqrt{M} = \\sigma/5$이려면 $\\sqrt{M} = 5$, 즉 $M = 25$입니다. 표준편차를 $k$배 줄이려면 "
        "$k^2$개가 필요합니다.",
        hint="표준편차는 $\\sqrt{M}$에 반비례합니다.",
        level="상",
    ),
    Choice(
        qid="l1_q07",
        prompt="ECG simulator에서 noise의 표준편차 $\\sigma$를 3배로 키웠습니다. 오차가 가장 작아지는 "
        "moving average의 길이 $M$은 어떻게 됩니까?",
        options=(
            "더 길어진다",
            "더 짧아진다",
            "변하지 않는다",
            "Noise와 상관없이 항상 가장 긴 $M$이 가장 좋다",
        ),
        answer=0,
        explain="기대 오차는 'signal distortion + $\\sigma^2/M$'입니다. $\\sigma$가 커지면 둘째 항이 커지므로, "
        "distortion을 조금 더 감수하더라도 더 길게 평균 내는 쪽이 유리해집니다. Simulator에서 "
        "$\\sigma = 0.12$일 때는 $M = 7$, $\\sigma = 0.30$일 때는 $M = 13$이 가장 좋았습니다.",
        hint="두 오차 가운데 어느 쪽이 커졌는지 생각해 보세요.",
        level="상",
    ),
    Numeric(
        qid="l1_q08",
        prompt="어떤 선로가 $y[n] = x[n] + 0.5\\,x[n-1]$이라는 echo를 만듭니다. 받은 값이 "
        "$y[n] = \\{4,\\ 4,\\ 3\\}$ ($n = 0, 1, 2$)이고 $n < 0$에서 $x[n] = 0$일 때, 보낸 값 $x[2]$는 얼마입니까?",
        answer=2.0,
        tol=0.01,
        step=0.5,
        fmt="%.2f",
        explain="$\\hat{x}[n] = y[n] - 0.5\\,\\hat{x}[n-1]$을 앞에서부터 계산합니다. $\\hat{x}[0] = 4$, "
        "$\\hat{x}[1] = 4 - 0.5 \\times 4 = 2$, $\\hat{x}[2] = 3 - 0.5 \\times 2 = 2$입니다.",
        hint="식을 $x[n]$에 대해 풀고 $n = 0$부터 차례로 구하세요.",
    ),
    Choice(
        qid="l1_q09",
        prompt="흐린 image를 정규화 역필터로 복원할 때 정규화 세기 $\\lambda$를 **지나치게 크게** 잡으면 어떻게 "
        "됩니까?",
        options=(
            "Noise가 더 크게 증폭되어 image 전체가 얼룩으로 덮인다",
            "가는 무늬를 되살리지 못해 여전히 흐린 image가 나온다",
            "원본과 완전히 같은 image가 나온다",
            "Blur의 종류가 초점 흐림에서 흔들림으로 바뀐다",
        ),
        answer=1,
        explain="$\\lambda$는 곱하는 배율의 상한을 낮춥니다. 너무 크면 굵은 무늬조차 충분히 되돌리지 못해 "
        "blur가 남습니다. 첫 번째 보기는 반대로 $\\lambda$가 너무 작을 때 생기는 일입니다.",
        hint="$\\lambda$가 0일 때(역필터)와 반대 방향의 실패입니다.",
        level="상",
    ),
    Numeric(
        qid="l1_q10",
        prompt="Radar가 pulse를 보내고 250 µs 뒤에 echo를 받았습니다. 표적까지의 거리는 몇 km입니까? "
        "($c = 3 \\times 10^{8}$ m/s)",
        answer=37.5,
        tol=0.05,
        unit="km",
        step=0.5,
        fmt="%.1f",
        explain="$R = c\\tau/2 = (3 \\times 10^{8})(250 \\times 10^{-6})/2 = 37\\,500$ m $= 37.5$ km입니다.",
        hint="1 µs가 150 m입니다.",
    ),
    Numeric(
        qid="l1_q11",
        prompt="Carrier가 $f_c = 10$ GHz인 radar에서, 돌아온 echo의 frequency가 보낸 것보다 4 kHz **낮았습니다**. "
        "표적의 속도는 몇 m/s입니까? 다가오면 양수, 멀어지면 음수로 답하세요.",
        answer=-60.0,
        tol=0.5,
        unit="m/s",
        step=10.0,
        fmt="%.1f",
        explain="$f_d = -4$ kHz이므로 $v = c f_d/(2 f_c) = (3 \\times 10^{8})(-4 \\times 10^{3})/(2 \\times 10^{10}) "
        "= -60$ m/s입니다. Frequency가 낮아졌으므로 초속 60 m로 멀어지고 있습니다.",
        hint="Frequency가 낮아졌다는 것은 $f_d$가 음수라는 뜻입니다.",
        level="상",
    ),
    Choice(
        qid="l1_q12",
        prompt="Radar의 송신 pulse 길이를 2배로 늘렸습니다 (진폭과 noise는 그대로). 수신 signal과 pulse의 "
        "inner product에서 echo 위치의 봉우리가 noise 속에서 **더 잘 보이게 되는** 이유는 무엇입니까?",
        options=(
            "Pulse가 길면 noise의 표준편차가 절반으로 줄기 때문에",
            "봉우리 높이는 쌓이는 항의 수에 비례해 2배가 되지만, noise 때문에 생기는 흔들림은 $\\sqrt{2}$배만 "
            "커지기 때문에",
            "Pulse가 길면 빛의 속도가 느려져 지연이 커지기 때문에",
            "Inner product의 값은 pulse 길이와 관계가 없으므로 실제로는 달라지지 않는다",
        ),
        answer=1,
        explain="Echo와 겹친 곳에서는 모든 항이 같은 부호로 쌓이므로 합이 항의 수에 비례합니다. Noise 쪽은 "
        "부호가 제각각이라 합의 표준편차가 항 수의 제곱근에만 비례합니다. 평균을 낼 때 noise가 "
        "$\\sqrt{M}$배 줄어든 것과 같은 원리입니다.",
        hint="같은 부호로 쌓이는 합과 부호가 섞인 합이 항의 수에 따라 어떻게 커지는지 비교해 보세요.",
        level="상",
    ),
    Choice(
        qid="l1_q13",
        prompt="Noise 낀 측정값에 다항식 model을 맞추면서, '측정값과의 오차가 가장 작은 차수'를 고르기로 했습니다. "
        "이 방법의 문제는 무엇입니까?",
        options=(
            "측정값과의 오차는 차수를 올릴수록 계속 줄어들기 때문에 항상 가장 복잡한 model이 뽑히고, "
            "그 model은 noise까지 따라간 것이다",
            "측정값과의 오차는 차수와 관계없이 일정해서 고를 수가 없다",
            "차수가 높을수록 측정값과의 오차가 커져서 항상 0차 model이 뽑힌다",
            "문제가 없다. 측정값에 가장 잘 맞는 model이 실제 signal에도 가장 가깝다",
        ),
        answer=0,
        explain="계수가 늘면 곡선이 측정값에 더 가까이 갈 수 있으므로 측정값과의 오차는 계속 줄어듭니다. 하지만 "
        "그 가운데 일부는 noise를 맞춘 것이어서 실제 signal과의 오차는 다시 커집니다. 그래서 model을 "
        "고를 때는 noise의 크기에 대한 지식이 필요합니다.",
        hint="Model section의 두 번째 그래프에서 '측정값과의 오차' 곡선을 떠올려 보세요.",
        level="상",
    ),
    Numeric(
        qid="l1_q14",
        prompt="$\\mathbf{x} = (2,\\ -1,\\ 3)$, $\\mathbf{y} = (1,\\ 4,\\ 2)$의 inner product는 얼마입니까?",
        answer=4.0,
        tol=0.01,
        step=1.0,
        fmt="%.1f",
        explain="$2 \\times 1 + (-1) \\times 4 + 3 \\times 2 = 2 - 4 + 6 = 4$입니다.",
        hint="같은 자리끼리 곱해서 더합니다. 부호에 주의하세요.",
    ),
    Numeric(
        qid="l1_q15",
        prompt="$\\mathbf{x} = (3,\\ 4)$, $\\mathbf{y} = (4,\\ 3)$ 사이의 $\\cos\\theta$를 소수 둘째 자리까지 구하세요.",
        answer=0.96,
        tol=0.006,
        step=0.01,
        fmt="%.2f",
        explain="$\\langle\\mathbf{x},\\mathbf{y}\\rangle = 12 + 12 = 24$, $\\|\\mathbf{x}\\| = \\|\\mathbf{y}\\| = 5$이므로 "
        "$\\cos\\theta = 24/25 = 0.96$입니다. 두 signal은 모양이 매우 닮았습니다.",
        hint="$\\cos\\theta = \\langle\\mathbf{x},\\mathbf{y}\\rangle / (\\|\\mathbf{x}\\|\\,\\|\\mathbf{y}\\|)$.",
        level="상",
    ),
    Choice(
        qid="l1_q16",
        prompt="독립인 측정을 평균 내서 값을 추정합니다. 측정 횟수를 **100배**로 늘리면 추정값의 불확실성 "
        "(표준편차)은 어떻게 됩니까?",
        options=("100분의 1로 준다", "10분의 1로 준다", "2분의 1로 준다", "변하지 않는다"),
        answer=1,
        explain="표준편차는 $\\sigma/\\sqrt{N}$입니다. $N$이 100배가 되면 $\\sqrt{100} = 10$배 줄어듭니다. "
        "정밀도를 10배 높이는 데 100배의 측정이 필요합니다.",
        hint="표준편차는 측정 횟수의 제곱근에 반비례합니다.",
    ),
)


def render() -> None:
    ui.key_idea(
        "개념 문제와 계산 문제가 섞여 있습니다. 계산 문제는 숫자를 직접 입력하고, 모든 문제는 '채점하기'를 누르면 "
        "바로 정답 여부와 해설이 나옵니다. 틀려도 다시 풀 수 있습니다.",
        key="quiz",
        label=f"{len(QUESTIONS)}문제, 난이도 중과 상",
    )
    quiz.quiz(QUESTIONS, key="l1_quiz")
    st.caption("채점 결과는 이 browser tab을 닫으면 지워집니다.")
