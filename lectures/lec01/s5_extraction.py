"""Lecture 1, section 5: problem 3 - extracting information."""

from __future__ import annotations

from urllib.parse import quote

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lectures.lec01 import common as cm
from lectures.lec01 import window
from sp import dsp, quiz, signals, theme, ui

US = 1e6  # seconds -> microseconds


def _radar_diagram(r_km: float, tau_us: float) -> None:
    """A schematic trip. The scrubber uses the ideal delay, not the noisy estimate."""

    def icon(paths: str) -> str:
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 80" fill="none" '
            'stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">'
            f"{paths}</svg>"
        )
        return f"""<span class="rd-icon" style="mask-image:url('data:image/svg+xml,{quote(svg)}')"></span>"""

    dish = icon("""
      <path d="M24 73h45M34 73l10-25 12 25Z" stroke-width="4"/>
      <path d="M16 13A39 39 0 0 0 77 54Z" fill="currentColor" fill-opacity=".17" stroke-width="3"/>
      <path d="M38 28l21-12-4 23" stroke-width="3"/>
      <circle cx="59" cy="16" r="4" fill="currentColor"/>
      <path d="M68 14q5 0 6 6m-5-13q11 1 13 12m-12-18q17 1 20 17" stroke-width="2.5"/>
    """)
    plane = icon("""
      <path fill="currentColor" d="M4 40Q8 32 23 32h15L64 5h9L59 32l23 2 9-11h5l-3 17 3 17h-5L82 46l-23 2 14 27h-9L38 48H23Q8 48 4 40Z"
        fill-opacity=".2" stroke-width="2.5"/>
      <path fill="currentColor" d="M14 40q3-5 8-4v8q-5 1-8-4Z"/>
      <path d="M30 40h40" stroke-width="2.5" stroke-dasharray="3 4"/>
    """)
    st.html(
        f"""
<div id="l1-radar" data-us="{tau_us}">
  <div class="rd-sky" role="img" aria-label="레이더가 보낸 펄스는 {tau_us / 2:.1f} 마이크로초 뒤 항공기에 닿고,
       송신 후 {tau_us:.1f} 마이크로초에 레이더에 돌아옵니다.">
    <div>{dish}레이더</div>
    <div class="rd-route">
      <div class="rd-out">송신 펄스 · {r_km:g} km</div>
      <div class="rd-back">반사파 · {r_km:g} km</div>
      <span class="rd-pulse"></span>
    </div>
    <div>{plane}항공기</div>
  </div>
  <div class="rd-controls">
    <button type="button">재생</button>
    <div class="rd-time">
      <input type="range" min="0" max="1000" value="0" aria-label="펄스의 이동 시간">
      <div><span>송신 0</span><span>반사 {tau_us / 2:.1f}</span><span>수신 {tau_us:.1f}</span></div>
    </div>
    <span class="rd-clock"></span>
  </div>
</div>"""
        + """
<style>
#l1-radar {
  --transmit: light-dark(#245be1, #8fb9ff);
  --reflect: light-dark(#007d71, #4adac6);
  container-type: inline-size; overflow: hidden; font-size: .9rem; font-weight: 600;
  border: 1px solid var(--sp-rule); border-radius: 16px; font-variant-numeric: tabular-nums;
}
#l1-radar .rd-sky {
  display: grid; grid-template-columns: clamp(48px, 13cqw, 98px) auto clamp(48px, 13cqw, 98px);
  align-items: center; gap: 2.5%; text-align: center; padding: 22px 4%;
  background: radial-gradient(color-mix(in srgb, var(--transmit) 14%, transparent) 1px, transparent 1px) 0 0 / 16px 16px,
    linear-gradient(180deg, light-dark(#eef5ff,#142640), light-dark(#f8fbff,#162131));
}
#l1-radar .rd-icon {
  display: block; aspect-ratio: 5/4; background: var(--transmit); mask-size: contain; margin-bottom: 6px;
}
#l1-radar .rd-route {position: relative; display: grid; gap: 30px; margin-bottom: 18px}
#l1-radar .rd-out {color: var(--transmit); border-bottom: 2px dashed; padding-bottom: 6px}
#l1-radar .rd-back {color: var(--reflect); border-top: 2px dashed; padding-top: 6px}
#l1-radar .rd-out::after, #l1-radar .rd-back::after {
  content: ""; position: absolute; width: 11px; height: 11px;
  border: solid currentColor; border-width: 2px 2px 0 0;
}
#l1-radar .rd-out::after {right: 0; bottom: calc(50% + 16px); transform: translateY(50%) rotate(45deg)}
#l1-radar .rd-back::after {left: 0; top: calc(50% + 16px); transform: translateY(-50%) rotate(-135deg)}
#l1-radar .rd-pulse {
  position: absolute; width: 14px; height: 14px; transform: translate(-50%,-50%);
  background: #ed723e; border: 2px solid white; border-radius: 50%;
  box-shadow: 0 0 0 6px #ed723e30, 0 0 0 11px #ed723e16;
}
#l1-radar .rd-controls {display: flex; align-items: center; gap: 1.5rem; padding: 16px 4%}
#l1-radar button {
  font: inherit; padding: 8px; background: #245be1; color: white; border-radius: 9px;
  border: 0; cursor: pointer; min-width: 6.4rem; min-height: 42px;
}
#l1-radar button:hover {background: #1645b7}
#l1-radar .rd-clock {text-align: right; width: 6rem; font-size: 1.05rem}
#l1-radar .rd-time {flex: 1}
#l1-radar input {width: 100%; accent-color: var(--transmit); cursor: pointer; display: block; height: 24px; margin: 0}
#l1-radar .rd-time div {display: flex; justify-content: space-between; color: var(--sp-ink-2); font-size: .8rem}
#l1-radar .rd-time span {flex: 1}
#l1-radar .rd-time span:nth-child(2) {text-align: center}
#l1-radar .rd-time span:last-child {text-align: right}
@container (max-width: 495px) {
  #l1-radar .rd-sky {font-size: .79rem}
  #l1-radar .rd-controls {flex-wrap: wrap; gap: 8px; justify-content: space-between}
  #l1-radar .rd-time {order: -1; min-width: 100%}
}
</style>
<script>
(() => {
  const root = document.currentScript.parentNode.querySelector("#l1-radar");
  if (!root) return;
  const get = sel => root.querySelector(sel);
  const seek = get("input"), play = get("button"), pulse = get(".rd-pulse"), clock = get(".rd-clock");
  const tau = Number(root.dataset.us);
  // The route is normalized to the screen. Each round trip takes 5 s in slow motion.
  let frame, start;
  function draw(t) {
    const elapsed = (tau * t).toFixed(1) + " µs";
    pulse.style.left = 200 * Math.min(t, 1 - t) + "%";
    pulse.style.top = t < .5 ? "calc(50% - 16px)" : "calc(50% + 16px)";
    seek.value = t * 1000;
    seek.setAttribute("aria-valuetext", elapsed);
    clock.textContent = elapsed;
  }
  function pause() {
    cancelAnimationFrame(frame);
    frame = null;
    play.textContent = seek.valueAsNumber === 1000 ? "다시 재생" : "재생";
  }
  function tick(now) {
    if (!root.isConnected) return;
    const t = Math.min(1, Math.max(0, (now - start) / 5000));
    draw(t);
    if (t === 1) pause();
    else frame = requestAnimationFrame(tick);
  }
  function resume() {
    start = performance.now() - (seek.valueAsNumber % 1000) * 5;
    play.textContent = "일시 정지";
    frame = requestAnimationFrame(tick);
  }
  play.onclick = () => frame ? pause() : resume();
  seek.oninput = () => { pause(); draw(seek.valueAsNumber / 1000); };
  draw(0);
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) resume();
})();
</script>
""",
        unsafe_allow_javascript=True,
    )


