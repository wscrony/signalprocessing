"""Lecture 1, section 4: problem 2 - correcting distortion."""

from __future__ import annotations

from base64 import b64encode
from io import BytesIO

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image

from lectures.lec01 import checkpoint, echo_steps, inverse_demo, pattern_lab, pixel_lab, stripe_lab
from lectures.lec01 import common as cm
from sp import dsp, quiz, signals, theme, ui

NOISE_LEVELS = [0.0, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05]
LAMBDAS = [1e-6, 1e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1]


def _fmt_lambda(v: float) -> str:
    return f"{v:.0e}".replace("e-0", "e-")


@st.fragment
def _echo() -> None:
    fs = 8000
    with ui.sim("메아리를 더한 뒤 빼 보기", "echo"):
        c1, c2, c3 = st.columns([1, 1, 1.1], vertical_alignment="bottom")
        d_ms = c1.slider("Echo Delay τ (ms)", 100, 400, 250, 10, key="ec_d", persist_state="session")
        a = c2.slider("메아리 세기 a", 0.2, 0.9, 0.6, 0.05, key="ec_a", persist_state="session")
        exact = c3.toggle("Echo의 D와 a를 정확히 안다", value=True, key="ec_exact", persist_state="session")
        if exact:
            d_hat_ms, a_hat = d_ms, a
        else:
            g1, g2, _ = st.columns([1, 1, 1.1])
            d_hat_ms = g1.slider("내가 가정한 지연 (ms)", 100, 400, 250, 10, key="ec_dh", persist_state="session")
            a_hat = g2.slider("내가 가정한 세기", 0.2, 0.9, 0.6, 0.05, key="ec_ah", persist_state="session")
        D, D_hat = int(d_ms * fs / 1000), int(d_hat_ms * fs / 1000)

        t, x = signals.melody(fs)
        y = dsp.add_echo(x, a, D)
        xh = dsp.remove_echo(y, a_hat, D_hat)

        step = 4  # plot every 4th sample: enough to see the envelope
        fig = theme.figure(
            height=440,
            rows=3,
            legend=False,
            xtitle="시간 t (s)",
            row_titles=["원래 x[n]", "Echo 낀 y[n]", "보정 결과"],
            vertical_spacing=0.07,
        )
        theme.line(fig, t[::step], x[::step], "원래 x[n]", theme.SIG, row=1, width=1.2)
        theme.line(fig, t[::step], y[::step], "Echo 낀 y[n]", theme.RAW, row=2, width=1.2)
        theme.line(fig, t[::step], xh[::step], "보정 결과", theme.OUT, row=3, width=1.2)
        fig.update_yaxes(range=[-1.6, 1.6])
        theme.show(fig, "ec_plot")

        a1, a2, a3 = st.columns(3)
        a1.markdown("원래 소리")
        a1.audio(signals.wav_bytes(x, fs), format="audio/wav")
        a2.markdown("Echo 낀 소리")
        a2.audio(signals.wav_bytes(y, fs), format="audio/wav")
        a3.markdown("보정한 소리")
        a3.audio(signals.wav_bytes(xh, fs), format="audio/wav")

        err_before, err_after = dsp.rmse(y, x), dsp.rmse(xh, x)
        ui.metrics(
            [
                ("보정 전 오차 (RMS)", f"{err_before:.3f}"),
                ("보정 후 오차 (RMS)", f"{err_after:.3f}"),
                ("판정", "완전히 복원" if err_after < 1e-9 else ("개선" if err_after < err_before else "오히려 악화")),
            ]
        )
        ui.data_note("합성 데이터: 음 네 개(C4, E4, G4, C5). Sampling rate 8 kHz. 재생 전에 음량을 확인하세요.")
        st.markdown(
            f"**노트 7쪽 · Delay 단위 바꾸기**　현재 {d_ms} ms × {fs:,} Hz ÷ 1,000 = {D:,} samples입니다. "
            "손으로 계산하는 짧은 예제에서는 따로 $D=2$, $a=0.6$, $y=[1,0,0.6,0,0]$을 씁니다. "
            "$n<0$의 값은 0입니다. $n=4$에서 두 칸 전의 Estimate와 두 칸 전의 관측값을 각각 써 보세요."
        )
    ui.try_it(
        [
            "먼저 세 소리를 차례로 들어 보세요. 'D와 a를 정확히 안다'가 켜져 있으면 보정한 소리는 원래 소리와 "
            "완전히 같고, 보정 후 오차가 0입니다.",
            "스위치를 끄고 **가정한 지연**만 실제와 다르게 해 보세요. Echo가 지워지지 않고, 엉뚱한 자리에 새 "
            "echo가 생깁니다.",
            "지연은 맞추고 **가정한 세기**만 틀리게 해 보세요. Echo가 작아지기는 하지만 남습니다.",
        ],
        key="echo",
    )


