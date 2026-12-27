"""Three representations of a feedforward echo system."""

import numpy as np
import streamlit as st

from sp import diagram, theme
from sp.lesson import Lesson, Topic
from sp.quiz import Choice, Numeric


def echo(x, gain, delay):
    """Sum two paths, including the entire delayed tail."""
    return np.pad(x, (0, delay)) + gain * np.pad(x, (delay, 0))


def _paths():
    a = st.slider("반사 경로의 배율 a", -1.0, 1.0, 0.5, 0.25, key="l09a_gain", persist_state="session")
    d = st.slider("지연 d (표본)", 1, 5, 2, key="l09a_delay", persist_state="session")
    x = np.array([2.0, 0.0, -1.0, 1.0, 0.0, 2.0])
    y = echo(x, a, d)
    n = st.slider("더할 위치 n", 0, len(y) - 1, 2, key="l09a_n", persist_state="session")
    direct = np.pad(x, (0, d))
    reflected = a * np.pad(x, (d, 0))
    diagram.render(
        diagram.text(5, 52, "입력 x[n]", anchor="start")
        + diagram.arrow(74, 48, 389, 48, f"직접 경로   {direct[n]:g}")
        + diagram.arrow(92, 48, 92, 112)
        + diagram.arrow(92, 112, 137, 112)
        + diagram.box(137, 89, 94, 46, f"{d}칸 지연")
        + diagram.arrow(231, 112, 263, 112)
        + diagram.box(263, 89, 84, 46, f"× {a:g}")
        + diagram.arrow(347, 112, 401, 112)
        + diagram.arrow(401, 112, 401, 60)
        + diagram.text(411, 93, f"{reflected[n]:g}", anchor="start")
        + diagram.plus(401, 48)
        + diagram.arrow(413, 48, 469, 48)
        + diagram.text(478, 52, f"출력 {y[n]:g}", anchor="start"),
        564,
        150,
        f"시각 {n}에서 직접 경로 {direct[n]:g}와 반사 경로 {reflected[n]:g}의 합은 {y[n]:g}입니다.",
    )
    k = np.arange(len(y))
    fig = theme.figure(height=416, rows=2, row_titles=["두 경로의 값", "합산한 출력"], xtitle="표본 번호 n")
    theme.stems(fig, k, direct, "직접 경로", theme.SIG, size=10, row=1)
    theme.dots(fig, k, reflected, "반사 경로", theme.AUX, size=7, symbol="diamond", row=1)
    theme.stems(fig, k, y, "출력", theme.OUT, row=2)
    for row in (1, 2):
        theme.band(fig, n - 0.25, n + 0.25, row=row, color=theme.AUX, opacity=0.28)
    theme.show(fig, "l09a_plot")
    previous = x[n - d] if n >= d else 0.0
    st.markdown(f"**{n}번 표본**  $y[{n}] = x[{n}]+a x[{n - d}]={direct[n]:g}+({a:g})({previous:g})={y[n]:g}$")
    st.caption("입력은 0~5번 밖에서 0입니다. 입력이 끝난 다음에 도착하는 반사음까지 표시합니다.")


def probe_pair(kind):
    n = np.arange(-4, 9)
    if kind == "한 점":
        x = (n == 0).astype(float)
    elif kind == "교대 신호":
        x = (-1.0) ** n
    else:
        x = np.ones(len(n))
    return n[3:], x[3:], x[3:] + 0.5 * x[2:-1], x[3:] + 0.5 * x[:-3]


def _probe():
    kind = st.radio(
        "시험 입력", ["상수", "교대 신호", "한 점"], horizontal=True, key="l09b_probe", persist_state="session"
    )
    n, x, y, z = probe_pair(kind)
    st.caption(
        "A는 한 칸, B는 세 칸 뒤에 절반 크기의 반사음을 더합니다. 상수와 교대 신호는 음의 시각에도 계속 이어집니다."
    )
    fig = theme.figure(xtitle="표본 번호 n", rows=2, height=400, row_titles=["시험 입력", "장치의 출력"])
    theme.stems(fig, n, x, "입력", theme.RAW, row=1)
    theme.stems(fig, n, y, "A", theme.SIG, size=12, row=2)
    theme.dots(fig, n, z, "B", theme.OUT, size=8, symbol="diamond", row=2)
    theme.show(fig, "l09b_plot")
    if np.allclose(y, z):
        st.markdown(
            f"출력 차이의 최댓값은 **0**입니다. {kind}에서는 1칸 전과 3칸 전의 값이 같아 두 장치를 구별할 수 없습니다."
        )
    else:
        st.markdown("**1번과 3번**에서 결과가 갈립니다. 두 번째 봉우리의 위치가 반사음의 지연을 알려 줍니다.")


