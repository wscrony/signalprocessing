"""Read a sinusoid as a projection, a sampled rotation and a vector sum."""

from math import gcd

import numpy as np
import pandas as pd
import streamlit as st

from sp import quiz, theme
from sp.lesson import Lesson, Topic


def _phasor(a, f, t, phase):
    return a * np.exp(1j * (2 * np.pi * f * t + np.deg2rad(phase)))


def _circle(radius):
    theta = np.linspace(0, 2 * np.pi, 321)
    fig = theme.figure(height=290, xtitle="실수부", ytitle="허수부", legend=False, hover=False)
    theme.line(fig, radius * np.cos(theta), radius * np.sin(theta), "원", theme.RAW, width=1)
    limit = radius * 1.2
    fig.update_xaxes(range=[-limit, limit], constrain="domain")
    fig.update_yaxes(range=[-limit, limit], scaleanchor="x", scaleratio=1, constrain="domain")
    return fig


def _vector(fig, start, end, color):
    theme.line(fig, [start.real, end.real], [start.imag, end.imag], "벡터", color, width=3)
    theme.dots(fig, [end.real], [end.imag], "끝점", color, size=10)


def _rotate():
    a, b, c = st.columns(3)
    amp = a.slider("진폭 A", 0.5, 2.0, 1.0, 0.25, key="l05a_A", persist_state="session")
    freq = b.slider("주파수 (Hz)", 1, 5, 2, key="l05a_f", persist_state="session")
    phase = c.slider("초기 위상 (도)", -180, 180, 0, 15, key="l05a_phase", persist_state="session")
    t0 = st.slider("관찰 시각 (초)", 0.0, 1.0, 0.125, 0.005, key="l05a_t", persist_state="session")
    z = _phasor(amp, freq, t0, phase)
    left, right = st.columns([1, 1.6])
    with left:
        fig = _circle(amp)
        _vector(fig, 0j, z, theme.SIG)
        theme.line(fig, [z.real, z.real], [0, z.imag], "수선", theme.AUX, dash="dot")
        theme.dots(fig, [z.real], [0], "실수부", theme.OUT, size=11)
        theme.show(fig, "l05a_circle")
    with right:
        t = np.linspace(0, 1, 1001)
        fig = theme.figure(height=290, xtitle="시간 (초)", ytitle="실수부", legend=False)
        theme.line(fig, t, _phasor(amp, freq, t, phase).real, "파형", theme.SIG)
        theme.dots(fig, [t0], [z.real], "지금", theme.OUT, size=12)
        fig.update_yaxes(range=[-2.2, 2.2])
        theme.show(fig, "l05a_wave")
    angle = (phase + 360 * freq * t0) % 360
    st.markdown(
        f"**한 바퀴 {1 / freq:.3g}초** · 현재 각도 {angle:.1f}° · 두 주황색 점이 나타내는 값은 **{z.real + 0.0:.3f}**입니다."
    )
    st.caption("원에서 가로 좌표를 읽고 시간 그래프에서 같은 값을 세로로 읽습니다. 원 그림은 진폭에 맞춰 확대됩니다.")


def _sampled(f, fs, phase):
    period = fs // gcd(f, fs)
    remainder = f % fs
    signed = remainder - fs if 2 * remainder > fs else remainder
    n = np.arange(2 * fs + 1)
    sampled = _phasor(1, f, n / fs, phase).real
    candidate = _phasor(1, abs(signed), n / fs, -phase if signed < 0 else phase).real
    return period, signed, n, sampled, candidate


