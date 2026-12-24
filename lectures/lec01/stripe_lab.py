"""Compare the effect of the same three-pixel average on three rows."""

import streamlit as st

from lectures.lec01.common import lab_diagram
from sp import ui

# Each row is a 16-pixel crop of a repeating pattern.
_ROWS = (
    ("굵은 줄", "2쌍", (0, 0, 0, 0, 1, 1, 1, 1) * 2),
    ("가는 줄", "8쌍", (0, 1) * 8),
    ("고른 회색", "무늬 없음", (0.5,) * 16),
)
_WEIGHTS = {"없음": (0, 1, 0), "약하게": (1, 6, 1), "강하게": (1, 2, 1)}


def _blur(row, weights):
    """Mix all positions from the original row, including its periodic neighbours."""
    left, center, right = weights
    return tuple(
        (left * row[i - 1] + center * pixel + right * row[(i + 1) % len(row)]) / sum(weights)
        for i, pixel in enumerate(row)
    )


_STYLE = """
<style>
.l1-stripes {container-type:inline-size;font-variant-numeric:tabular-nums;word-break:keep-all}
.l1-stripes .sample {
  display:grid;grid-template-columns:7rem 1fr 1fr;gap:.5rem 1.25rem;align-items:center;
  padding:.8rem 0;border-top:1px solid var(--sp-rule)
}
.l1-stripes .pattern {grid-row:span 2}
.l1-stripes small {display:block;color:var(--muted);font-size:.85rem}
.l1-stripes .band {position:relative;margin-top:.65rem}
.l1-stripes svg {
  display:block;width:100%;height:2.4rem;border-radius:.3rem;
  outline:1px solid var(--sp-rule-strong);outline-offset:-1px
}
.l1-stripes .marker {
  position:absolute;bottom:calc(100% + 2px);height:6px;border:2px solid var(--blue);
  border-bottom:0;box-sizing:border-box
}
.l1-stripes .readout {
  grid-column:2/-1;display:flex;flex-wrap:wrap;gap:.28rem 1rem;justify-content:space-between;
  align-items:center;font-size:.92rem
}
.l1-stripes .readout b {color:var(--blue)}
.l1-stripes .contrast {border-radius:.35rem;padding:.13rem .5rem;background:var(--tint)}
@container (max-width: 570px) {
  .l1-stripes .sample {grid-template-columns:1fr 1fr;gap:.45rem .85rem}
  .l1-stripes .pattern,.l1-stripes .readout {grid-column:1/-1}
  .l1-stripes .pattern {display:flex;align-items:baseline;gap:.5rem;grid-row:auto}
  .l1-stripes svg {height:1.85rem}
}
</style>
"""


def _band(row, pos, original):
    label = "원본" if original else "결과"
    radius = 1 if original else 0
    unit = 100 / len(row)
    marker = f"left:{(pos - radius) * unit}%;width:{(2 * radius + 1) * unit}%"
    bars = "".join(
        f'<rect x="{i}" width="1" height="1" fill="hsl(0,0%,{100 * value:g}%)"/>' for i, value in enumerate(row)
    )
    values = ", ".join(f"{value:g}" for value in row)
    low, high = min(row), max(row)
    levels = f"{low:g} ~ {high:g}" if low != high else f"모두 {low:g}"
    return f"""
        <div>
          <small>{label} 밝기 {levels}</small>
          <div class="band">
            <span class="marker" style="{marker}" aria-hidden="true"></span>
            <svg viewBox="0 0 {len(row)} 1" preserveAspectRatio="none" shape-rendering="crispEdges"
                 role="img" aria-label="{label}의 왼쪽부터 각 칸의 밝기 {values}">{bars}</svg>
          </div>
        </div>
    """


def _sample(name, count, row, weights, pos):
    result = _blur(row, weights)
    a, b, c = row[pos - 1 : pos + 2]
    if weights[0]:
        expression = f"({a:g} + {weights[1]} × {b:g} + {c:g}) ÷ {sum(weights)}"
    else:
        expression = "가운데 밝기"
    return f"""
      <div class="sample">
        <div class="pattern"><strong>{name}</strong><small>{count}</small></div>
        {_band(row, pos, True)}
        {_band(result, pos, False)}
        <div class="readout" aria-live="polite">
          <span>{expression} = <b>{result[pos]:g}</b></span>
          <span class="contrast">대비 {max(row) - min(row):g} → <b>{max(result) - min(result):g}</b></span>
        </div>
      </div>
    """


@st.fragment
def render() -> None:
    with ui.sim("이웃과 밝기를 섞으면 어떤 줄무늬가 먼저 사라질까요?", "stripes"):
        st.markdown(
            "검은 줄과 흰 줄을 한 쌍으로 세어 보세요. "
            "같은 거리에서 무늬가 더 많이 반복될수록 **Spatial Frequency**가 높습니다. "
            "가로 16칸에 굵은 줄은 2쌍, 가는 줄은 8쌍입니다.\n\n"
            "검정의 밝기는 0, 흰색은 1입니다. 여기서 **Contrast**는 가장 밝은 값에서 가장 어두운 값을 뺀 차이입니다."
        )
        st.markdown("**먼저 예상해 보세요.** Blur를 ‘강하게’로 바꾸면 어느 줄무늬가 고른 회색과 똑같아질까요?")
        strength, position = st.columns(2)
        mode = strength.segmented_control(
            "Blur 세기", list(_WEIGHTS), default="약하게", required=True, key="stripe_blur", persist_state="session"
        )
        index = position.slider(
            "계산할 Pixel · 왼쪽에서 몇 번째인가요?", 2, 15, 6, key="stripe_position", persist_state="session"
        )
        weights = _WEIGHTS[mode]
        rule = (
            f"왼쪽과 오른쪽 밝기를 한 번씩, 가운데 밝기를 {weights[1]}번 세어 총 {sum(weights)}개 값의 평균을 냅니다."
            if weights[0]
            else "이웃과 섞지 않고 가운데 밝기를 그대로 옮깁니다."
        )
        st.markdown(f"**{index}번째 칸 계산**　{rule} 파란 괄호는 원본 세 칸과 그 가운데 칸의 결과를 가리킵니다.")
        panels = "".join(_sample(name, count, row, weights, index - 1) for name, count, row in _ROWS)
        lab_diagram(f'{_STYLE}<div class="l1-stripes">{panels}</div>')
        st.caption("무늬는 양쪽 끝 너머로도 반복됩니다. 모든 칸을 원본에서 계산하며 Noise는 더하지 않았습니다.")
        if mode == "강하게":
            st.markdown(
                "**Noise가 전혀 없어도 가는 줄은 사라집니다.** "
                "검은 칸은 (1 + 2 × 0 + 1) ÷ 4, 흰 칸은 (0 + 2 × 1 + 0) ÷ 4입니다. "
                "모든 칸이 0.5가 되니 원래 가는 줄이 있었는지, 처음부터 회색이었는지 알 수 없습니다. "
                "굵은 줄은 경계만 흐려지고 안쪽에는 검정과 흰색이 남습니다."
            )
        elif mode == "약하게":
            st.markdown(
                "가는 줄은 **8쌍 그대로**인데 대비는 0.75 − 0.25 = 0.5로 절반이 됐습니다. "
                "굵은 줄에서 **5번째 칸과 6번째 칸**을 번갈아 보세요. 흰 줄의 가장자리와 안쪽에서 이웃의 밝기가 어떻게 다른가요?"
            )
        else:
            st.markdown("두 줄무늬의 촘촘함은 달라도 대비는 모두 1입니다. 세 줄의 평균 밝기도 모두 0.5입니다.")