# --------------------------------------------------------------------------
# 2-D: blurred image
# --------------------------------------------------------------------------
def _before_after(observed: np.ndarray, restored: np.ndarray) -> None:
    """Compare the two arrays at matching pixel locations, including on phones."""

    def png(values: np.ndarray) -> str:
        buf = BytesIO()
        Image.fromarray(np.rint(255 * values).astype(np.uint8)).save(buf, format="PNG")
        return b64encode(buf.getvalue()).decode("ascii")

    st.html(
        f"""
        <div class="l1-compare">
          <div class="l1-split">
            <img alt="복원한 시력표" src="data:image/png;base64,{png(restored)}">
            <img alt="흐리게 관측한 시력표" src="data:image/png;base64,{png(observed)}">
            <i aria-hidden="true">↔</i>
            <input type="range" aria-label="왼쪽의 관측 영상과 오른쪽의 복원 영상 비교" min="0" max="100" value="50">
          </div>
          <div class="l1-caption"><span>관측</span>경계선을 끌어 비교하세요<span>복원</span></div>
        </div>
        <script>
        (() => {{
          const box = document.currentScript.parentNode.querySelector('.l1-split');
          const slider = box.querySelector('input');
          function update() {{
            box.style.setProperty('--split', slider.value+'%');
            slider.setAttribute('aria-valuetext', '관측 '+slider.value+'%, 복원 '+(100-slider.value)+'%');
          }}
          slider.addEventListener('input', update);
          update();
        }})();
        </script>""",
        unsafe_allow_javascript=True,
    )


