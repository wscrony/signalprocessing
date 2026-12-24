"""Lecture 1, section 3: problem 1 - removing noise."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from lectures.lec01 import common as cm
from lectures.lec01 import window
from sp import diagram as dg
from sp import dsp, quiz, signals, theme, ui


def _model_diagram() -> None:
    b = dg.text(30, 44, "s[n]", "t-math") + dg.text(30, 64, "실제 ECG", "t-sub")
    b += dg.arrow(58, 40, 146, 40)
    b += dg.plus(160, 40)
    b += dg.text(160, 122, "w[n]", "t-math") + dg.text(196, 122, "noise", "t-sub", anchor="start")
    b += dg.arrow(160, 102, 160, 54)
    b += dg.arrow(172, 40, 290, 40, "x[n] 측정값")
    b += dg.box(292, 10, 190, 60, "Moving average", "이웃 M개의 평균", kind="bx-accent")
    b += dg.arrow(482, 40, 600, 40, "y[n] 결과")
    b += dg.text(640, 44, "≈ s[n]", "t-math")
    dg.render(
        b,
        700,
        134,
        "실제 ECG s[n]에 noise w[n]이 더해져 측정값 x[n]이 되고, moving average를 거쳐 "
        "s[n]에 가까운 y[n]이 나오는 block diagram",
        max_width=760,
    )


# --------------------------------------------------------------------------
# Main simulator
# --------------------------------------------------------------------------
def _reset_ecg() -> None:
    st.session_state.update(nz_seed=0, nz_sigma=0.12, nz_m=7, nz_true=True, nz_reveal=False)


def _ecg_readings(s, x, idx, sigma, seed):
    """Raw inputs for the centered mean and the ratio of mean R Peak heights."""
    center = int(idx[0])
    samples = "\n".join(f"| {n} | {x[n]:.3f} |" for n in range(center - 4, center + 5))
    totals = {m: sum(s[n - m // 2 : n + m // 2 + 1].sum() for n in idx) for m in (1, 7, 9, 41)}
    rows = "\n".join(f"| {m} | {total:.3f} | {len(idx)} × {m} |" for m, total in totals.items())
    with st.expander("노트 5쪽 · 첫 R Peak 주변의 표본과 평균 높이 비교", key="nz_readings"):
        if sigma != 0.12 or seed != 0:
            st.caption("현재 측정값은 노트와 다릅니다. 노트와 같은 기록을 보려면 처음 설정으로 돌아가세요.")
        else:
            st.caption("노트와 같은 ECG입니다. 위에서 M을 바꿔 가며 같은 기록의 SNR과 Peak Retention을 비교하세요.")
        st.button("노트 설정으로 복원", key="nz_reset", icon=":material/restart_alt:", on_click=_reset_ecg)
        a, b = st.columns(2)
        with a:
            st.markdown(f"**첫 R Peak · n = {center}**")
            st.markdown(
                "중심에서 양옆으로 L = (M − 1) / 2칸씩 읽습니다. M = 7에 필요한 표본을 골라 합을 M으로 나누세요."
            )
            st.markdown("| n | x[n] (mV) |\n|--:|--:|\n" + samples)
        with b:
            st.markdown("**Clean Signal · 일곱 R Peak의 합계**")
            st.markdown(
                "각 박동의 기준 시각을 중심으로 s[n]을 M개씩 모았습니다. 일곱 묶음을 더한 값이 T입니다. "
                "x[n]은 Noise가 섞인 첫 박동이므로 y[162]를 구할 때만 쓰세요."
            )
            st.markdown("| M | T (mV) | Sample 수 |\n|--:|--:|--:|\n" + rows)
            st.markdown("M = 1의 기준 높이는 6.963 ÷ 7 ≈ 0.995 mV입니다.")
        st.markdown(
            "1. **Mean 높이** H = T ÷ (7 × M)을 소수 셋째 자리까지 구하세요.\n"
            "2. **Peak Retention** = H ÷ 0.995 × 100을 정수로 반올림하세요.\n"
            "3. **Noise SD** = σ ÷ √M에서 √41 ≈ 6.40을 쓰세요. 노트 5쪽은 M = 7, 41이고 연습문제 13번은 M = 7, 9입니다."
        )
        if st.session_state.get("nz_reveal"):
            for m in (7, 9, 41):
                height = round(totals[m] / (m * len(idx)), 3)
                st.markdown(
                    f"**M = {m}**　{totals[m]:.3f} ÷ {7 * m} ≈ {height:.3f} mV　→　"
                    f"{height:.3f} ÷ 0.995 × 100 ≈ {100 * height / 0.995:.1f}%　→　**{height / 0.995:.0%}**"
                )


@st.fragment
def _denoise() -> None:
    seed = st.session_state.setdefault("nz_seed", 0)
    st.session_state.setdefault("nz_sigma", 0.12)
    st.session_state.setdefault("nz_m", 7)
    st.session_state.setdefault("nz_true", True)
    with ui.sim("심전도에서 잡음 줄이기", "denoise"):
        c1, c2, c3 = st.columns([1.3, 1.3, 1], vertical_alignment="bottom")
        sigma = c1.slider("잡음 크기 σ (mV)", 0.0, 0.40, step=0.02, key="nz_sigma", persist_state="session")
        M = c2.slider("평균 창 길이 M (표본 수)", 1, 41, step=2, key="nz_m", persist_state="session")
        with c3:
            if st.button("잡음 다시 뽑기", key="nz_new", icon=":material/casino:"):
                st.session_state["nz_seed"] = seed = seed + 1
            show_true = st.toggle("실제 s[n] 표시", key="nz_true", persist_state="session")

        t, s, x, beats = cm.ecg_case(sigma, seed)
        y = dsp.moving_average(x, M)
        sl = slice(cm.ECG_MARGIN, -cm.ECG_MARGIN)
        view = t <= 3.0

        fig = theme.figure(height=360, xtitle="시간 t (s)", ytitle="전압 (mV)")
        theme.line(fig, t[view], x[view], "측정값 x[n]", theme.RAW, width=1, unit="mV")
        if show_true:
            theme.line(fig, t[view], s[view], "원 신호 s[n]", theme.SIG, unit="mV")
        theme.line(fig, t[view], y[view], "결과 y[n]", theme.OUT, unit="mV")
        fig.update_traces(customdata=np.flatnonzero(view), hovertemplate="n = %{customdata} · %{y:.3f} mV")
        fig.update_yaxes(range=[-0.75, 1.45])
        theme.show(
            fig,
            "nz_plot",
            table=lambda: pd.DataFrame(
                {
                    "n": np.flatnonzero(view),
                    "t (s)": t[view].round(4),
                    "x[n]": x[view].round(4),
                    "s[n]": s[view].round(4),
                    "y[n]": y[view].round(4),
                }
            ),
        )

        snr_in = dsp.snr_db(s[sl], x[sl])
        snr_out = dsp.snr_db(s[sl], y[sl])
        idx = np.round(beats * cm.ECG_FS).astype(int)
        keep = float(np.mean(dsp.moving_average(s, M)[idx]) / np.mean(s[idx]))
        gain = "변화 없음" if np.isinf(snr_in) else f"{snr_out - snr_in:+.1f} dB".replace("-", "−")
        scores = st.container()
        reveal = st.checkbox("Peak Retention 계산 후 결과 보기", key="nz_reveal")
        with scores:
            ui.metrics(
                [
                    ("처리 전 SNR", ui.fmt_db(snr_in), "측정값 x[n]의 signal-to-noise ratio"),
                    ("처리 후 SNR", ui.fmt_db(snr_out), "결과 y[n]의 signal-to-noise ratio"),
                    ("SNR 변화", gain, "양수이면 좋아진 것입니다"),
                    (
                        "Peak Retention",
                        f"{100 * keep:.0f}%" if reveal else "? %",
                        "평균 후에도 남은 R Peak 높이의 비율입니다. 아래 노트 표에서 높이를 비교해 보세요.",
                    ),
                    ("창의 길이", f"{1000 * M / cm.ECG_FS:.0f} ms", f"M = {M} sample, fs = {cm.ECG_FS:.0f} Hz"),
                ]
            )
        st.caption("그림은 처음 3초입니다. SNR은 6초 기록에서 양 끝 20개씩을 빼고 계산합니다.")
        _ecg_readings(s, x, idx, sigma, seed)

        st.markdown("**최적의 창 길이 찾기** · 잡음이 줄어드는 만큼 왜곡은 얼마나 커질까요?")
        dist, resid, total = dsp.ma_tradeoff(s, sigma, cm.MA_SIZES, cm.ECG_MARGIN)
        k_best = int(np.argmin(total))
        k_now = int(np.searchsorted(cm.MA_SIZES, M))
        fig2 = theme.figure(height=320, xtitle="평균 창 길이 M (표본 수)", ytitle="평균 제곱 오차 (10⁻³ mV²)")
        theme.line(fig2, cm.MA_SIZES, 1e3 * resid, "남은 잡음 σ²/M", theme.RAW, fmt=".2f")
        theme.line(fig2, cm.MA_SIZES, 1e3 * dist, "신호 왜곡", theme.SIG, fmt=".2f")
        theme.line(fig2, cm.MA_SIZES, 1e3 * total, "합계 (기대 오차)", theme.OUT, width=2.6, fmt=".2f")
        theme.dots(fig2, [M], [1e3 * total[k_now]], "지금 M", theme.OUT, size=12, fmt=".2f", showlegend=False)
        theme.ref_vline(fig2, int(cm.MA_SIZES[k_best]), f"오차가 가장 작은 M = {cm.MA_SIZES[k_best]}")
        fig2.update_yaxes(rangemode="tozero")
        theme.show(
            fig2,
            "nz_tradeoff",
            table=lambda: pd.DataFrame(
                {
                    "M": cm.MA_SIZES,
                    "남은 noise": (1e3 * resid).round(3),
                    "distortion": (1e3 * dist).round(3),
                    "합계": (1e3 * total).round(3),
                }
            ),
        )
        st.caption(
            "'남은 noise'는 평균을 길게 낼수록 줄어들고, '신호 왜곡'은 평균이 signal 자체를 뭉개서 생기는 "
            "오차라서 반대로 커집니다. 둘의 '합계'가 가장 작은 곳이 가장 좋은 M입니다. 이 곡선은 noise를 무수히 "
            "다시 뽑았을 때의 평균값입니다."
        )
    ui.try_it(
        [
            "**M = 1**로 내려 보세요. 평균을 내지 않으므로 결과가 측정값과 똑같고 SNR 변화가 0입니다.",
            "M을 **7 근처**까지 올려 보세요. 들쭉날쭉함이 사라지고 처리 후 SNR이 크게 오릅니다.",
            "M을 **41**까지 올려 보세요. Noise는 더 줄지만 R peak가 주저앉아 SNR이 오히려 떨어집니다. "
            "노트 표에서 Peak Retention을 계산하고 ‘계산 후 결과 보기’를 눌러 확인하세요.",
            "σ를 0.30으로 키운 뒤 아래 곡선의 최솟값 위치를 보세요. Noise가 클수록 더 긴 평균이 유리합니다.",
            "'잡음 다시 뽑기'를 여러 번 눌러 보세요. 숫자는 조금씩 바뀌지만 경향은 그대로입니다.",
        ],
        key="denoise",
    )


# --------------------------------------------------------------------------
# How one output sample is made (client-side animation)
# --------------------------------------------------------------------------
def _window_animation(M: int) -> None:
    rng = np.random.default_rng(11)
    N = 36
    n = np.arange(N)
    s = 1.2 * np.sin(2 * np.pi * n / 30) + 0.4 * np.sin(2 * np.pi * n / 11)
    x = s + 0.45 * rng.standard_normal(N)
    window.animate(f"nz_window_{M}", x, M)


@st.fragment
def _window_demo() -> None:
    with ui.sim("평균 창이 한 칸씩 지나가는 모습", "window"):
        M = st.segmented_control(
            "평균 창 길이 M", [3, 5, 7, 9], default=5, key="nz_win_m", required=True, persist_state="session"
        )
        _window_animation(int(M))
        st.caption(
            "여기서는 ECG와 다른 36개 표본으로 창의 움직임을 연습합니다. 파란 띠를 화살표로 한 칸씩 옮겨 보세요. "
            "주황색 점은 창 안의 표본을 평균 낸 값입니다. 이 그림에서는 창이 온전히 들어가는 구간만 계산합니다."
        )


# --------------------------------------------------------------------------
# sigma^2 / M
# --------------------------------------------------------------------------
def _split_figure() -> None:
    t, s, x, _ = cm.ecg_case(0.12, seed=2, duration=2.4)
    w = x - s
    M = 9
    fig = theme.figure(
        height=380,
        rows=2,
        xtitle="시간 t (s)",
        row_titles=["Signal 부분 (mV)", "Noise 부분 (mV)"],
        vertical_spacing=0.12,
    )
    theme.line(fig, t, s, "평균 전", theme.RAW, row=1, unit="mV", width=1.6)
    theme.line(fig, t, dsp.moving_average(s, M), "평균 후 (M = 9)", theme.OUT, row=1, unit="mV")
    theme.line(fig, t, w, "평균 전", theme.RAW, row=2, unit="mV", width=1, showlegend=False)
    theme.line(fig, t, dsp.moving_average(w, M), "평균 후 (M = 9)", theme.OUT, row=2, unit="mV", showlegend=False)
    theme.show(fig, "nz_split")


@st.fragment
def _variance_demo() -> None:
    c1, c2 = st.columns([1, 2.2], vertical_alignment="center")
    with c1:
        M = st.select_slider(
            "평균 내는 개수 M", options=[1, 2, 4, 9, 16, 25, 49, 100], value=9, key="nz_var_m", persist_state="session"
        )
        sigma = 0.2
        rng = np.random.default_rng(5)
        trials = 20_000
        single = sigma * rng.standard_normal(trials)
        averaged = sigma * rng.standard_normal((trials, M)).mean(axis=1)
        st.metric("실험으로 잰 표준편차", f"{averaged.std():.4f} mV")
        st.metric("식이 말하는 값 σ/√M", f"{sigma / np.sqrt(M):.4f} mV")
    with c2:
        edges = np.linspace(-0.7, 0.7, 71)
        centers = 0.5 * (edges[:-1] + edges[1:])
        h1, _ = np.histogram(single, bins=edges, density=True)
        h2, _ = np.histogram(averaged, bins=edges, density=True)
        fig = theme.figure(height=300, xtitle="값 (mV)", ytitle="확률 밀도")
        theme.line(fig, centers, h1, "Noise sample 하나", theme.RAW, shape="hvh", fill="tozeroy", fmt=".2f")
        theme.line(fig, centers, h2, f"{M}개의 평균", theme.OUT, shape="hvh", fill="tozeroy", fmt=".2f")
        theme.show(fig, "nz_var_hist")
    st.caption(
        "표준편차 σ = 0.2 mV인 noise를 20,000번 뽑아 그린 histogram입니다. 평균을 낸 값의 분포가 0 근처로 "
        "좁게 모입니다. M을 4배로 하면 폭이 절반이 됩니다."
    )


# --------------------------------------------------------------------------
# Listen
# --------------------------------------------------------------------------
@st.fragment
def _listen() -> None:
    with ui.sim("Noise 낀 소리와 평균 낸 소리", "listen"):
        c1, c2 = st.columns(2)
        sigma = c1.slider("Noise 크기 σ", 0.02, 0.30, 0.12, 0.02, key="nz_au_sigma", persist_state="session")
        M = c2.slider("평균 창 길이 M (표본 수)", 1, 15, 5, 2, key="nz_au_m", persist_state="session")
        fs = 8000
        _, s = signals.melody(fs)
        rng = np.random.default_rng(21)
        x = s + sigma * rng.standard_normal(s.size)
        y = dsp.moving_average(x, M)
        a1, a2 = st.columns(2)
        a1.markdown("측정값 $x[n]$")
        a1.audio(signals.wav_bytes(x, fs), format="audio/wav")
        a2.markdown(f"결과 $y[n]$ (M = {M})")
        a2.audio(signals.wav_bytes(y, fs), format="audio/wav")
        ui.metrics(
            [
                ("처리 전 SNR", ui.fmt_db(dsp.snr_db(s, x))),
                ("처리 후 SNR", ui.fmt_db(dsp.snr_db(s, y))),
                ("창의 길이", f"{1000 * M / fs:.2f} ms", f"fs = {fs} Hz"),
            ]
        )
        st.caption(
            "M을 키우면 '쉬' 하는 noise가 줄어듭니다. 더 키우면 악기 소리의 높은 성분까지 깎여 소리가 먹먹해집니다. "
            "ECG에서 R peak가 주저앉은 것과 같은 distortion입니다. 재생 전에 음량을 확인하세요."
        )
        ui.data_note("합성 데이터: 음 네 개(C4, E4, G4, C5)에 white noise를 더했습니다. Sampling rate 8 kHz.")


# --------------------------------------------------------------------------
# Check questions
# --------------------------------------------------------------------------
Q_STD = quiz.Numeric(
    qid="l1_noise_std",
    prompt="표준편차가 $\\sigma = 0.2$ mV인 white noise를 $M = 16$ point moving average에 넣었습니다. "
    "Output에 남는 noise의 표준편차는 몇 mV입니까?",
    answer=0.05,
    tol=0.0006,
    unit="mV",
    step=0.01,
    fmt="%.3f",
    explain="분산이 $\\sigma^2/M$이므로 표준편차는 $\\sigma/\\sqrt{M} = 0.2/\\sqrt{16} = 0.05$ mV입니다.",
    hint="분산은 $M$배 줄고, 표준편차는 그 제곱근만큼 줄어듭니다.",
)
Q_WHY = quiz.Choice(
    qid="l1_noise_why",
    prompt="Moving average의 $M$을 키울수록 noise는 계속 줄어듭니다. 그런데도 simulator에서 $M$을 아주 크게 "
    "하면 처리 후 SNR이 다시 나빠졌습니다. 이유는 무엇입니까?",
    options=(
        "$M$이 커지면 noise의 분산이 $M$에 비례해서 다시 커지기 때문에",
        "창 안에 ECG의 빠르게 변하는 부분(R peak)까지 들어와 signal 자체가 평균에 섞여 뭉개지기 때문에",
        "$M$이 커지면 sampling rate가 낮아지기 때문에",
        "평균은 덧셈이 아니라 곱셈 연산이어서 오차가 누적되기 때문에",
    ),
    answer=1,
    explain="평균은 noise와 signal을 가리지 않고 창 안의 값을 모두 섞습니다. 창이 R peak의 폭보다 길어지면 "
    "peak가 주변의 낮은 값과 평균되어 낮아집니다. 이 distortion이 noise 감소분보다 커지는 순간부터 "
    "전체 오차가 늘어납니다.",
    hint="'봉우리 높이 보존' 값이 M에 따라 어떻게 변했는지 떠올려 보세요.",
    level="상",
)


def _hand_example() -> None:
    s = np.full(5, 2.0)
    w = np.array([2.0, -1.0, 2.0, 1.0, -2.0])
    x = s + w
    y = np.array([np.mean(x[n - 1 : n + 2]) for n in (1, 2, 3)])
    e_before = x[1:4] - s[1:4]
    e_after = y - s[1:4]
    mse_b, mse_a = np.mean(e_before**2), np.mean(e_after**2)
    st.markdown(
        "실제 값이 계속 $s[n] = 2$인데, noise 때문에 "
        f"$x[n] = \\{{{', '.join(f'{v:g}' for v in x)}\\}}$ ($n = 0, \\dots, 4$)이 측정되었습니다. "
        "3-point moving average $y[n] = \\tfrac{1}{3}(x[n-1] + x[n] + x[n+1])$를 $n = 1, 2, 3$에서 구하고, "
        "오차가 얼마나 줄었는지 확인해 보세요."
    )
    st.markdown("**1단계. 평균 계산**")
    st.latex(
        rf"y[1] = \frac{{{x[0]:g} + {x[1]:g} + {x[2]:g}}}{{3}} = {y[0]:.3f}, \quad "
        rf"y[2] = \frac{{{x[1]:g} + {x[2]:g} + {x[3]:g}}}{{3}} = {y[1]:.3f}, \quad "
        rf"y[3] = \frac{{{x[2]:g} + {x[3]:g} + {x[4]:g}}}{{3}} = {y[2]:.3f}"
    )
    st.markdown("**2단계. 실제 값 2와의 오차 비교**")
    st.dataframe(
        pd.DataFrame(
            {
                "n": [1, 2, 3],
                "측정값 x[n]": x[1:4],
                "처리 전 오차 x[n] − 2": e_before,
                "결과 y[n]": y.round(3),
                "처리 후 오차 y[n] − 2": e_after.round(3),
            }
        ),
        hide_index=True,
    )
    st.markdown("**3단계. 평균 제곱 오차와 SNR**")
    st.latex(
        rf"\text{{처리 전: }}\tfrac{{1}}{{3}}\left[({e_before[0]:g})^2 + ({e_before[1]:g})^2 + ({e_before[2]:g})^2\right] = {mse_b:.3f}"
        rf"\qquad \text{{처리 후: }}\tfrac{{1}}{{3}}\left[({e_after[0]:.3f})^2 + ({e_after[1]:.3f})^2 + ({e_after[2]:.3f})^2\right] = {mse_a:.3f}"
    )
    snr_b = 10 * np.log10(4.0 / mse_b)
    snr_a = 10 * np.log10(4.0 / mse_a)
    st.markdown(
        f"Signal의 power는 $2^2 = 4$이므로 SNR은 처리 전 $10\\log_{{10}}(4/{mse_b:.3f}) = {snr_b:.1f}$ dB, "
        f"처리 후 $10\\log_{{10}}(4/{mse_a:.3f}) = {snr_a:.1f}$ dB입니다. 약 {snr_a - snr_b:.1f} dB 좋아졌습니다. "
        f"식이 말하는 평균적인 개선량은 $10\\log_{{10}}3 = {10 * np.log10(3):.1f}$ dB인데, sample이 3개뿐이라 "
        "정확히 같지는 않습니다. Sample이 많아질수록 이 값에 가까워집니다."
    )


def render() -> None:
    ui.key_idea(
        "**평균을 많이 낼수록 좋을까요?** 이웃한 전압을 평균 내면 무작위로 섞인 잡음이 줄어듭니다. "
        "하지만 평균에 쓰는 구간이 길어지면 심장이 뛸 때 생기는 뾰족한 봉우리까지 낮아집니다.",
        key="noise",
    )

    ui.heading("들쭉날쭉한 ECG에서 박동 구별하기", "개념")
    st.markdown(
        "심전도(ECG)를 잴 때는 근육의 움직임이나 주변 전자 기기의 영향도 기록됩니다. "
        "여기서는 그 영향을 **잡음**(noise)이라고 부릅니다. 먼저 측정값을 두 부분으로 나눠 봅시다."
    )
    ui.formula(
        r"x[n] = s[n] + w[n]",
        key="noise_model",
        symbols={
            "x[n]": "측정값 (우리가 가진 것)",
            "s[n]": "원래 심전도 신호. 짧은 구간에서는 값이 비슷하다고 가정",
            "w[n]": "잡음. 이 실험에서는 평균이 0이고 표본마다 독립이며 표준편차가 $\\sigma$라고 가정 (white noise)",
        },
    )
    _model_diagram()
    st.markdown(
        "가까운 시점의 신호는 비슷하지만 잡음은 위아래로 튑니다. 그래서 이웃한 측정값을 평균 내면 "
        "신호는 대체로 남고 양수와 음수인 잡음은 일부 상쇄됩니다. 이 계산을 한 칸씩 옮겨 가며 반복하는 것이 "
        "**이동평균**(moving average)입니다."
        "\n\n먼저 창 길이를 **1 → 7 → 41**로 바꿔 보세요. 잔떨림과 봉우리 높이를 비교합니다. "
        "여기서 **신호 대 잡음비**(SNR)는 결과가 원래 신호에 가까울수록 커집니다."
    )
    _denoise()

    ui.heading("이동평균을 식으로 읽기", "수식")
    st.markdown(
        "앞에서 배운 이동평균은 현재와 과거의 값만 썼습니다. 여기서는 이미 기록한 심전도를 다루므로, 현재 표본 $n$의 양쪽에서 $L$개씩 가져와 모두 $M = 2L + 1$개를 평균 냅니다."
    )
    ui.formula(
        r"y[n] = \frac{1}{M}\sum_{k=-L}^{L} x[n-k], \qquad M = 2L + 1",
        key="ma",
        symbols={
            "M": "평균 내는 sample 수 (창의 길이). 홀수",
            "L": "창이 한쪽으로 뻗는 길이. $M = 7$이면 $L = 3$",
            "y[n]": "$x[n-L]$부터 $x[n+L]$까지의 평균",
        },
    )
    _window_demo()

    ui.heading("잡음의 분산이 σ²/M으로 줄어드는 이유", "수식")
    with ui.step(1, "Output을 signal 부분과 noise 부분으로 나눈다", "nz1"):
        st.markdown("$x[n] = s[n] + w[n]$을 moving average 식에 넣으면 합이 둘로 갈라집니다.")
        st.latex(
            r"y[n] = \underbrace{\frac{1}{M}\sum_{k=-L}^{L} s[n-k]}_{\text{평균 낸 signal}}"
            r" \;+\; \underbrace{\frac{1}{M}\sum_{k=-L}^{L} w[n-k]}_{\text{평균 낸 noise}}"
        )
        st.markdown(
            "그래서 두 부분을 따로 생각해도 됩니다. 아래 그림에서 위쪽은 signal만, 아래쪽은 noise만 평균 낸 것입니다. "
            "Signal은 R peak 말고는 거의 그대로이고, noise는 눈에 띄게 작아졌습니다."
        )
        _split_figure()
    with ui.step(2, "평균 낸 noise의 분산을 계산한다", "nz2"):
        st.markdown(
            "분산의 두 가지 성질을 씁니다. 상수 $a$를 곱하면 분산은 $a^2$배가 되고, 서로 독립인 값들의 합의 분산은 "
            "각 분산의 합입니다. $w[n]$들은 독립이고 분산이 모두 $\\sigma^2$이므로"
        )
        st.latex(
            r"\operatorname{Var}\!\left[\frac{1}{M}\sum_{k=-L}^{L} w[n-k]\right]"
            r" = \frac{1}{M^2}\sum_{k=-L}^{L}\operatorname{Var}\big[w[n-k]\big]"
            r" = \frac{1}{M^2}\cdot M\sigma^2 = \frac{\sigma^2}{M}"
        )
        st.markdown("정말 그런지 숫자를 뽑아서 확인해 보세요.")
        _variance_demo()
    with ui.step(3, "결론을 SNR로 옮긴다", "nz3"):
        st.markdown(
            "Noise의 분산(power)이 $M$배 줄고 signal이 그대로라면, signal과 noise의 power 비율은 $M$배 좋아집니다. "
            "이 비율을 dB로 나타낸 것이 **SNR** (signal-to-noise ratio)입니다."
        )
        ui.formula(
            r"\mathrm{SNR} = 10\log_{10}\frac{\sum_n s[n]^2}{\sum_n \big(x[n]-s[n]\big)^2}\ \text{dB},"
            r"\qquad \text{moving average의 개선량} \le 10\log_{10} M\ \text{dB}",
            key="snr",
        )
        gains = "\n".join(f"| {M} | {1 / np.sqrt(M):.3f}배 | {10 * np.log10(M):.1f} dB |" for M in (4, 9, 16, 100))
        st.markdown(
            "| $M$ | Noise 표준편차 | SNR 개선 (최대) |\n|---|---|---|\n" + gains + "\n\n"
            "'최대'라고 쓴 이유는 signal이 전혀 뭉개지지 않을 때의 값이기 때문입니다. 위 simulator에서 본 것처럼 "
            "실제로는 $M$이 커지면 signal distortion이 생겨 이득이 줄어듭니다."
        )

    ui.heading("귀로 확인하기", "Simulator")
    _listen()

    ui.heading("예제", "예제")
    with ui.example("예제. 3-point moving average를 손으로 계산하기", expanded=True):
        _hand_example()

    ui.heading("확인 문제", "확인")
    quiz.ask(Q_STD)
    quiz.ask(Q_WHY)
