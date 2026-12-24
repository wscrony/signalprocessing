"""Lecture 1, section 2: what signal processing is."""

from __future__ import annotations

from fractions import Fraction

import numpy as np
import pandas as pd
import streamlit as st

from sp import dsp, quiz, signals, theme, ui

SYSTEMS = {
    "Gain": "배율 조절",
    "Time shift": "시간 이동",
    "Moving average": "이동평균",
    "First difference": "1차 차분",
    "Echo": "메아리",
}


def _moving_average_steps(x: np.ndarray, ma: np.ndarray) -> None:
    """Animate the same length-three calculation as the worked table, including the two leading zeros."""
    padded = np.pad(x, (2, 0))
    bars = "".join(f'<span>{value:g}<i style="height:{value / padded.max() * 64}px"></i></span>' for value in padded)
    # Fractions keep the equality exact even when the decimal expansion repeats.
    results = "".join(f'<span data-value="{Fraction(v).limit_denominator(3)}"></span>' for v in ma)
    st.html(
        """
<style>
  .sp-ma {
    --input: light-dark(#245be1, #8ab8ff);
    --output: light-dark(#b04418, #ffab78);
    border: 1px solid var(--sp-rule);
    border-radius: 16px;
    padding: clamp(12px, 3vw, 24px);
    font-variant-numeric: tabular-nums;
    container-type: inline-size;
  }
  .sp-ma .controls { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .sp-ma .controls strong { margin-right: auto; letter-spacing: -.02em; }
  .sp-ma button {
    font: inherit; font-size: .875rem; font-weight: 600; color: inherit;
    border: 1px solid var(--sp-rule); background: transparent; cursor: pointer;
    padding: 0 .75rem; border-radius: 9px; height: 40px;
  }
  .sp-ma button[data-play] { min-width: 6rem; background: #245be1; border-color: #245be1; color: white; }
  .sp-ma button:hover:enabled { border-color: var(--input); box-shadow: 0 0 0 2px #245be127; }
  .sp-ma button:disabled { cursor: default; opacity: .36; }
  .sp-ma .matrix {
    display: grid; grid-template-columns: 2.2rem minmax(0, 1fr); align-items: center;
    margin: 1.25rem 0; gap: .55rem 0; text-align: center;
  }
  .sp-ma .row { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); position: relative; }
  .sp-ma .index { font-size: .85rem; color: var(--sp-ink-2); }
  .sp-ma .index .current { color: var(--input); font-weight: 700; }
  .sp-ma .bars {
    background: linear-gradient(var(--sp-rule), var(--sp-rule)) 0 calc(100% - 8px) / 100% 1px no-repeat;
    padding: 8px 0; align-items: end;
  }
  .sp-ma .bars span { font-weight: 600; z-index: 1; }
  .sp-ma .bars i {
    display: block; background: var(--sp-rule-strong); border-radius: 4px 4px 0 0;
    width: min(45%, 26px); margin: 4px auto 0; min-height: 2px;
  }
  .sp-ma .bars .chosen { color: var(--input); }
  .sp-ma .bars .chosen i { background: var(--input); }
  .sp-ma .bars::before {
    content: ""; position: absolute; inset: 0 auto 0 0; width: calc(300% / 7);
    border: 2px solid var(--input); border-radius: 10px; box-sizing: border-box;
    background: color-mix(in srgb, var(--input) 8%, transparent);
    transform: translateX(var(--offset, 0%)); transition: transform .4s ease;
  }
  .sp-ma .outputs { color: var(--output); }
  .sp-ma .outputs span { border-radius: 8px; line-height: 2.2rem; font-size: clamp(.76rem, 3.8cqi, 1rem); }
  .sp-ma .outputs .current { background: light-dark(#fff0e6, #512f1f); font-weight: 700; }
  .sp-ma .equation {
    display: block; background: var(--sp-tint); border-radius: 10px; text-align: center;
    padding: .8rem .1rem; font-size: clamp(.85rem, 4.4cqi, 1.15rem); font-weight: 600;
  }
  .sp-ma .equation b { color: var(--output); }
  .sp-ma .equation span { color: var(--input); }
  .sp-ma .note { margin-top: .8rem; font-size: .875rem; color: var(--sp-ink-2); }
  .sp-ma .mask {display:flex;align-items:center;gap:.55rem;margin-top:.8rem;cursor:pointer;
    font-size:.91rem;font-weight:600;color:var(--input)}
  .sp-ma .mask input {width:1.05rem;height:1.05rem;accent-color:var(--input)}
  .sp-ma .bars .unknown i {height:2rem !important;visibility:hidden}
  @container (max-width: 430px) {
    .sp-ma .controls strong { width: 100%; padding-bottom: .3rem; }
    .sp-ma .controls button { flex: 1; padding: 0 .3rem; }
    .sp-ma .matrix { grid-template-columns: 1.9rem minmax(0, 1fr); }
  }
  @media (prefers-reduced-motion: reduce) { .sp-ma .bars::before { transition: none; } }
</style>
<div class="sp-ma sp-html" role="group" aria-label="세 점 이동평균 계산">
  <div class="controls">
    <strong>이동평균 · 세 칸의 평균 구하기</strong>
    <button type="button" data-back aria-label="이전 칸">← 이전</button>
    <button type="button" data-play>재생</button>
    <button type="button" data-next aria-label="다음 칸">다음 →</button>
  </div>
  <div class="matrix" aria-hidden="true">
    <b class="index">n</b><div class="row index">
      <span>−2</span><span>−1</span><span>0</span><span>1</span><span>2</span><span>3</span><span>4</span>
    </div>
    <b>x[n]</b><div class="row bars">__BARS__</div>
    <b>y[n]</b><div class="row outputs"><i></i><i></i>__RESULTS__</div>
  </div>
  <output class="equation" aria-live="polite" aria-atomic="true">
    <b></b> = <span></span> ÷ 3 = <b></b>
  </output>
  <label class="mask"><input type="checkbox" checked>노트 4쪽 · x[4] 가리고 거꾸로 풀기</label>
  <div class="note">입력은 n = 0부터 시작합니다. n = −2와 −1에는 0을 넣고, 처음부터 세 값의 합을 3으로 나눕니다.</div>
  <div class="note reverse" hidden>세 수의 합은 3 × y[4]입니다. 마지막 창의 왼쪽 두 값을 찾아 그 합에서 빼 보세요.</div>
</div>
<script>
(() => {
  const root = document.querySelector(".sp-ma");
  if (!root || root.dataset.ready) return;
  root.dataset.ready = "yes";
  const bars = [...root.querySelectorAll(".bars span")];
  const indices = root.querySelectorAll(".index span");
  const outputs = root.querySelectorAll(".outputs span");
  const [lhs, terms, rhs] = root.querySelector(".equation").children;
  const back = root.querySelector("[data-back]");
  const play = root.querySelector("[data-play]");
  const next = root.querySelector("[data-next]");
  const mask = root.querySelector(".mask input");
  const finalBar = bars[bars.length - 1];
  const finalValue = finalBar.textContent;
  const last = outputs.length - 1;
  let n = 0, timer = null;

  function draw() {
    root.style.setProperty("--offset", n * 100 / 3 + "%");
    finalBar.classList.toggle("unknown", mask.checked);
    finalBar.firstChild.nodeValue = mask.checked ? "?" : finalValue;
    const reverse = mask.checked && n === last;
    root.querySelector(".note").hidden = reverse;
    root.querySelector(".reverse").hidden = !reverse;
    bars.forEach((bar, i) => {
      bar.classList.toggle("chosen", i >= n && i <= n + 2);
      indices[i].classList.toggle("current", i === n + 2);
    });
    outputs.forEach((cell, i) => {
      cell.textContent = i > n ? "·" : cell.dataset.value;
      cell.classList.toggle("current", i === n);
    });
    lhs.textContent = "y[" + n + "]";
    terms.textContent = "(" + bars.slice(n, n + 3).map(bar => bar.textContent).join(" + ") + ")";
    rhs.textContent = outputs[n].textContent;
    back.disabled = n === 0;
    next.disabled = n === last;
    play.textContent = timer ? "일시정지" : n === last ? "다시 재생" : "재생";
  }

  function stop() {
    clearInterval(timer);
    timer = null;
  }
  function step(direction) {
    n = Math.max(0, Math.min(last, n + direction));
    if (n === last) stop();
    draw();
  }
  function start() {
    if (n === last) n = 0;
    timer = setInterval(() => {
      if (!root.isConnected) return stop();
      step(1);
    }, 2300);
  }
  back.onclick = () => { stop(); step(-1); };
  next.onclick = () => { stop(); step(1); };
  mask.onchange = () => { stop(); n = last; draw(); };
  play.onclick = () => { timer ? stop() : start(); draw(); };
  draw();
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      observer.disconnect();
      if (n === 0 && !timer) { start(); draw(); }
    }, {threshold: .7});
    observer.observe(root);
  }
})();
</script>""".replace("__BARS__", bars).replace("__RESULTS__", results),
        unsafe_allow_javascript=True,
    )