def echo_response(w, a, d):
    return 1 + a * np.exp(-1j * w * d)


def _frequency():
    d = st.slider("지연 d (표본)", 1, 5, 2, key="l09c_delay", persist_state="session")
    a = st.slider("반사 경로의 배율 a", -1.0, 1.0, 1.0, 0.25, key="l09c_gain", persist_state="session")
    k = st.slider("각주파수 (π/12 단위)", 0, 12, 6, key="l09c_k", persist_state="session")
    w = k * np.pi / 12
    grid = np.linspace(0, np.pi, 601)
    H = echo_response(w, a, d)
    fig = theme.figure(xtitle="각주파수 ω / π", ytitle="출력 진폭 / 입력 진폭", height=260, legend=False)
    theme.line(fig, grid / np.pi, abs(echo_response(grid, a, d)), "이득", theme.SIG)
    theme.dots(fig, [w / np.pi], [abs(H)], "선택", theme.OUT, size=11)
    fig.update_yaxes(range=[-0.1, 2.15])
    theme.show(fig, "l09c_gain_plot")
    n = np.arange(18)
    x = np.cos(n * w)
    y = x + a * np.cos((n - d) * w)
    z = (H * np.exp(1j * w * n)).real
    fig = theme.figure(xtitle="표본 번호 n", ytitle="크기", height=282)
    theme.line(fig, n, x, "입력", theme.RAW, dash="dot")
    theme.stems(fig, n, y, "경로의 합", theme.SIG, size=11)
    theme.dots(fig, n, z, "주파수 응답으로 예측", theme.OUT, size=7, symbol="diamond")
    theme.show(fig, "l09c_time")
    phase = f"{np.angle(H) / np.pi:.3f}π" if abs(H) > 1e-10 else "정의되지 않음"
    st.markdown(f"**이득 {abs(H):.3f}** · 위상 {phase} · 두 계산의 최대 차이 {np.max(abs(y - z)):.1e}")
    st.caption(
        "코사인 입력은 관찰 구간 이전부터 이어집니다. 회색 점선은 입력 표본을 잇는 보조선입니다. "
        "약 10⁻¹⁴ 이하의 작은 차이는 반올림 오차입니다."
    )


