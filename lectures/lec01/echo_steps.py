"""A single clap, first recorded and then recovered, for lecture notes p. 7."""

import streamlit as st

from lectures.lec01 import checkpoint
from sp import dsp, ui

_X = (1, 0, 0, 0, 0)
_D, _A = 2, 0.6
_N = len(_X)


def _go(step: int) -> None:
    st.session_state["ec_walk_step"] = step


def _timeline(rows, n: int, source_row: int, hide_result: bool) -> None:
    """Show only the part of the calculation that the reader has reached."""
    header = "".join(f'<th scope="col">{k}</th>' for k in range(_N))
    body = ""
    for i, (label, values) in enumerate(rows):
        body += f'<tr><th scope="row">{label}</th>'
        for k, value in enumerate(values):
            source = ' class="past"' if i == source_row and k == n - _D else ""
            text = f"{value:g}"
            if i and k > n:
                text = "·"
            elif i and k == n and hide_result:
                text = "?"
            body += f"<td{source}>{text}</td>"
        body += "</tr>"
    st.html(
        f"""
        <style>
        .ec-time {{width:100%;table-layout:fixed;border-collapse:separate;border-spacing:2px;
                   font-variant-numeric:tabular-nums;font-size:clamp(.83rem,3.6cqw,.98rem)}}
        .ec-time :is(td,th) {{text-align:center;padding:.42rem 0;border:0;border-radius:.35rem}}
        .ec-time th:first-child {{width:26%;text-align:left;word-break:keep-all}}
        .ec-time thead {{color:var(--muted)}}
        .ec-time td {{background:var(--sp-tint)}}
        .ec-time tr > :nth-child({n + 2}) {{background:var(--tint);color:var(--blue);font-weight:700}}
        .ec-time thead th:nth-child({n + 2}) {{background:#245be1;color:white}}
        .ec-time td.past {{box-shadow:inset 0 0 0 2px var(--blue);font-weight:700}}
        </style>
        <table class="ec-time" aria-live="polite" aria-label="현재 {n}번 칸, 테두리는 두 칸 전 값">
          <thead><tr><th scope="col">칸 번호 n</th>{header}</tr></thead>
          <tbody>{body}</tbody>
        </table>"""
    )


def _record(n: int, y) -> None:
    st.markdown(
        "**① 메아리 더하기**　지금 칸 번호 $n$에서 $D$를 뺀 $n-D$는 원음이 출발한 칸입니다. "
        "그때의 값 $x[n-D]$에 $a$를 곱하면 지금 도착하는 메아리입니다."
    )
    st.latex(r"y[n] = x[n] + a\,x[n-D]")
    _controls(n)
    echo = _A * dsp.delay(_X, _D)
    _timeline((("원음 x[n]", _X), ("메아리", echo), ("녹음 y[n]", y)), n, source_row=0, hide_result=False)
    prev = _X[n - _D] if n >= _D else 0
    st.latex(rf"y[{n}] = {_X[n]} + {_A} \times {prev} = {y[n]:g}")
    st.markdown(
        (
            "박수를 친 순간입니다. 두 칸 전은 녹음 시작 전이므로 $x[-2]=0$입니다. 박수만 녹음됩니다.",
            "한 칸 지났습니다. $x[-1]=0$이고 아직 박수 소리는 돌아오지 않았습니다.",
            "**박수가 돌아왔습니다.** $n-D=2-2=0$이므로 테두리 안의 $x[0]=1$을 읽습니다. 그 0.6배가 지금 들립니다.",
            "두 칸 전인 1번 칸에는 박수가 없었습니다. 돌아오는 소리도 없습니다.",
            "2번 칸의 **원음**은 0입니다. 벽에 한 번만 반사되므로 2번 칸에 녹음된 메아리가 다시 울리지는 않습니다.",
        )[n]
    )