def _chain_diagram() -> None:
    st.html(
        """
<style>
  .sp-chain { container-type: inline-size; }
  .sp-chain .path { display: flex; align-items: center; gap: 6px; text-align: center; }
  .sp-chain .path > div { flex: 1; border-radius: 10px; background: var(--sp-tint); padding: 12px 2px; }
  .sp-chain small { display: block; color: var(--sp-ink-2); margin-top: 2px; }
  .sp-chain .path .processor { background: light-dark(#eaf1ff,#20344c); color: var(--sp-accent); }
  @container (max-width: 650px) {
    .sp-chain .path { flex-direction: column; gap: 0; }
    .sp-chain .path > div { width: 100%; padding: 8px; }
    .sp-chain small { display: inline; margin-left: 12px; }
    .sp-chain .path span { transform: rotate(90deg); }
  }
</style>
<div class="sp-chain sp-html">
  <div class="path">
    <div>마이크<small>소리 → 전압</small></div><span>→</span>
    <div>ADC<small>전압 → x[n]</small></div><span>→</span>
    <div class="processor"><b>디지털 처리</b><small>잡음 줄이기</small></div><span>→</span>
    <div>DAC<small>y[n] → 전압</small></div><span>→</span>
    <div>스피커<small>전압 → 소리</small></div>
  </div>
</div>"""
    )


