"""Lecture 14. Analysis and synthesis in finite-dimensional bases."""

import numpy as np
import streamlit as st

from sp import quiz, theme
from sp.lesson import Lesson, Topic


def oblique_coordinates(angle, x):
    theta = np.deg2rad(angle)
    basis = np.array([[1.0, np.cos(theta)], [0.0, np.sin(theta)]])
    coeff = np.linalg.solve(basis, x) if angle != 0 else None
    return basis, coeff


def basis_lab():
    angle = st.select_slider(
        "두 기저 후보 사이의 각도 (도)",
        [0, 5, 15, 30, 45, 60, 75, 90],
        value=45,
        key="l14a_angle",
        persist_state="session",
    )
    offset = st.slider("둘째 표본에 더한 오차", -0.2, 0.2, 0.0, 0.05, key="l14a_offset", persist_state="session")
    x = np.array([2.0, 1 + offset])
    b, c = oblique_coordinates(angle, x)
    fig = theme.figure(height=365, xtitle="첫째 표본", ytitle="둘째 표본", hover="closest")
    for u, name, color in [(b[:, 0], "첫 방향", theme.SIG), (b[:, 1], "둘째 방향", theme.AUX)]:
        theme.line(fig, [0, u[0]], [0, u[1]], name, color, width=4)
        theme.dots(fig, [u[0]], [u[1]], name, color, showlegend=False, size=9)
    if c is not None:
        intermediate = b[:, 0] * c[0]
        theme.line(fig, [0, intermediate[0], x[0]], [0, intermediate[1], x[1]], "두 항의 합성", theme.OUT, dash="dash")
        theme.dots(fig, [intermediate[0]], [intermediate[1]], "첫 항", theme.OUT, showlegend=False)
    theme.dots(fig, [x[0]], [x[1]], "목표 벡터", theme.OUT, size=12, symbol="diamond")
    fig.update_xaxes(rangemode="tozero")
    fig.update_yaxes(scaleanchor="x", scaleratio=1, rangemode="tozero")
    theme.show(fig, "l14a_basis")
    if c is None:
        st.warning("두 방향이 같습니다. 어떤 계수를 곱해도 둘째 표본은 0입니다. 지금 목표 벡터는 만들 수 없습니다.")
        return
    st.latex(
        rf"\begin{{bmatrix}}1 & {b[0, 1]:.3f}\\0 & {b[1, 1]:.3f}\end{{bmatrix}}"
        rf"\begin{{bmatrix}}{c[0]:.3f}\\{c[1]:.3f}\end{{bmatrix}}\approx"
        rf"\begin{{bmatrix}}2\\{x[1]:.2f}\end{{bmatrix}}"
    )
    naive = b.T @ x
    st.markdown(
        f"두 방향에 내적만 하면 **({naive[0]:.3f}, {naive[1]:.3f})**입니다. "
        f"이 값을 그대로 곱해 더한 결과와 목표 사이의 거리는 **{np.linalg.norm(b @ naive - x):.3f}**입니다."
    )
    st.caption(
        f"둘째 표본이 0.1만큼 증가하면 둘째 계수는 {0.1 / b[1, 1]:.3f}만큼 증가합니다. 방향이 가까울수록 작은 측정 오차가 크게 증폭됩니다."
    )


def project(x, direction):
    c = np.dot(x, direction) / np.dot(direction, direction)
    return c, c * direction


def projection_lab():
    options = {"일정한 값": [1, 1, 1, 1], "앞뒤 차이": [1, 1, -1, -1], "교대 진동": [1, -1, 1, -1]}
    mode = st.radio("남길 방향", tuple(options), horizontal=True, key="l14b_mode", persist_state="session")
    x = np.array([4.0, 2.0, 1.0, 1.0])
    u = np.array(options[mode], dtype=float)
    c, estimate = project(x, u)
    delta = st.slider("최적 계수에서 벗어난 양", -2.0, 2.0, 0.0, 0.25, key="l14b_delta", persist_state="session")
    approx = (c + delta) * u
    residual = x - approx
    n = np.arange(len(x))
    fig = theme.figure(height=350, rows=2, row_titles=["크기", "잔차"], xtitle="표본 번호 n")
    theme.stems(fig, n, x, "원래 신호", theme.SIG, row=1)
    theme.dots(fig, n, approx, "한 방향 근사", theme.OUT, symbol="diamond", size=11, row=1)
    theme.stems(fig, n, residual, "남은 오차", theme.AUX, row=2)
    fig.update_xaxes(dtick=1)
    theme.show(fig, "l14b_project", table=lambda: {"n": n, "입력": x, "방향": u, "근사": approx, "잔차": residual})
    coeff = np.linspace(c - 2, c + 2, 81)
    errors = np.sum((x - coeff[:, None] * u) ** 2, axis=1)
    fig = theme.figure(height=230, xtitle="계수", ytitle="제곱오차 합")
    theme.line(fig, coeff, errors, "오차 곡선", theme.SIG)
    theme.dots(fig, [c + delta], [residual @ residual], "현재 값", theme.OUT, size=12)
    theme.show(fig, "l14b_cost")
    st.markdown(
        f"최적 계수는 **{c:g}**, 현재 계수는 **{c + delta:g}**입니다. "
        f"잔차와 방향의 내적은 **{residual @ u:g}**이고 제곱오차 합은 **{residual @ residual:g}**입니다."
    )
    st.caption(
        f"최소 제곱오차 합은 {np.sum((x - estimate) ** 2):g}입니다. 계수 차이의 제곱에 방향의 길이 제곱 4를 곱하면 추가 오차 {4 * delta**2:g}를 얻습니다."
    )