def _sampling():
    a, b, c = st.columns(3)
    f = a.slider("원래 주파수 (Hz)", 1, 7, 3, key="l05b_f", persist_state="session")
    fs = b.slider("표본화 주파수 (Hz)", 4, 16, 4, key="l05b_fs", persist_state="session")
    phase = c.slider("초기 위상 (도)", -180, 180, 45, 15, key="l05b_phase", persist_state="session")
    period, signed, n, x, y = _sampled(f, fs, phase)
    t = np.linspace(0, 2, 1601)
    fig = theme.figure(xtitle="시간 (초)", ytitle="크기", hover="closest")
    theme.line(fig, t, _phasor(1, f, t, phase).real, f"원래 {f} Hz", theme.SIG)
    if signed != f:
        theme.line(fig, t, _phasor(1, signed, t, phase).real, f"후보 {abs(signed)} Hz", theme.AUX, dash="dash")
    theme.dots(fig, n / fs, x, "표본", theme.OUT, size=10)
    fig.update_yaxes(range=[-1.18, 1.18])
    theme.show(
        fig,
        "l05b_plot",
        table=lambda: pd.DataFrame({"n": n, "시각 (초)": n / fs, "원래 값": x.round(6), "후보 값": y.round(6)}),
    )
    actual = 1 if np.ptp(x) < 1e-10 else period
    st.markdown(
        f"표본당 **{360 * f / fs:.2f}°** 회전 · 회전 벡터의 기본 주기 **{period}표본** · 실수 표본열의 기본 주기 **{actual}표본**"
    )
    if actual != period:
        st.info(
            "벡터가 반 바퀴씩 도는데 실수부가 계속 0입니다. 벡터가 제자리로 돌아오기 전에도 실수 표본값이 반복되는 특수한 경우입니다."
        )
    if signed != f:
        phase2 = -phase if signed < 0 else phase
        st.markdown(
            f"{(f - signed) // fs}바퀴를 빼면 표본당 {360 * signed / fs:.2f}°입니다. **{abs(signed)} Hz, 위상 {phase2}°**인 코사인도 같은 표본을 만듭니다. 최대 표본 차이는 {np.max(abs(x - y)):.6f}입니다."
        )
    else:
        st.caption("원래 주파수가 표본화 주파수의 절반 이하라서 후보가 원본과 같습니다. 3 Hz를 4 Hz로 읽어 보세요.")


def _addition():
    a, b = st.columns(2)
    amp = b.slider("두 번째 진폭", 0.25, 2.0, 1.0, 0.25, key="l05c_amp", persist_state="session")
    phase = a.slider("두 파형의 위상 차이 (도)", -180, 180, 120, 15, key="l05c_phase", persist_state="session")
    first = 1 + 0j
    second = _phasor(amp, 0, 0, phase)
    total = first + second
    left, right = st.columns([1, 1.6])
    with left:
        fig = _circle(1 + amp)
        _vector(fig, 0j, first, theme.SIG)
        _vector(fig, first, total, theme.AUX)
        theme.line(fig, [0, total.real], [0, total.imag], "합", theme.OUT, width=2.5, dash="dash")
        theme.dots(fig, [total.real], [total.imag], "합의 끝", theme.OUT, size=12)
        theme.show(fig, "l05c_vector")
    with right:
        t = np.linspace(0, 1, 501)
        x = np.cos(4 * np.pi * t)
        y = _phasor(amp, 2, t, phase).real
        fig = theme.figure(height=290, xtitle="시간 (초)", ytitle="크기")
        theme.line(fig, t, x, "첫째", theme.SIG)
        theme.line(fig, t, y, "둘째", theme.AUX, dash="dot")
        theme.line(fig, t, x + y, "합", theme.OUT, width=3)
        fig.update_yaxes(range=[-3.1, 3.1])
        theme.show(fig, "l05c_wave")
    if abs(total) < 1e-10:
        st.markdown("**합성 진폭 0** · 두 파형이 정확히 상쇄됩니다. 합의 위상은 정의되지 않습니다.")
    else:
        st.markdown(
            f"**합성 진폭 {abs(total):.3f}** · 합의 초기 위상 {np.angle(total, deg=True):.1f}° · 두 파형과 합의 주파수는 모두 2 Hz입니다."
        )
    st.caption(
        "첫째 벡터 끝에서 둘째 벡터를 시작합니다. 원점부터 최종 끝점까지가 합입니다. 바깥 원은 두 진폭을 단순히 더한 최대 길이입니다."
    )