@st.fragment
def _systems() -> None:
    with ui.sim("같은 입력에 다섯 가지 규칙 적용하기", "systems"):
        c1, c2 = st.columns([1, 2])
        source = c1.segmented_control(
            "입력 신호",
            ["Test pattern", "ECG"],
            format_func={"Test pattern": "시험 신호", "ECG": "심전도"}.get,
            default="Test pattern",
            key="sys_src",
            required=True,
            persist_state="session",
        )
        system = c2.segmented_control(
            "처리 규칙",
            list(SYSTEMS),
            format_func=SYSTEMS.get,
            default="Moving average",
            key="sys_kind",
            wrap=True,
            required=True,
            persist_state="session",
        )
        if source == "ECG":
            _, x, _ = signals.ecg(duration=2.0)
            n = np.arange(x.size)
            big = True
        else:
            n, x = signals.test_pattern()
            big = False

        p1, p2 = st.columns(2)
        if system == "Gain":
            a = p1.slider("배율 a", -2.0, 3.0, 2.0, 0.25, key="sys_gain", persist_state="session")
            y = a * x
            latex = rf"y[n] = a\,x[n], \qquad a = {a:g}"
            what = (
                "**배율 조절**(Gain)은 모든 값에 같은 수를 곱합니다. 소리라면 음량이 달라집니다. "
                "배율 $a$를 음수로 바꾸면 파형이 위아래로 뒤집힙니다."
            )
        elif system == "Time shift":
            n0 = p1.slider(
                "지연 n₀ (표본 수)",
                0,
                200 if big else 40,
                60 if big else 10,
                key=f"sys_delay_{big}",
                persist_state="session",
            )
            y = dsp.delay(x, n0)
            latex = rf"y[n] = x[n - n_0], \qquad n_0 = {n0}"
            what = (
                "**시간 이동**(Time shift)은 파형을 오른쪽으로 $n_0$칸 옮깁니다. "
                "레이더는 반사파가 얼마나 늦게 돌아오는지 측정해 거리를 구합니다."
            )
        elif system == "Moving average":
            M = p1.slider(
                "평균 창 길이 M (표본 수)",
                1,
                41 if big else 15,
                9 if big else 5,
                key=f"sys_ma_{big}",
                persist_state="session",
            )
            y = dsp.causal_moving_average(x, M)
            latex = rf"y[n] = \frac{{1}}{{M}}\sum_{{k=0}}^{{M-1}} x[n-k], \qquad M = {M}"
            what = (
                "**이동평균**(Moving average)은 현재 값과 직전 $M-1$개 값의 평균입니다. "
                "창이 길어지면 급한 변화가 완만해지고, 뾰족한 봉우리가 낮아집니다."
            )
        elif system == "First difference":
            y = dsp.first_difference(x)
            latex = r"y[n] = x[n] - x[n-1]"
            what = (
                "**1차 차분**(First difference)은 현재 값에서 직전 값을 뺍니다. "
                "값이 일정하면 0, 커지면 양수, 작아지면 음수입니다."
            )
        else:
            D = p1.slider(
                "메아리 지연 D (표본 수)",
                30 if big else 5,
                250 if big else 40,
                120 if big else 20,
                key=f"sys_echo_d_{big}",
                persist_state="session",
            )
            a = p2.slider("메아리 세기 a", 0.1, 0.9, 0.6, 0.1, key="sys_echo_a", persist_state="session")
            y = dsp.add_echo(x, a, D)
            latex = rf"\begin{{gathered}}y[n] = x[n] + a\,x[n-D] \\ a={a:g},\quad D={D}\end{{gathered}}"
            what = (
                "**메아리**(Echo)는 원래 신호에 조금 늦고 약한 복사본을 더합니다. "
                "통화 중 내 목소리가 잠시 뒤에 다시 들리는 경우입니다. 왜곡 보정 실험에서 메아리를 지워 봅니다."
            )

        st.latex(latex)
        fig = theme.figure(
            height=420,
            rows=2,
            legend=False,
            xtitle="표본 번호 n",
            row_titles=["입력 x[n]", "출력 y[n]"],
            vertical_spacing=0.1,
        )
        if big:
            theme.line(fig, n, x, "x[n]", theme.SIG, row=1)
            theme.line(fig, n, y, "y[n]", theme.OUT, row=2)
        else:
            theme.stems(fig, n, x, "x[n]", theme.SIG, row=1, size=6)
            theme.stems(fig, n, y, "y[n]", theme.OUT, row=2, size=6)
        # A common vertical scale keeps gain changes and peak attenuation visible.
        fig.update_yaxes(matches="y", row=2, col=1)
        theme.show(
            fig, "sys_plot", table=lambda: pd.DataFrame({"n": n, "x[n]": np.round(x, 4), "y[n]": np.round(y, 4)})
        )
        st.markdown(what)
    ui.try_it(
        [
            "**시험 신호**에서 **이동평균**을 고르고 $M$을 1에서 9까지 키워 보세요. "
            "$n=100$의 뾰족한 봉우리 하나가 높이 $2/M$인 표본 $M$개로 퍼집니다.",
            "**1차 차분**을 선택하세요. 계단의 시작과 끝에서 부호가 어떻게 달라지나요?",
            "입력을 **심전도**로 바꾸세요. 심장이 뛸 때 생기는 가파른 봉우리(R파)의 양쪽이 뚜렷하게 드러납니다.",
        ],
        key="systems",
    )


