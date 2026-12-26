"""An end-to-end example from the analogue sensor to a digital decision."""

import numpy as np
import pandas as pd
import streamlit as st

from sp import quiz, theme
from sp.lesson import Lesson, Topic


def _sensor(t, filtered=False):
    wanted = 0.6 * np.cos(4 * np.pi * t)
    return wanted if filtered else wanted + 0.3 * np.cos(18 * np.pi * t)


def _sampling():
    left, right = st.columns(2, vertical_alignment="center")
    fs = left.slider("표본화 주파수 (Hz)", 10, 24, 12, key="l03a_fs", persist_state="session")
    filtered = right.toggle("표본화 전에 9 Hz 제거", key="l03a_lp", persist_state="session")
    t = np.linspace(0, 1, 1201)
    ts = np.arange(fs + 1) / fs
    x = _sensor(ts, filtered)
    folded = min(9, fs - 9)
    fig = theme.figure(xtitle="시간 (초)", ytitle="전압 (V)", hover="closest")
    theme.line(fig, t, _sensor(t), "센서 출력", theme.RAW if filtered else theme.SIG)
    if filtered:
        theme.line(fig, t, _sensor(t, True), "필터 출력", theme.SIG, width=2.6)
    elif fs < 18:
        other = _sensor(t, True) + 0.3 * np.cos(2 * np.pi * folded * t)
        theme.line(fig, t, other, f"2 + {folded} Hz 후보", theme.AUX, dash="dash")
    theme.dots(fig, ts, x, "저장 전 표본", theme.OUT, size=9)
    fig.update_yaxes(range=[-1.05, 1.05])
    theme.show(
        fig,
        "l03a_plot",
        table=lambda: pd.DataFrame(
            {"시각 (초)": ts, "센서 (V)": _sensor(ts), "표본 (V)": x, "목표 (V)": _sensor(ts, True)}
        ),
    )
    if filtered:
        note = "회색 곡선에서 9 Hz를 먼저 제거했습니다. 파란색은 2 Hz만 남은 신호입니다."
    elif fs < 18:
        note = f"9 Hz가 {folded} Hz로 접힙니다. 초록색 점선도 모든 주황색 점을 지나므로 두 후보를 구별할 수 없습니다."
        if folded == 2:
            note += " 이때는 목표 2 Hz의 진폭이 0.6 V에서 0.9 V로 커진 것처럼 보입니다."
    elif fs == 18:
        note = "9 Hz당 두 점입니다. 지금의 코사인은 보이지만 같은 주파수의 위상 0인 사인파는 모든 표본이 0입니다."
    else:
        note = (
            "9 Hz가 표본화 주파수의 절반보다 낮습니다. 두 성분의 주파수가 구별되므로 디지털 필터로 분리할 수 있습니다."
        )
    st.markdown(f"**표본 간격 {1000 / fs:.2f} ms** · {note}")
    st.caption(
        "1초의 끝점도 비교용으로 그렸습니다. 전처리 필터는 이 실험의 두 성분 중 9 Hz만 완전히 차단한다고 가정합니다."
    )


def _quantize(x, bits):
    levels = 2**bits
    step = 2 / levels
    code = np.clip(np.floor((np.asarray(x) + 1) / step), 0, levels - 1).astype(int)
    return code, -1 + (code + 0.5) * step