LESSON = Lesson(
    number=9,
    title="같은 LTI 시스템을 세 가지로 표현하기",
    lead="방 안에서 들리는 짧은 메아리를 예로 들어, 배선도와 클릭 한 번의 기록과 음높이별 이득이 어떻게 같은 장치를 설명하는지 알아봅니다.",
    topics=(
        Topic(
            title="경로를 따라 식 세우기",
            idea="지연기는 표본의 위치를, 곱셈기는 크기를 바꿉니다. 합산점에서는 같은 시각의 값끼리 더합니다.",
            theory=r"마이크로 곧장 들어오는 소리와 벽을 거쳐 늦게 도착한 한 번의 반사음을 모형화합니다. 매 시각 현재 입력과 과거 입력 하나만 읽습니다. 배율과 지연이 고정되어 있으면 두 경로와 그 합이 모두 선형이고 시불변입니다.",
            formula=r"y[n]=x[n]+a\,x[n-d]",
            symbols={
                "a": "반사 경로의 부호를 포함한 배율",
                "d": "양의 정수 지연량",
                "x[n-d]": "n번에 도착한 과거 입력",
            },
            steps=(
                r"현재 입력 $x[n]$을 두 경로에 복사합니다. 첫 경로에서는 그대로 전달합니다.",
                r"둘째 경로에서는 표본을 $d$칸 보관한 뒤 $a$를 곱합니다.",
                r"두 경로를 더합니다. 표본화 주파수가 $f_s$라면 실제 지연은 $d/f_s$초입니다.",
            ),
            example=r"0번부터 $x=[2,0,-1]$이고 바깥은 0입니다. $d=2$, $a=0.5$이면 $y[2]=-1+0.5(2)=0$입니다. 마지막 입력의 반사음이 4번에 도착하여 전체 출력은 $[2,0,0,0,-0.5]$입니다.",
            lab_title="반사음이 도착하는 칸 따라가기",
            lab=_paths,
            tasks=(
                "d=2, a=0.5로 두고 2번에서 두 경로가 서로 지워지는지 확인하세요.",
                "배율을 음수로 바꾸고 5번 이후에 무엇이 남는지 확인하세요.",
            ),
            check=Numeric(
                "l09_ca",
                "초당 8,000개 표본에서 24칸 지연은 몇 ms입니까?",
                3,
                0.001,
                "24를 8,000으로 나눈 값은 0.003초, 즉 3 ms입니다.",
                unit="ms",
                hint="초를 ms로 바꾸려면 1,000을 곱합니다.",
            ),
        ),
        Topic(
            title="어떤 입력으로 장치를 알아낼까?",
            idea="상수 신호로는 같은 값을 내는 두 장치도, 한 점짜리 입력에는 다른 흔적을 남길 수 있습니다.",
            theory=r"0번만 1이고 나머지는 0인 단위 임펄스 $\delta[n]$를 주었을 때의 출력이 **임펄스 응답** $h[n]$입니다. 초기 상태가 0인 이산 LTI 시스템에서 이 기록으로 모든 유한 입력에 대한 출력을 구할 수 있습니다. 관찰 시작과 입력 시작을 구분하세요. $a=0.5, d=2$일 때 과거부터 입력이 1이면 지연기에 이미 1이 있어 처음 세 출력이 1.5, 1.5, 1.5입니다. 0번에 켜면 그 전 값은 0이어서 1, 1, 1.5가 됩니다.",
            formula=r"h[n]=\delta[n]+a\delta[n-d]",
            symbols={r"\delta[n-d]": "d번에서만 1인 신호", "h[n]": "한 점짜리 입력을 넣었을 때 얻은 출력"},
            steps=(
                r"입력 자리에 $\delta[n]$를 넣으면 0번에서 1, d번에서 a를 얻습니다.",
                r"시불변성에 의해 k번에 넣은 한 점은 응답을 k칸 옮깁니다. 선형성에 의해 입력이 c배면 응답도 c배입니다.",
                r"유한 입력을 한 점씩 나눠 각 응답을 더합니다. 실제 측정에서는 끝을 너무 일찍 자르면 늦게 도착하는 반사음을 놓칩니다.",
            ),
            example=r"A와 B의 지연은 각각 1과 3, 두 배율은 모두 0.5입니다. 항상 1을 넣으면 둘 다 1.5입니다. 임펄스를 넣으면 $h_A[1]=0.5$, $h_B[1]=0$이라 구별됩니다.",
            lab_title="상수와 교대 신호로 보이지 않는 차이 찾기",
            lab=_probe,
            tasks=(
                "상수와 교대 신호가 두 시스템을 구별할지 미리 판단하세요.",
                "한 점을 선택하세요. 기록을 0번에서 끝내면 두 장치를 구별할 수 있을까요?",
            ),
            check=Choice(
                "l09_cb",
                "반사 경로의 배율이 0일 때 출력만으로 지연량을 알아낼 수 있습니까?",
                ("상수로 가능", "교대 입력으로 가능", "임펄스로 가능", "어떤 입력으로도 불가능"),
                3,
                "배율이 0인 경로는 출력에 어떤 영향도 주지 않습니다.",
                hint="지연이 들어간 항을 직접 계산하세요.",
            ),
        ),
        Topic(
            title="음높이별 이득과 위상",
            idea="두 경로에 같은 음을 흘려도 지연 때문에 위상이 달라집니다. 주파수 응답은 두 경로를 더한 결과를 복소수 하나로 나타냅니다.",
            theory=r"주파수 응답은 임펄스 응답의 DTFT입니다. 입력이 0번 이전부터 계속 이어진 복소 지수라면 출력은 입력에 이 복소수를 곱한 값입니다. 실수 계수의 장치에서 코사인의 결과는 그 실수부로 읽습니다.",
            formula=r"H(\omega)=1+a e^{-j\omega d}",
            symbols={
                r"\omega": "표본당 라디안",
                r"|H(\omega)|": "해당 주파수의 이득",
                r"\arg H(\omega)": "이득이 0이 아닐 때의 위상 변화",
            },
            steps=(
                r"$x[n]=e^{j\omega n}$을 넣습니다. 지연된 값은 $x[n-d]=e^{j\omega n}e^{-j\omega d}$입니다.",
                r"공통 인자 $e^{j\omega n}$을 묶으면 괄호 안에 $H(\omega)$가 남습니다.",
                r"실수부를 취하면 $|H|\cos(\omega n+\arg H)$입니다. 이득이 0이면 출력은 0이고 위상은 정의되지 않습니다.",
            ),
            example=r"$a=1$, $d=2$일 때 상수 입력은 두 배가 됩니다. $\omega=\pi/2$에서는 $1+e^{-j\pi}=0$이라 같은 장치가 이 음을 완전히 지웁니다.",
            lab_title="두 경로로 계산한 값과 복소수 예측 대조하기",
            lab=_frequency,
            tasks=(
                "d=2, a=1로 두고 주파수 눈금을 0, 6, 12로 바꾸세요.",
                "a를 0.5로 줄였을 때 완전히 사라지는 음이 있는지 확인하세요.",
            ),
            check=Numeric(
                "l09_cc",
                r"직접음에 한 칸 늦은 반사음을 더합니다. $a=0.25$, $d=1$, $\omega=\pi$에서 이득은?",
                0.75,
                0.001,
                r"$e^{-j\pi}=-1$이므로 $|1-0.25|=0.75$입니다.",
                hint="한 칸 늦추면 부호가 바뀝니다.",
                fmt="%.3f",
            ),
        ),
    ),
    questions=(
        Numeric(
            "l09_q1",
            r"$y[n]=x[n]+a x[n-d]$에서 $a=-0.5$, $d=2$, $x[3]=4$, $x[1]=-2$이면 $y[3]$은?",
            5,
            0.001,
            "4+(−0.5)×(−2)=5입니다.",
            hint="3번보다 두 칸 앞의 값을 찾으세요.",
        ),
        Choice(
            "l09_q2",
            "세 표현 중 실시간 계산에 필요한 저장 공간을 가장 직접적으로 드러내는 것은?",
            ("한 음의 이득", "출력의 최댓값", "지연기를 그린 블록도", "직류 이득"),
            2,
            "지연을 구현하려면 몇 칸의 과거 입력을 보관할지 블록도에서 읽을 수 있습니다.",
            hint="지나간 입력을 보관하는 장치를 찾으세요.",
        ),
        Numeric(
            "l09_q3",
            "한 번 반사되는 장치의 임펄스 응답에서 0번은 1, 5번은 −0.4, 나머지는 0입니다. 음수 시각부터 항상 2인 입력의 출력은?",
            1.2,
            0.001,
            "2에서 0.8을 뺀 1.2입니다.",
            hint="과거 입력도 2입니다.",
            fmt="%.3f",
        ),
        Choice(
            "l09_q4",
            "정해진 주파수 한 곳에서 두 장치의 응답이 일치합니다. 어떤 결론이 타당합니까?",
            (
                "모든 입력의 출력이 일치",
                "그 주파수의 이득과 복소 응답이 일치",
                "두 장치의 지연량이 일치",
                "두 임펄스 응답이 일치",
            ),
            1,
            "상수에 대한 응답이 같아도 반사음의 도착 시각은 다를 수 있습니다.",
            hint="0 주파수에 대한 실험을 떠올리세요.",
        ),
        Numeric(
            "l09_q5",
            r"$y[n]=x[n]+x[n-4]$에서 이득이 0이 되는 가장 작은 양의 각주파수를 π의 배수로 쓰면 계수는?",
            0.25,
            0.001,
            r"$4\omega=\pi$인 첫 지점에서 두 경로가 상쇄됩니다.",
            hint="π만큼 위상이 어긋나는 최초의 지점을 찾습니다.",
            level="상",
            fmt="%.3f",
        ),
        Choice(
            "l09_q6",
            r"실수 계수 LTI 장치에서 $H(\pi/2)=-j$입니다. 계속 이어진 $\cos(\pi n/2)$의 출력은?",
            (r"$\sin(\pi n/2)$", r"$-\sin(\pi n/2)$", r"$\cos(\pi n/2)$", "0"),
            0,
            "이득은 1이고 위상은 −π/2입니다. 코사인을 π/2만큼 늦추면 사인입니다.",
            hint="−j를 곱한 복소 지수의 실수부를 취하세요.",
            level="상",
        ),
    ),
    summary=(
        "지연과 배율을 따라가면 입력과 출력의 관계식을 얻습니다.",
        "임펄스 응답은 각 경로의 지연과 배율을 한 번에 드러냅니다.",
        "같은 계수를 주파수별로 합치면 어떤 음이 커지고 사라지는지 예측할 수 있습니다.",
    ),
    references=(
        (
            "MIT OCW · 이산 시스템의 여러 표현",
            "https://ocw.mit.edu/courses/6-01sc-introduction-to-electrical-engineering-and-computer-science-i-spring-2011/pages/unit-2-signals-and-systems/signals-and-systems/",
        ),
        (
            "MIT OCW · LTI 시스템의 임펄스 응답과 푸리에 변환",
            "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/pages/lecture-notes/",
        ),
    ),
)
