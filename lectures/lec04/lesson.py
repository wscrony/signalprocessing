"""Coordinates, spatial slices and the distinction between repetition and periodicity."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from sp import quiz, theme
from sp.lesson import Lesson, Topic


def _pulse(t):
    return np.maximum(0, 1 - np.abs(t - 0.25) / 0.25)


def _shift():
    a, b, c = st.columns(3)
    fs = a.select_slider("표본화 주파수 (Hz)", options=[4, 8, 12, 16], value=8, key="l04a_fs", persist_state="session")
    delay = b.slider("이동량 d (표본)", -3, 3, 2, key="l04a_d", persist_state="session")
    read = c.slider("읽을 번호 n", -3, 11, 4, key="l04a_read", persist_state="session")
    n = np.arange(-4, 13)
    t = np.linspace(-4 / fs, 12 / fs, 1201)
    x, y = _pulse(n / fs), _pulse((n - delay) / fs)
    fig = theme.figure(xtitle="표본 번호 n", ytitle="크기")
    theme.line(fig, t * fs, _pulse(t), "연속 파형", theme.RAW)
    theme.dots(fig, n, x, "원본 x[n]", theme.SIG, size=11)
    theme.stems(fig, n, y, "이동 y[n]", theme.OUT, size=7)
    theme.ref_vline(fig, read, "선택한 n")
    fig.update_xaxes(dtick=2)
    fig.update_yaxes(range=[-0.12, 1.25])
    theme.show(
        fig,
        "l04a_plot",
        table=lambda: pd.DataFrame({"n": n, "시각 (초)": n / fs, "x[n]": x, "n − d": n - delay, "y[n]": y}),
    )
    st.markdown(
        f"**{read / fs:.4g}초**에 읽는 값은 y[{read}] = x[{read - delay}] = **{_pulse((read - delay) / fs):.4g}**입니다. "
        f"봉우리는 n = {fs // 4}에서 n = {fs // 4 + delay}로 이동합니다."
    )
    st.caption(
        f"회색 선의 실제 시간 t를 n = {fs}t로 바꾸어 같은 가로축에 그렸습니다. 한 칸은 {1000 / fs:.4g} ms입니다."
    )


def _image():
    m, n = np.indices((6, 8))
    return 10 * m + n + 100 * ((m >= 2) & (m <= 4) & (n >= 3) & (n <= 5))


def _slice():
    image = _image()
    a, b, c = st.columns(3)
    row = a.slider("행 m", 0, 5, 2, key="l04b_row", persist_state="session")
    col = b.slider("열 n", 0, 7, 4, key="l04b_col", persist_state="session")
    axis = c.radio("고정할 좌표", ("행", "열"), horizontal=True, key="l04b_axis", persist_state="session")
    horizontal = axis == "행"
    fig = theme.figure(height=300, xtitle="열 n", ytitle="행 m", legend=False, hover="closest")
    fig.add_trace(
        go.Heatmap(
            z=image,
            colorscale=theme.GREYS,
            showscale=False,
            zmin=0,
            zmax=155,
            xgap=2,
            ygap=2,
            hovertemplate="I[%{y}, %{x}] = %{z}<extra></extra>",
        )
    )
    fig.update_yaxes(autorange="reversed", dtick=1)
    fig.update_xaxes(dtick=1, side="top")
    x0, x1, y0, y1 = (-0.47, 7.47, row - 0.47, row + 0.47) if horizontal else (col - 0.47, col + 0.47, -0.47, 5.47)
    fig.add_shape(type="rect", x0=x0, x1=x1, y0=y0, y1=y1, line=dict(color=theme.OUT, width=3))
    theme.dots(fig, [col], [row], "선택", theme.OUT, size=13)
    theme.show(fig, "l04b_image")
    values = image[row, :] if horizontal else image[:, col]
    k = col if horizontal else row
    label = "열 n" if horizontal else "행 m"
    fig = theme.figure(height=205, xtitle=label, ytitle="밝기", legend=False)
    theme.stems(fig, np.arange(values.size), values, "단면", theme.SIG)
    theme.dots(fig, [k], [values[k]], "선택", theme.OUT, size=11)
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(range=[-8, 165])
    theme.show(fig, "l04b_slice", table=lambda: pd.DataFrame({label: np.arange(values.size), "밝기": values}))
    st.markdown(
        f"**I[{row}, {col}] = {image[row, col]}** · {axis}을 고정하면 {values.size}개 표본이 남습니다. 두 그림의 주황색 점은 같은 픽셀입니다."
    )
    st.caption("6행 8열의 합성 영상입니다. 밝기 0은 검정, 이 그림의 최댓값 145는 흰색에 가깝습니다.")


def _pattern(n, defect=False):
    return np.take([2, 1, 2, -1], np.asarray(n) % 4) + int(defect) * (np.asarray(n) == 11)


def _period():
    a, b = st.columns(2, vertical_alignment="center")
    shift = a.slider("주기 후보 N", 1, 12, 2, key="l04c_N", persist_state="session")
    defect = b.toggle("11번 표본만 1만큼 올리기", key="l04c_defect", persist_state="session")
    n = np.arange(-3, 17)
    x, y = _pattern(n, defect), _pattern(n + shift, defect)
    diff = y - x
    fig = theme.figure(rows=2, height=385, xtitle="표본 번호 n", row_titles=["값", "옮긴 값 − 원본"])
    theme.dots(fig, n, x, "x[n]", theme.SIG, size=12, row=1)
    theme.dots(fig, n, y, "x[n+N]", theme.OUT, size=7, row=1, symbol="diamond")
    theme.stems(fig, n, diff, "차이", theme.AUX, row=2)
    fig.update_xaxes(dtick=2)
    fig.update_yaxes(range=[-3.5, 3.5], row=2, col=1)
    theme.show(fig, "l04c_plot", table=lambda: pd.DataFrame({"n": n, "x[n]": x, "x[n+N]": y, "차이": diff}))
    if np.any(diff):
        i = int(np.flatnonzero(diff)[0])
        st.markdown(
            f"**반례** · x[{n[i]}] = {x[i]}, x[{n[i] + shift}] = {y[i]}이므로 {shift}칸은 주기가 될 수 없습니다."
        )
    else:
        st.markdown(
            f"**{shift}칸은 주기입니다.** 네 칸짜리 블록을 양쪽으로 끝없이 반복하므로 모든 위치가 맞습니다. 기본 주기는 4입니다."
        )
    st.caption(
        "표시 범위 밖에서도 같은 생성 규칙으로 값을 계산합니다. 11번만 바꾸면 한 번뿐인 변화가 생겨 어떤 양의 주기도 없습니다."
    )


LESSON = Lesson(
    number=4,
    title="신호의 좌표와 반복 규칙",
    lead="그래프의 세 번째 점을 3초라고 읽어도 될까요? 같은 데이터를 시간, 표본 번호, 픽셀 좌표로 읽으며 기호가 뜻하는 바를 익힙니다.",
    topics=(
        Topic(
            title="시간과 표본 번호",
            idea="연속 시간의 t에는 소수도 들어갑니다. 이산 시간의 n에는 정수가 들어갑니다. 두 축을 연결하는 값은 표본 간격입니다.",
            theory=r"연속 시간 신호는 $x_a(t)$, 이산 시간 신호는 $x[n]$으로 적습니다. 표본의 크기에는 소수도 들어갈 수 있습니다. 표본화 주파수를 바꾸면 같은 n이 가리키는 시각도 달라집니다. 음수 n은 기준 시각보다 앞선 표본입니다.",
            formula=r"t_n=t_0+n/f_s,\qquad x[n]=x_a(t_n),\qquad y[n]=x[n-d]",
            symbols={
                r"t_0": "0번 표본을 읽은 기준 시각",
                r"f_s": "표본화 주파수(Hz)",
                "d": "정수 이동량, 양수이면 지연",
                "n": "표본 번호",
            },
            steps=(
                r"0번과 $n$번 사이의 간격 수는 $|n|$입니다. 기준 시각에 부호를 포함해 $n/f_s$초를 더합니다. 예를 들어 8 Hz에서 −2번은 0번보다 0.25초 앞섭니다.",
                r"원본의 k번 값이 어디로 갈지 찾으려면 $n-d=k$를 풉니다. 따라서 출력의 $n=k+d$에 나타납니다.",
                r"이동량이 d표본이면 실제 시간 차이는 $d/f_s$초입니다. 이동량이 같아도 표본화 주파수가 커지면 시간 차이는 줄어듭니다.",
            ),
            example=r"8 Hz로 0초부터 읽습니다. 원래 봉우리가 0.25초라면 $k=8\times0.25=2$입니다. $y[n]=x[n-3]$의 봉우리는 $n-3=2$에서 생깁니다. 따라서 5번, 즉 0.625초이고 지연은 0.375초입니다.",
            lab_title="번호가 바뀐 봉우리를 찾아보세요",
            lab=_shift,
            tasks=(
                "8 Hz, d = 2, n = 4에서 y[4]가 어떤 원본 값을 읽는지 확인하세요.",
                "d는 그대로 두고 16 Hz로 올리세요. 봉우리 번호와 초 단위 지연이 어떻게 바뀌나요?",
            ),
            check=quiz.Numeric(
                "l04_a",
                "20 Hz로 읽고 0번 표본의 시각은 1.5초입니다. 7번 표본의 시각은?",
                1.85,
                0.001,
                "1.5초에 7/20초를 더하면 1.85초입니다.",
                unit="초",
                fmt="%.3f",
                hint="0번 표본을 첫 번째로 셉니다.",
            ),
        ),
        Topic(
            title="영상과 단면",
            idea="한 픽셀을 지정하려면 두 좌표가 필요합니다. 한 좌표를 고정하면 영상의 단면을 1차원 그래프로 읽을 수 있습니다.",
            theory=r"왼쪽 위를 $I[0,0]$으로 둡니다. 첫 번째 번호 m은 아래로 갈수록, 두 번째 번호 n은 오른쪽으로 갈수록 증가합니다. 가로축은 두 번째 첨자입니다. 같은 좌표에서 빨강·초록·파랑을 모두 읽는 경우에는 한 위치의 값이 세 성분을 가집니다.",
            formula=r"r_m[n]=I[m,n],\qquad c_n[m]=I[m,n]",
            symbols={
                "I": "행과 열로 밝기 값을 찾는 함수",
                r"r_m": "m행을 가로로 읽은 수열",
                r"c_n": "n열을 세로로 읽은 수열",
            },
            steps=(
                "행을 정하면 해당 행의 왼쪽부터 오른쪽까지 열 번호만 변합니다. 열을 정하면 위에서 아래로 행 번호만 변합니다.",
                r"기본 밝기는 $10m+n$입니다. 행 2~4와 열 3~5가 겹치는 아홉 픽셀에는 100을 더해 밝은 사각형을 만듭니다.",
                "두 단면의 교차점에서는 정확히 한 픽셀을 공유하므로 밝기가 같습니다. 그래프를 볼 때 해당 점의 가로축 번호는 두 단면에서 서로 다를 수 있습니다.",
            ),
            example=r"2행 4열은 밝은 영역 안에 있어 $I[2,4]=20+4+100=124$입니다. 2행 그래프의 4번도, 4열 그래프의 2번도 124입니다. 순서를 바꾼 $I[4,2]$는 밝은 영역 밖이므로 42입니다.",
            lab_title="가로 단면과 세로 단면에서 같은 픽셀 찾기",
            lab=_slice,
            tasks=(
                "2행 4열을 선택하고 행과 열을 번갈아 고정하세요. 두 점의 번호와 값 중 무엇이 같나요?",
                "4행 2열로 좌표를 바꾼 뒤 두 그래프의 밝은 구간이 어떻게 달라지는지 보세요.",
            ),
            check=quiz.Choice(
                "l04_b",
                "6행 8열 흑백 영상에서 열 하나를 고정합니다. 남는 독립 변수와 값의 개수는?",
                ("행, 6개", "행, 8개", "열, 6개", "열, 8개"),
                0,
                "위에서 아래로 행 번호 0부터 5까지를 읽습니다.",
                hint="고정한 번호를 제외하고 어느 쪽이 움직이는지 보세요.",
            ),
        ),
        Topic(
            title="주기와 기본 주기",
            idea="모든 위치에서 같은 값이 다시 나타나는 양의 이동량이 주기입니다. 가능한 주기 중 가장 작은 값이 기본 주기입니다.",
            theory=r"연속 시간에서는 $x(t+T)=x(t)$가 모든 t에서 성립하는 $T>0$을 찾습니다. 이산 시간의 주기 N은 양의 정수입니다. 주기가 A와 B이고 A가 더 크면 A칸 앞으로, B칸 뒤로 가도 값이 같습니다. 따라서 $A-B$도 주기입니다. 기본 주기를 반복해서 빼고 양의 나머지가 남으면 더 짧은 주기가 생기므로 모든 주기는 기본 주기의 배수입니다. 몇 점만 우연히 겹칠 수 있으므로 전체 생성 규칙을 살펴야 합니다. 반대로 다른 값은 한 쌍만 찾아도 후보를 기각할 수 있습니다.",
            formula=r"x[n+N]=x[n]\quad(\forall n\in\mathbb Z),\qquad e_N[n]=x[n+N]-x[n]",
            symbols={"N": "양의 정수인 이동량 후보", r"e_N[n]": "N칸 뒤의 값과 현재 값의 차이"},
            steps=(
                "한 블록 [2, 1, 2, −1]을 양쪽으로 끝없이 반복합니다. 0번 표본은 첫 번째 2입니다.",
                "N = 2이면 0번과 2번은 같지만 1번과 3번의 값은 1과 −1입니다. N = 1과 3도 0번의 값이 맞지 않습니다.",
                "4칸 이동하면 블록 안의 위치가 언제나 일치하므로 기본 주기는 4입니다. 8과 12도 주기입니다.",
            ),
            example=r"표본화 주파수가 20 Hz이고 수열의 기본 주기가 4표본이라면 한 블록은 $4/20=0.2$초입니다. 매초 5블록이 반복됩니다. 이 사실만으로 표본화 전 신호의 주파수 성분을 유일하게 정할 수는 없습니다.",
            lab_title="모든 점이 겹치는 가장 짧은 이동량",
            lab=_period,
            tasks=(
                "N을 2, 4, 8로 바꾸며 아래 차이 그래프를 보세요. 주기와 기본 주기를 구별하세요.",
                "N = 4에서 11번만 올려 보세요. 두 곳에서 차이가 생기는 이유를 설명하세요.",
            ),
            check=quiz.Numeric(
                "l04_c",
                "[3, 0, −2, 3, 0, −2]를 끝없이 반복합니다. 기본 주기는 몇 표본입니까?",
                3,
                0.001,
                "3칸 단위로 반복하고 1칸이나 2칸 이동하면 첫 값부터 맞지 않습니다.",
                unit="표본",
                hint="쓰기 편하게 묶은 길이보다 짧은 반복 단위를 찾아보세요.",
            ),
        ),
    ),
    questions=(
        quiz.Numeric(
            "l04_q1",
            "0초부터 40 Hz로 읽은 여섯 번째 표본은 몇 초에 해당합니까?",
            0.125,
            0.0005,
            "여섯 번째 표본의 번호는 5입니다. 따라서 5/40초입니다.",
            unit="초",
            fmt="%.3f",
            hint="첫 번째 번호는 0입니다.",
        ),
        quiz.Numeric(
            "l04_q2",
            "x[n]의 유일한 최댓값이 n = 1에 있습니다. y[n] = x[n+4]의 최댓값은 몇 번에 있습니까?",
            -3,
            0.001,
            "n+4 = 1을 풀면 n = −3입니다.",
            hint="대괄호 안이 원래 번호와 같아야 합니다.",
        ),
        quiz.Choice(
            "l04_q3",
            "행은 아래로, 열은 오른쪽으로 증가합니다. 픽셀 I[행, 열] = I[1, 7]에서 아래로 3칸, 왼쪽으로 5칸 움직이면?",
            ("I[4, 2]", "I[2, 4]", "I[−2, 12]", "I[6, 4]"),
            0,
            "아래로 이동하면 행 번호가 3 증가하고 왼쪽으로 이동하면 열 번호가 5 감소합니다.",
            hint="행 번호가 먼저입니다.",
        ),
        quiz.Numeric(
            "l04_q4",
            "행 m, 열 n의 기본 밝기는 10m + n입니다. 2~4행과 3~5열이 겹치는 칸에만 100을 더합니다. 3행의 0~7열 밝기를 모두 더하면 얼마입니까?",
            568,
            0.001,
            "기본 밝기의 합은 30부터 37까지 268입니다. 세 픽셀에 각 100을 더하면 568입니다.",
            hint="3행에는 밝은 영역에 속한 열이 3개 있습니다.",
            level="상",
        ),
        quiz.Choice(
            "l04_q5",
            "한 수열의 기본 주기가 6일 때 주기가 될 수 없는 값은?",
            ("6", "12", "15", "18"),
            2,
            "15와 12가 모두 주기라면 그 차이인 3도 주기가 되어 기본 주기 6과 모순입니다.",
            hint="주기만큼 뒤로 이동해도 값이 같습니다.",
            level="상",
        ),
        quiz.Choice(
            "l04_q6",
            "0 ≤ n ≤ 99인 모든 정수 n에서 x[n+5] = x[n]임을 확인했습니다. 다른 정보는 없을 때 옳은 말은?",
            ("기본 주기는 5다", "5는 주기다", "수열은 상수다", "관측한 범위 안에서만 일치를 확인했다"),
            3,
            "105번에서 처음 달라지는 수열도 지금까지의 관측과 양립합니다.",
            hint="관찰하지 않은 위치를 바꿔 보세요.",
        ),
    ),
    summary=(
        "표본 번호를 초로 바꿀 때는 기준 시각과 표본 간격을 함께 씁니다.",
        "영상에서 고정한 좌표에 따라 다른 단면을 얻습니다.",
        "한 쌍의 불일치로 주기 후보를 기각할 수 있습니다. 주기임을 보이려면 모든 위치를 설명해야 합니다.",
    ),
    references=(
        (
            "Michael D. Adams · Signals and Systems, §2.10",
            "https://www.ece.uvic.ca/~frodo/sigsysbook/downloads/signals_and_systems-4.0.pdf",
        ),
        (
            "MIT OpenCourseWare · Signals and Systems, Part I",
            "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/defeabeacb2b0ffecfbda27d7cc0b1dd_MITRES_6_007S11_lec02.pdf",
        ),
    ),
)
