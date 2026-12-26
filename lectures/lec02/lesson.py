"""Three historical questions about representing, observing and computing a signal."""

import numpy as np
import pandas as pd
import streamlit as st

from sp import theme
from sp.lesson import Lesson, Topic
from sp.quiz import Choice, Numeric


def harmonics(t, count):
    k = np.arange(1, 2 * count, 2)[:, None]
    return 4 / np.pi * np.sin(2 * np.pi * k * t) / k


def synthesis():
    count = st.slider("더할 물결 수", 1, 15, 2, key="l02a_count", persist_state="session")
    probe = st.select_slider(
        "높이를 읽을 시각 (초)",
        [0.0, 0.05, 0.125, 0.25, 0.45, 0.50],
        value=0.25,
        key="l02a_time",
        persist_state="session",
    )
    t = np.linspace(0, 1, 1601)
    terms = harmonics(t, count)
    approx = terms.sum(axis=0)
    vals = harmonics(np.array([probe]), count)[:, 0]
    target = np.where(t < 0.5, 1, -1)
    fig = theme.figure(xtitle="시간 (초)", ytitle="높이", height=335)
    theme.line(fig, t, target, "목표 사각파", theme.RAW, shape="hv", dash="dash")
    if count > 1:
        theme.line(fig, t, approx - terms[-1], "한 항 전", theme.SIG, width=1.5)
    theme.line(fig, t, approx, f"{count}개 합", theme.OUT, width=2.6)
    theme.dots(fig, [probe], [vals.sum()], "읽은 값", theme.AUX, size=12)
    fig.update_yaxes(range=[-1.5, 1.5])
    theme.show(fig, "l02a_sum")
    st.markdown(
        f"**{probe:g}초**에서 앞의 합 **{vals[:-1].sum():.3f}**에 "
        f"{2 * count - 1} Hz 성분 **{vals[-1]:+.3f}**을 더하면 **{vals.sum():.3f}**입니다."
    )
    if probe in (0, 0.5):
        st.info(
            "여기는 높이가 갑자기 바뀌는 경계입니다. 모든 사인 항이 0이므로 합도 왼쪽과 오른쪽 높이의 평균인 0입니다."
        )
    else:
        st.caption("가파른 모서리 옆에서 1을 넘는 구간도 살펴보세요. 항이 많아지면 그 구간이 좁아집니다.")
    with st.expander("각 물결의 높이와 누적 합"):
        st.dataframe(
            pd.DataFrame({"주파수 (Hz)": np.arange(1, 2 * count, 2), "높이": vals, "누적 합": vals.cumsum()}).round(4),
            hide_index=True,
        )


def observed_pair(fs):
    t = np.arange(fs) / fs
    return t, np.cos(2 * np.pi * t), np.cos(6 * np.pi * t)


def sampling():
    fs = st.segmented_control(
        "초당 표본 수 (Hz)", [4, 6, 8, 12], default=4, required=True, key="l02b_fs", persist_state="session"
    )
    reveal = st.toggle("표본 사이의 두 곡선 보기", True, key="l02b_curves", persist_state="session")
    ts, slow, fast = observed_pair(fs)
    fig = theme.figure(xtitle="시간 (초)", ytitle="높이", height=325)
    if reveal:
        t = np.linspace(0, 1, 1201)
        theme.line(fig, t, np.cos(2 * np.pi * t), "1 Hz", theme.SIG)
        theme.line(fig, t, np.cos(6 * np.pi * t), "3 Hz", theme.AUX)
    theme.dots(fig, ts, slow, "1 Hz 표본", theme.SIG, size=14, symbol="circle-open")
    theme.dots(fig, ts, fast, "3 Hz 표본", theme.OUT, size=8)
    fig.update_xaxes(range=[-0.03, 1.03])
    fig.update_yaxes(range=[-1.25, 1.25])
    theme.show(fig, "l02b_curves_plot")
    unequal = np.flatnonzero(~np.isclose(slow, fast, atol=1e-12))
    if unequal.size:
        i = unequal[0]
        st.markdown(f"**{ts[i]:.4f}초**에 처음 갈라집니다. 1 Hz는 **{slow[i]:.3f}**, 3 Hz는 **{fast[i]:.3f}**입니다.")
    else:
        st.markdown(f"**{fs}개 점이 모두 겹칩니다.** 0.125초에 두 높이는 +0.707과 −0.707이지만 그때는 읽지 않았습니다.")
    if fs == 6:
        st.warning(
            "이 두 코사인파는 구별됩니다. 하지만 3 Hz 사인파는 같은 시각에 늘 0입니다. 6 Hz로는 시작 위상에 관계없이 복원할 수 없습니다."
        )
    st.dataframe(
        pd.DataFrame(
            {"번호 n": np.arange(fs), "시각 (초)": ts, "1 Hz": slow, "3 Hz": fast, "절대 차이": abs(slow - fast)}
        ).round(4),
        hide_index=True,
    )