@st.fragment
def _deblur() -> None:
    with ui.sim("흐려진 시력표 복원하기", "deblur"):
        c1, c2, c3 = st.columns([1.15, 1, 1], vertical_alignment="top")
        kind_label = c1.segmented_control(
            "흐림의 종류",
            ["초점 흐림", "흔들림"],
            default="초점 흐림",
            key="db_kind",
            required=True,
            persist_state="session",
        )
        kind = "motion" if kind_label == "흔들림" else "gaussian"
        if kind == "gaussian":
            size = c2.slider(
                "흐림 크기 (pixel)",
                0.5,
                4.0,
                2.0,
                0.25,
                key="db_size_g",
                persist_state="session",
                help="점 하나가 퍼지는 Gaussian의 표준편차",
            )
        else:
            size = float(
                c2.slider(
                    "흔들린 거리 (pixel)",
                    3,
                    25,
                    11,
                    2,
                    key="db_size_m",
                    persist_state="session",
                    help="노출 중에 카메라가 가로로 움직인 거리",
                )
            )
        noise = c3.select_slider(
            "잡음 크기 σ (밝기 0~1 기준)", NOISE_LEVELS, value=0.002, key="db_noise", persist_state="session"
        )

        d1, d2, d3 = st.columns([1.15, 1, 1], vertical_alignment="top")
        method = d1.segmented_control(
            "복원 방법",
            ["역필터", "정규화 역필터"],
            default="정규화 역필터",
            key="db_method",
            required=True,
            persist_state="session",
        )
        regularized = method == "정규화 역필터"
        lam = 0.0
        if regularized:
            lam = d2.select_slider(
                "정규화 세기 λ", LAMBDAS, value=1e-3, format_func=_fmt_lambda, key="db_lam", persist_state="session"
            )
        exact = d3.toggle("흐림 크기를 정확히 안다", value=True, key="db_exact", persist_state="session")
        assumed = size
        if not exact:
            if kind == "gaussian":
                assumed = d3.slider("가정한 흐림 크기", 0.5, 4.0, 2.0, 0.25, key="db_as_g", persist_state="session")
            else:
                assumed = float(d3.slider("가정한 흔들린 거리", 3, 25, 11, 2, key="db_as_m", persist_state="session"))

        f, g = cm.blur_case(kind, size, noise, 1)
        fh = cm.restore_case(kind, size, noise, 1, assumed, lam)
        g_show, fh_show = np.clip(g, 0, 1), np.clip(fh, 0, 1)

        st.markdown(
            "**글자를 몇 번째 줄까지 읽을 수 있나요?** 복원 전후에 가는 줄무늬가 얼마나 또렷한지도 비교해 보세요."
        )
        ref, comparison = st.columns(2)
        ref.image(f, width="stretch", caption="원본 · 실험에서만 알 수 있는 기준")
        with comparison:
            _before_after(g_show, fh_show)
        st.caption("PSNR은 원본과 얼마나 비슷한지를 나타냅니다. 값이 클수록 픽셀 밝기의 평균 제곱 오차가 작습니다.")

        psnr_g, psnr_fh = dsp.psnr_db(f, g_show), dsp.psnr_db(f, fh_show)
        ui.metrics(
            [
                ("관측 영상의 PSNR", f"{psnr_g:.1f} dB", "원본과 얼마나 가까운지. 클수록 좋습니다"),
                ("복원 결과의 PSNR", f"{psnr_fh:.1f} dB"),
                (
                    "복원의 효과",
                    f"{psnr_fh - psnr_g:+.1f} dB".replace("-", "−"),
                    "음수이면 복원 후 원본과의 차이가 커졌습니다",
                ),
            ]
        )

        st.markdown("**한 줄만 잘라서 보기**")
        m = st.slider("가로줄(row) 번호 m", 0, f.shape[0] - 1, 70, key="db_row", persist_state="session")
        n = np.arange(f.shape[1])
        fig = theme.figure(height=300, xtitle="세로줄(column) 번호 n", ytitle=f"밝기 (m = {m})")
        theme.line(fig, n, g_show[m], "관측 g", theme.RAW, width=1.4, fmt=".2f")
        theme.line(fig, n, f[m], "원본 f", theme.SIG, fmt=".2f")
        theme.line(fig, n, fh_show[m], "복원 결과", theme.OUT, fmt=".2f")
        fig.update_yaxes(range=[-0.08, 1.12])
        theme.show(fig, "db_row_plot")

        if regularized:
            st.markdown("**λ를 얼마로 해야 하나**")
            psnrs = [
                dsp.psnr_db(f, np.clip(cm.restore_case(kind, size, noise, 1, assumed, lv), 0, 1)) for lv in LAMBDAS
            ]
            fig2 = theme.figure(
                height=280, xtitle="정규화 세기 λ", ytitle="복원 결과의 PSNR (dB)", legend=False, hover="closest"
            )
            theme.line(fig2, LAMBDAS, psnrs, "PSNR", theme.OUT, fmt=".1f", unit="dB")
            theme.dots(fig2, [lam], [psnrs[LAMBDAS.index(lam)]], "지금 λ", theme.OUT, size=12, fmt=".1f", unit="dB")
            theme.ref_hline(fig2, psnr_g, f"관측 image {psnr_g:.1f} dB", position="top left")
            fig2.update_xaxes(
                type="log", tickvals=LAMBDAS, ticktext=[_fmt_lambda(v) for v in LAMBDAS], range=[-6.25, -0.75]
            )
            theme.show(
                fig2,
                "db_lam_plot",
                table=lambda: pd.DataFrame({"λ": [_fmt_lambda(v) for v in LAMBDAS], "PSNR (dB)": np.round(psnrs, 2)}),
            )
            st.caption(
                "λ가 너무 작으면 noise가 증폭되고, 너무 크면 blur가 덜 풀리고 전체 밝기도 조금 줄어듭니다. "
                "가운데 어딘가가 가장 좋습니다. Noise 제거에서 M을 고를 때와 같은 구조입니다."
            )
        ui.data_note(
            "합성 사진의 위아래와 좌우가 이어진다고 가정하고, Fourier Transform을 빠르게 계산하는 "
            "Fast Fourier Transform (FFT)을 썼습니다."
        )
    ui.try_it(
        [
            "Noise를 **0**으로 두고 **역필터**를 고르세요. 흐림 크기가 2 이하라면 원본과 구별할 수 없을 만큼 돌아옵니다. "
            "Blur의 규칙을 정확히 알면 되돌릴 수 있습니다. (크기를 3 이상으로 키우면 noise가 0이어도 흐트러집니다. "
            "컴퓨터 계산의 아주 작은 반올림 오차마저 증폭되기 때문입니다.)",
            "흐림 크기를 2로 두고 noise만 **0.001**로 올려 보세요. 눈에 보이지도 않는 noise인데 역필터 결과는 완전히 "
            "망가집니다.",
            "**정규화 역필터**로 바꾸고 λ를 움직여 PSNR이 가장 높은 곳을 찾으세요. 글자가 몇째 줄까지 읽히나요?",
            "'흐림 크기를 정확히 안다'를 끄고 **가정한 흐림 크기**를 실제보다 크게 잡아 보세요. 글자 둘레에 "
            "물결무늬(ringing)가 생깁니다. Model이 틀리면 결과도 틀립니다.",
            "흐림의 종류를 **흔들림**으로 바꿔 같은 실험을 해 보세요.",
        ],
        key="deblur",
    )


