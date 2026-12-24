"""A single pattern with a known attenuation, before the full restoration lab."""

from __future__ import annotations

from math import cos, pi

import streamlit as st

from lectures.lec01.common import lab_diagram
from sp import ui

CASES = {
    "① Noise 없음": (0.60, 0.00),
    "② Noise 추가": (0.60, 0.02),
    "③ 다른 원본": (0.64, 0.00),
}


def _stripe(label: str, amplitude: float, color: str) -> str:
    # Normalized contrast about mid-gray. A, not the mean brightness, is attenuated.
    bars = []
    for x in range(160):
        intensity = round(127.5 * (1 + amplitude * cos(2 * pi * x / 40)))
        bars.append(f'<rect x="{x}" width="1" height="39" fill="rgb({intensity},{intensity},{intensity})"/>')
    return f"""
      <div>
        <strong>{label}</strong>
        <svg viewBox="0 0 160 39" role="img" aria-label="{label}의 무늬 크기 {amplitude:.2f}"
             shape-rendering="crispEdges" style="display:block;width:100%;border-radius:5px;margin:.55rem 0">
          {"".join(bars)}
        </svg>
        <div style="height:6px;background:var(--sp-line,#dce6f4);border-radius:4px">
          <div style="background:{color};width:{amplitude:.2%};height:100%;border-radius:4px"></div>
        </div>
        <div style="font-size:1.4rem;line-height:1.8;font-weight:700">{amplitude:.2f}</div>
      </div>"""


@st.fragment
def render() -> None:
    with ui.sim("한 무늬만 따라가기", "one-pattern"):
        st.markdown(
            "카메라가 무늬의 크기를 절반으로 줄입니다. **① → ② → ③** 순서로 눌러 보세요. "
            "막대 길이는 밝고 어두운 정도의 차이인 **Contrast**를 나타냅니다."
        )
        case = st.segmented_control(
            "촬영 조건",
            list(CASES),
            required=True,
            default=next(iter(CASES)),
            key="one_pattern_case",
            persist_state="session",
            label_visibility="collapsed",
        )
        original, noise = CASES[case]
        attenuation = 0.5
        measured = original * attenuation + noise
        estimate = measured / attenuation
        lab_diagram(
            '<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(8px,2vw,24px);'
            'text-align:center;font-variant-numeric:tabular-nums;font-size:.9rem">'
            + _stripe("원래 F", original, "#6282ad")
            + _stripe("관측 G", measured, "#e07a32")
            + _stripe("추정 F̂", estimate, "#137d78")
            + "</div>"
        )
        st.markdown(
            f"**촬영**　{original:.2f} × {attenuation:.2f} + {noise:.2f} = **{measured:.2f}**  \n"
            f"**복원**　{measured:.2f} ÷ {attenuation:.2f} = **{estimate:.2f}**"
        )
        if noise:
            st.info("Noise 0.02도 두 배가 되어 0.04만큼 크게 추정했습니다. 이제 ③을 눌러 관측값을 비교하세요.")
        elif original > 0.60:
            st.info("②와 ③에서 관측값은 모두 0.32입니다. 원래 값이 서로 달라도 카메라에는 같은 무늬가 기록됩니다.")
        else:
            st.caption(
                "원본은 실험을 만들고 결과를 확인할 때만 씁니다. 복원 계산에는 가운데 값과 카메라의 배율만 들어갑니다."
            )
        st.caption("여기서는 Noise도 이 무늬와 같은 간격, 같은 위치에서 밝아지는 경우를 골랐습니다.")