Q_MA = quiz.Numeric(
    qid="l1_proc_ma",
    prompt=r"입력값이 순서대로 $x[0]=3$, $x[1]=0$, $x[2]=6$, $x[3]=9$입니다. "
    r"세 점 이동평균 $y[n] = \frac{1}{3}(x[n]+x[n-1]+x[n-2])$의 마지막 값 $y[3]$은 얼마일까요?",
    answer=5.0,
    tol=0.01,
    step=0.5,
    fmt="%.2f",
    explain=r"$y[3] = \frac{1}{3}(x[3]+x[2]+x[1]) = \frac{1}{3}(9+6+0)=5$입니다.",
    hint="$n=3$을 식에 넣으면 필요한 값은 $x[3], x[2], x[1]$입니다.",
)
Q_PURPOSE = quiz.Choice(
    qid="l1_proc_purpose",
    prompt="다음 중 신호 처리의 목적이 **정보 추출**인 경우는 무엇일까요?",
    options=(
        "음악의 저음을 키우는 이퀄라이저",
        "통화 중 주변 소음을 줄이는 기능",
        "흐리게 찍힌 사진을 선명하게 만드는 기능",
        "심전도에서 1분당 심박수를 계산하는 기능",
    ),
    answer=3,
    explain="앞의 세 경우는 소리나 사진의 특성을 바꿉니다. 마지막 경우는 심전도를 분석해 "
    "‘분당 72회’와 같은 수치로 결과를 알려 줍니다.",
    hint="처리한 결과물이 무엇인지 생각해 보세요.",
)


