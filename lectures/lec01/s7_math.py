"""Lecture 1, section 7: the language of signal processing - mathematics."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from sp import dsp, quiz, theme, ui


# --------------------------------------------------------------------------
# Linear algebra: a two-sample signal is a vector in the plane
# --------------------------------------------------------------------------
@st.fragment
def _vector_demo() -> None:
    with ui.sim("표본 두 개를 화살표 하나로 그리기", "vector"):
        c1, c2 = st.columns([1, 1.5], vertical_alignment="center")
        with c1:
            a1, a2 = st.columns(2)
            x0 = a1.slider("x[0]", -4.0, 4.0, 3.0, 0.5, key="vec_x0", persist_state="session")
            x1 = a2.slider("x[1]", -4.0, 4.0, 1.0, 0.5, key="vec_x1", persist_state="session")
            y0 = a1.slider("y[0]", -4.0, 4.0, 2.0, 0.5, key="vec_y0", persist_state="session")
            y1 = a2.slider("y[1]", -6.0, 6.0, 3.0, 0.5, key="vec_y1", persist_state="session")
            x, y = np.array([x0, x1]), np.array([y0, y1])
            ip = dsp.inner(x, y)
            nx, ny = float(np.linalg.norm(x)), float(np.linalg.norm(y))
            cos_t = dsp.cos_angle(x, y)
            st.latex(rf"\langle \mathbf{{x}}, \mathbf{{y}}\rangle = ({x0:g})({y0:g}) + ({x1:g})({y1:g}) = {ip:g}")
            ui.metrics([("‖x‖", f"{nx:.2f}"), ("‖y‖", f"{ny:.2f}")])
            if nx and ny:
                ui.metrics([("cos θ", f"{cos_t:.3f}"), ("θ", f"{np.degrees(np.arccos(cos_t)):.1f}°")])
            else:
                st.caption("길이가 0인 벡터에는 방향이 없습니다. 내적은 0이고 두 벡터 사이의 각도는 정의되지 않습니다.")
        with c2:
            fig = theme.figure(height=400, xtitle="첫 번째 표본값", ytitle="두 번째 표본값", hover=False)
            if ny > 0:
                proj = (ip / ny**2) * y
                theme.line(fig, [0, proj[0]], [0, proj[1]], "x를 y 방향에 비춘 그림자", theme.AUX, width=5)
                fig.add_shape(
                    type="line",
                    x0=x0,
                    y0=x1,
                    x1=proj[0],
                    y1=proj[1],
                    line=dict(color=theme.REF, width=1.5, dash="4px,3px"),
                )
            for vec, color, name in ((x, theme.SIG, "x"), (y, theme.OUT, "y")):
                theme.line(fig, [0, vec[0]], [0, vec[1]], f"signal {name}", color, width=2.6)
                fig.add_annotation(
                    x=vec[0],
                    y=vec[1],
                    ax=0,
                    ay=0,
                    xref="x",
                    yref="y",
                    axref="x",
                    ayref="y",
                    showarrow=True,
                    arrowhead=2,
                    arrowsize=1.2,
                    arrowwidth=2.6,
                    arrowcolor=color,
                    text="",
                )
                fig.add_annotation(
                    x=vec[0], y=vec[1], text=f"<b>{name}</b>", showarrow=False, xshift=12, yshift=10, font=dict(size=14)
                )
            fig.update_xaxes(
                range=[-5.2, 5.2],
                zeroline=True,
                zerolinewidth=1,
                zerolinecolor=theme.alpha(theme.REF, 0.35),
                showgrid=True,
                dtick=1,
            )
            limit = max(4.6, abs(y1) + 0.8)
            fig.update_yaxes(range=[-limit, limit], scaleanchor="x", scaleratio=1, dtick=1)
            theme.show(fig, "vec_plot")
        st.caption(
            "굵은 선은 x를 y 방향으로 비춘 그림자입니다. 그림자 길이에 ‖y‖를 곱하면 내적의 절댓값이 됩니다. "
            "그림자가 y와 같은 방향이면 내적은 양수, 반대면 음수입니다. x와 y가 직각이면 내적은 0입니다."
        )
        st.markdown(
            "**노트 10쪽 · Orthogonal**　$x=(3,1)$, $y=(a,6)$에서 $3a+1\\times6=0$을 먼저 풀어 보세요. "
            "y[1]을 6으로 올린 뒤 y[0]에 구한 a를 넣고 각도를 확인하세요."
        )
    ui.try_it(
        [
            "$\\mathbf{y}$를 $\\mathbf{x}$와 같은 방향으로 맞춰 보세요 (예: x = (2, 1), y = (4, 2)). "
            "$\\cos\\theta = 1$이 됩니다.",
            "x = (3, 1), y = (−1, 3)으로 두세요. 두 화살표가 직각이고 inner product가 0입니다. "
            "이런 두 signal을 **orthogonal**하다고 합니다.",
        ],
        key="vector",
    )


@st.fragment
def _inner_demo() -> None:
    with ui.sim("두 정현파의 모양은 얼마나 비슷할까요?", "inner"):
        c1, c2, c3 = st.columns(3)
        k1 = c1.slider(
            "x의 주기 수 k₁", 1, 8, 3, key="ip_k1", persist_state="session", help="64 sample 동안 몇 번 진동하는가"
        )
        k2 = c2.slider("y의 주기 수 k₂", 1, 8, 3, key="ip_k2", persist_state="session")
        phase = c3.slider("y의 phase 이동 (도)", 0, 360, 0, 15, key="ip_phase", persist_state="session")
        N = 64
        n = np.arange(N)
        x = np.cos(2 * np.pi * k1 * n / N)
        y = np.cos(2 * np.pi * k2 * n / N - np.radians(phase))
        prod = x * y
        run = np.cumsum(prod)

        fig = theme.figure(
            height=520,
            rows=3,
            xtitle="Sample 번호 n",
            vertical_spacing=0.08,
            row_titles=["두 signal", "곱 x[n]·y[n]", "곱을 더해 간 값"],
        )
        theme.line(fig, n, x, "x[n]", theme.SIG, row=1)
        theme.line(fig, n, y, "y[n]", theme.OUT, row=1)
        theme.stems(fig, n, prod, "곱 x[n]·y[n]", theme.AUX, row=2, size=5)
        theme.line(fig, n, run, "곱을 더해 간 값", theme.REF, row=3, fmt=".2f")
        theme.dots(fig, [n[-1]], [run[-1]], "마지막 값 = inner product", theme.REF, row=3, size=11, fmt=".2f")
        theme.show(
            fig,
            "ip_plot",
            table=lambda: pd.DataFrame(
                {"n": n, "x[n]": x.round(4), "y[n]": y.round(4), "곱": prod.round(4), "누적 합": run.round(4)}
            ),
        )
        ip = dsp.inner(x, y)
        cos_t = dsp.cos_angle(x, y)
        ui.metrics(
            [
                ("Inner product ⟨x, y⟩", f"{ip:.2f}".replace("-0.00", "0.00").replace("-", "−")),
                ("‖x‖", f"{np.linalg.norm(x):.2f}"),
                ("‖y‖", f"{np.linalg.norm(y):.2f}"),
                (
                    "cos θ (닮은 정도)",
                    f"{cos_t:.3f}".replace("-0.000", "0.000").replace("-", "−"),
                    "+1이면 같은 모양, 0이면 무관, −1이면 정반대",
                ),
            ]
        )
    ui.try_it(
        [
            "$k_1 = k_2$, phase 0으로 두세요. 두 signal이 완전히 겹치고, 곱이 모두 0 이상이라 더할수록 쌓여서 "
            "inner product가 32가 됩니다.",
            "Phase만 **90도**로 바꿔 보세요. 곱에 양수와 음수가 똑같이 섞여 합이 0이 됩니다. **180도**면 −32입니다.",
            "$k_1$과 $k_2$를 **다르게** 해 보세요. Phase를 어떻게 바꿔도 합은 0입니다. Frequency가 다른 sinusoid는 "
            "서로 orthogonal합니다.",
        ],
        key="inner",
    )
    ui.later(
        "마지막 실험이 frequency 분석의 출발점입니다. 어떤 signal과 '주기 수 k인 sinusoid'의 inner product를 "
        "구하면, 그 signal 안에 들어 있는 다른 frequency 성분은 모두 0이 되어 사라지고 k 성분의 크기만 남습니다. "
        "Doppler 속도를 찾을 때 한 일이 바로 이것입니다. Sinusoid는 5강에서, <b>Fourier transform</b>은 8강에서 배웁니다."
    )


# --------------------------------------------------------------------------
# Calculus: accumulate and differentiate
# --------------------------------------------------------------------------
_DRIVES = {
    "가속한 뒤 일정하게": [(0, 10, 2.0)],
    "가속, 정속, 제동": [(0, 8, 2.5), (20, 28, -2.5)],
    "가다 서다": [(0, 5, 2.0), (5, 10, -2.0), (15, 20, 2.0), (20, 25, -2.0)],
}


def _accel(t, pattern) -> np.ndarray:
    a = np.zeros_like(t, dtype=float)
    for t0, t1, value in pattern:
        a[(t >= t0) & (t < t1)] = value
    return a


def _exact_motion(t, pattern):
    """Integrate each constant-acceleration interval, including the coast after it."""
    velocity = np.zeros_like(t, dtype=float)
    distance = np.zeros_like(t, dtype=float)
    for start, end, acceleration in pattern:
        elapsed = np.clip(t - start, 0, end - start)
        dv = acceleration * elapsed
        velocity += dv
        distance += dv * (elapsed / 2 + np.maximum(t - end, 0))
    return velocity, distance


@st.fragment
def _car_demo() -> None:
    with ui.sim("가속 페달에서 속도와 거리까지: 더해서 쌓기", "car"):
        c1, c2 = st.columns([2, 1])
        name = c1.segmented_control(
            "운전 방식",
            list(_DRIVES),
            default="가속, 정속, 제동",
            key="car_drive",
            required=True,
            persist_state="session",
        )
        dt = c2.select_slider(
            "계산 간격 Δt (s)", [0.1, 0.5, 1.0, 2.0, 5.0], value=2.0, key="car_dt", persist_state="session"
        )
        T = 30.0
        tf = np.arange(0.0, T + 1e-9, 0.01)
        af = _accel(tf, _DRIVES[name])
        vf, xf = _exact_motion(tf, _DRIVES[name])

        ts = np.arange(0.0, T + 1e-9, dt)
        a_s = _accel(ts, _DRIVES[name])
        v_s = np.concatenate(([0.0], dsp.running_sum(a_s[:-1], dt)))
        x_s = np.concatenate(([0.0], dsp.running_sum(v_s[:-1], dt)))

        fig = theme.figure(
            height=540,
            rows=3,
            xtitle="시간 t (s)",
            vertical_spacing=0.08,
            row_titles=["가속도 (m/s²)", "속도 (m/s)", "이동 거리 (m)"],
        )
        theme.line(fig, tf, af, "정확한 값", theme.SIG, row=1, shape="hv", fmt=".2f")
        theme.dots(fig, ts, a_s, f"Δt = {dt:g} s마다 읽은 값과 누적 합", theme.OUT, row=1, size=6, fmt=".2f")
        theme.line(fig, tf, vf, "정확한 값", theme.SIG, row=2, showlegend=False, fmt=".2f")
        theme.line(fig, ts, v_s, "누적 합", theme.OUT, row=2, shape="hv", width=1.8, showlegend=False, fmt=".2f")
        theme.line(fig, tf, xf, "정확한 값", theme.SIG, row=3, showlegend=False, fmt=".1f")
        theme.line(fig, ts, x_s, "누적 합", theme.OUT, row=3, shape="hv", width=1.8, showlegend=False, fmt=".1f")
        theme.show(
            fig,
            "car_plot",
            table=lambda: pd.DataFrame(
                {"t (s)": ts, "가속도": a_s, "속도 (누적 합)": v_s.round(3), "거리 (누적 합)": x_s.round(2)}
            ),
        )
        _, exact_at_ts = _exact_motion(ts, _DRIVES[name])
        ui.metrics(
            [
                ("정확한 이동 거리", f"{xf[-1]:.1f} m"),
                ("누적 합으로 구한 거리", f"{x_s[-1]:.1f} m"),
                (
                    "도중의 최대 오차",
                    f"{np.max(np.abs(x_s - exact_at_ts)):.1f} m",
                    "거리의 누적 합이 정확한 값에서 가장 크게 벗어난 정도. Δt를 줄이면 0에 가까워집니다",
                ),
                ("최고 속도", f"{vf.max() * 3.6:.0f} km/h"),
            ]
        )
        st.caption(
            "거리 지표는 30초 동안의 주행을 기준으로 하며, 최대 오차는 표의 측정 시각에서 비교합니다. "
            "가속 페달을 밟은 깊이가 그대로 가속도가 된다고 가정했습니다."
        )
        st.markdown(
            "**노트 11쪽 · 첫 8초만 계산하기**　‘가속, 정속, 제동’에서 Δt = 2 s를 선택하세요. "
            "처음에는 $v[0]=d[0]=0$이고 첫 8초 동안 $a=2.5$ m/s²입니다. "
            "각 구간의 **시작** 속도를 사용해 6초와 8초의 두 값을 계산한 다음 표로 확인하세요."
        )
        st.latex(r"\begin{aligned}v[n+1]&=v[n]+a[n]\,\Delta t\\d[n+1]&=d[n]+v[n]\,\Delta t\end{aligned}")
    ui.try_it(
        [
            "Δt = **5 s**로 두세요. 누적 합이 계단 모양으로 정확한 값에서 꽤 벗어납니다.",
            "Δt를 **0.1 s**까지 줄여 보세요. 계단이 정확한 곡선과 겹칩니다. 적분은 '아주 잘게 나눠 더한 것'입니다.",
            "속도 그래프의 **기울기**가 가속도와 같은지 확인하세요. 거꾸로 가면 미분, 즉 이웃한 값의 차이입니다.",
        ],
        key="car",
    )


# --------------------------------------------------------------------------
# Probability and statistics: how sure are we?
# --------------------------------------------------------------------------
@st.fragment
def _stats_demo() -> None:
    with ui.sim("같은 측정을 여러 번 해서 평균 내면", "stats"):
        c1, c2 = st.columns(2)
        sigma = c1.slider("측정 한 번의 오차 σ (m/s)", 2.0, 20.0, 10.0, 1.0, key="st_sigma", persist_state="session")
        N = c2.select_slider(
            "평균 내는 측정 횟수 N", [1, 4, 8, 16, 32, 64, 256], value=16, key="st_n", persist_state="session"
        )
        truth = 120.0
        rng = np.random.default_rng(8)
        trials = 4000
        est = truth + sigma * rng.standard_normal((trials, N)).mean(axis=1)
        half = 1.96 * sigma / np.sqrt(N)
        span = max(3.2 * sigma, 6.0)
        edges = np.linspace(truth - span, truth + span, 81)
        centers = 0.5 * (edges[:-1] + edges[1:])
        hist, _ = np.histogram(est, bins=edges, density=True)
        fig = theme.figure(height=330, xtitle="추정한 속도 (m/s)", ytitle="확률 밀도", legend=False)
        theme.band(fig, truth - half, truth + half, color=theme.OUT, opacity=0.14)
        theme.line(fig, centers, hist, "추정값의 분포", theme.OUT, shape="hvh", fill="tozeroy", fmt=".3f")
        theme.ref_vline(fig, truth, "실제 값 120 m/s")
        theme.show(fig, "st_hist")
        inside = float(np.mean(np.abs(est - truth) <= half))
        ui.metrics(
            [
                ("추정값의 표준편차 (실험)", f"{est.std():.2f} m/s"),
                ("식이 말하는 값 σ/√N", f"{sigma / np.sqrt(N):.2f} m/s"),
                ("95% 구간", f"± {half:.2f} m/s", "실제 값 ± 1.96·σ/√N. 그림에서 색칠한 범위"),
                ("그 구간 안에 든 비율 (실험)", f"{100 * inside:.1f}%"),
            ]
        )
        st.caption(
            "독립인 Gaussian Noise를 더해 속도 120 m/s를 N번 측정하고 평균을 내는 실험을 4,000번 반복했습니다. "
            "색칠한 구간의 중심은 실제 속도입니다."
        )
        st.markdown(
            "**노트 11쪽 · Mean의 95% 범위**　σ = 10 m/s, N = 16으로 맞추고 "
            "$120\\pm1.96\\,\\sigma/\\sqrt{N}$의 양 끝을 계산하세요. "
            "그다음 σ는 고정하고 N만 바꿔 이론상 SD가 처음의 절반이 되는 설정을 찾으세요."
        )
    ui.try_it(
        [
            "N을 **1 → 4 → 16**으로 올려 보세요. 4배가 될 때마다 분포의 폭이 절반이 됩니다.",
            "이 식이 어디서 본 것과 같은지 떠올려 보세요. Moving average에서 noise의 분산이 $\\sigma^2/M$이 된 "
            "것과 같은 식입니다.",
        ],
        key="stats",
    )


Q_INNER = quiz.Numeric(
    qid="l1_math_inner",
    prompt="$\\mathbf{x} = (1,\\ 2,\\ 2)$, $\\mathbf{y} = (2,\\ 1,\\ 2)$일 때 inner product "
    "$\\langle \\mathbf{x}, \\mathbf{y} \\rangle$는 얼마입니까?",
    answer=8.0,
    tol=0.01,
    step=1.0,
    fmt="%.1f",
    explain="같은 자리끼리 곱해서 더합니다. $1 \\times 2 + 2 \\times 1 + 2 \\times 2 = 8$.",
    hint="같은 자리의 값끼리 곱한 뒤 모두 더합니다.",
)
Q_ORTHO = quiz.Choice(
    qid="l1_math_ortho",
    prompt="$N = 64$이고 $x[n] = \\cos(2\\pi \\cdot 3n/64)$, $y[n] = \\cos(2\\pi \\cdot 5n/64)$입니다 "
    "($n = 0, \\dots, 63$). $\\langle \\mathbf{x}, \\mathbf{y} \\rangle$는 얼마입니까?",
    options=("64", "32", "0", "−32"),
    answer=2,
    explain="64 sample 안에서 진동하는 횟수가 다른(3번과 5번) 두 sinusoid는 orthogonal합니다. 곱에 양수와 "
    "음수가 똑같이 섞여 합이 0이 됩니다. 탐색기에서 $k_1 = 3$, $k_2 = 5$로 확인할 수 있습니다. "
    "참고로 $\\langle \\mathbf{x}, \\mathbf{x} \\rangle = 32$입니다.",
    hint="Inner product 탐색기의 세 번째 실험을 떠올려 보세요.",
    level="상",
)


def _examples() -> None:
    with ui.example("예제 1. Inner product, 길이, 각도", expanded=True):
        x, y = np.array([1.0, 2.0, 2.0]), np.array([2.0, 1.0, 2.0])
        ip, nx, ny = dsp.inner(x, y), np.linalg.norm(x), np.linalg.norm(y)
        cos_t = ip / (nx * ny)
        st.markdown(
            "$\\mathbf{x} = (1, 2, 2)$, $\\mathbf{y} = (2, 1, 2)$에 대해 inner product, 두 signal의 길이, "
            "사이의 각도를 구하세요."
        )
        st.latex(
            rf"\langle\mathbf{{x}},\mathbf{{y}}\rangle = 1\cdot2 + 2\cdot1 + 2\cdot2 = {ip:g}, \qquad "
            rf"\|\mathbf{{x}}\| = \sqrt{{1^2 + 2^2 + 2^2}} = {nx:g}, \qquad \|\mathbf{{y}}\| = \sqrt{{2^2 + 1^2 + 2^2}} = {ny:g}"
        )
        st.latex(
            rf"\cos\theta = \frac{{\langle\mathbf{{x}},\mathbf{{y}}\rangle}}{{\|\mathbf{{x}}\|\,\|\mathbf{{y}}\|}}"
            rf" = \frac{{{ip:g}}}{{{nx:g}\cdot{ny:g}}} = {cos_t:.3f} \quad\Longrightarrow\quad "
            rf"\theta = {np.degrees(np.arccos(cos_t)):.1f}^\circ"
        )
        st.markdown("$\\cos\\theta$가 1에 가까우므로 두 signal은 모양이 많이 닮았습니다.")
    with ui.example("예제 2. Orthogonal한 두 signal"):
        st.markdown(
            "$\\mathbf{x} = (1, 2, 3)$과 $\\mathbf{y} = (3, 0, -1)$의 inner product는 "
            f"$1\\cdot3 + 2\\cdot0 + 3\\cdot(-1) = {dsp.inner([1, 2, 3], [3, 0, -1]):g}$입니다. 0이므로 두 signal은 "
            "orthogonal합니다. 한쪽을 template으로 삼아 다른 쪽을 찾으면 '전혀 닮지 않았다'는 답이 나옵니다."
        )
    with ui.example("예제 3. 원하는 정밀도에 필요한 측정 횟수"):
        st.markdown(
            "속도 측정 한 번의 오차가 표준편차 $\\sigma = 6$ m/s입니다. 평균값의 표준편차를 1 m/s로 줄이려면 "
            "독립인 측정을 몇 번 평균 내야 할까요?"
        )
        st.latex(r"\frac{\sigma}{\sqrt{N}} = 1 \quad\Longrightarrow\quad \sqrt{N} = 6 \quad\Longrightarrow\quad N = 36")
        st.markdown(
            f"36번입니다. 이때 95% 구간은 $\\pm 1.96 \\times 1 = \\pm 1.96$ m/s입니다. 정밀도를 2배 더 높여 "
            f"0.5 m/s로 만들려면 $N = {int((6 / 0.5) ** 2)}$번, 즉 **4배**가 필요합니다. 정밀도는 측정 횟수의 "
            "제곱근에 비례해서만 좋아집니다."
        )


def render() -> None:
    ui.key_idea(
        "레이더에서 비슷한 파형을 찾고, 가속도에서 이동 거리를 구하고, 평균을 내서 오차를 줄였습니다. "
        "각각의 계산을 설명하는 도구가 **내적**, **적분**, **확률과 통계**입니다.",
        key="math",
    )
    ui.heading("세 가지 수학과 그 쓰임", "개념")
    st.markdown(
        "| 분야 | 어떤 질문에 답할까요? | 앞에서 본 예 |\n|---|---|---|\n"
        "| 선형대수 | 두 신호의 모양이 얼마나 비슷할까? | 레이더의 반사파 찾기, 최소제곱법 |\n"
        "| 미적분 | 얼마나 빨리 변하고, 얼마나 쌓일까? | 1차 차분, 속도와 거리 |\n"
        "| 확률과 통계 | 여러 번 재서 평균을 내면 얼마나 정확해질까? | 잡음 분산 $\\sigma^2/M$, 신호 대 잡음비 |"
    )
    ui.heading("선형대수 · 두 신호를 비교하는 내적", "수식")
    st.markdown(
        "표본이 $N$개인 신호를 숫자 $N$개로 나란히 적으면 $N$차원 **벡터**(vector)가 됩니다. "
        "두 벡터에서 같은 자리의 값끼리 곱해 모두 더한 값이 **내적**(inner product)입니다. "
        "예를 들어 $(1, 2)$와 $(3, 4)$의 내적은 $1 \\times 3 + 2 \\times 4 = 11$입니다."
    )
    ui.formula(
        r"\langle \mathbf{x}, \mathbf{y} \rangle = \sum_{n=0}^{N-1} x[n]\,y[n] = \|\mathbf{x}\|\,\|\mathbf{y}\|\cos\theta,"
        r"\qquad \|\mathbf{x}\|^{2} = \langle \mathbf{x}, \mathbf{x} \rangle = \sum_{n=0}^{N-1} x[n]^{2}",
        key="inner",
        symbols={
            r"\mathbf{x}": "signal $x[0], \\dots, x[N-1]$을 한 덩어리(vector)로 본 것",
            r"\|\mathbf{x}\|": "vector의 길이. 제곱하면 signal의 energy",
            r"\theta": "두 vector 사이의 각도. $\\cos\\theta$가 '모양이 닮은 정도'",
        },
    )
    st.markdown(
        "가운데 등식이 핵심입니다. 길이가 정해져 있을 때 inner product는 $\\cos\\theta$에 비례하므로, "
        "**두 signal의 모양이 닮았을수록 큽니다.** Sample이 두 개일 때는 이것을 그림으로 볼 수 있습니다."
    )
    _vector_demo()
    st.markdown(
        "**노트 10쪽 · Matched Filter**　$p=[1,2,-1]$을 $r=[0,1,2,-1,0]$ 위에서 한 칸씩 옮겨 보세요. "
        "Lag 0, 1, 2에서 r의 연속된 세 값을 p와 같은 자리끼리 곱해 더합니다. 가장 큰 Score가 나온 Lag를 골라 "
        "$\\tau=\\ell/f_s$에 넣으세요. 여기서 $f_s=2$ MHz입니다."
    )
    st.markdown(
        "Sample이 64개가 되어도 식은 똑같습니다. 화살표를 그릴 수 없을 뿐입니다. 이번에는 두 sinusoid를 "
        "곱해서 더하는 과정을 그대로 따라가 봅니다."
    )
    _inner_demo()
    st.markdown(
        "**이미 세 번 썼습니다.** 지금까지의 처리 방법을 inner product로 다시 읽으면 다음과 같습니다.\n\n"
        "| 처리 | 무엇과 무엇의 inner product인가 |\n|---|---|\n"
        "| Moving average $y[n]$ | 창 안의 sample들과, 모든 성분이 $1/M$인 vector |\n"
        "| Radar의 $c[\\ell]$ | 수신 signal의 $\\ell$번째 구간과 송신 pulse |\n"
        "| Doppler 속도 찾기 | 수신 signal과 후보 frequency의 cos, sin tone |\n"
        "| Blur | 한 pixel 주변의 이웃들과 PSF |\n\n"
        "곱하고 더하는 일을 끝없이 반복하는 셈입니다. 그래서 signal processing 전용 chip은 '곱해서 더하기'를 "
        "빠르게 하도록 설계됩니다."
    )

    ui.heading("미적분 · 변화율과 누적", "수식")
    st.markdown(
        "Continuous-time signal에서 '얼마나 빨리 변하는가'는 미분이고 '지금까지 얼마나 쌓였는가'는 적분입니다. "
        "Discrete-time에서는 각각 **이웃한 값의 차이**와 **더해 나가기**가 됩니다. System 맛보기에서 본 "
        "first difference가 미분의 discrete-time 판입니다."
    )
    ui.formula(
        r"v(t) = \int_{0}^{t} a(\tau)\,d\tau \;\approx\; \sum_{k=0}^{n-1} a[k]\,\Delta t"
        r"\qquad\qquad a(t) = \frac{dv}{dt} \;\approx\; \frac{v[n] - v[n-1]}{\Delta t}",
        key="calculus",
        symbols={
            "a(t)": "가속도. $a[k] = a(k\\Delta t)$는 그것을 $\\Delta t$마다 읽은 값",
            "v(t)": "속도. 가속도를 쌓은 것",
            r"\Delta t": "계산 간격. 작을수록 합이 적분에 가까워진다",
        },
    )
    _car_demo()

    ui.heading("확률과 통계 · 측정값의 불확실성", "수식")
    st.markdown(
        "Noise는 다음 값이 무엇일지 알 수 없습니다. 하지만 '평균이 0이고 표준편차가 $\\sigma$'처럼 **통계적 "
        "성질**은 말할 수 있고, 이것이 noise의 model입니다. Radar의 Doppler shift처럼 우리가 찾으려는 값도 "
        "처음에는 모르는 값입니다. Probability는 이런 불확실성을 식으로 다루는 방법이고, statistics는 계산한 "
        "결과를 얼마나 믿어도 되는지 말해 줍니다."
    )
    ui.formula(
        r"\bar{x} = \frac{1}{N}\sum_{i=1}^{N} x_i, \qquad \operatorname{std}(\bar{x}) = \frac{\sigma}{\sqrt{N}},"
        r"\qquad \text{95\% 범위: } \mu \pm 1.96\,\frac{\sigma}{\sqrt{N}}",
        key="stats",
        symbols={
            "x_i": "$i$번째 측정값. 실제 값에 표준편차 $\\sigma$인 독립 noise가 더해진 것",
            r"\bar{x}": "$N$번 측정의 평균. 이것을 추정값으로 쓴다",
            r"\mu": "실제 속도. 아래 실험에서는 120 m/s",
            r"\sigma/\sqrt{N}": "추정값이 흔들리는 정도",
        },
    )
    _stats_demo()

    ui.heading("예제", "예제")
    _examples()

    ui.heading("확인 문제", "확인")
    quiz.ask(Q_INNER)
    quiz.ask(Q_ORTHO)