def products(m):
    n = 2**m
    return n * n, (n // 2) * m


def compute():
    m = st.slider("반으로 나누는 단계 수 m", 2, 16, 3, key="l02c_stages", persist_state="session")
    n = 2**m
    direct, fast = products(m)
    st.markdown(f"표본 **{n:,}개**를 처리합니다. 한 단계에서 **{n // 2:,}번** 곱하며 총 **{m}단계**입니다.")
    left, right = st.columns(2)
    left.metric("직접 계산 (회)", f"{direct:,}")
    right.metric("FFT 계산 (회)", f"{fast:,}")
    with st.expander("단계마다 곱셈 횟수가 같은 이유", expanded=m <= 4):
        sizes = 2 ** np.arange(1, m + 1)
        st.dataframe(
            {
                "합치는 단계": np.arange(1, m + 1),
                "묶음 길이": sizes,
                "묶음 수": n // sizes,
                "묶음당 곱셈": sizes // 2,
                "단계별 곱셈": (n // sizes) * (sizes // 2),
            },
            hide_index=True,
        )
        st.caption("한 묶음 안에서 두 배로 많이 곱할 때 묶음 수가 절반으로 줄어듭니다.")
    scale = st.toggle("세로축을 10배 간격으로 보기", True, key="l02c_log", persist_state="session")
    stages = np.arange(2, m + 1)
    a, b = products(stages)
    fig = theme.figure(xtitle="단계 수 m  (한 칸마다 표본 수가 두 배)", ytitle="복소 곱셈 횟수")
    theme.dots(fig, stages, a, "직접 계산", theme.SIG, size=9, fmt=",.0f")
    theme.dots(fig, stages, b, "FFT", theme.OUT, size=9, fmt=",.0f")
    fig.update_xaxes(dtick=1, range=[1.6, max(m + 0.4, 3.4)])
    fig.update_yaxes(type="log" if scale else "linear")
    theme.show(fig, "l02c_cost")
    st.markdown(
        f"직접 계산의 곱셈 횟수는 FFT의 **{direct / fast:,.2f}배**입니다. 메모리 접근과 덧셈을 포함한 실행 시간의 비율은 따로 측정해야 합니다."
    )
    st.caption("세로축을 10배 간격으로 두면 10에서 100까지와 100에서 1,000까지의 높이 차이가 같습니다.")
    with st.expander("두 방법이 같은 값을 내는지 표본 8개로 검산하기"):
        x = np.array([1, 0, -1, 0, 1, 0, -1, 0])
        j = np.arange(len(x))
        direct_values = np.exp(-2j * np.pi * np.outer(j, j) / len(x)) @ x
        fft_values = np.fft.fft(x)
        st.write("입력은 [1, 0, −1, 0, 1, 0, −1, 0]입니다. 각 주파수 칸에서 두 결과의 크기를 비교하세요.")
        st.dataframe(
            {"주파수 칸": j, "직접 계산": abs(direct_values).round(6), "FFT": abs(fft_values).round(6)}, hide_index=True
        )
        st.caption(
            f"위상까지 포함한 두 결과의 최대 절대 차이는 {np.max(abs(direct_values - fft_values)):.2g}입니다. 컴퓨터의 반올림 오차가 남습니다."
        )


LESSON = Lesson(
    number=2,
    title="신호 처리의 역사",
    lead="물결을 더하면 네모가 될까요? 열의 흐름을 설명하던 수학이 전화와 디지털 분석에 어떻게 쓰이는지 세 실험으로 살펴봅니다.",
    topics=(
        Topic(
            title="1822년 · 열과 물결",
            idea="더운 곳과 찬 곳이 번갈아 있는 막대를 생각해 보세요. 복잡한 온도 분포도 매끈한 물결을 여러 개 더해 나타낼 수 있습니다.",
            theory=(
                "푸리에는 1822년에 출간한 열 이론 저서에서 열의 분포를 사인과 코사인으로 분석했습니다. "
                "각 물결이 시간에 따라 어떻게 변하는지 따로 계산한 뒤 더하면 전체 변화를 이해하기 쉽습니다.\n\n"
                "여기서는 막대 위 위치 대신 **1초 동안의 시간**을 가로축에 놓습니다. 반초 동안 +1, 다음 반초 동안 −1을 반복하는 신호를 **사각파**라고 합니다. "
                "사인파는 한 바퀴를 돌 때 0, 1, 0, −1, 0을 차례로 지납니다. 한 바퀴의 각도는 $2\\pi$ 라디안입니다."
            ),
            formula=r"S_M(t)=\frac4\pi\sum_{k=1}^M\frac{\sin(2\pi(2k-1)t)}{2k-1}",
            symbols={
                r"\sum_{k=1}^{M}": "k에 1부터 M까지 차례로 넣어 더합니다. 2k−1은 1, 3, 5, …입니다.",
                "M": "더할 물결의 개수입니다. 첫 항부터 M번째까지만 씁니다.",
                "t": "시각을 초로 나타냅니다.",
                "S_M": "물결 M개를 같은 시각에서 더한 높이입니다.",
            },
            steps=(
                "1 Hz 사인파로 시작합니다. 목표 사각파에 맞게 첫 물결의 진폭을 $4/\\pi$로 정합니다. 진폭은 중심선에서 꼭대기까지의 높이입니다.",
                "주파수가 3, 5, 7 Hz인 물결을 차례로 더합니다. 각 진폭은 첫 진폭의 1/3, 1/5, 1/7입니다. 이 사각파에 해당하는 규칙입니다.",
                "홀수를 1부터 세면 M번째 수는 $2M-1$입니다. 한 시각에서 각 높이를 더하고 이 계산을 모든 시각에서 반복합니다.",
            ),
            example=r"0.25초에는 1 Hz가 1/4바퀴, 3 Hz가 3/4바퀴를 돕니다. 사인값은 각각 +1과 −1입니다. 첫 항은 $4/\pi\approx1.273$, 둘째 항까지의 합은 $(4/\pi)(1-1/3)\approx0.849$입니다. 목표 높이 1을 사이에 두고 값이 달라집니다.",
            lab_title="둥근 물결로 사각파 만들기",
            lab=synthesis,
            tasks=(
                "0.25초를 고정하고 물결 수를 1, 2, 5로 늘리세요. 합이 매번 커질지 먼저 예상해 보세요.",
                "0.5초를 선택하고 15개까지 늘리세요. 경계의 값과 경계 바로 옆의 높이를 구별하세요.",
            ),
            check=Numeric(
                "l02_a",
                "1초 주기의 사각파에 1 Hz부터 홀수 주파수를 차례로 4개 쓰면 가장 높은 주파수는?",
                7,
                0.01,
                "1, 3, 5, 7 Hz입니다.",
                unit="Hz",
                hint="1에서 시작해 세 번 2를 더합니다.",
            ),
        ),
        Topic(
            title="1949년 · 언제 읽어야 할까?",
            idea="전화로 소리를 보내려면 얼마나 자주 높이를 기록해야 할까요? 측정 사이에 빠진 굴곡은 표본만으로 알아낼 수 없을 때가 있습니다.",
            theory=(
                "나이퀴스트는 1928년에 전신에서 전송 속도와 주파수 대역의 관계를 연구했습니다. 섀넌은 1949년 논문에서 "
                "**포함된 주파수에 상한이 있는 신호**를 일정 간격의 표본으로 나타내는 정리를 설명했습니다.\n\n"
                "여기서 1 Hz와 3 Hz인 두 코사인파를 비교합니다. 코사인은 꼭대기에서 출발해 1/4바퀴마다 1, 0, −1, 0, 1을 지납니다. "
                "1강에서 본 합성 신호보다 단순한 두 후보로 같은 표본이 생기는 이유를 따져 봅니다."
            ),
            formula=r"t_n=\frac{n}{f_s},\qquad f_s>2B",
            symbols={
                "n": "0부터 시작하는 정수 번호입니다.",
                "f_s": "1초에 높이를 읽는 횟수입니다.",
                "B": "포함된 주파수의 상한(Hz)입니다.",
            },
            steps=(
                "4 Hz로 첫 1초를 기록하면 0, 0.25, 0.5, 0.75초에 읽습니다. 1초는 다음 구간에 넣습니다.",
                "두 코사인파는 매번 각각 1/4바퀴와 3/4바퀴씩 움직입니다. 3/4바퀴 전진은 1/4바퀴 후진과 같은 위치입니다. 코사인은 좌우 좌표이므로 반대 방향이어도 값이 같습니다.",
                "잡음이 없고 주파수가 0에서 B까지로 제한된 신호를 무한히 균일하게 읽는 이상적인 조건에서, 초당 2B번보다 자주 읽으면 유일하게 복원할 수 있습니다. 정확히 2B이면 최고 주파수의 시작 위치에 따라 놓치는 성분이 있습니다.",
            ),
            example="3 Hz까지 담긴 소리라면 두 배는 6 Hz입니다. 8 Hz에서는 0.125초에 새 표본이 생깁니다. 1 Hz 코사인은 1/8바퀴여서 약 +0.707이고, 3 Hz 코사인은 3/8바퀴여서 약 −0.707입니다. 두 후보가 갈라집니다.",
            lab_title="어느 파형이었을까요?",
            lab=sampling,
            tasks=(
                "4 Hz에서 곡선을 숨기고 표본만으로 구별해 보세요.",
                "8 Hz로 바꾸고 처음으로 두 값이 달라지는 행을 찾으세요. 6 Hz에서는 어떤 한계가 남을까요?",
            ),
            check=Choice(
                "l02_b",
                "최고 주파수 5 Hz의 두 배를 넘어야 합니다. 이 조건에 맞는 표본화 주파수는?",
                ("5 Hz", "8 Hz", "10 Hz", "11 Hz"),
                3,
                "5의 두 배인 10보다 큰 선택지는 11 Hz뿐입니다.",
                hint="경계와 경계를 넘는 값을 구별하세요.",
            ),
        ),
        Topic(
            title="1965년 · 같은 계산을 줄이는 법",
            idea="표본을 충분히 모아도 분석이 늦으면 지진계가 새로 보내는 기록을 따라가지 못합니다. 계산한 값을 다시 쓸 수 있을까요?",
            theory=(
                "이산 푸리에 변환(DFT)은 표본 묶음을 주파수별 성분으로 바꿉니다. 표본을 N개 넣으면 주파수 칸도 N개 나옵니다. "
                "각 칸에서 표본마다 정해진 가중치를 곱하고 더합니다. 가중치는 크기와 시작 각도를 함께 나타내는 복소수입니다. 여기서는 이 곱을 한 번으로 셉니다.\n\n"
                "1965년 쿨리와 튜키가 발표한 알고리즘은 고속 푸리에 변환(FFT)의 보급에 기여했습니다. "
                "아래에서는 N이 2의 거듭제곱일 때 짝수 번째와 홀수 번째 표본을 나누는 방식을 비교합니다."
            ),
            formula=r"N=2^m,\qquad C_{\rm direct}=N^2,\qquad C_{\rm FFT}=\frac{N}{2}\,m",
            symbols={
                "N": "입력 표본 수이자 출력 칸 수입니다.",
                "m": "1개씩 남을 때까지 반으로 나누는 횟수입니다.",
                "C": "1을 곱하는 경우도 포함한 복소 곱셈 횟수입니다.",
            },
            steps=(
                "직접 계산은 한 칸에 N번 곱하고 이런 칸이 N개입니다. 총 $N^2$번입니다.",
                "짝수 묶음의 결과 E와 홀수 묶음의 결과 O를 짝지어 두 칸을 만듭니다. 가중치 W로 한 번 곱한 WO를 재사용해 $E+WO$와 $E-WO$를 만듭니다.",
                "한 단계에 두 칸씩 총 $N/2$쌍이 생깁니다. 같은 일을 m단계 반복합니다. 가중치를 미리 준비하고 덧셈은 따로 셉니다.",
            ),
            example="표본 8개는 8 → 4 → 2 → 1로 세 번 나뉩니다. 직접 계산은 8 × 8 = 64회입니다. FFT는 작은 묶음부터 합치며 4묶음 × 1회, 2묶음 × 2회, 1묶음 × 4회를 씁니다. 세 단계 모두 4회씩 총 12회입니다. 52번을 아끼면서 같은 주파수 성분을 얻습니다.",
            lab_title="분석할 기록이 두 배가 되면?",
            lab=compute,
            tasks=(
                "m을 3에서 4로 늘리기 전 두 계산 횟수를 예상하세요.",
                "m을 10까지 늘린 뒤 그래프 아래에서 표본 8개의 실제 결과도 비교하세요.",
            ),
            check=Numeric(
                "l02_c",
                "표본 16개를 하나씩 남을 때까지 반씩 나누는 FFT입니다. 매 단계 두 출력당 한 번 곱하면 총 몇 번 곱합니까?",
                32,
                0.01,
                "16은 2의 네제곱입니다. 8쌍을 네 단계 처리합니다.",
                unit="회",
                hint="16을 1까지 몇 번 반으로 나눌까요?",
            ),
        ),
    ),
    questions=(
        Choice(
            "l02_1",
            "푸리에가 열 분포를 다룰 때 사용한 핵심 생각은 무엇인가요?",
            ("표본을 같은 간격으로 버린다.", "여러 사인과 코사인의 합으로 표현한다.", "각 위치의 온도를 제곱한다."),
            1,
            "물결별로 열의 변화를 따로 계산하고 결과를 더할 수 있습니다.",
            hint="첫 실험에서 사각파를 어떻게 만들었나요?",
        ),
        Numeric(
            "l02_2",
            "진폭이 A, A/3, A/5, …로 홀수 분모를 따라갑니다. 다섯째 진폭은 첫째의 몇 배입니까? 소수 셋째 자리까지 쓰세요.",
            1 / 9,
            0.00051,
            "다섯 번째 홀수는 9이므로 진폭의 비는 1/9입니다.",
            hint="주파수가 커질수록 계수는 작아집니다.",
            fmt="%.3f",
            step=0.001,
        ),
        Numeric(
            "l02_3",
            "8 Hz로 0초부터 1초까지 양 끝을 모두 포함하면 표본은 몇 개인가요?",
            9,
            0.01,
            "번호가 0에서 8까지이므로 9개입니다.",
            unit="개",
            hint="간격의 수와 점의 수를 구별하세요.",
        ),
        Choice(
            "l02_4",
            "최고 3 Hz인 신호를 6 Hz로 읽을 때 3 Hz 사인파가 전부 0으로 기록될 수 있는 이유는 무엇인가요?",
            (
                "매번 반 바퀴씩 이동해 영점에서 읽기 때문입니다.",
                "항상 한 바퀴씩 이동하기 때문입니다.",
                "표본의 개수가 홀수이기 때문입니다.",
            ),
            0,
            "0에서 출발한 사인파는 반 바퀴마다 다시 0을 지납니다.",
            hint="한 표본 사이에 3/6바퀴 움직입니다.",
            level="상",
        ),
        Numeric(
            "l02_5",
            "32개 표본으로 32칸을 계산합니다. 직접 계산은 칸당 32회, FFT는 하나가 될 때까지 반씩 나누며 단계마다 두 칸당 1회 곱합니다. FFT로 몇 회를 아낍니까?",
            944,
            0.01,
            "직접 계산은 1,024번, FFT는 16 × 5 = 80번입니다. 차이는 944번입니다.",
            unit="회",
            hint="두 횟수를 먼저 따로 구하세요.",
            level="상",
        ),
        Choice(
            "l02_6",
            "4 Hz로 기록한 1 Hz와 3 Hz의 두 코사인파가 완전히 같은 배열입니다. 더 빠른 FFT로 둘을 구별할 수 있을까요?",
            ("주파수 칸을 늘리면 항상 가능하다.", "FFT라면 가능하다.", "같은 입력 배열에서는 구별할 수 없다."),
            2,
            "계산 순서를 바꿔도 입력에서 빠진 정보가 생기지는 않습니다. 표본을 더 자주 읽어야 합니다.",
            hint="FFT가 바꾸는 것은 관측 시각일까요, 계산 횟수일까요?",
            level="상",
        ),
    ),
    summary=(
        "1822년의 열 이론은 복잡한 분포를 단순한 물결의 합으로 분석하는 길을 열었습니다.",
        "표본화할 때 두 후보가 같은 배열을 남기면 이후의 계산만으로 구분할 수 없습니다.",
        "FFT는 중간 결과를 다시 써서 같은 DFT의 계산량을 줄입니다.",
    ),
    references=(
        ("세인트앤드루스대 MacTutor · Joseph Fourier", "https://mathshistory.st-andrews.ac.uk/Strick/Fourier.pdf"),
        ("C. E. Shannon · Communication in the Presence of Noise (1949)", "https://doi.org/10.1109/JRPROC.1949.232969"),
        ("IEEE Spectrum · FFT의 개발과 보급", "https://spectrum.ieee.org/fft-algorithm-ieee-milestone"),
        ("플로리다대 · FFT의 연산 수", "https://smartdata.ece.ufl.edu/eee5502/notes/class22/lecture.html"),
    ),
)