def haar_basis():
    """Eight orthonormal column vectors, ordered from coarse to fine."""
    cols = [np.ones(8) / np.sqrt(8)]
    for width in (8, 4, 2):
        for start in range(0, 8, width):
            col = np.zeros(8)
            col[start : start + width // 2] = 1
            col[start + width // 2 : start + width] = -1
            cols.append(col / np.sqrt(width))
    return np.column_stack(cols)


def best_k(x, basis, k):
    c = basis.T @ x
    indices = np.argsort(-abs(c), kind="stable")[:k]
    keep = np.zeros(len(c), dtype=bool)
    keep[indices] = True
    return c, keep, basis @ (c * keep)


def compression_lab():
    inputs = {
        "두 평탄 구간": [4, 4, 4, 4, 2, 2, 2, 2],
        "순간 충격": [0, 0, 0, 4, 0, 0, 0, 0],
        "완만한 변화": [1, 2, 3, 4, 5, 6, 7, 8],
    }
    mode = st.radio("입력 신호", tuple(inputs), horizontal=True, key="l14c_x", persist_state="session")
    k = st.slider("남길 계수 수 K", 1, 8, 2, key="l14c_k", persist_state="session")
    x = np.array(inputs[mode], dtype=float)
    n = np.arange(8)
    q = haar_basis()
    c, mask, recon = best_k(x, q, k)
    _, _, standard = best_k(x, np.eye(8), k)
    fig = theme.figure(height=260, xtitle="하르 기저 번호 i", ytitle="계수")
    theme.stems(fig, n, c, "전체", theme.RAW)
    theme.dots(fig, n[mask], c[mask], "선택", theme.OUT, size=10)
    fig.update_xaxes(dtick=1)
    theme.show(fig, "l14c_coeff", table=lambda: {"번호": n, "계수": c, "선택": mask, "에너지": c**2})
    fig = theme.figure(height=280, xtitle="표본 번호 n", ytitle="신호")
    theme.stems(fig, n, x, "입력", theme.SIG)
    theme.dots(fig, n, recon, "하르", theme.OUT, symbol="diamond", size=13)
    theme.dots(fig, n, standard, "표준", theme.AUX, symbol="x", size=8)
    fig.update_xaxes(dtick=1)
    theme.show(fig, "l14c_recon")
    haar_error = np.sum((x - recon) ** 2)
    standard_error = np.sum((x - standard) ** 2)
    st.markdown(
        f"계수 **{k}개**를 남겼을 때 제곱오차 합은 하르 기저 **{haar_error:.3f}**, 표준 기저 **{standard_error:.3f}**입니다. "
        f"버린 하르 계수의 제곱합은 **{np.sum(c[~mask] ** 2):.3f}**입니다."
    )
    with st.expander("여덟 방향을 열로 놓은 하르 기저행렬"):
        st.dataframe({f"q{i}": q[:, i].round(3) for i in n}, hide_index=True)
        st.caption("첫 열은 전체 평균 방향입니다. 이후 열들은 구간을 절반씩 나눠 앞과 뒤의 차이를 봅니다.")
    st.caption(
        "절댓값이 같으면 번호가 작은 계수부터 남깁니다. 계수의 개수만 비교하며 위치를 저장하는 비용과 양자화 오차는 제외합니다."
    )


LESSON = Lesson(
    number=14,
    title="신호를 표현하는 기저를 바꾸면",
    lead="여덟 표본을 두 숫자로도 정확히 표현할 수 있을까요? 같은 신호를 서로 다른 좌표로 옮겨 보고, 계수를 버릴 때 생기는 오차를 계산합니다.",
    topics=(
        Topic(
            title="두 방향으로 신호 만들기",
            idea="기저는 모든 신호를 유일한 계수 조합으로 표현할 수 있는 방향들의 모음입니다. 두 표본을 한 점으로 그리면 이 조건을 눈으로 확인할 수 있습니다.",
            theory=r"길이 $N$의 실수 신호를 열벡터로 씁니다. $N$개의 독립인 열을 모은 정사각행렬 $B$가 있으면 $Bc=x$를 풀어 좌표 $c$를 얻습니다. "
            r"이를 **분석**이라 부르고, 계수와 기저를 곱해 신호를 되찾는 과정을 **합성**이라 부릅니다. 두 열을 $b_1,b_2$라 쓰면 $Bc=c_1b_1+c_2b_2$입니다."
            "\n\n"
            r"**내적**은 같은 자리의 수끼리 곱해 더합니다. 첫 실험에서 $(2,1)$과 45도 방향의 내적은 $2/\sqrt2+1/\sqrt2\approx 2.121$입니다. 위첨자 T는 행과 열을 맞바꾸는 전치입니다. $Q^TQ$의 각 칸은 두 열의 내적이고, 대각선이 1이며 다른 칸이 0이면 단위행렬 I가 됩니다. 각 방향의 길이가 1이어도 서로 수직이 아니면 내적만으로 좌표를 구할 수 없습니다.",
            formula=r"x=Bc,\quad B=\begin{bmatrix}1&\cos\theta\\0&\sin\theta\end{bmatrix},\quad c=B^{-1}x",
            symbols={
                r"x": "표본 두 개를 쌓은 열벡터",
                r"B": "두 방향을 열로 갖는 기저행렬",
                r"c": "각 방향에 곱할 두 계수",
                r"\theta": "두 방향이 이루는 각",
            },
            steps=(
                r"첫 열을 $(1,0)^T$로 정합니다. 둘째 열은 $(\cos\theta,\sin\theta)^T$입니다.",
                r"둘째 행에서 $\sin\theta\ne0$이면 $c_2=x_2/\sin\theta$입니다. 첫째 행에서 $c_1=x_1-c_2\cos\theta$를 얻습니다.",
                r"$\theta=0$이면 두 열이 같아집니다. 둘째 표본이 0인 벡터는 무한히 많은 방법으로 만들 수 있고, 둘째 표본이 0이 아닌 벡터는 만들 수 없습니다. 예를 들어 (2, 0)은 만들 수 있지만 (2, 1)은 불가능합니다.",
            ),
            example=r"$x=(2,1)^T$이고 $\theta=45^\circ$이면 $c_2=1/(\sqrt2/2)=\sqrt2$, $c_1=2-1=1$입니다. 두 항을 더하면 $(1,0)^T+(1,1)^T=(2,1)^T$입니다. 둘째 방향과의 내적에는 첫째 항의 기여 $1/\sqrt2$도 섞입니다. 그래서 내적 2.121은 실제 계수 1.414보다 약 0.707 큽니다.",
            lab_title="두 방향 사이의 각도를 좁히세요",
            lab=basis_lab,
            tasks=(
                "각도를 90도에서 45도로 바꾸세요. 두 내적과 실제 계수가 같은지 비교하세요.",
                "각도를 5도로 좁힌 뒤 둘째 표본에 0.1을 더하세요. 그다음 각도를 0도로 바꾸면 왜 해가 사라질까요?",
            ),
            check=quiz.Numeric(
                "l14_coordinates",
                r"열이 $(1,0)^T$와 $(1,1)^T$인 기저에서 $(5,2)^T$의 첫 계수는 얼마입니까?",
                3,
                0.001,
                "둘째 계수는 2입니다. 첫 좌표에서 이 기여를 빼면 5−2=3입니다.",
                hint="둘째 행부터 푸세요.",
            ),
        ),
        Topic(
            title="가장 가까운 한 방향 찾기",
            idea="하나의 방향에만 신호를 담아야 한다면 잔차가 그 방향과 직교할 때 제곱오차가 가장 작습니다.",
            theory=r"0이 아닌 벡터 $u$에 대해 $cu$로 $x$를 근사합니다. 제곱오차는 각 표본에서 차이를 제곱해 더한 값입니다. "
            r"잔차 $x-cu$에 $u$ 방향의 성분이 남아 있으면 계수를 더 조절해 오차를 줄일 수 있습니다. 이 원리를 **직교 투영**이라 합니다.",
            formula=r"c_*=\frac{u^Tx}{u^Tu},\qquad u^T(x-c_*u)=0",
            symbols={
                r"u^Tx": "대응하는 표본끼리 곱한 뒤 더한 내적",
                r"u^Tu": "방향 벡터의 길이 제곱",
                r"c_*": "제곱오차를 최소화하는 계수",
            },
            steps=(
                r"잔차를 $r=x-c_*u$라고 두고 $u^Tr=0$을 풀면 위 식의 계수가 나옵니다.",
                r"다른 계수 $c_*+d$의 잔차는 $r-du$입니다. 제곱하면 교차항 $-2d\,u^Tr$가 사라집니다.",
                r"남는 값은 $\|r\|^2+d^2\|u\|^2$입니다. $u$가 0이 아니므로 $d=0$일 때만 최소가 됩니다.",
            ),
            example=r"$x=[4,2,1,1]$, $u=[1,1,1,1]$이면 $c_*=8/4=2$입니다. 잔차는 $[2,0,-1,-1]$, 잔차의 합은 0, 제곱오차 합은 6입니다. 계수를 3으로 바꾸면 오차는 $6+4=10$입니다.",
            lab_title="잔차가 직교할 때 오차가 최소인지 확인하세요",
            lab=projection_lab,
            tasks=(
                "일정한 값 방향에서 계수 차이를 −1과 1로 바꿔 보세요. 잔차 내적의 부호와 제곱오차를 비교하세요.",
                "계수 차이를 0으로 놓고 세 방향을 비교하세요. 어떤 방향이 원래 신호를 가장 잘 근사합니까?",
            ),
            check=quiz.Numeric(
                "l14_projection",
                r"$x=[3,1]$, $u=[2,0]$입니다. $cu$로 근사할 때 제곱오차 합을 최소화하는 계수 $c$는 얼마입니까?",
                1.5,
                0.001,
                "내적 6을 방향의 길이 제곱 4로 나누면 1.5입니다.",
                hint="주어진 방향의 길이는 1이 아닙니다.",
                fmt="%.3f",
            ),
        ),
        Topic(
            title="같은 개수의 계수로 복원하기",
            idea="정규직교 기저에서는 버린 계수의 제곱합이 곧 복원 오차입니다. 주어진 개수만큼 가장 큰 절댓값을 남기면 그 기저에서 오차가 최소입니다.",
            theory=r"길이가 1이고 서로 수직인 열을 가진 정사각행렬 $Q$는 $Q^TQ=I$를 만족합니다. 표준 기저는 표본 자체를, 하르(Haar) 기저는 전체 평균과 여러 구간의 차이를 표현합니다. "
            r"예를 들어 길이 4의 하르 기저는 $[1,1,1,1]/2$, $[1,1,-1,-1]/2$, $[1,-1,0,0]/\sqrt2$, $[0,0,1,-1]/\sqrt2$입니다.",
            formula=r"c=Q^Tx,\quad \hat x=Q\hat c,\quad \|x-\hat x\|^2=\sum_{i\notin S}|c_i|^2",
            symbols={
                r"S": "남길 계수의 번호 집합",
                r"\hat c": "선택한 계수만 보존하고 나머지를 0으로 바꾼 벡터",
                r"\hat x": "남긴 계수로 복원한 신호",
            },
            steps=(
                r"$x=Qc$의 양변에 $Q^T$를 곱하면 각 열과의 내적이 곧 계수가 됩니다.",
                r"잔차 $Q(c-\hat c)$의 길이 제곱을 전개하면 가운데 $Q^TQ$가 단위행렬이 됩니다. 이를 이용하면 에너지 보존을 확인할 수 있습니다.",
                r"남긴 위치에서는 계수 차이가 0입니다. 버린 계수 중 더 큰 절댓값을 남긴 작은 것과 교환하면 오차가 줄어듭니다.",
            ),
            example=r"$x=[4,4,2,2]$를 위 하르 기저에 투영하면 $c=[6,2,0,0]$입니다. 첫 계수만 남기면 $[3,3,3,3]$으로 복원되어 오차가 $2^2=4$입니다. 두 개면 완전히 복원됩니다. 표준 기저에서 두 개만 남기면 오차가 $2^2+2^2=8$입니다.",
            lab_title="표본 여덟 개를 계수 두 개로 표현하세요",
            lab=compression_lab,
            tasks=(
                "두 평탄 구간에서 K를 1에서 2로 늘리세요. 사라진 오차가 어느 계수의 제곱인지 찾으세요.",
                "순간 충격을 선택하고 K를 1로 놓으세요. 같은 개수의 계수를 남겨도 유리한 기저가 바뀌는 이유를 설명하세요.",
            ),
            check=quiz.Numeric(
                "l14_energy",
                r"정규직교 기저의 계수가 $[5,-4,1,2]$입니다. 절댓값이 가장 큰 두 계수만 남길 때 제곱오차 합을 구하세요.",
                5,
                0.001,
                "버린 두 계수는 1과 2입니다. 제곱해서 더하면 5입니다.",
                hint="음수인 계수의 절댓값에도 주의하세요.",
            ),
        ),
    ),
    questions=(
        quiz.Choice(
            "l14_q1",
            "길이 3인 모든 실수 신호를 유일하게 표현하는 기저의 조건은 무엇입니까?",
            ("길이가 1인 세 벡터", "합이 0인 세 벡터", "선형 독립인 세 벡터", "서로 다른 두 벡터"),
            2,
            "3차원에서는 선형 독립인 세 벡터가 전 공간을 생성하고 계수도 유일합니다.",
            hint="세 방향 중 하나가 나머지 둘의 합이면 어떤 일이 생길까요?",
        ),
        quiz.Numeric(
            "l14_q2",
            r"$x=[2,-1,3]$, $u=[1,2,0]$입니다. 내적 $u^Tx$는 얼마입니까?",
            0,
            0.001,
            "2−2+0=0이므로 두 벡터는 직교합니다.",
            hint="같은 위치끼리 곱하세요.",
        ),
        quiz.Choice(
            "l14_q3",
            r"실수 정규직교 기저행렬이 $Q$일 때 분석 계수는 무엇입니까?",
            (r"$Q^Tx$", r"$Q+x$", r"$x^Tx$", r"$Q^TQx$"),
            0,
            r"$x=Qc$에서 왼쪽에 $Q^T$를 곱합니다.",
            hint="전치가 역행렬 역할을 합니다.",
        ),
        quiz.Numeric(
            "l14_q4",
            r"$x=[1,3,5]$를 한 가지 상수로 근사할 때 최소 제곱오차 합은 얼마입니까?",
            8,
            0.001,
            "최적 상수는 평균 3입니다. 잔차 −2, 0, 2의 제곱합은 8입니다.",
            hint="전부 1인 벡터에 투영하세요.",
        ),
        quiz.Numeric(
            "l14_q5",
            r"정규직교 기저에서 원 신호의 에너지는 50입니다. 계수 6과 −3만 그대로 남기면 제곱오차 합은 얼마입니까?",
            5,
            0.001,
            "남긴 에너지가 36+9=45이므로 50−45=5입니다.",
            level="상",
            hint="전체 에너지를 남긴 부분과 버린 부분으로 나누세요.",
        ),
        quiz.Choice(
            "l14_q6",
            "두 표본을 표현하려고 서로 독립이지만 수직이 아닌 길이 1의 두 열을 기저로 씁니다. 항상 옳은 설명은 무엇입니까?",
            (
                "두 내적이 곧 계수다",
                "계수의 제곱합이 항상 신호의 에너지다",
                "어떤 신호도 유일하게 나타낼 수 없다",
                "두 표본의 좌표를 연립방정식으로 구할 수 있다",
            ),
            3,
            "독립인 두 열을 모은 2×2 행렬은 역행렬이 존재합니다. 내적 공식과 에너지 보존은 일반적으로 성립하지 않습니다.",
            level="상",
            hint="독립성과 직교성을 구분하세요.",
        ),
    ),
    summary=(
        "기저가 정해지면 모든 신호의 좌표가 유일합니다. 두 방향이 거의 겹치면 측정 오차가 좌표에서 커질 수 있습니다.",
        "직교 투영에서는 잔차가 남긴 방향과 수직입니다. 이때 제곱오차가 최소입니다.",
        "정규직교 기저에서 계수를 지울 때 드는 오차는 버린 계수의 제곱합입니다. 유리한 기저는 신호마다 달라집니다.",
    ),
    references=(
        (
            "MIT OpenCourseWare · Linear Algebra, Lecture 17. Orthogonal matrices and Gram-Schmidt",
            "https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/resources/lecture-17-orthogonal-matrices-and-gram-schmidt/",
        ),
        (
            "MIT OpenCourseWare · Change of basis and image compression, Exercises 31",
            "https://ocw.mit.edu/courses/18-06sc-linear-algebra-fall-2011/59b81b79eaab5acab8135f0dbe502955_MIT18_06SCF11_Ses3.7sol.pdf",
        ),
    ),
)
