"""Lecture 1, section 5: problem 3 - extracting information."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lectures.lec01 import common as cm
from sp import diagram as dg
from sp import dsp, quiz, signals, theme, ui

US = 1e6  # seconds -> microseconds


def _radar_diagram() -> None:
    b = dg.box(10, 44, 120, 64, "Radar", "송신과 수신")
    b += dg.box(610, 44, 140, 64, "항공기", "속도 v로 접근")
    b += dg.arrow(134, 60, 606, 60, "① 송신 pulse가 빛의 속도 c로 나간다", label_dy=-10)
    b += dg.arrow(606, 92, 134, 92, "② 반사된 echo가 τ초 뒤에 돌아온다", label_dy=22)
    b += '<line x1="130" y1="150" x2="610" y2="150" class="ln ln-dash"/>'
    b += '<line x1="130" y1="142" x2="130" y2="158" class="ln"/><line x1="610" y1="142" x2="610" y2="158" class="ln"/>'
    b += dg.text(370, 144, "거리 R", "t-strong")
    dg.render(
        b, 760, 168, "radar가 보낸 pulse가 거리 R만큼 떨어진 항공기에 반사되어 tau초 뒤에 돌아오는 그림", max_width=800
    )


# --------------------------------------------------------------------------
# Range from delay
# --------------------------------------------------------------------------
@st.fragment
def _range_sim() -> None:
    seed = st.session_state.setdefault("rd_seed", 0)
    with ui.sim("Time delay에서 거리 알아내기", "range"):
        c1, c2, c3 = st.columns([1.3, 1.3, 1], vertical_alignment="bottom")
        r_km = c1.slider(
            "항공기까지의 실제 거리 R (km)", 5.0, 100.0, 60.0, 0.5, key="rd_range", persist_state="session"
        )
        sigma = c2.slider("Noise 크기 σ (echo의 진폭 = 1)", 0.0, 2.5, 1.0, 0.1, key="rd_sigma", persist_state="session")
        with c3:
            if st.button("새 noise 뽑기", key="rd_new", icon=":material/casino:"):
                st.session_state["rd_seed"] = seed = seed + 1
            reveal = st.toggle("Noise 없는 echo 표시", value=False, key="rd_reveal", persist_state="session")

        case = cm.radar_case(r_km * 1000.0, sigma, seed)
        t_us = case["t"] * US
        lag_us = case["lag"] * US
        p = case["p"]

        fig = theme.figure(
            height=470,
            rows=2,
            xtitle="시간 (µs)",
            vertical_spacing=0.1,
            row_titles=["Signal 값", "송신 pulse와 닮은 정도"],
        )
        theme.line(fig, t_us, case["r"], "수신 r[n]", theme.RAW, width=1, row=1, fmt=".2f")
        theme.line(fig, np.arange(p.size) / cm.RADAR_FS * US, p, "송신 pulse p[n]", theme.SIG, row=1, fmt=".2f")
        if reveal:
            theme.line(fig, t_us, case["echo"], "Noise 없는 echo", theme.AUX, row=1, fmt=".2f", width=1.6)
        km = dsp.range_from_delay(case["lag"]) / 1000.0
        fig.add_trace(
            go.Scatter(
                x=lag_us,
                y=case["c"],
                name="닮은 정도 c[ℓ]",
                mode="lines",
                line=dict(color=theme.OUT, width=2),
                customdata=km,
                hovertemplate="%{y:.1f} (거리 %{customdata:.1f} km에 해당)",
            ),
            row=2,
            col=1,
        )
        theme.ref_vline(fig, case["tau_hat"] * US, f"최대: τ̂ = {case['tau_hat'] * US:.1f} µs", row=2)
        theme.show(fig, "rd_plot")

        err = case["range_hat"] - r_km * 1000.0
        ui.metrics(
            [
                ("실제 거리", f"{r_km:.1f} km"),
                ("추정한 지연 τ̂", f"{case['tau_hat'] * US:.1f} µs", "닮은 정도가 최대인 위치"),
                ("추정한 거리 R̂ = c·τ̂ / 2", f"{case['range_hat'] / 1000:.2f} km"),
                ("오차", f"{err:+,.0f} m".replace("-", "−")),
            ]
        )
        st.caption(
            "위쪽: 0초에 내보낸 송신 pulse와 그 뒤 800 µs 동안 받은 signal입니다. 아래쪽: 받은 signal의 각 위치에 "
            "송신 pulse 모양을 겹쳐 놓고 계산한 inner product입니다. 값이 가장 큰 위치가 echo가 도착한 시간입니다."
        )
        ui.data_note(
            "합성 데이터: 길이 100 µs의 chirp pulse(진폭 1)를 보내고, 지연된 복사본에 white noise를 더했습니다. "
            "Sampling rate 2 MHz, c = 3 × 10⁸ m/s."
        )
    ui.try_it(
        [
            "Noise를 **0**으로 내리고 거리 slider를 움직여 보세요. Echo가 좌우로 움직이고 추정 거리가 정확히 따라옵니다.",
            "Noise를 다시 **1.0**으로 올리세요. 위쪽 그림에서는 echo가 어디 있는지 눈으로 찾을 수 없습니다. "
            "그런데 아래쪽에는 봉우리가 분명히 솟아 있습니다. 'Noise 없는 echo 표시'로 정답을 확인하세요.",
            "Noise를 **2.0 이상**으로 올리고 '새 noise 뽑기'를 여러 번 누르세요. 가끔 엉뚱한 봉우리가 더 커져 "
            "거리가 크게 틀립니다. 어떤 방법에도 한계가 있습니다.",
        ],
        key="range",
    )


# --------------------------------------------------------------------------
# Sliding inner product (client-side animation)
# --------------------------------------------------------------------------
def _slide_figure() -> go.Figure:
    rng = np.random.default_rng(4)
    N, P, true_lag = 110, 24, 58
    m = np.arange(P)
    p = np.sin(2 * np.pi * (0.06 * m + 0.004 * m**2)) * np.hanning(P)
    r = 0.35 * rng.standard_normal(N)
    r[true_lag : true_lag + P] += p
    n = np.arange(N)
    lags = np.arange(0, N - P + 1)
    c = np.array([np.dot(r[l : l + P], p) for l in lags])
    shown = lags[::2]

    fig = theme.figure(
        height=470,
        rows=2,
        xtitle="Sample 번호 n (아래쪽 그림에서는 겹친 위치 ℓ)",
        vertical_spacing=0.1,
        row_titles=["Signal 값", "Inner product c[ℓ]"],
        hover=False,
    )
    theme.line(fig, n, r, "수신 r[n]", theme.RAW, width=1.4, row=1)
    fig.add_trace(
        go.Scatter(x=m, y=p, mode="lines", name="겹쳐 놓은 pulse p[n − ℓ]", line=dict(color=theme.SIG, width=2.4)),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=lags[:1],
            y=c[:1],
            mode="lines+markers",
            name="지금까지 계산한 c[ℓ]",
            line=dict(color=theme.OUT, width=2),
            marker=dict(color=theme.OUT, size=6, line=dict(color=theme.SURFACE, width=1)),
        ),
        row=2,
        col=1,
    )

    def note(l: int) -> dict:
        return dict(
            annotations=[
                dict(
                    xref="paper",
                    yref="paper",
                    x=0.5,
                    y=1.0,
                    yanchor="bottom",
                    showarrow=False,
                    font=dict(size=13),
                    text=f"ℓ = {l}: r[{l}]부터 {P}개와 pulse를 곱해서 더한 값 c[{l}] = {c[l]:.2f}",
                )
            ]
        )

    fig.frames = [
        go.Frame(
            name=str(int(l)),
            traces=[1, 2],
            layout=note(int(l)),
            data=[go.Scatter(x=m + l, y=p), go.Scatter(x=lags[: l + 1], y=c[: l + 1])],
        )
        for l in shown
    ]
    step = dict(frame=dict(duration=0, redraw=True), mode="immediate", transition=dict(duration=0))
    play = dict(frame=dict(duration=140, redraw=True), fromcurrent=True, transition=dict(duration=0))
    fig.update_layout(
        **note(0),
        margin=dict(l=8, r=12, t=64, b=8),
        legend=dict(y=1.08),
        updatemenus=[
            dict(
                type="buttons",
                direction="left",
                x=0.0,
                y=-0.17,
                xanchor="left",
                yanchor="top",
                showactive=False,
                bgcolor=theme.SURFACE,
                bordercolor=theme.alpha(theme.REF, 0.5),
                font=dict(color=theme.SIG, size=13),
                pad=dict(t=6, r=8),
                buttons=[
                    dict(label="▶ 재생", method="animate", args=[None, play]),
                    dict(label="❚❚ 멈춤", method="animate", args=[[None], step]),
                ],
            )
        ],
        sliders=[
            dict(
                active=0,
                x=0.2,
                len=0.8,
                y=-0.17,
                yanchor="top",
                pad=dict(t=6, b=4),
                currentvalue=dict(prefix="겹친 위치 ℓ = ", font=dict(size=13)),
                bgcolor=theme.alpha(theme.REF, 0.18),
                activebgcolor=theme.alpha(theme.SIG, 0.6),
                bordercolor=theme.alpha(theme.REF, 0.3),
                tickcolor=theme.alpha(theme.REF, 0.5),
                ticklen=4,
                steps=[dict(label=str(int(l)), method="animate", args=[[str(int(l))], step]) for l in shown],
            )
        ],
    )
    fig.update_xaxes(range=[-2, N + 1])
    fig.update_yaxes(range=[float(r.min()) - 0.3, float(r.max()) + 0.3], row=1, col=1)
    fig.update_yaxes(range=[float(c.min()) - 0.6, float(c.max()) + 0.8], row=2, col=1)
    return fig


# --------------------------------------------------------------------------
# Velocity from Doppler shift
# --------------------------------------------------------------------------
@st.fragment
def _doppler_picture() -> None:
    c1, c2 = st.columns([1, 2.6], vertical_alignment="center")
    ratio = c1.slider(
        "표적 속도 (과장한 값, 2v/c)",
        -0.30,
        0.30,
        0.15,
        0.05,
        key="dp_pic",
        persist_state="session",
        help="실제 항공기에서는 2v/c가 100만 분의 1 정도라 그림으로 볼 수 없어서 크게 과장했습니다.",
    )
    t = np.linspace(0, 10, 1200)
    sent = np.sin(2 * np.pi * t)
    back = np.sin(2 * np.pi * (1 + ratio) * t)
    with c2:
        fig = theme.figure(
            height=290,
            rows=2,
            legend=False,
            xtitle="시간 (송신파의 주기를 1로 둠)",
            row_titles=["송신", "수신"],
            hover=False,
            vertical_spacing=0.14,
        )
        theme.line(fig, t, sent, "송신한 파", theme.SIG, row=1)
        theme.line(fig, t, back, "수신한 파", theme.OUT, row=2)
        fig.update_yaxes(showticklabels=False, range=[-1.25, 1.25])
        theme.show(fig, "dp_picture")
    word = "다가오는" if ratio > 0 else ("멀어지는" if ratio < 0 else "멈춰 있는")
    change = (
        "많아집니다 (frequency 상승)" if ratio > 0 else ("적어집니다 (frequency 하강)" if ratio < 0 else "그대로입니다")
    )
    c1.markdown(f"**{word} 표적.** 같은 시간에 수신파의 마루가 {10 * (1 + ratio):.1f}개로, 송신파의 10개보다 {change}.")


@st.fragment
def _velocity_sim() -> None:
    seed = st.session_state.setdefault("dp_seed", 0)
    with ui.sim("Doppler shift에서 속도 알아내기", "velocity"):
        c1, c2, c3, c4 = st.columns([1.3, 1.1, 1, 0.9], vertical_alignment="bottom")
        v = c1.slider("실제 속도 v (m/s, +는 접근)", -300, 300, 120, 5, key="dp_v", persist_state="session")
        sigma = c2.slider("Noise 크기 σ (진폭 = 1)", 0.0, 3.0, 1.0, 0.1, key="dp_sigma", persist_state="session")
        dur_ms = c3.select_slider("관측 시간 T (ms)", [1, 2, 4, 8], value=2, key="dp_T", persist_state="session")
        with c4:
            if st.button("새 noise 뽑기", key="dp_new", icon=":material/casino:"):
                st.session_state["dp_seed"] = seed = seed + 1

        case = cm.doppler_case(float(v), sigma, seed, dur_ms / 1000.0)
        n_show = 80  # 0.4 ms
        t_ms = case["n"][:n_show] / cm.DOPPLER_FS * 1000
        fine = np.linspace(0, t_ms[-1], 800)
        fig = theme.figure(height=260, xtitle="시간 (ms), 처음 0.4 ms만 표시", ytitle="Signal 값")
        theme.line(fig, t_ms, case["r"][:n_show], "수신 r[n]", theme.RAW, width=1.2, fmt=".2f")
        theme.line(
            fig,
            fine,
            np.cos(2 * np.pi * cm.DOPPLER_IF * fine / 1000),
            "기준 tone (shift 없음)",
            theme.SIG,
            width=1.6,
            hover=False,
        )
        theme.show(fig, "dp_time")

        fig2 = theme.figure(height=320, xtitle="후보 속도 (m/s)", ytitle="후보 tone과 닮은 정도")
        theme.line(fig2, case["v"], case["score"], "닮은 정도", theme.OUT, fmt=".3f")
        theme.ref_vline(fig2, case["v_hat"], f"최대: v̂ = {case['v_hat']:.1f} m/s")
        fig2.update_yaxes(rangemode="tozero")
        theme.show(
            fig2,
            "dp_score",
            table=lambda: pd.DataFrame({"후보 속도 (m/s)": case["v"], "닮은 정도": case["score"].round(4)}),
        )

        err = case["v_hat"] - v
        ui.metrics(
            [
                ("실제 속도", f"{v:+d} m/s".replace("-", "−")),
                ("실제 Doppler shift", f"{case['fd'] / 1000:+.2f} kHz".replace("-", "−"), "f_d = 2·v·f_c / c"),
                ("추정한 속도 v̂", f"{case['v_hat']:+.1f} m/s".replace("-", "−")),
                ("오차", f"{err:+.1f} m/s".replace("-", "−")),
                ("봉우리의 폭 (분해능)", f"약 {case['resolution']:.1f} m/s", "λ / (2T). 관측 시간이 길수록 좁아집니다"),
            ]
        )
        st.caption(
            "아래쪽: 속도 후보마다 '그 속도라면 받았을 tone'을 만들어 수신 signal과의 inner product를 계산한 "
            "결과입니다. 가장 닮은 후보가 추정 속도입니다."
        )
        ui.data_note(
            f"합성 데이터: carrier f_c = 10 GHz(파장 3 cm). 수신 signal을 {cm.DOPPLER_IF / 1000:.0f} kHz로 낮춘 뒤 "
            f"{cm.DOPPLER_FS / 1000:.0f} kHz로 sampling했다고 가정합니다. 실제 radar는 접근과 후퇴를 구분하려고 "
            "complex(I/Q) signal을 쓰지만, 여기서는 원리만 보이도록 단순화했습니다."
        )
    ui.try_it(
        [
            "Noise를 **0**으로 두고 속도를 바꿔 보세요. 위쪽에서 수신파가 기준 tone보다 조금씩 앞서거나 뒤처지고, "
            "아래쪽 봉우리가 그 속도로 옮겨 갑니다.",
            "Noise를 **2.0**으로 올리세요. 위쪽에서는 tone이 보이지도 않는데 속도는 여전히 맞습니다.",
            "**관측 시간 T**를 1 ms에서 8 ms로 늘려 보세요. 봉우리가 좁아지고 noise 속에서도 더 정확해집니다. "
            "오래 볼수록 frequency를 정밀하게 잴 수 있습니다.",
        ],
        key="velocity",
    )


# --------------------------------------------------------------------------
# Calculator and the sunspot bonus
# --------------------------------------------------------------------------
@st.fragment
def _calculator() -> None:
    c1, c2, c3 = st.columns(3)
    tau_us = c1.number_input("왕복 지연 τ (µs)", 0.0, 5000.0, 400.0, 10.0, key="calc_tau", persist_state="session")
    fd_khz = c2.number_input("Doppler shift f_d (kHz)", -100.0, 100.0, 8.0, 0.5, key="calc_fd", persist_state="session")
    fc_ghz = c3.number_input("Carrier f_c (GHz)", 0.1, 100.0, 10.0, 0.5, key="calc_fc", persist_state="session")
    R = dsp.range_from_delay(tau_us * 1e-6)
    v = dsp.velocity_from_doppler(fd_khz * 1e3, fc_ghz * 1e9)
    st.latex(
        rf"R = \frac{{c\,\tau}}{{2}} = \frac{{(3\times10^{{8}})({tau_us:g}\times10^{{-6}})}}{{2}} "
        rf"= {ui.num(R / 1000, ',.2f')}\ \text{{km}}"
        rf"\qquad v = \frac{{c\,f_d}}{{2 f_c}} = \frac{{(3\times10^{{8}})({fd_khz:g}\times10^{{3}})}}"
        rf"{{2\,({fc_ghz:g}\times10^{{9}})}} = {ui.num(v, ',.1f')}\ \text{{m/s}}"
    )
    direction = "다가오는 중" if v > 0 else ("멀어지는 중" if v < 0 else "거리 변화 없음")
    st.caption(f"속도 {abs(v) * 3.6:,.0f} km/h, {direction}.")


def _sunspot_cycle() -> None:
    years, counts = signals.sunspots()
    r = dsp.autocorrelation(counts, 40)
    k = 5 + int(np.argmax(r[5:20]))
    period = dsp.parabolic_peak(r, k)
    fig = theme.figure(
        height=300, xtitle="밀어 놓은 햇수 ℓ (년)", ytitle="자기 자신과 닮은 정도", legend=False, hover="closest"
    )
    theme.stems(fig, np.arange(r.size), r, "닮은 정도", theme.OUT, fmt=".3f", size=6)
    theme.ref_vline(fig, period, f"첫 봉우리: 약 {period:.1f}년")
    theme.show(fig, "sun_acf", table=lambda: pd.DataFrame({"ℓ (년)": np.arange(r.size), "닮은 정도": r.round(3)}))
    st.markdown(
        f"Sunspot 기록(1700~2008)을 ℓ년 밀어서 원래 기록과 inner product를 계산했습니다. ℓ = 0에서는 자기 "
        f"자신이므로 1이고, 약 **{period:.1f}년** 밀었을 때 다시 가장 닮습니다. 흔히 '11년 주기'라고 부르는 "
        "태양 활동 주기입니다. Radar와 똑같은 계산으로, 이번에는 '주기'라는 정보를 꺼냈습니다."
    )
    ui.data_note("실제 측정 데이터: 연평균 sunspot number 1700~2008 (NOAA NGDC). 평균을 뺀 뒤 계산했습니다.")


Q_RANGE = quiz.Numeric(
    qid="l1_ext_range",
    prompt="Radar가 pulse를 보내고 $\\tau = 0.8$ ms 뒤에 echo를 받았습니다. 표적까지의 거리는 몇 km입니까? "
    "($c = 3 \\times 10^{8}$ m/s)",
    answer=120.0,
    tol=0.5,
    unit="km",
    step=1.0,
    fmt="%.1f",
    explain="$R = c\\tau/2 = (3 \\times 10^{8})(0.8 \\times 10^{-3})/2 = 1.2 \\times 10^{5}$ m $= 120$ km입니다. "
    "전파가 간 거리는 왕복 240 km이므로 2로 나눕니다.",
    hint="전파는 갔다가 돌아옵니다.",
)
Q_PEAK = quiz.Choice(
    qid="l1_ext_peak",
    prompt="수신 signal의 각 위치에 송신 pulse 모양을 겹쳐 놓고 inner product를 계산했더니 한 곳에서 값이 "
    "가장 컸습니다. Noise 때문에 수신 signal에서는 echo가 눈에 보이지 않았습니다. 이 방법이 통하는 이유로 "
    "가장 알맞은 것은 무엇입니까?",
    options=(
        "Inner product를 계산하면 noise가 수신 signal에서 완전히 제거되기 때문에",
        "Echo가 있는 위치에서는 곱한 값들이 모두 같은 부호로 쌓이지만, noise는 부호가 제각각이라 더해도 "
        "크게 쌓이지 않기 때문에",
        "송신 pulse의 진폭이 noise보다 항상 크기 때문에",
        "Echo가 도착하는 시간에는 noise가 발생하지 않기 때문에",
    ),
    answer=1,
    explain="Pulse와 모양이 맞는 곳에서는 (양수 × 양수)와 (음수 × 음수)가 모두 양수가 되어 pulse 길이만큼 계속 "
    "쌓입니다. Noise와 pulse의 곱은 양수와 음수가 섞여 서로 지워집니다. Moving average가 noise를 줄인 "
    "것과 같은 원리입니다. Noise가 없어지는 것은 아니므로, noise가 아주 크면 틀릴 수 있습니다.",
    hint="Moving average에서 noise가 줄어든 이유를 떠올려 보세요.",
    level="상",
)


def render() -> None:
    ui.key_idea(
        "**때로는 signal 자체가 아니라 그 안에 묻혀 있는 값이 목적입니다.** Radar에서는 echo가 돌아오는 "
        "**time delay**가 거리를, **Doppler shift**가 속도를 알려 줍니다. 꺼내는 방법은 한 가지입니다. "
        "후보마다 '그 값이라면 받았을 signal'을 만들어, 실제로 받은 signal과 가장 닮은 후보를 고릅니다.",
        key="ext",
    )

    ui.heading("문제: 항공기는 어디에 있고 얼마나 빠른가", "개념")
    st.markdown(
        "Radar는 전파 pulse를 쏘고 그것이 물체에 부딪혀 돌아오는 echo를 받습니다. 돌아온 echo의 파형 자체는 "
        "별로 흥미롭지 않습니다. 우리가 알고 싶은 것은 그 파형에 담긴 두 가지 숫자, 항공기까지의 **거리**와 "
        "항공기의 **속도**입니다."
    )
    _radar_diagram()

    ui.heading("두 개의 식: 물리가 알려 주는 model", "수식")
    with ui.step(1, "Time delay는 거리를 알려 준다", "ex1"):
        st.markdown(
            "전파는 빛의 속도 $c$로 거리 $R$을 갔다가 다시 $R$을 돌아옵니다. 이동한 거리 $2R$을 속도로 나누면 걸린 "
            "시간이므로 $\\tau = 2R/c$이고, 이것을 $R$에 대해 풀면"
        )
        ui.formula(
            r"R = \frac{c\,\tau}{2}",
            key="range",
            symbols={
                "R": "표적까지의 거리 (m)",
                "c": "빛의 속도. 약 $3 \\times 10^{8}$ m/s",
                r"\tau": "pulse를 보낸 뒤 echo가 돌아올 때까지의 시간 (s)",
            },
        )
        st.markdown("1 µs는 150 m에 해당합니다. 거리를 150 m 단위로 알려면 지연을 100만 분의 1초 단위로 재야 합니다.")
    with ui.step(2, "Doppler shift는 속도를 알려 준다", "ex2"):
        st.markdown(
            "표적이 속도 $v$로 다가오면, 전파의 마루 하나가 다녀오는 동안 왕복 거리가 조금 짧아집니다. 그래서 "
            "다음 마루는 조금 더 일찍 돌아오고, 마루와 마루 사이의 간격(주기)이 줄어듭니다. 주기가 줄면 frequency가 "
            "올라갑니다. 구급차가 다가올 때 사이렌이 높게 들리는 것과 같은 현상입니다."
        )
        _doppler_picture()
        st.markdown(
            "송신파의 주기를 $T_c = 1/f_c$라 하면, 그 시간 동안 왕복 거리는 $2vT_c$만큼 줄어들고 그만큼 전파가 "
            "덜 가도 되므로 수신파의 주기는 $T_c(1 - 2v/c)$가 됩니다. $v$가 $c$보다 훨씬 작으므로 frequency의 "
            "변화는 다음과 같습니다."
        )
        ui.formula(
            r"f_d = \frac{2\,v\,f_c}{c} \qquad\Longleftrightarrow\qquad v = \frac{c\,f_d}{2\,f_c}",
            key="doppler",
            symbols={
                "f_d": "Doppler shift. 수신 frequency와 송신 frequency의 차이 (Hz)",
                "v": "표적이 radar 쪽으로 다가오는 속도 (m/s). 멀어지면 음수",
                "f_c": "송신한 전파의 frequency (carrier, Hz)",
            },
        )
    st.markdown(
        "두 식은 데이터에서 나온 것이 아니라 **물리 법칙**에서 나왔습니다. 이것이 정보 추출의 model입니다. "
        "남은 일은 noise 낀 수신 signal에서 $\\tau$와 $f_d$를 찾아내는 것입니다."
    )

    ui.heading("거리 찾기", "Simulator")
    _range_sim()

    ui.heading("닮은 정도를 재는 방법: 겹쳐 놓고 inner product", "수식")
    st.markdown(
        "봉우리를 만든 계산은 단순합니다. 송신 pulse $p[n]$을 수신 signal의 $\\ell$번째 위치에 겹쳐 놓고, "
        "같은 자리의 값끼리 곱해서 모두 더합니다. 이것이 **inner product**입니다. 위치 $\\ell$을 한 칸씩 옮기며 "
        "반복하면 '위치마다 얼마나 닮았는가'를 나타내는 새 signal $c[\\ell]$이 생깁니다."
    )
    ui.formula(
        r"c[\ell] = \sum_{n=0}^{P-1} r[n+\ell]\;p[n], \qquad \hat{\tau} = \frac{\hat{\ell}}{f_s},\quad "
        r"\hat{\ell} = \text{$c[\ell]$이 최대인 위치}",
        key="xcorr",
        symbols={
            "r[n]": "수신 signal",
            "p[n]": "송신 pulse (길이 $P$ sample). 찾으려는 모양",
            r"c[\ell]": "pulse를 $\\ell$ sample 밀어 겹쳤을 때의 inner product",
            "f_s": "sampling rate",
        },
    )
    with ui.sim("Pulse를 한 칸씩 밀면서 inner product 계산하기", "slide"):
        theme.show(_slide_figure(), "rd_slide")
        st.caption(
            "재생을 누르면 pulse가 왼쪽에서 오른쪽으로 움직이며 위치마다 inner product가 하나씩 찍힙니다. "
            "Pulse가 숨어 있는 echo와 정확히 겹치는 순간에만 값이 크게 솟습니다. 이 그림은 원리를 보이려고 "
            "짧고 단순하게 만든 예입니다."
        )

    ui.heading("속도 찾기", "Simulator")
    st.markdown(
        "속도도 같은 방법으로 찾습니다. 이번에는 후보가 '지연'이 아니라 '속도'입니다. 속도 후보마다 그 속도가 "
        "만들었을 Doppler shift를 계산하고, 그 frequency의 tone과 수신 signal의 inner product를 구합니다. "
        "Tone의 시작 위상을 모르므로 cos tone과 sin tone 두 개와 각각 inner product를 구해 제곱해서 더합니다."
    )
    _velocity_sim()

    ui.heading("예제", "예제")
    with ui.example("예제 1. 지연과 Doppler shift에서 거리와 속도 구하기", expanded=True):
        st.markdown(
            "Carrier가 $f_c = 10$ GHz인 radar가 pulse를 보낸 뒤 $\\tau = 400$ µs 만에 echo를 받았고, echo의 "
            "frequency는 보낸 것보다 $f_d = 8$ kHz 높았습니다. 표적의 거리와 속도를 구하세요."
        )
        R = dsp.range_from_delay(400e-6)
        v = dsp.velocity_from_doppler(8e3, 10e9)
        st.markdown("**거리.** 왕복이므로 2로 나눕니다.")
        st.latex(
            rf"R = \frac{{c\,\tau}}{{2}} = \frac{{(3\times10^{{8}}\ \text{{m/s}})(400\times10^{{-6}}\ \text{{s}})}}{{2}} "
            rf"= {ui.num(R)}\ \text{{m}} = {R / 1000:.0f}\ \text{{km}}"
        )
        st.markdown("**속도.** Frequency가 높아졌으므로 다가오는 표적입니다.")
        st.latex(
            rf"v = \frac{{c\,f_d}}{{2 f_c}} = \frac{{(3\times10^{{8}})(8\times10^{{3}})}}{{2\,(10\times10^{{9}})}} "
            rf"= {v:.0f}\ \text{{m/s}} \;(= {v * 3.6:.0f}\ \text{{km/h}})"
        )
        st.markdown("**값을 바꿔서 다시 계산해 보기**")
        _calculator()
    with ui.example("예제 2. 원하는 정밀도에 필요한 측정 정밀도"):
        dtau = 2 * 150 / dsp.C_LIGHT
        dfd = dsp.doppler_from_velocity(1.5, 10e9)
        st.markdown(
            "**(a)** 거리를 150 m 이내로 알고 싶습니다. 지연 $\\tau$를 얼마나 정밀하게 재야 합니까?\n\n"
            f"$\\Delta\\tau = 2\\Delta R / c = 2 \\times 150 / (3 \\times 10^{{8}}) = {dtau * 1e6:.0f}$ µs. "
            "100만 분의 1초입니다. 그래서 radar는 수 MHz 이상의 빠른 sampling이 필요합니다.\n\n"
            "**(b)** $f_c = 10$ GHz에서 속도를 1.5 m/s 이내로 알고 싶습니다. Doppler shift를 얼마나 정밀하게 "
            "재야 합니까?\n\n"
            f"$\\Delta f_d = 2\\,\\Delta v\\,f_c / c = 2 \\times 1.5 \\times 10^{{10}} / (3 \\times 10^{{8}}) = "
            f"{dfd:.0f}$ Hz. 10 GHz 가운데 100 Hz, 즉 1억 분의 1의 차이를 구별해야 합니다. "
            "Simulator에서 본 것처럼 관측 시간을 늘리면 가능합니다."
        )

    ui.heading("같은 방법, 다른 정보: sunspot의 주기", "개념")
    st.markdown(
        "닮은 정도를 재는 방법은 radar에만 쓰이지 않습니다. Signal gallery에서 본 sunspot 기록에서 "
        "'몇 년마다 되풀이되는가'를 꺼내 봅니다. 이번에는 찾을 모양이 따로 없으므로 **기록을 자기 자신과** 비교합니다."
    )
    _sunspot_cycle()

    ui.heading("확인 문제", "확인")
    quiz.ask(Q_RANGE)
    quiz.ask(Q_PEAK)