# --------------------------------------------------------------------------
# Range from delay
# --------------------------------------------------------------------------
@st.fragment
def _range_sim() -> None:
    seed = st.session_state.setdefault("rd_seed", 0)
    diagram = st.empty()
    r_km = st.slider(
        "레이더에서 항공기까지의 거리 R (km)",
        5.0,
        100.0,
        60.0,
        0.5,
        format="%.1f",
        key="rd_range",
        persist_state="session",
    )
    tau_us = dsp.delay_from_range(r_km * 1000) * US
    with diagram.container():
        _radar_diagram(r_km, tau_us)
    st.caption(
        "그림은 경로를 화면 크기에 맞추고 왕복 과정을 5초로 늘려 보여 줍니다. "
        "거리를 바꾸고 시간 막대를 가운데에 놓아 보세요. 이때 전파가 항공기에 닿습니다."
    )
    st.markdown(
        f"항공기가 **{r_km:g} km** 앞에 있으면 전파는 돌아올 때까지 총 **{2 * r_km:g} km**를 이동합니다. "
        f"빛의 속도로 이 거리를 가는 데 걸리는 시간은 **{tau_us:.1f} µs**입니다. "
        "반대로 왕복 시간 $\\tau$를 측정했다면, 전파가 이동한 거리 $c\\tau$의 **절반**이 항공기까지의 거리입니다."
    )
    ui.formula(
        r"R = \frac{c\,\tau}{2}",
        key="range",
        symbols={
            "R": "항공기까지의 거리 (m)",
            "c": "빛의 속도. 약 $3 \\times 10^{8}$ m/s",
            r"\tau": "송신부터 반사파를 받을 때까지 걸린 시간 (s)",
        },
    )
    st.markdown(
        "왕복 시간이 1 µs 늘면 거리는 150 m 늘어납니다. 그런데 잡음이 심해 반사파가 보이지 않으면 어떻게 시간을 잴까요?"
    )

    with ui.sim("잡음 속에 숨은 반사파 찾기", "range"):
        c1, c2, c3 = st.columns([1.5, 1, 1.1], vertical_alignment="center")
        sigma = c1.slider("잡음 크기 σ (반사파 진폭 = 1)", 0.0, 2.5, 1.0, 0.1, key="rd_sigma", persist_state="session")
        if c2.button("새 잡음 뽑기", key="rd_new", icon=":material/casino:"):
            st.session_state["rd_seed"] = seed = seed + 1
        reveal = c3.toggle("원래 반사파 표시", value=False, key="rd_reveal", persist_state="session")

        case = cm.radar_case(r_km * 1000.0, sigma, seed)
        t_us = case["t"] * US
        lag_us = case["lag"] * US
        p = case["p"]

        fig = theme.figure(
            height=470,
            rows=2,
            xtitle="시간 (µs)",
            vertical_spacing=0.1,
            row_titles=["신호의 크기", "송신 펄스와 닮은 정도"],
        )
        theme.line(fig, t_us, case["r"], "수신 r[n]", theme.RAW, width=1, row=1, fmt=".2f")
        theme.line(fig, np.arange(p.size) / cm.RADAR_FS * US, p, "송신 펄스 p[n]", theme.SIG, row=1, fmt=".2f")
        if reveal:
            theme.line(fig, t_us, case["echo"], "원래 반사파", theme.AUX, row=1, fmt=".2f", width=1.6)
        km = dsp.range_from_delay(case["lag"]) / 1000.0
        fig.add_trace(
            go.Scatter(
                x=lag_us,
                y=case["c"],
                name="닮은 정도 c[ℓ]",
                mode="lines",
                line=dict(color=theme.OUT, width=2),
                customdata=np.column_stack((np.arange(km.size), km)),
                hovertemplate="Lag %{customdata[0]:.0f} · %{customdata[1]:.2f} km · Score %{y:.1f}",
            ),
            row=2,
            col=1,
        )
        theme.ref_vline(
            fig,
            case["tau_hat"] * US,
            f"τ̂ = {case['tau_hat'] * US:.1f} µs",
            row=2,
            position="top left" if case["tau_hat"] * US > 400 else "top right",
        )
        theme.show(
            fig,
            "rd_plot",
            table=lambda: _peak_readings(case),
        )

        err = round(case["range_hat"] - r_km * 1000.0)
        ui.metrics(
            [
                ("실제 거리", f"{r_km:.1f} km"),
                ("추정한 지연 τ̂", f"{case['tau_hat'] * US:.1f} µs", "닮은 정도가 최대인 위치"),
                ("추정한 거리 R̂ = c·τ̂ / 2", f"{case['range_hat'] / 1000:.2f} km"),
                ("오차", f"{err:+,d} m".replace("-", "−") if err else "0 m"),
            ]
        )
        st.caption(
            "위 그래프는 0초에 송신한 펄스와 800 µs 동안 수신한 신호입니다. 아래 그래프는 송신 펄스를 조금씩 옮기며 "
            "수신 신호와 비교한 결과입니다. 가장 높은 봉우리의 위치를 반사파의 도착 시각으로 추정합니다."
        )
        ui.data_note(
            "길이 100 µs의 처프 펄스(시간에 따라 주파수가 변하는 신호)를 지연시킨 뒤 백색 잡음을 더했습니다. "
            "샘플링 주파수는 2 MHz, 전파 속도는 3 × 10⁸ m/s입니다."
        )
        st.markdown(
            "**노트 8쪽 · 이론값과 Estimate 구분하기**　45 km의 Lag는 실제 Range를 m로 바꿔 "
            "$\\ell=2Rf_s/c$로 계산하세요. $f_s=2$ MHz에서 한 칸은 0.5 µs입니다. "
            "Noise를 0으로 내리고 거리도 맞춘 뒤, 표에서 Score가 가장 큰 행과 비교하세요. "
            "위의 Estimate는 이웃한 Score까지 이용하므로 두 칸 사이에 놓일 수도 있습니다."
        )
    ui.try_it(
        [
            "잡음을 **0**으로 내리세요. 위에서 바꾼 거리에 맞춰 반사파와 아래 그래프의 봉우리가 같은 시각에 나타납니다.",
            "잡음을 **1.0**으로 올리세요. 반사파가 잘 보이지 않아도 아래 그래프에는 봉우리가 남습니다. "
            "**원래 반사파 표시**를 켜고 두 그래프를 비교하세요.",
            "잡음을 **2.0 이상**으로 올리고 **새 잡음 뽑기**를 여러 번 누르세요. "
            "잡음 때문에 다른 봉우리가 더 높아지면 추정 거리가 크게 틀릴 수 있습니다.",
        ],
        key="range",
    )