def render() -> None:
    ui.key_idea(
        "**신호 처리**로 통화 소음은 줄이고, 심전도에서는 심박수를 알아낼 수 있습니다. "
        "앞의 경우는 신호의 **특성을 바꾸고**, 뒤의 경우는 신호에서 **정보를 뽑아냅니다**.",
        key="proc",
    )

    ui.heading("입력을 출력으로 바꾸는 규칙", "개념")
    st.markdown(
        r"입력 신호 $x[n]$에 규칙 $T$를 적용해 출력 신호 $y[n]$을 만듭니다. "
        r"이 규칙을 **시스템**(system)이라고 부릅니다."
    )
    ui.formula(r"x[n] \;\xrightarrow{\,T\,}\; y[n] = T\{x[n]\}", key="system")
    st.markdown(
        "**이동평균**을 예로 들어 볼까요? 지금 들어온 값과 바로 앞 두 값의 평균을 구합니다. "
        "아래에서 파란 창이 오른쪽으로 한 칸 움직일 때마다 주황색 출력이 하나씩 생깁니다."
    )
    x = np.array([1, 3, 2, 5, 4])
    ma = dsp.causal_moving_average(x, 3)
    _moving_average_steps(x, ma)

    with ui.example("같은 다섯 값으로 시간 이동과 1차 차분도 계산해 보기"):
        table = pd.DataFrame(
            {
                "n": np.arange(len(x)),
                "입력 x[n]": x,
                "시간 이동 x[n−1]": dsp.delay(x, 1).astype(int),
                "1차 차분 x[n] − x[n−1]": dsp.first_difference(x).astype(int),
                "이동평균 (M = 3)": ma.round(3),
            }
        )
        st.dataframe(table, hide_index=True)
        st.markdown(
            "입력이 시작되기 전에는 $x[n]=0$으로 둡니다. $n=2$일 때의 결과를 비교해 보세요.\n\n"
            "- **시간 이동**은 직전 값 $x[1]=3$을 그대로 가져옵니다.\n"
            "- **1차 차분**은 지금 값에서 직전 값을 뺍니다. $x[2]-x[1]=2-3=-1$이므로 값이 줄었습니다.\n"
            "- **이동평균**은 세 값을 더한 뒤 3으로 나눕니다. $(1+3+2)/3=2$입니다."
        )

    ui.heading("규칙을 바꾸면 파형은 어떻게 달라질까요?", "예제")
    _systems()

    ui.heading("누가 계산하는가", "개념")
    st.markdown(
        "무선 이어폰으로 통화하는 상대의 목소리를 떠올려 보세요. "
        "마이크가 소리를 전압으로 바꾸면 **아날로그-디지털 변환기**(ADC)가 전압을 일정한 간격으로 읽어 숫자로 저장합니다. "
        "이 숫자열이 바로 입력 신호 $x[n]$입니다."
    )
    _chain_diagram()
    st.markdown(
        "프로그램이 잡음을 줄이면 **디지털-아날로그 변환기**(DAC)가 출력 $y[n]$을 전압으로 바꿉니다. "
        "스피커가 이 전압을 소리로 바꾸면 목소리가 들립니다. 심박수나 거리처럼 숫자가 필요할 때는 "
        "신호를 다시 소리로 바꾸는 과정이 필요 없습니다."
    )
    st.markdown(
        "처리 규칙은 여러 방식으로 구현할 수 있습니다.\n\n"
        "- **아날로그 회로**는 저항, 축전기, 증폭기 등으로 전압을 직접 바꿉니다.\n"
        "- **전용 집적회로**는 특정 계산을 효율적으로 처리하도록 설계한 칩입니다.\n"
        "- **범용 프로세서**는 프로그램을 바꿔 같은 장치에서 여러 규칙을 실행합니다."
    )

    ui.heading("생활 속 신호 처리", "개념")
    st.markdown(
        "| 분야 | 예 | 하는 일 |\n|---|---|---|\n"
        "| 통신 | 휴대전화 | 음성을 압축하고 통화 중 주변 소음을 줄입니다. |\n"
        "| 교통 | GPS | 여러 위성에서 신호가 도착한 시각을 이용해 위치를 계산합니다. |\n"
        "| 의료 | 심전도, 뇌파 | 심장이나 뇌의 전기 활동에서 변화 양상을 찾습니다. |\n"
        "| 항공 | 레이더 | 반사된 전파로 항공기의 거리와 속도를 측정합니다. |\n"
        "| 원격 탐사 | 천문 관측 | 관측한 신호로 천체의 영상을 만듭니다. |"
    )
    st.markdown(
        "다음 세 실험에서 심전도의 **잡음 제거**, 흐린 사진의 **왜곡 보정**, "
        "레이더 신호의 **정보 추출**을 차례로 해 봅시다."
    )

    ui.heading("확인 문제", "확인")
    quiz.ask(Q_MA)
    quiz.ask(Q_PURPOSE)