def _recover(n: int, y) -> None:
    st.markdown(
        "**② 원음 복원하기**　녹음값은 원음과 메아리의 합입니다. 식의 양쪽에서 "
        "메아리 $a\\,x[n-D]$를 똑같이 빼면 오른쪽에는 원음만 남습니다."
    )
    st.latex(r"\begin{gathered} y[n] = x[n] + a\,x[n-D] \\ y[n] - a\,x[n-D] = x[n] \end{gathered}")
    st.markdown(
        "그런데 녹음에는 $y$만 남아 있습니다. 그래서 과거의 원음 대신 **앞에서 복원한 값**을 씁니다. "
        "이 값을 추정값(Estimate)이라 하고, $x$ 위에 모자를 씌워 $\\hat{x}$로 적습니다. "
        "앞선 결과를 다시 쓰는 계산을 **재귀(Recursive)** 계산이라고 합니다."
    )
    st.latex(r"\hat{x}[n] = y[n] - a\,\hat{x}[n-D]")
    st.caption("녹음값을 받아 원래 소리를 되찾는 이 계산이 메아리의 효과를 되돌리는 역시스템(Inverse System)입니다.")
    _controls(_N + n)
    xh = dsp.remove_echo(y, _A, _D)
    subtract = _A * dsp.delay(xh, _D)
    hidden = n == _N - 1 and not checkpoint.solved(7)
    _timeline((("녹음 y[n]", y), ("뺄 양", subtract), ("복원 x̂[n]", xh)), n, source_row=2, hide_result=hidden)
    if hidden:
        st.latex(r"\hat{x}[4] = y[4] - 0.6\,\hat{x}[2] = ?")
    else:
        prev = xh[n - _D] if n >= _D else 0
        st.latex(rf"\hat{{x}}[{n}] = {y[n]:g} - {_A} \times {prev:g} = {xh[n]:g}")
    st.markdown(
        (
            "처음에는 앞에서 복원한 값이 없습니다. 녹음 전은 무음이므로 $\\hat{x}[-2]=0$에서 시작합니다.",
            "아직 메아리가 도착하기 전입니다. $\\hat{x}[-1]=0$이므로 이번에도 녹음값 그대로입니다.",
            "테두리 안의 $\\hat{x}[0]=1$에 0.6을 곱해 뺍니다. 2번 칸에 들린 소리는 전부 메아리였습니다.",
            "1번 칸에서 복원한 값이 0이므로 지금 뺄 메아리도 없습니다.",
            "**노트 7쪽**　테두리 안의 $\\hat{x}[2]$와 그 위의 $y[2]$를 비교하세요. "
            "$y[2]$에는 메아리가 이미 들어 있어 이 값을 쓰면 메아리까지 한 번 더 뺍니다. "
            "두 방법으로 각각 계산해 보세요.",
        )[n]
    )
    if hidden:
        st.caption("노트 7쪽 문제에서 정답을 골라 ‘선택 확인’을 누르면 표의 마지막 값이 열립니다.")


def _controls(step: int) -> None:
    with st.container(horizontal=True, vertical_alignment="center"):
        st.button("이전", key="ec_walk_back", disabled=step == 0, on_click=_go, args=(step - 1,))
        st.button(
            "복원 시작" if step == _N - 1 else "다음",
            key="ec_walk_next",
            type="primary",
            disabled=step == 2 * _N - 1,
            on_click=_go,
            args=(step + 1,),
        )
        st.button(
            "복원으로" if step < _N - 1 else "처음부터",
            key="ec_walk_jump",
            type="tertiary",
            on_click=_go,
            args=(_N if step < _N - 1 else 0,),
        )


@st.fragment
def _walk() -> None:
    step = st.session_state.get("ec_walk_step", 0)
    y = dsp.add_echo(_X, _A, _D)
    if step < _N:
        _record(step, y)
    else:
        _recover(step - _N, y)