@st.fragment
def _gain_demo() -> None:
    c1, c2 = st.columns([1, 2.4], vertical_alignment="center")
    with c1:
        sb = st.slider("흐림 크기 (pixel)", 0.5, 4.0, 2.0, 0.25, key="db_gain_size", persist_state="session")
        lam = st.select_slider(
            "정규화 세기 λ", LAMBDAS, value=1e-3, format_func=_fmt_lambda, key="db_gain_lam", persist_state="session"
        )
    w = 320
    psf = dsp.gaussian_psf((1, w), sb)
    H = np.abs(np.fft.fft(psf[0]))[: w // 2 + 1]
    freq = np.arange(w // 2 + 1) / w
    inv = 1.0 / np.maximum(H, 1e-12)
    reg = H / (H**2 + lam)
    with c2:
        fig = theme.figure(
            height=330, xtitle="무늬의 촘촘함 (cycle/pixel). 오른쪽일수록 가는 무늬", ytitle="곱해지는 배율"
        )
        theme.line(fig, freq, H, "Blur가 곱하는 배율 |H|", theme.SIG, fmt=".2e")
        theme.line(fig, freq, inv, "역필터가 곱하는 배율 1/|H|", theme.RAW, fmt=".2e")
        theme.line(fig, freq, reg, "정규화 역필터가 곱하는 배율", theme.OUT, fmt=".2e")
        fig.update_yaxes(type="log", range=[-6, 9], dtick=3, exponentformat="power", zeroline=False)
        theme.show(fig, "db_gain_plot")
    with c1:
        st.metric("역필터의 최대 배율", f"{inv.max():.1e}".replace("e+0", "e+").replace("e+", " × 10^"))
        st.metric("정규화 역필터의 최대 배율", f"{reg.max():.1f}")


Q_ECHO = quiz.Numeric(
    qid="l1_dist_echo",
    prompt="전화선의 echo가 $y[n] = x[n] + 0.5\\,x[n-2]$로 생기고, 관측값이 "
    "$y[n] = \\{2,\\ 4,\\ 1,\\ 0\\}$ ($n = 0, \\dots, 3$)입니다. $n < 0$에서 $x[n] = 0$이라 할 때, "
    "보정식 $\\hat{x}[n] = y[n] - 0.5\\,\\hat{x}[n-2]$로 구한 $\\hat{x}[3]$은 얼마입니까?",
    answer=-2.0,
    tol=0.01,
    step=0.5,
    fmt="%.2f",
    explain="앞에서부터 차례로 구합니다. $\\hat{x}[0] = 2$, $\\hat{x}[1] = 4$, "
    "$\\hat{x}[2] = 1 - 0.5 \\times 2 = 0$, $\\hat{x}[3] = 0 - 0.5 \\times 4 = -2$입니다.",
    hint="$\\hat{x}[3]$을 구하려면 $\\hat{x}[1]$이 먼저 필요합니다.",
)
Q_INVERSE = quiz.Choice(
    qid="l1_dist_inverse",
    prompt="Blur의 규칙을 정확히 아는데도, 관측에 아주 작은 noise만 있으면 역필터의 결과가 완전히 망가졌습니다. "
    "가장 알맞은 설명은 무엇입니까?",
    options=(
        "Noise가 있으면 blur의 규칙 자체가 바뀌기 때문에",
        "Blur가 거의 0배로 줄여 놓은 가는 무늬를 되살리려고 아주 큰 수를 곱하는데, 그때 같은 자리의 noise도 "
        "함께 커지기 때문에",
        "역필터는 image의 평균 밝기를 보존하지 못하기 때문에",
        "Noise는 평균이 0이라 역필터를 지나면 저절로 사라져야 하는데 계산 오차가 생겼기 때문에",
    ),
    answer=1,
    explain="Blur는 가는 무늬를 $|H| \\approx 0$배로 줄입니다. 역필터는 이를 되돌리려고 $1/|H|$라는 큰 수를 "
    "곱하는데, 관측값은 '줄어든 signal + noise'이므로 noise도 같은 배율로 커집니다. 정규화는 이 배율에 "
    "상한을 두어 noise 증폭을 막는 대신 가는 무늬를 일부 포기합니다.",
    hint="위쪽 ‘더 살펴보기’ 그래프에서 역필터 곡선의 오른쪽 끝을 보세요.",
    level="상",
)


def _hand_example() -> None:
    x = np.array([1.0, 2.0, 0.0, -1.0, 0.0, 0.0])
    a, D = 0.5, 2
    y = dsp.add_echo(x, a, D)
    xh = dsp.remove_echo(y, a, D)
    st.markdown(
        "어떤 통신 선로가 $y[n] = x[n] + 0.5\\,x[n-2]$라는 echo를 만듭니다. 보낸 signal이 "
        f"$x[n] = \\{{{', '.join(f'{v:g}' for v in x)}\\}}$ ($n = 0, \\dots, 5$)일 때 받은 signal $y[n]$을 구하고, "
        "거기서 다시 $x[n]$을 되찾아 보세요. $n < 0$에서는 모든 값이 0입니다."
    )
    st.markdown("**1단계. Echo 넣기** ($y[n] = x[n] + 0.5\\,x[n-2]$)")
    st.dataframe(
        pd.DataFrame({"n": np.arange(6), "x[n]": x, "0.5·x[n−2]": a * dsp.delay(x, D), "y[n]": y}),
        hide_index=True,
    )
    st.markdown(
        "**2단계. 식을 뒤집기.** $y[n] = x[n] + 0.5\\,x[n-2]$를 $x[n]$에 대해 풀면 "
        "$x[n] = y[n] - 0.5\\,x[n-2]$입니다. 오른쪽의 $x[n-2]$는 두 칸 전에 이미 구한 값이므로, 앞에서부터 "
        "차례로 계산할 수 있습니다."
    )
    st.latex(r"\hat{x}[n] = y[n] - 0.5\,\hat{x}[n-2]")
    rows = []
    for k in range(6):
        prev = xh[k - 2] if k >= 2 else 0.0
        rows.append({"n": k, "y[n]": y[k], "x̂[n−2]": prev, "x̂[n] = y[n] − 0.5·x̂[n−2]": xh[k]})
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.markdown(
        "마지막 열이 처음의 $x[n]$과 똑같습니다. Echo를 만든 규칙($a = 0.5$, $D = 2$)을 **정확히 알았기 때문에** "
        "완전히 되돌릴 수 있었습니다. 이 규칙이 바로 distortion의 model입니다."
    )


def _photo_model() -> None:
    ui.heading("검정과 흰색 사이에 회색이 생긴 이유", "개념")
    st.markdown(
        "사진은 작은 칸인 **Pixel**마다 밝기를 적은 **Signal**입니다. 검정은 0, 흰색은 1로 표시해 볼게요. "
        "한 점의 빛이 이웃으로 퍼져 경계가 흐려지는 현상을 **Blur**라고 합니다."
    )
    stripe_lab.render()
    st.markdown(
        "점 하나가 어디에 얼마나 퍼지는지 나타내는 모양을 **Point Spread Function** (PSF)이라고 부릅니다. "
        "같은 규칙을 모든 점에 적용해 겹치는 빛을 더하는 계산이 **Convolution**입니다."
    )
    psf_g = dsp.psf_preview(dsp.gaussian_psf((64, 64), 2.0), 8)
    psf_m = dsp.psf_preview(dsp.motion_psf((64, 64), 11), 8)
    with st.container(key="psf-demo"):
        p1, p2, p3 = st.columns([1, 1, 3], vertical_alignment="center")
        p1.image(np.kron(psf_g / psf_g.max(), np.ones((8, 8))), caption="초점이 빗나간 점", width="stretch")
        p2.image(np.kron(psf_m / psf_m.max(), np.ones((8, 8))), caption="가로로 흔들린 점", width="stretch")
        p3.markdown(
            "첫 그림은 중앙이 가장 밝고 멀어질수록 어두운 **Gaussian Blur**입니다. "
            "두 번째는 촬영 중 카메라가 움직여 점이 선으로 늘어진 **Motion Blur**입니다. "
            "같은 글자도 어느 쪽으로 퍼졌는지에 따라 복원 방법이 달라집니다."
        )
    ui.heading("노트 06B · 2D 사진에서 한 칸 계산하기", "예제")
    st.markdown(
        "이제 8행 × 8열 사진입니다. 왼쪽 위를 [0, 0]으로 세고 [행 m, 열 n]으로 위치를 표시합니다. "
        "원본의 각 칸을 f, 흐려진 값을 b, 센서가 더한 Noise를 w, 최종 관측값을 g라고 부르겠습니다. "
        "첫 실험의 ‘강하게’ 설정인 ¼, ½, ¼로 좌우를 섞고 같은 비율로 위아래도 섞습니다. "
        "가운데 칸의 비율은 ½ × ½ = 4/16이고 대각선은 ¼ × ¼ = 1/16입니다."
    )
    pixel_lab.render()
    st.markdown(
        "모든 칸에서 이렇게 이웃의 밝기를 섞는 일을 별표로 줄여 씁니다. **h**는 방금 쓴 아홉 개의 비율입니다. "
        "같은 위치에 Noise를 더하면 관측 사진이 됩니다."
    )
    st.latex(r"g=h*f+w")
    with st.expander("식으로 읽기 · 이웃의 밝기를 얼마나 가져올까요?"):
        st.markdown(
            "사진의 세로와 가로 위치를 $m,n$으로 씁니다. $f$는 원본, $g$는 관측 사진, $w$는 더해진 Noise입니다. "
            "$h[i,j]$는 세로로 $i$칸, 가로로 $j$칸 떨어진 점에서 오는 빛의 비율이고, 비율의 합은 1입니다. "
            "$\\sum$는 각 점에서 온 양을 모두 더하라는 기호입니다."
        )
        st.latex(r"g[m,n]=\sum_i\sum_j h[i,j]\,f[m-i,n-j]+w[m,n]")
        st.markdown(
            "이 식을 짧게 쓰면 $g=h*f+w$입니다. 여기서 $*$는 방금 한 Convolution입니다. "
            "한 줄에서 왼쪽, 가운데, 오른쪽을 ¼, ½, ¼씩 섞은 것도 같은 계산입니다."
        )


def _undo_one_pattern() -> None:
    pattern_lab.render()
    st.markdown(
        "실제로는 찍힌 사진에서 **G**를 구하고, 카메라를 미리 시험하거나 흐림을 추정해 **H**를 얻습니다. "
        "원래 무늬 **F**와 이번에 더해진 **W**는 모릅니다. 지금부터 H는 알고 있다고 가정합니다."
    )
    with ui.step(2, "절반으로 줄어든 값을 어떻게 되돌릴까요?", "inverse-photo"):
        st.markdown(
            "먼저 Noise가 없다고 놓습니다. 원래 크기의 절반이 0.30이면 원래 크기는 0.60입니다. "
            "같은 계산을 문자로 쓰려면 양변을 H로 나눕니다."
        )
        st.latex(r"\begin{aligned}0.50\,F&=0.30\\ F&=0.30/0.50=0.60\end{aligned}")
        st.latex(r"HF=G \ \Rightarrow\ F=G/H \quad(H\ne 0)")
        st.markdown(
            "입력값을 다른 값으로 바꾸는 계산 규칙을 **Filter**라고 합니다. "
            "앞에서 일어난 변화를 거꾸로 푸는 규칙이 **Inverse Filter** (역필터)입니다. "
            "실제 사진에서는 이렇게 얻은 값이 원본과 다를 수 있어 **Estimate**라고 하고, $\\hat F$처럼 표시합니다."
        )
    inverse_demo.render()
    with ui.step(3, "같은 0.32가 두 방법으로 나옵니다", "unknown-noise"):
        st.latex(r"0.50\times0.60+0.02=0.32")
        st.latex(r"0.50\times0.64+0=0.32")
        st.markdown(
            "두 경우 모두 관측값을 0.50으로 나누면 0.64입니다. 첫 번째 경우에는 0.04만큼 틀립니다. "
            "만약 Noise까지 따로 알았다면 $F=(G-W)/H$로 풀 수 있었겠죠. "
            "W를 모르는 채로 나눌 때 어떤 일이 일어나는지 식에 넣어 봅시다."
        )
        st.latex(r"\hat F=\frac{G}{H}=\frac{HF+W}{H}=F+\frac{W}{H}")
        st.markdown(
            "**H = 0**이면 원래 무늬의 정보가 사라져 나눌 수 없습니다. "
            "검정과 흰색이 모두 회색으로 바뀐 경우가 그 예입니다. "
            "**H가 0에 가까우면** 작은 Noise도 크게 증폭됩니다."
        )


def _regularization() -> None:
    with ui.step(4, "너무 큰 배율을 어떻게 줄일까요?", "limit-amplification"):
        st.markdown(
            "관측값에 곱하는 수를 **Gain**이라고 합니다. 0.50으로 나누면 Gain은 2입니다. "
            "0.01로 나누면 100이 됩니다. 글자도, 더해진 Noise도 이 배율로 커집니다."
        )
        st.markdown(
            "Noise를 지나치게 키우지 않도록 복원 규칙에 제약을 주는 방법을 **Regularization** (정규화)이라고 합니다. "
            "여기서는 배율을 분수로 다시 쓴 뒤 분모에 우리가 정하는 양수 **λ** (lambda)를 더합니다. "
            "화살표 오른쪽은 새로 선택한 규칙입니다."
        )
        st.latex(r"\frac{1}{H}=\frac{H}{H^2}\qquad\longrightarrow\qquad\frac{H}{H^2+\lambda}")
        st.markdown(
            "이 규칙이 **Regularized Inverse Filter** (정규화 역필터)입니다. 같은 0.001을 더해도 분모가 0.25라면 변화가 작지만 "
            "분모가 0.0001이면 11배가 됩니다. 그래서 원래 크게 증폭될 무늬에서 Gain이 특히 많이 줄어듭니다."
        )
        with st.expander("왜 분모에 더할까요? · 원본 후보에 점수 매기기"):
            st.markdown(
                "원래 크기의 후보를 $z$라 두면 다시 흐리게 만든 값은 $Hz$입니다. 관측과의 차이를 제곱한 "
                "$(Hz-G)^2$에, 후보 자체가 지나치게 클 때의 비용 $\\lambda z^2$을 더합니다. 작은 점수가 좋습니다."
            )
            st.latex(r"(Hz-G)^2+\lambda z^2=(H^2+\lambda)z^2-2HGz+G^2")
            st.markdown("같은 식을 하나의 제곱과 나머지로 묶어 보면 다음과 같습니다.")
            st.latex(r"(H^2+\lambda)\left(z-\frac{HG}{H^2+\lambda}\right)^2+\frac{\lambda G^2}{H^2+\lambda}")
            st.markdown(
                "마지막 항은 후보를 바꿔도 그대로입니다. 앞의 제곱이 0일 때 가장 작으므로 "
                "$z=HG/(H^2+\\lambda)$를 고릅니다. 여기서는 한 무늬를 실수로 표현했습니다."
            )

    ui.heading("노트 6쪽 · 한 무늬에서 사진 전체로", "예제")
    st.markdown(
        "실험자가 한 무늬의 크기 $F=0.6$을 $H=0.01$배로 줄이고 $W=0.002$를 더했습니다. "
        "복원하는 사람에게는 관측값 $G=0.008$과 H만 줍니다. W는 결과를 검산할 때 씁니다."
    )
    st.latex(r"G=0.01\times0.6+0.002=0.008")
    st.markdown(
        "단순히 나누면 $0.008/0.01=0.8$입니다. 이제 $\\lambda=0.001$로 배율을 제한해 보세요. "
        "Output은 Gain에 G를 곱하고, 그 안에 남은 Noise의 몫은 같은 Gain에 W만 곱합니다."
    )
    checkpoint.prompt(6)
    st.markdown(
        "각 무늬를 조절한 뒤 다시 더하면 복원한 사진입니다. 이를 채점하려고 실험용 원본을 꺼냅니다. "
        "**Mean Squared Error** (MSE)는 두 사진에서 같은 위치의 밝기 차이를 제곱하고 모든 Pixel에서 평균 낸 값입니다. "
        "이 오차가 작을수록 높아지는 점수가 **Peak Signal-to-Noise Ratio** (PSNR)이며 단위는 **decibel** (dB)입니다."
    )
    st.caption(
        "아래 실험의 σ는 사진 전체에 더하는 Noise의 표준편차입니다. 위의 W는 한 무늬에 더한 특정 값입니다. "
        "두 수가 0.002로 같아도 역할이 다릅니다. 1e-3은 0.001을 뜻합니다."
    )


def render() -> None:
    ui.key_idea(
        "**흐릿한 사진 한 장에서 어떤 부분이 Noise인지 알 수 있을까요?** "
        "사진 한 장만으로는 보통 구분할 수 없습니다. 선명한 사진을 모르더라도 카메라가 빛을 어떻게 퍼뜨렸는지 알면 "
        "원래 모습을 추정할 수 있습니다.",
        key="dist",
    )
    st.markdown(
        "앞에서 다룬 **Noise**는 측정할 때 더해진 불필요한 값입니다. "
        "이번에 다룰 **Distortion**은 원래 신호의 모양이 전달 과정에서 바뀌는 현상입니다. "
        "사진에서는 이웃의 빛이, 소리에서는 앞서 난 소리가 섞입니다."
    )
    _photo_model()
    _undo_one_pattern()
    _regularization()
    _deblur()
    with st.expander("더 살펴보기 · 무늬의 간격에 따라 배율은 어떻게 달라질까요?"):
        st.markdown(
            "가로축은 Pixel 한 칸당 반복 횟수입니다. 0.5는 두 칸마다 한 번씩 반복되는 가장 가는 줄입니다. "
            "세로축의 눈금은 같은 간격마다 1,000배씩 커집니다. |H|는 무늬에 곱하는 배율의 크기입니다."
        )
        _gain_demo()
        st.caption(
            "실제 사진에서 무늬의 위치까지 바뀌면 크기와 위치를 함께 다뤄야 합니다. Fourier Transform과 "
            "무늬별 변화인 Frequency Response는 이후 강의에서 다룹니다."
        )

    echo_steps.render()
    checkpoint.prompt(7)
    st.markdown(
        "아래 실험에서 **Delay τ**는 늦게 온 시간이고, D는 그 시간에 해당하는 Sample 개수입니다. **RMS Error**는 원음과의 차이를 제곱해 평균 낸 뒤 제곱근을 취한 값입니다. "
        "0이면 모든 칸에서 원음과 같습니다. 녹음이 시작되기 전에는 소리가 없다고 가정합니다."
    )
    _echo()
    ui.heading("다른 숫자로 연습하기", "예제")
    with ui.example("Echo를 손으로 넣고 지우기", expanded=True):
        _hand_example()

    ui.heading("확인 문제", "확인")
    quiz.ask(Q_ECHO)
    quiz.ask(Q_INVERSE)