def _adc():
    c1, c2 = st.columns(2)
    bits = c1.slider("표본당 비트 수", 1, 8, 3, key="l03b_bits", persist_state="session")
    gain = c2.slider("입력 이득 (배)", 0.5, 3.0, 1.0, 0.25, key="l03b_gain", persist_state="session")
    n = np.arange(25)
    x = gain * _sensor(n / 24, True)
    code, out = _quantize(x, bits)
    err = out - x
    bound = 1 / 2**bits
    fig = theme.figure(rows=2, height=410, xtitle="표본 번호 n", row_titles=["전압 (V)", "오차 (V)"])
    theme.dots(fig, n, x, "입력", theme.SIG, row=1, size=10)
    theme.line(fig, n, out, "유지 출력", theme.OUT, shape="hv", row=1)
    theme.dots(fig, n, out, "대표값", theme.OUT, row=1, size=6, symbol="square")
    theme.stems(fig, n, err, "대표값 − 입력", theme.AUX, row=2)
    for v in (-1, 1):
        fig.add_hline(y=v, row=1, col=1, line_color=theme.REF, line_dash="dot")
        fig.add_hline(y=v * bound, row=2, col=1, line_color=theme.REF, line_dash="dot")
    theme.show(
        fig,
        "l03b_plot",
        table=lambda: pd.DataFrame({"n": n, "입력 (V)": x, "코드": code, "대표값 (V)": out, "오차 (V)": err}),
    )
    count = int(np.sum(abs(x) > 1))
    st.markdown(f"**{2**bits}단계** · 한 칸 {2 * bound:.5g} V · 최대 절대 오차 **{max(abs(err)):.5g} V**")
    if count:
        st.warning(f"표시된 25개 중 {count}개가 ±1 V 범위를 넘었습니다. 이득을 낮춰 봉우리가 잘리지 않게 하세요.")
    else:
        st.caption(f"입력이 모두 범위 안에 있어 절대 오차가 아래 점선의 한계({bound:.5g} V)를 넘지 않습니다.")
    st.caption(
        "위쪽 계단은 변환기가 다음 표본까지 대표값을 유지할 때의 전압입니다. 연속 신호의 원래 모양과 차이가 납니다."
    )


def _alarm(duration, width, threshold):
    n = np.arange(32)
    x = np.zeros(n.size)
    x[3] = 1.0
    x[13 : 13 + duration] = 0.8
    y = np.convolve(x, np.ones(width) / width)[: len(x)]
    return n, x, y, np.flatnonzero(y >= threshold - 1e-12)


def _decision():
    a, b, c = st.columns(3)
    duration = a.slider("실제 사건 길이", 1, 9, 3, key="l03c_duration", persist_state="session")
    width = b.slider("평균 길이 M", 1, 9, 3, key="l03c_width", persist_state="session")
    threshold = c.slider("경보 기준 (V)", 0.1, 1.0, 0.5, 0.05, key="l03c_threshold", persist_state="session")
    n, x, y, hits = _alarm(duration, width, threshold)
    fig = theme.figure(xtitle="표본 번호 n", ytitle="전압 (V)")
    theme.band(fig, 12.5, 12.5 + duration, color=theme.AUX, opacity=0.16)
    theme.stems(fig, n, x, "원시값", theme.SIG)
    theme.line(fig, n, y, "최근 평균", theme.OUT, shape="hv")
    theme.dots(fig, hits, y[hits], "경보", theme.AUX, size=10, symbol="diamond")
    theme.ref_hline(fig, threshold, "기준", position="top right")
    fig.update_yaxes(range=[-0.07, 1.22])
    theme.show(
        fig,
        "l03c_plot",
        caption="n = 3의 짧은 잡음과 n = 13부터의 실제 사건(음영)을 구별하세요. 주황색 계단은 표본 사이의 표시를 위한 선입니다.",
    )
    event = hits[(hits >= 13) & (hits < 13 + duration)]
    false = "오경보 발생" if np.any(hits < 13) else "오경보 없음"
    true = f"사건 검출까지 {event[0] - 13}표본 지연" if event.size else "사건 놓침"
    st.markdown(f"**{false} · {true}**")
    st.caption(
        f"잡음 구간의 가장 큰 평균은 {1 / width:.3f} V, 사건 구간에서는 {0.8 * min(duration, width) / width:.3f} V입니다. 사건이 끝나도 평균에는 이전 값이 남습니다."
    )