def _peak_readings(case):
    """Keep the integer lag candidates separate from the interpolated estimate."""
    peak = int(np.argmax(case["c"]))
    lags = np.arange(max(0, peak - 2), min(peak + 3, len(case["c"])))
    return pd.DataFrame(
        {
            "Lag ℓ": lags,
            "Delay (µs)": (case["lag"][lags] * US).round(1),
            "Score c[ℓ]": case["c"][lags].round(3),
        }
    )


# --------------------------------------------------------------------------
# Sliding inner product (client-side animation)
# --------------------------------------------------------------------------
def _slide_animation() -> None:
    rng = np.random.default_rng(4)
    N, P, true_lag = 110, 24, 58
    m = np.arange(P)
    p = np.sin(2 * np.pi * (0.06 * m + 0.004 * m**2)) * np.hanning(P)
    r = 0.35 * rng.standard_normal(N)
    r[true_lag : true_lag + P] += p
    window.animate("rd_slide", r, P, pulse=p)


# --------------------------------------------------------------------------
# Velocity from Doppler shift
# --------------------------------------------------------------------------
@st.fragment
def _doppler_picture() -> None:
    c1, c2 = st.columns([1, 2.6], vertical_alignment="center")
    ratio = c1.slider(
        "주파수 변화율 (2v/c, 과장한 값)",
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
    direction = "다가올" if ratio > 0 else ("멀어질" if ratio < 0 else "정지해 있을")
    c1.markdown(
        f"표적이 **{direction} 때** 송신파가 10번 진동하는 동안 수신파는 **{10 * (1 + ratio):.1f}번** 진동합니다."
    )


@st.fragment
def _velocity_sim() -> None:
    seed = st.session_state.setdefault("dp_seed", 0)
    with ui.sim("수신파와 가장 비슷한 속도 후보 찾기", "velocity"):
        c1, c2, c3, c4 = st.columns([1.3, 1.1, 1, 0.9], vertical_alignment="bottom")
        v = c1.slider("실제 속도 v (m/s, +는 접근)", -300, 300, 120, 5, key="dp_v", persist_state="session")
        sigma = c2.slider("잡음 크기 σ (진폭 = 1)", 0.0, 3.0, 1.0, 0.1, key="dp_sigma", persist_state="session")
        dur_ms = c3.select_slider("관측 시간 T (ms)", [1, 2, 4, 8], value=2, key="dp_T", persist_state="session")
        with c4:
            if st.button("새 잡음 뽑기", key="dp_new", icon=":material/casino:"):
                st.session_state["dp_seed"] = seed = seed + 1

        case = cm.doppler_case(float(v), sigma, seed, dur_ms / 1000.0)
        n_show = 80  # 0.4 ms
        t_ms = case["n"][:n_show] / cm.DOPPLER_FS * 1000
        fine = np.linspace(0, t_ms[-1], 800)
        fig = theme.figure(height=260, xtitle="시간 (ms), 처음 0.4 ms만 표시", ytitle="신호의 크기")
        theme.line(fig, t_ms, case["r"][:n_show], "수신 r[n]", theme.RAW, width=1.2, fmt=".2f")
        theme.line(
            fig,
            fine,
            np.cos(2 * np.pi * cm.DOPPLER_IF * fine / 1000),
            "기준파 (정지 상태)",
            theme.SIG,
            width=1.6,
            hover=False,
        )
        theme.show(fig, "dp_time")

        fig2 = theme.figure(height=320, xtitle="후보 속도 (m/s)", ytitle="예상 파형과 닮은 정도")
        theme.line(fig2, case["v"], case["score"], "닮은 정도", theme.OUT, fmt=".3f")
        theme.ref_vline(
            fig2,
            case["v_hat"],
            f"v̂ = {case['v_hat']:.1f} m/s",
            position="top left" if case["v_hat"] > 0 else "top right",
        )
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
                ("실제 도플러 편이", f"{case['fd'] / 1000:+.2f} kHz".replace("-", "−"), "f_d = 2·v·f_c / c"),
                ("추정한 속도 v̂", f"{case['v_hat']:+.1f} m/s".replace("-", "−")),
                ("오차", f"{err:+.1f} m/s".replace("-", "−")),
                ("봉우리의 폭 (분해능)", f"약 {case['resolution']:.1f} m/s", "λ / (2T). 관측 시간이 길수록 좁아집니다"),
            ]
        )
        st.caption(
            "가장 높은 봉우리의 가로축 값이 추정 속도입니다. 노트 8쪽에서는 실제 속도의 크기를 120 m/s로 고정하고 "
            "방향만 바꿔 보세요. 실제 Doppler Shift의 부호를 예상한 뒤 슬라이더로 확인하세요."
        )
        ui.data_note(
            f"송신 주파수는 10 GHz(파장 3 cm)입니다. 수신 신호를 {cm.DOPPLER_IF / 1000:.0f} kHz 대역으로 낮춘 뒤 "
            f"{cm.DOPPLER_FS / 1000:.0f} kHz로 샘플링했다고 가정합니다. 실제 레이더는 접근과 후퇴를 구분하려고 "
            "복소 신호(I/Q)를 쓰기도 합니다."
        )
    ui.try_it(
        [
            "잡음을 **0**으로 두고 속도를 바꿔 보세요. 수신파가 기준파보다 앞서거나 뒤처질 때 "
            "아래 그래프의 봉우리가 어느 쪽으로 옮겨가는지 살펴보세요.",
            "잡음을 **2.0**으로 올리세요. 위에서 파형이 잘 보이지 않을 때도 아래에 봉우리가 생기나요?",
            "**관측 시간 T**를 1 ms에서 8 ms로 늘려 보세요. 봉우리가 좁아집니다. "
            "오래 관측할수록 주파수를 정밀하게 잴 수 있어 비슷한 속도를 더 잘 구별할 수 있습니다.",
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
    fd_khz = c2.number_input("도플러 편이 f_d (kHz)", -100.0, 100.0, 8.0, 0.5, key="calc_fd", persist_state="session")
    fc_ghz = c3.number_input("반송 주파수 f_c (GHz)", 0.1, 100.0, 10.0, 0.5, key="calc_fc", persist_state="session")
    R = dsp.range_from_delay(tau_us * 1e-6)
    v = dsp.velocity_from_doppler(fd_khz * 1e3, fc_ghz * 1e9)
    left, right = st.columns(2)
    left.latex(rf"R = \frac{{c\,\tau}}{{2}} = {ui.num(R / 1000, ',.2f')}\ \text{{km}}")
    right.latex(rf"v = \frac{{c\,f_d}}{{2 f_c}} = {ui.num(v, ',.1f')}\ \text{{m/s}}")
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
        f"흑점 기록(1700~2008)을 ℓ년 밀어 원래 기록과 내적을 구한 뒤, ℓ = 0일 때의 값으로 나눴습니다. ℓ = 0에서는 자기 "
        f"자신이므로 1이고, 약 **{period:.1f}년** 밀었을 때 다시 가장 닮습니다. 흔히 '11년 주기'라고 부르는 "
        "태양 활동 주기입니다. 레이더처럼 닮은 정도를 계산해 이번에는 주기를 알아냈습니다."
    )
    ui.data_note("실측 자료 · 연평균 태양 흑점 수 1700~2008 (NOAA NGDC). 평균을 뺀 뒤 계산했습니다.")


Q_RANGE = quiz.Numeric(
    qid="l1_ext_range",
    prompt="레이더가 펄스를 보내고 $\\tau = 0.8$ ms 뒤에 반사파를 받았습니다. 표적까지의 거리는 몇 km입니까? "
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
    prompt="잡음 때문에 반사파가 눈에 보이지 않습니다. 그런데 송신 펄스를 수신 신호 위에서 조금씩 옮기며 "
    "내적을 계산하자 한 곳에서 큰 봉우리가 나타났습니다. 이유는 무엇일까요?",
    options=(
        "내적을 계산하면 수신 신호에서 잡음이 완전히 사라지기 때문에",
        "펄스와 반사파가 겹치면 같은 부호끼리 곱해져 값이 쌓이지만, 잡음은 부호가 제각각이라 서로 상쇄되기 때문에",
        "송신 펄스의 진폭이 잡음보다 항상 크기 때문에",
        "반사파가 도착하는 시간에는 잡음이 발생하지 않기 때문에",
    ),
    answer=1,
    explain="모양이 맞는 곳에서는 양수끼리 곱해도 음수끼리 곱해도 양수가 되어 값이 쌓입니다. "
    "반면 잡음과 펄스의 곱에는 양수와 음수가 섞여 있어 더하면 일부가 상쇄됩니다. "
    "그래도 잡음이 아주 크면 다른 곳에 더 큰 봉우리가 나타날 수 있습니다.",
    hint="이동 평균에서 잡음이 줄어든 이유를 떠올려 보세요.",
    level="상",
)


def render() -> None:
    ui.key_idea(
        "레이더는 반사파에서 두 숫자를 읽습니다. **돌아오는 데 걸린 시간**으로 거리를, "
        "**주파수의 변화**로 레이더 쪽으로 다가오는 속도를 구합니다.",
        key="ext",
    )

    ui.heading("항공기는 어디에 있고 얼마나 빠를까?", "개념")
    st.markdown(
        "레이더가 짧은 전파 신호인 **펄스**(pulse)를 쏘면 항공기에 부딪힌 전파가 **반사파**(echo)로 돌아옵니다. "
        "먼저 전파가 오가는 시간을 따라가 봅시다."
    )
    _range_sim()

    ui.heading("닮은 정도를 재는 방법", "수식")
    st.markdown(
        "송신 펄스 $p[n]$을 수신 신호의 $\\ell$번째 위치에 겹쳐 놓고, 같은 자리의 값끼리 곱해서 더합니다. "
        "이 계산이 **내적**(inner product)입니다. 겹치는 위치를 한 칸씩 옮기며 구한 내적 $c[\\ell]$이 "
        "가장 큰 곳을 찾으면 반사파가 언제 도착했는지 추정할 수 있습니다."
    )
    ui.formula(
        r"c[\ell] = \sum_{n=0}^{P-1} r[n+\ell]\;p[n], \qquad \hat{\tau} = \frac{\hat{\ell}}{f_s}",
        key="xcorr",
        symbols={
            "r[n]": "수신 신호",
            "p[n]": "찾으려는 모양인 송신 펄스 (길이 $P$개 샘플)",
            r"c[\ell]": "펄스를 $\\ell$개 샘플만큼 밀어 겹쳤을 때의 내적",
            r"\hat{\ell}": "내적이 가장 큰 위치",
            "f_s": "샘플링 주파수 (Hz)",
        },
    )
    with ui.sim("펄스를 한 칸씩 밀면서 내적 계산하기", "slide"):
        _slide_animation()
        st.caption(
            "가로축은 위에서 샘플 번호 n, 아래에서 겹친 위치 ℓ을 나타냅니다. 재생을 누르면 펄스가 움직이며 내적 값이 찍힙니다. "
            "최대 내적 찾기를 눌러 파란 펄스와 수신 신호가 어디에서 가장 잘 겹치는지 확인해 보세요. "
            "여기서는 계산 과정을 쉽게 보도록 신호를 짧게 만들었습니다."
        )

    ui.heading("주파수 변화로 속도 알아내기", "개념")
    st.markdown(
        "구급차가 다가올 때 사이렌 소리가 더 높게 들리죠. 전파도 마찬가지입니다. "
        "항공기가 레이더에 다가오면 전파의 마루가 한 번 왕복할 때마다 다음 마루가 갈 거리는 더 짧아집니다. "
        "그래서 마루가 더 자주 도착하고 **주파수가 높아집니다**. 이 주파수 변화를 **도플러 편이**(Doppler shift)라고 합니다."
    )
    _doppler_picture()
    st.markdown(
        "송신파의 한 주기 $T_c = 1/f_c$ 동안 왕복 거리는 약 $2vT_c$만큼 줄어듭니다. "
        "수신파의 주기는 약 $T_c(1 - 2v/c)$가 됩니다. 항공기의 속도가 빛의 속도보다 훨씬 작을 때 "
        "주파수 변화와 속도의 관계를 다음과 같이 근사합니다."
    )
    ui.formula(
        r"f_d \approx \frac{2\,v\,f_c}{c} \qquad\Longleftrightarrow\qquad v \approx \frac{c\,f_d}{2\,f_c}",
        key="doppler",
        symbols={
            "f_d": "수신 주파수에서 송신 주파수를 뺀 값 (Hz)",
            "v": "항공기가 레이더 쪽으로 다가오는 속도 (m/s). 멀어지면 음수",
            "f_c": "송신한 전파의 주파수 (Hz)",
        },
    )
    st.markdown(
        "거리와 속도를 구하는 두 식은 물리 법칙에서 나온 **모델**입니다. 이 모델로 속도 후보마다 예상되는 반사파를 "
        "만들고, 수신 신호와 가장 닮은 후보를 고릅니다. 시작 위상을 모르기 때문에 같은 주파수의 코사인파와 "
        "사인파를 각각 수신 신호와 내적하고, 두 결과를 제곱해 더합니다."
    )
    _velocity_sim()

    ui.heading("거리와 속도 계산 연습", "예제")
    with ui.example("예제 1. 왕복 시간과 도플러 편이로 거리와 속도 구하기", expanded=True):
        st.markdown(
            "송신 주파수가 $f_c = 10$ GHz인 레이더가 펄스를 보낸 뒤 $\\tau = 400$ µs 만에 반사파를 받았습니다. 도착한 전파의 "
            "주파수는 보낸 것보다 $f_d = 8$ kHz 높았습니다. 표적의 거리와 속도를 구하세요."
        )
        R = dsp.range_from_delay(400e-6)
        v = dsp.velocity_from_doppler(8e3, 10e9)
        st.markdown("**거리.** 왕복이므로 2로 나눕니다.")
        st.latex(
            r"\begin{aligned} R &= \frac{(3\times10^{8})(400\times10^{-6})}{2} \\"
            rf"&= {ui.num(R)}\ \text{{m}} = {R / 1000:.0f}\ \text{{km}} \end{{aligned}}"
        )
        st.markdown("**속도.** 주파수가 높아졌으므로 다가오는 표적입니다.")
        st.latex(
            r"\begin{aligned} v &= \frac{(3\times10^{8})(8\times10^{3})}{2\,(10\times10^{9})} \\"
            rf"&= {v:.0f}\ \text{{m/s}} = {v * 3.6:.0f}\ \text{{km/h}} \end{{aligned}}"
        )
        st.markdown("**값을 바꿔서 다시 계산해 보기**")
        _calculator()
    with ui.example("예제 2. 원하는 정밀도에 필요한 측정 정밀도"):
        dtau = 2 * 150 / dsp.C_LIGHT
        dfd = dsp.doppler_from_velocity(1.5, 10e9)
        st.markdown(
            "**(a)** 거리를 150 m 이내로 알고 싶습니다. 지연 $\\tau$를 얼마나 정밀하게 재야 합니까?\n\n"
            f"$\\Delta\\tau = 2\\Delta R / c = 2 \\times 150 / (3 \\times 10^{{8}}) = {dtau * 1e6:.0f}$ µs. "
            "100만 분의 1초입니다. 이 예제에서는 2 MHz로 샘플링하므로 샘플 사이의 간격이 0.5 µs입니다.\n\n"
            "**(b)** $f_c = 10$ GHz에서 속도를 1.5 m/s 이내로 알고 싶습니다. 도플러 편이를 얼마나 정밀하게 "
            "재야 합니까?\n\n"
            f"$\\Delta f_d = 2\\,\\Delta v\\,f_c / c = 2 \\times 1.5 \\times 10^{{10}} / (3 \\times 10^{{8}}) = "
            f"{dfd:.0f}$ Hz. 10 GHz 가운데 100 Hz, 즉 1억 분의 1의 차이를 구별해야 합니다. "
            "관측 시간을 늘리면 더 작은 차이도 구별할 수 있습니다."
        )

    ui.heading("태양 흑점은 몇 년마다 늘어날까?", "개념")
    st.markdown(
        "이번에는 앞에서 본 태양 흑점 기록이 "
        "몇 년마다 되풀이되는지 알아봅시다. 찾을 모양이 따로 없으므로 **기록을 자기 자신과** 비교합니다."
    )
    _sunspot_cycle()

    ui.heading("확인 문제", "확인")
    quiz.ask(Q_RANGE)
    quiz.ask(Q_PEAK)