LESSON = Lesson(
    number=5,
    title="원을 돌면 왜 파동이 보일까?",
    lead="원 위의 점을 옆에서 관찰하면 코사인이 보입니다. 회전 속도와 출발 각도가 표본화와 파형의 합에 어떻게 작용하는지 실험합니다.",
    topics=(
        Topic(
            title="진폭·주파수·위상",
            idea="화살표의 길이는 진폭, 초당 회전 수는 주파수, 처음 가리키는 방향은 초기 위상입니다.",
            theory=r"복소평면에서 가로축은 실수부, 세로축은 허수부입니다. $j^2=-1$인 허수 단위를 쓰면 오일러 공식은 $e^{j\theta}=\cos\theta+j\sin\theta$입니다. 회전하는 끝점의 가로 좌표만 시간에 따라 기록하면 코사인 파형을 얻습니다.",
            formula=r"x(t)=\Re\{Ae^{j(2\pi ft+\phi)}\}=A\cos(2\pi ft+\phi)",
            symbols={
                "A": "진폭, 0 이상",
                "f": "주파수(Hz)",
                r"\phi": "초기 위상(rad), 실험에서는 도 단위로 입력",
                r"\Re": "실수부를 취하는 연산",
            },
            steps=(
                r"한 바퀴는 $2\pi$라디안입니다. 초당 f바퀴를 돌면 각주파수는 $\omega=2\pi f$ rad/s입니다.",
                r"t초 동안 돈 각도에 초기 위상을 더하고 반지름 A에 그 각도의 코사인을 곱합니다. 양의 f에서 한 바퀴 걸리는 시간은 $T=1/f$입니다.",
                r"파형을 $\tau$초 늦추면 $t$ 대신 $t-\tau$를 넣습니다. 초기 위상은 $2\pi f\tau$만큼 줄고 진폭은 그대로입니다.",
            ),
            example=r"진폭 2, 주파수 2 Hz, 위상 0°에서 0.125초가 지나면 $2\times0.125=1/4$바퀴를 돕니다. 각도는 90°이므로 실수부는 0입니다. 초기 위상을 90°로 바꾸면 같은 시각에 각도는 180°, 실수부는 −2입니다.",
            lab_title="지금의 각도와 파형 높이 연결하기",
            lab=_rotate,
            tasks=(
                "2 Hz에서 관찰 시각을 0초부터 0.5초까지 옮기세요. 원에서 한 바퀴 도는 동안 파형이 몇 번 반복되나요?",
                "관찰 시각 0.125초에서 초기 위상을 0°, 90°, −90°로 바꾸세요. 매번 주황색 점의 위치를 먼저 예측하세요.",
            ),
            check=quiz.Numeric(
                "l05_a",
                "5 Hz 코사인을 0.05초 지연시킵니다. 초기 위상의 변화량을 부호가 있는 도 단위로 입력하세요. 한 바퀴를 더하거나 빼지 마세요.",
                -90,
                0.001,
                "0.05초는 주기의 1/4입니다. 지연이므로 −90°입니다.",
                unit="도",
                hint="−360 × 주파수 × 지연 시간입니다.",
            ),
        ),
        Topic(
            title="이산 시간의 회전",
            idea="한 표본마다 몇 바퀴를 도는지 보면 서로 다른 주파수가 같은 표본으로 남는 이유를 알 수 있습니다.",
            theory=r"초당 $f_s$번 읽으면 표본마다 $f/f_s$바퀴를 돕니다. 한 번에 정수 바퀴를 더 돌아도 끝점은 같습니다. 회전 비율이 유리수이면 회전 벡터가 언젠가 처음 위치로 돌아옵니다. 무리수이면 정확히 돌아오지 않습니다.",
            formula=r"\Omega=2\pi f/f_s,\quad e^{j(\Omega+2\pi k)n}=e^{j\Omega n},\quad k\in\mathbb Z",
            symbols={
                r"\Omega": "표본당 각도(rad/표본)",
                r"k": "표본 사이에 추가로 도는 정수 바퀴 수",
                "n": "표본 번호",
            },
            steps=(
                r"회전 비율을 기약분수 $p/q$로 줄입니다. N표본 뒤에 누적 회전 수 $Np/q$가 정수인 가장 작은 양의 N은 q입니다.",
                r"실수 코사인의 경우 $\cos(-\Omega n+\phi)=\cos(\Omega n-\phi)$입니다. 음의 회전을 양의 회전으로 표현할 때 위상 부호도 바뀝니다.",
                r"실수부만 보면 예외가 있습니다. 표본당 반 바퀴, 출발 각도 90°이면 벡터는 위아래를 오가지만 실수부는 항상 0입니다.",
            ),
            example=r"3 Hz를 4 Hz로 읽으면 한 칸에 270°를 돕니다. 출발 각도가 45°라면 270°n+45°에서 360°n을 빼 −90°n+45°를 얻습니다. 아직 출발 각도는 그대로입니다. 코사인은 전체 부호를 뒤집어도 같으므로 90°n−45°로 쓸 수 있습니다. 1번에서 원래 각도 315°와 새 각도 45°는 코사인값이 같습니다. 출발 각도를 그대로 둔 135°는 부호가 반대입니다. 4표본 후 두 벡터가 각자의 출발점에 돌아옵니다.",
            lab_title="다른 회전 속도로 같은 표본 만들기",
            lab=_sampling,
            tasks=(
                "3 Hz를 4 Hz로 읽고 위상을 45°로 두세요. 비교 파형의 위상이 왜 −45°인지 설명하세요.",
                "표본화 주파수를 6 Hz로 바꾸고 초기 위상을 90°로 맞추세요. 벡터의 주기와 실수부의 주기를 비교하세요.",
            ),
            check=quiz.Numeric(
                "l05_b",
                "10 Hz 회전 벡터를 24 Hz로 읽었습니다. 기본 주기는 몇 표본입니까?",
                12,
                0.001,
                "10/24 = 5/12입니다. 12표본에 5바퀴를 돌고 처음 위치로 돌아옵니다.",
                unit="표본",
                hint="회전 비율을 기약분수로 줄이세요.",
            ),
        ),
        Topic(
            title="같은 주파수의 합",
            idea="같은 주파수의 파형을 더하면 크기가 커질 수도, 완전히 사라질 수도 있습니다. 두 방향을 함께 봐야 합니다.",
            theory=r"주파수가 같으면 두 회전 벡터의 상대 각도가 고정됩니다. 공통 회전을 밖으로 묶으면 초기 벡터 두 개만 더해도 합의 진폭과 위상이 결정됩니다. 주파수가 다르면 두 벡터 사이 각도가 계속 바뀌므로 이 단순화를 그대로 적용할 수 없습니다.",
            formula=r"C=A_1 e^{j\phi_1}+A_2 e^{j\phi_2},\quad x_1(t)+x_2(t)=\Re\{Ce^{j2\pi ft}\}",
            symbols={
                "C": "처음 두 벡터의 복소수 합",
                r"|C|": "합성 진폭",
                r"\arg C": "합성 초기 위상, C가 0이 아닐 때 정의",
            },
            steps=(
                r"첫째 위상이 0이고 둘째가 $\phi$라면 합의 실수부는 $A_1+A_2\cos\phi$, 허수부는 $A_2\sin\phi$입니다.",
                r"두 좌표의 제곱을 더해 $|C|^2=A_1^2+A_2^2+2A_1A_2\cos\phi$를 얻습니다.",
                r"위상 차이가 0°이면 진폭의 합, 180°이면 진폭 차의 절댓값입니다. 차이가 180°이고 진폭도 같으면 신호가 사라집니다.",
            ),
            example=r"두 진폭이 모두 1이고 위상 차이가 120°이면 합의 가로 좌표는 $1-1/2=1/2$, 세로 좌표는 $\sqrt3/2$입니다. 합의 길이는 1이고 각도는 60°입니다. 파형을 하나 더해도 진폭이 그대로인 경우입니다.",
            lab_title="두 파형을 더했는데 더 작아지는 경우",
            lab=_addition,
            tasks=(
                "두 번째 진폭을 1로 유지하고 0°, 120°, 180°에서 주황색 합을 비교하세요.",
                "위상 차이 180°에서 두 번째 진폭을 0.5와 1.5로 바꾸세요. 진폭은 같지만 방향이 바뀌는 이유를 설명하세요.",
            ),
            check=quiz.Numeric(
                "l05_c",
                "진폭 3과 4, 같은 주파수, 위상 차이 90°인 두 파형의 합성 진폭은?",
                5,
                0.001,
                "직각을 이루는 두 벡터의 합은 길이가 5입니다. 3² + 4² = 25입니다.",
                hint="두 벡터를 직각삼각형의 두 변으로 생각하세요.",
            ),
        ),
    ),
    questions=(
        quiz.Numeric(
            "l05_q1",
            "250 Hz 파형의 주기는 몇 ms입니까?",
            4,
            0.001,
            "1/250초는 4 ms입니다.",
            unit="ms",
            hint="1초는 1000 ms입니다.",
        ),
        quiz.Choice(
            "l05_q2",
            r"$x(t)=2\cos(6\pi t+\pi/3)$의 주파수와 0초의 값은?",
            ("6 Hz, 1", "3 Hz, 1", "3 Hz, 2", "6 Hz, 2"),
            1,
            "6π를 2π로 나누면 3 Hz이고 2 cos(π/3) = 1입니다.",
            hint="주파수와 각주파수의 단위를 구별하세요.",
        ),
        quiz.Numeric(
            "l05_q3",
            "8 Hz 회전 벡터를 30 Hz로 읽습니다. 0번의 위치로 처음 돌아오기까지 몇 표본 간격이 지납니까?",
            15,
            0.001,
            "8/30 = 4/15이므로 15표본 동안 4바퀴를 돕니다.",
            hint="8과 30의 최대공약수로 나누세요.",
        ),
        quiz.Choice(
            "l05_q4",
            "8 Hz, 초기 위상 30°의 코사인을 0초부터 10 Hz로 읽습니다. 같은 표본을 만드는 코사인은?",
            ("2 Hz, 30°", "2 Hz, −30°", "5 Hz, 30°", "4 Hz, −30°"),
            1,
            "8 Hz는 −2 Hz와 같은 회전입니다. 양수 2 Hz로 쓰면 위상이 −30°가 됩니다.",
            hint="주파수의 부호를 바꿀 때 위상도 살펴보세요.",
            level="상",
        ),
        quiz.Numeric(
            "l05_q5",
            "같은 주파수의 두 신호 진폭이 각각 2, 5입니다. 위상 차이를 바꿨을 때 가능한 가장 작은 합성 진폭은?",
            3,
            0.001,
            "180°에서 반대 방향으로 더하면 5 − 2 = 3입니다.",
            hint="벡터 두 개의 길이는 고정입니다.",
        ),
        quiz.Choice(
            "l05_q6",
            "같은 주파수의 두 신호가 각각 진폭 2입니다. 합성 진폭도 2일 때 0° 이상 180° 이하인 위상 차이는?",
            ("30°", "60°", "90°", "120°"),
            3,
            "4 = 4 + 4 + 8 cos φ에서 cos φ = −1/2입니다. 따라서 120°입니다.",
            hint="진폭 공식 양변을 제곱해 보세요.",
            level="상",
        ),
    ),
    summary=(
        "한 바퀴를 2π라디안으로 놓으면 회전과 파형이 연결됩니다.",
        "표본당 회전 비율의 기약분수 분모가 회전 벡터의 기본 주기입니다.",
        "같은 주파수의 파형은 초기 벡터를 먼저 더해 분석할 수 있습니다.",
    ),
    references=(
        (
            "Barry Van Veen · Complex Sinusoid Representations for Real Sinusoids",
            "https://www.youtube.com/watch?v=Tm3gI6PQOYo",
        ),
        (
            "MIT OpenCourseWare · Signals and Systems, Part I",
            "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/defeabeacb2b0ffecfbda27d7cc0b1dd_MITRES_6_007S11_lec02.pdf",
        ),
    ),
)