LESSON = Lesson(
    number=3,
    title="센서에서 경보까지",
    lead="설비가 흔들리면 경보가 울립니다. 어디서 신호가 달라졌는지, 어떤 정보는 왜 다시 얻을 수 없는지 전압과 숫자를 따라가 봅니다.",
    topics=(
        Topic(
            title="측정과 표본화",
            idea="센서가 만든 전압을 읽기 전에 어떤 주파수를 남길지 정합니다. 잘못 겹친 주파수는 기록한 숫자만으로 분리할 수 없습니다.",
            theory=r"**센서 → 아날로그 필터 → 표본화 → 양자화 → 디지털 처리 → 출력** 순서로 생각해 봅시다. 진동 센서의 전압에는 관측할 2 Hz와 방해 성분 9 Hz가 섞여 있습니다. 1강에서 본 에일리어싱을 막으려면 표본을 뜨기 전에 방해 성분을 줄이거나 더 자주 읽어야 합니다.",
            formula=r"x[n]=x_a(n/f_s),\quad x_a(t)=0.6\cos(4\pi t)+0.3\cos(18\pi t)",
            symbols={
                r"x_a(t)": "필터를 끈 상태의 센서 전압(V), 시간 t의 단위는 초",
                r"f_s": "초당 읽는 표본 수(Hz)",
                r"n": "0부터 시작하는 정수 번호",
            },
            steps=(
                r"표본 한 칸의 시간은 $1/f_s$초입니다. 9 Hz 코사인의 각도는 한 칸마다 $2\pi\cdot9/f_s$만큼 늘어납니다.",
                r"12 Hz로 읽으면 $9/12=1-3/12$입니다. 각도에서 $2\pi n$을 빼고 코사인의 좌우 대칭을 쓰면 $\cos(2\pi\cdot9n/12)=\cos(2\pi\cdot3n/12)$입니다.",
                r"대역이 0부터 B Hz까지인 신호의 임의 위상을 보존하려면 이상적인 균일 표본화에서 $f_s>2B$로 잡으면 됩니다. 실제 필터의 감쇠 구간에도 여유를 둡니다.",
            ),
            example=r"12 Hz로 읽은 2번 표본의 시각은 $2/12=1/6$초입니다. 목표는 $0.6\cos(2\pi/3)=-0.3$ V이고 방해 성분은 $0.3\cos(3\pi)=-0.3$ V입니다. 합은 −0.6 V입니다. 9 Hz를 3 Hz로 바꿔도 $0.3\cos(\pi)=-0.3$ V가 더해집니다.",
            lab_title="필터를 켜는 시점이 왜 중요할까요?",
            lab=_sampling,
            tasks=(
                "12 Hz에서 두 곡선과 표본을 비교하세요. 11 Hz로 낮추면 두 주파수가 어디에 겹칠지 예측하세요.",
                "11 Hz에서 필터를 켰다가 끄세요. 그다음 24 Hz에서 필터를 끄고 전압을 비교하세요.",
            ),
            check=quiz.Numeric(
                "l03_a",
                "0초부터 위상 0인 9 Hz 코사인을 14 Hz로 읽습니다. 0~7 Hz 사이에서 같은 표본을 만드는 코사인의 주파수는 얼마입니까?",
                5,
                0.001,
                "14 − 9 = 5 Hz입니다. 위상 0인 코사인은 각도의 부호가 바뀌어도 같습니다.",
                unit="Hz",
                hint="한 바퀴에 해당하는 14 Hz에서 빼 보세요.",
            ),
        ),
        Topic(
            title="양자화와 포화",
            idea="표본화는 언제 읽을지 정하고, 양자화는 읽은 높이를 어떤 숫자로 저장할지 정합니다.",
            theory="이 실험의 아날로그·디지털 변환기(ADC)는 −1 V부터 1 V까지를 같은 폭의 칸으로 나눕니다. 각 칸에 정수 코드를 붙이고 복원할 때 칸 중앙 전압을 씁니다. 경계점은 위 칸에 넣고 마지막 1 V는 맨 위 칸에 넣습니다. 범위 밖 전압은 양 끝 코드로 포화됩니다. 저장 용량은 채널 수와 채널당 표본 수, 표본당 비트 수를 곱한 뒤 8로 나누면 바이트 단위가 됩니다. 8비트가 1바이트입니다.",
            formula=r"L=2^b,\quad \Delta=\frac{2}{L},\quad q_k=-1+(k+1/2)\Delta",
            symbols={
                "b": "표본 하나를 저장하는 비트 수",
                "L": "서로 다른 코드의 수",
                r"\Delta": "한 칸의 전압 폭(V)",
                "k": "0에서 L−1까지의 코드",
                r"q_k": "코드 k가 나타내는 전압(V)",
            },
            steps=(
                r"각 비트에는 두 선택지가 있어서 b개를 조합하면 $2^b$개의 코드를 만들 수 있습니다.",
                r"k번째 칸의 왼쪽 끝은 $-1+k\Delta$입니다. 반 칸을 더하면 대표값을 얻습니다.",
                r"범위 안에서 입력과 대표값의 차이는 최대 $\Delta/2$입니다. 비트를 하나 더 쓰면 이 한계가 절반이 됩니다. 범위를 넘는 순간에는 이 보장이 사라집니다.",
            ),
            example="2비트면 4칸이고 한 칸은 0.5 V입니다. 0.4 V는 0 이상 0.5 미만인 2번 칸에 속합니다. 대표값은 0.25 V, 부호가 있는 오차는 0.25 − 0.4 = −0.15 V입니다. 입력이 1.4 V라면 최대 대표값 0.75 V에 걸려 오차가 −0.65 V까지 커집니다.",
            lab_title="비트 수를 늘려도 봉우리가 잘릴까요?",
            lab=_adc,
            tasks=(
                "이득 1에서 비트 수를 2에서 6으로 올리세요. 아래 그래프의 점선 간격이 몇 배 줄었나요?",
                "이득 2에서 8비트까지 올린 뒤 최대 오차를 보세요. 입력 이득을 1로 낮춘 결과와 비교하세요.",
            ),
            check=quiz.Numeric(
                "l03_b",
                "−1~1 V를 3비트로 균등하게 나누고 각 칸의 중심을 기록합니다. 범위 안의 최대 절대 오차는?",
                0.125,
                0.0005,
                "2 V를 8칸으로 나누면 한 칸은 0.25 V입니다. 최대 오차는 그 절반입니다.",
                unit="V",
                fmt="%.3f",
                hint="한 칸의 폭과 반 칸의 폭을 구별하세요.",
            ),
        ),
        Topic(
            title="처리와 판단",
            idea="평균을 길게 내면 순간적인 잡음은 줄어듭니다. 짧은 사건도 놓칠 수 있으므로 경보의 목적에 맞춰 길이를 골라야 합니다.",
            theory="출력은 스피커에 보낼 파형일 수도, 경보를 울릴지 정하는 숫자일 수도 있습니다. 여기서는 현재와 과거의 표본만 쓰는 실시간 경보기를 만듭니다. 1 V짜리 한 표본은 잡음이고, 0.8 V짜리 연속 표본은 검출할 사건입니다. 사건이 진행되는 동안 한 번이라도 기준을 넘거나 같으면 검출로 셉니다.",
            formula=r"y[n]=\frac1M\sum_{k=0}^{M-1}x[n-k],\qquad d[n]=\mathbf{1}\{y[n]\ge\theta\}",
            symbols={
                "M": "평균에 들어가는 표본 수",
                r"y[n]": "최근 M개 전압의 평균, 측정 시작 전 전압은 0으로 가정",
                r"\theta": "경보 기준 전압",
                r"d[n]": "경보를 켜면 1, 끄면 0",
            },
            steps=(
                r"창 안에 1 V 잡음만 한 번 들어오면 평균의 최댓값은 $1/M$ V입니다.",
                r"길이 D인 사건에서는 창 안에 최대 $\min(D,M)$개가 들어옵니다. 평균은 최대 $0.8\min(D,M)/M$ V입니다.",
                r"두 구간이 충분히 떨어졌을 때 $1/M<\theta\le 0.8\min(D,M)/M$이면 잡음은 무시하고 사건은 검출합니다.",
            ),
            example=r"$M=4$, 기준 0.5 V, 사건 길이 3이라면 잡음의 평균은 최대 0.25 V입니다. 사건이 시작되면 0.2, 0.4, 0.6 V가 차례로 나와 세 번째에 경보가 켜집니다. 첫 표본에서 두 칸 늦으므로 100 Hz라면 20 ms 지연입니다. 기준을 0.25 V로 낮추면 잡음도 기준과 같아서 경보가 켜집니다.",
            lab_title="짧은 잡음과 실제 사건을 구별하기",
            lab=_decision,
            tasks=(
                "경보 기준을 0.5 V, 사건 길이를 3으로 맞추고 M을 1, 4, 8로 바꿔 보세요.",
                "사건 길이를 1로 줄이세요. 어떤 기준이든 잡음에 반응하지 않으면서 사건만 검출할 수 있을까요?",
            ),
            check=quiz.Choice(
                "l03_c",
                "잡음은 1 V 한 표본, 사건은 0.8 V 두 표본입니다. 두 구간은 충분히 떨어져 있고 나머지 값은 0입니다. 최근 네 표본의 평균이 기준 이상일 때 경보를 울립니다. 잡음을 무시하고 사건을 검출하는 기준은?",
                ("0.20 V", "0.25 V", "0.40 V", "0.45 V"),
                2,
                "잡음은 0.25 V, 사건은 0.4 V까지 올라옵니다. 기준이 0.25 V보다 크고 0.4 V 이하여야 합니다.",
                hint="기준과 정확히 같은 값도 경보를 켭니다.",
                level="상",
            ),
        ),
    ),
    questions=(
        quiz.Numeric(
            "l03_q1",
            "4 kHz로 읽은 신호에서 n = 80은 몇 ms입니까? 0번 표본은 0초입니다.",
            20,
            0.001,
            "80을 4000으로 나눈 0.02초는 20 ms입니다.",
            unit="ms",
            hint="1초는 1000 ms입니다.",
        ),
        quiz.Choice(
            "l03_q2",
            "2 Hz와 9 Hz가 섞인 센서 출력을 11 Hz로 읽으며 2 Hz만 남기려 합니다. 어떤 방법이 유효합니까?",
            (
                "기록한 뒤 9 Hz만 지운다",
                "표본화 전에 9 Hz를 억제한다",
                "표본당 비트 수를 늘린다",
                "표본을 직선으로 잇는다",
            ),
            1,
            "9 Hz는 2 Hz로 접히므로 기록 전에 줄여야 합니다.",
            hint="표본화 이후 두 성분이 구별되는지 보세요.",
        ),
        quiz.Numeric(
            "l03_q3",
            "두 채널을 각각 초당 8000번 읽고 표본당 12비트로 빈틈없이 저장합니다. 1초의 데이터는 몇 바이트입니까? 헤더는 무시합니다.",
            24000,
            0.001,
            "2 × 8000 × 12 = 192000비트입니다. 8로 나누면 24000바이트입니다.",
            unit="바이트",
            hint="채널 수를 포함하고 8비트씩 묶으세요.",
        ),
        quiz.Choice(
            "l03_q4",
            "같은 전압 범위를 균등하게 나눠 칸의 중심을 씁니다. 포화가 없다면 3비트에서 6비트로 바꿀 때 최대 절대 오차는 원래의 몇 배입니까?",
            ("1/2배", "1/3배", "1/6배", "1/8배"),
            3,
            "코드 수는 8개에서 64개로 늘고 한 칸의 폭은 1/8이 됩니다.",
            hint="추가한 한 비트마다 칸 수가 두 배가 됩니다.",
        ),
        quiz.Numeric(
            "l03_q5",
            "한 표본만 1 V인 잡음이고 나머지는 0입니다. 최근 M개 평균이 0.2 V 이상이면 경보가 울립니다. 경보가 울리지 않는 가장 작은 정수 M은?",
            6,
            0.001,
            "1/M < 0.2이므로 M은 5보다 커야 합니다. 5에서는 기준과 같아 경보가 울립니다.",
            hint="등호가 어느 쪽에 속하는지 확인하세요.",
            level="상",
        ),
        quiz.Choice(
            "l03_q6",
            "0.8 V 사건 두 표본과 1 V 잡음 한 표본이 충분히 떨어져 있고 나머지는 0입니다. 최근 평균이 0.5 V 이상일 때 경보를 울립니다. 잡음을 무시하고 사건을 검출하는 평균 길이는?",
            ("1", "2", "3", "4"),
            2,
            "M = 3이면 잡음은 약 0.333 V, 사건은 약 0.533 V입니다. M = 2는 잡음에 반응하고 M = 4는 사건을 놓칩니다.",
            hint="두 구간의 최대 평균을 각각 계산하세요.",
            level="상",
        ),
    ),
    summary=(
        "센서 출력에서 어떤 주파수를 남길지 표본화 전에 결정합니다.",
        "표본 간격은 시간 해상도에, 비트 수와 입력 범위는 전압 해상도에 영향을 줍니다.",
        "목적에 맞게 오경보, 놓친 사건, 검출 지연을 함께 비교합니다.",
    ),
    references=(
        ("Steven W. Smith · ADC and DAC", "https://dspguide.com/ch3.htm"),
        ("Steven W. Smith · Analog Filters for Data Conversion", "https://www.dspguide.com/ch3/4.htm"),
    ),
)