def render() -> None:
    ui.heading("박수는 한 번 쳤는데 왜 두 번 들릴까요?", "개념")
    st.markdown(
        "체육관에서 손뼉을 치면 소리가 귀에 바로 닿고, 벽에 반사된 소리가 조금 뒤에 작게 들립니다. "
        "이렇게 **같은 소리가 늦게 돌아오는 현상**이 메아리(Echo)입니다. "
        "선풍기 소리 같은 잡음(Noise)은 박수와 무관하지만, 메아리는 박수를 언제 얼마나 세게 쳤는지에 따라 달라집니다. "
        "사진의 한 점이 주변 픽셀로 퍼졌듯이, 박수 한 번이 시간상 서로 다른 두 곳에 기록됩니다."
    )
    st.markdown(
        "녹음기가 일정한 간격으로 소리의 떨림을 숫자로 기록합니다. 한 번 읽은 값이 **Sample**입니다. "
        "시간 순서대로 0부터 붙인 칸 번호를 $n$, 그 칸의 원음을 $x[n]$, 메아리까지 녹음한 값을 $y[n]$이라 씁니다."
    )
    st.markdown(
        "- **몇 칸 늦게 올까요?** 지연(Delay) $D$는 원음과 메아리 사이의 칸 수입니다. "
        "아래 녹음 실험은 1초에 8,000번 읽습니다(8,000 Hz). 1초는 1,000밀리초(ms)입니다. "
        "기본 지연 250 ms는 0.25초이므로 "
        "$D=8{,}000\\times 0.25=2{,}000$칸입니다.\n"
        "- **얼마나 작아질까요?** 떨림의 크기를 진폭이라 합니다. 배율(Gain) $a$는 각 표본에 곱하는 수입니다. "
        "$a=0.6$이면 진폭이 원음의 60%인 복사본이 도착합니다."
    )
    with st.container(key="single-echo"):
        st.markdown(
            "**노트 07A · 한 칸 뒤에 절반이 돌아오면**　첫 칸에 크기 2인 박수를 한 번 칩니다. "
            "그 전후에는 조용하고, 메아리는 한 번만 옵니다."
        )
        st.markdown(
            "| n | 0 | 1 | 2 |\n|:--|--:|--:|--:|\n"
            "| 원래 소리 | 2 | 0 | 0 |\n| 한 칸 늦게 온 소리 | 0 | 1 | 0 |\n| 녹음 | 2 | 1 | 0 |"
        )
        st.markdown(
            "두 번째 칸에 들린 1에서 첫 칸에 냈던 소리의 절반을 빼면 **1 − 0.5 × 2 = 0**입니다. "
            "세 번째 칸에서는 방금 복원한 0을 씁니다. 이미 구한 값을 다시 사용하는 방식을 **Recursion**이라고 합니다."
        )
        st.latex(r"\begin{aligned}y[n]&=x[n]+a\,x[n-D]\\x[n]&=y[n]-a\,x[n-D]\end{aligned}")
        st.markdown(
            "양쪽에서 같은 Echo를 빼면 원음만 남습니다. 원래의 소리를 되찾는 이 규칙이 **Inverse System**입니다. "
            "사진에서는 위치별로, 여기서는 시간 순서대로 섞인 것을 되돌립니다."
        )
    ui.heading("노트 7쪽 · echo를 식으로 지우기", "예제", level=3)
    st.markdown(
        "이번에는 지연을 **두 칸**으로 바꾸고 세기도 바꿉니다. $D=2$, $a=0.6$을 정확히 알고, "
        "반사는 한 번뿐이며 다른 잡음은 없다고 가정합니다. 박수 한 번을 첫 칸만 1인 "
        "$x=[1,0,0,0,0]$으로 나타냅니다. 녹음 전에는 조용했으므로 $n<0$이면 $x[n]=0$입니다."
    )
    with st.container(border=True, key="ec_walk"):
        st.caption("‘다음’을 눌러 한 칸씩 계산하세요. 파란 칸은 현재, 테두리는 두 칸 전의 값입니다.")
        _walk()
