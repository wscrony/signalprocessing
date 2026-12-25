"""Reconstruct the pixel lab image with three real, in-phase Fourier modes."""

from __future__ import annotations

import numpy as np
import streamlit as st

from lectures.lec01 import fourier_lab, image_code
from lectures.lec01.common import lab_diagram
from sp import ui

MODES = ((2, 0), (0, 2), (2, 2))
LABELS = ("세로줄", "가로줄", "사선")
F = np.array([0.60, 0.20, 0.20])
W = np.array([0.02, 0.00, 0.00])
m, n = np.indices((8, 8))
BASIS = np.round([np.cos(2 * np.pi * (u * n + v * m) / 8) for u, v in MODES], 12)


def response(axis: str) -> np.ndarray:
    # [1, 2, 1]/4 gives (1 + cos(2πk/8))/2 in each active direction.
    return np.array(
        [
            (0.5 if u and axis in ("가로", "둘 다") else 1.0) * (0.5 if v and axis in ("세로", "둘 다") else 1.0)
            for u, v in MODES
        ]
    )


def compose(coefficients: np.ndarray) -> np.ndarray:
    return 0.5 + 0.5 * np.einsum("k,kmn->mn", coefficients, BASIS)


def _tile(label: str, data: np.ndarray, detail: str) -> str:
    cells = []
    for row, col in np.ndindex(data.shape):
        shade = round(np.clip(data[row, col], 0, 1) * 255)
        cells.append(f'<rect x="{col}" y="{row}" width="1" height="1" fill="rgb({shade},{shade},{shade})"/>')
    return f"""
    <div style="min-width:0;text-align:center;font-size:clamp(12px,2.4vw,16px);font-variant-numeric:tabular-nums">
      <strong>{label}</strong>
      <svg role="img" aria-label="{label} {detail}" viewBox="0 0 8 8" shape-rendering="crispEdges"
           style="display:block;width:100%;max-width:180px;margin:.55rem auto;border-radius:4px">
        {"".join(cells)}
      </svg>
      <div>{detail}</div>
    </div>"""


def _gallery(tiles: list[str]) -> None:
    lab_diagram(
        f'<div style="display:grid;grid-template-columns:repeat({len(tiles)},minmax(0,1fr));'
        'gap:clamp(6px,2vw,20px);margin:.5rem 0 1rem">' + "".join(tiles) + "</div>"
    )


@st.fragment
def _layers() -> None:
    with ui.sim("8 × 8 사진을 세 가지 무늬로 만들기", "layers"):
        stages = ["① 세로줄", "② 가로줄 추가", "③ 사선 추가"]
        stage = st.segmented_control(
            "회색 바탕 위에 무늬를 하나씩 더해 보세요.",
            stages,
            default="① 세로줄",
            required=True,
            key="pattern_stage",
            persist_state="session",
        )
        count = stages.index(stage) + 1
        values = F.copy()
        values[count:] = 0
        _gallery(
            [
                _tile(f"{name} {MODES[i]}", 0.5 + 0.5 * F[i] * BASIS[i], f"F = {F[i]:.2f}")
                for i, name in enumerate(LABELS)
            ]
        )
        st.caption(
            "각 무늬를 따로 볼 때는 바탕 0.50을 넣었습니다. 합칠 때는 회색 바탕을 한 번만 세고, "
            "각 칸이 회색보다 밝거나 어두운 양만 더합니다."
        )
        with st.container(key="layer-result"):
            previous = np.copy(values)
            previous[count - 1] = 0
            current = compose(values)
            _gallery(
                [
                    _tile("지금까지", compose(previous), f"{compose(previous)[4, 4]:.2f}"),
                    _tile(
                        "+ " + LABELS[count - 1],
                        0.5 + 0.5 * values[count - 1] * BASIS[count - 1],
                        f"+{values[count - 1] / 2:.2f}",
                    ),
                    _tile("합친 사진", current, f"{current[4, 4]:.2f}"),
                ]
            )
            st.markdown(
                "**[4, 4]에서**　0.50"
                + "".join(f" + {c / 2:.2f}" for c in values[:count])
                + f" = **{current[4, 4]:.2f}**"
            )
        st.markdown(
            (
                "세로줄의 한 줄은 0.80, 0.50, 0.20, 0.50을 두 번 반복합니다. "
                "가장 밝은 칸과 어두운 칸의 차이 **F = 0.80 − 0.20 = 0.60**입니다. "
                "회색 0.50에서 위아래로 0.30씩 변합니다.",
                "가로줄을 얹으면 행마다 밝기가 달라집니다. [4, 4]에는 0.10을 더하고, "
                "두 줄 아래 [6, 4]에서는 0.10을 뺍니다.",
                "사선도 [4, 4]에서 가장 밝습니다. 세 무늬가 겹친 이 사진이 앞에서 아홉 칸을 섞기 전의 원본입니다.",
            )[count - 1]
        )


@st.fragment
def camera(*, show_code: bool = False) -> None:
    with ui.sim("같은 사진에서 H와 W를 바꿔 보세요", "camera"):
        left, right = st.columns([3, 2], vertical_alignment="bottom")
        axis = left.segmented_control(
            "이웃을 섞는 방향",
            ["없음", "가로", "세로", "둘 다"],
            required=True,
            default="둘 다",
            key="pattern_axis",
            persist_state="session",
        )
        noisy = right.toggle("세로줄 Noise 더하기", value=True, key="pattern_noise", persist_state="session")
        h = response(axis)
        w = W if noisy else np.zeros_like(W)
        g = h * F + w
        with st.container(key="pattern-photos"):
            _gallery(
                [
                    _tile(label, compose(c), f"[4, 4] = {compose(c)[4, 4]:.3f}")
                    for label, c in zip(("원본 f", "Blur", "관측 g"), (F, h * F, g))
                ]
            )
            st.markdown(
                "| 무늬 (u, v) | H × F | + W | = G |\n|:--|--:|--:|--:|\n"
                + "\n".join(
                    f"| {name} {MODES[i]} | {h[i]:.2f} × {F[i]:.2f} | {w[i]:.2f} | **{g[i]:.2f}** |"
                    for i, name in enumerate(LABELS)
                )
            )
        st.markdown(
            {
                "없음": "어느 방향도 섞지 않으면 H는 세 무늬에서 모두 1입니다.",
                "가로": "왼쪽과 오른쪽을 섞습니다. 좌우가 같은 색인 가로줄만 그대로 남습니다.",
                "세로": "위와 아래를 섞습니다. Blur만 보면 위아래가 같은 색인 세로줄만 그대로 남습니다.",
                "둘 다": "사선은 양쪽 방향에서 모두 밝기가 바뀝니다. 가로로 한 번, 세로로 또 한 번 절반이 되어 "
                "**H(2, 2) = 0.50 × 0.50 = 0.25**만 남습니다.",
            }[axis]
        )
        if axis == "없음" and noisy:
            st.caption(
                "계산값 1.010은 표시 범위를 넘습니다. 숫자는 그대로 두고 그림에서만 1 이상의 값을 흰색으로 표시합니다."
            )
        with st.container(key="rebuild"):
            st.markdown(
                "**무늬 세 개를 다시 사진으로**　아래는 관측된 무늬입니다. "
                "[4, 4]에서는 세 무늬가 모두 가장 밝아서 각 G의 절반을 더합니다."
            )
            _gallery([_tile(name, 0.5 + 0.5 * g[i] * BASIS[i], f"G = {g[i]:.2f}") for i, name in enumerate(LABELS)])
            st.markdown(
                "**g[4, 4]** = 0.50 + (" + " + ".join(f"{v:.2f}" for v in g) + f") ÷ 2 = **{compose(g)[4, 4]:.3f}**"
            )
            st.markdown(
                "두 칸 오른쪽 [4, 6]에서 세로줄과 사선은 가장 어둡고, 가로줄은 그대로입니다.  \n"
                f"**g[4, 6]** = 0.50 + (−{g[0]:.2f} + {g[1]:.2f} − {g[2]:.2f}) ÷ 2 = **{compose(g)[4, 6]:.3f}**"
            )
        if axis == "둘 다" and noisy:
            st.success("아홉 칸을 직접 섞은 결과와 같습니다. [4, 4]의 0.725에 0.010이 더해져 0.735가 됩니다.")
        else:
            st.caption("앞의 Pixel 실험과 맞추려면 ‘둘 다’를 고르고 세로줄 Noise를 켜세요.")
        image_code.render(axis, noisy, expanded=show_code)


def render() -> None:
    ui.heading("한 사진을 두 가지 방법으로 읽기", "개념")
    st.markdown(
        "지금까지는 **어느 칸이 얼마나 밝은지** 봤습니다. 이번에는 **어떤 무늬가 얼마나 들어 있는지** 봅니다. "
        "넓은 띠와 가는 띠는 서로 다르게 흐려지므로, 무늬별로 보면 무엇이 얼마나 사라졌는지 설명하기 쉽습니다."
    )
    st.markdown(
        "사진의 한쪽 끝에서 다른 쪽 끝까지 밝기가 물결처럼 반복되는 횟수를 셉니다. "
        "**가로로 이동할 때**의 횟수를 $u$, **세로로 이동할 때**의 횟수를 $v$로 씁니다. "
        "예를 들어 $(u,v)=(2,0)$은 좌우로 두 번 반복되고 위아래로는 밝기가 같습니다. 그래서 **세로줄**로 보입니다."
    )
    st.markdown(
        "여기서는 사진을 만들 때 넣은 무늬별 밝기 차이를 **F**라고 부릅니다. "
        "각 무늬가 회색 0.50을 중심으로 위아래로 변합니다. 전체 차이의 절반씩 밝아지고 어두워져 가장 밝은 칸은 0.50 + F/2입니다."
    )
    with st.expander("노트 06B · 세 가지 무늬를 손으로 그리는 방법"):
        st.markdown(
            "노트의 C는 +1, 0, −1, 0이 반복되는 표입니다. 0번은 +1입니다. 세로줄은 열 번호 n, "
            "가로줄은 행 번호 m, 사선은 m+n으로 표를 읽습니다. 4칸마다 같아지므로 4로 나눈 나머지를 써도 됩니다."
        )
        st.markdown(
            "**예를 들어 [4, 6]**에서 세로줄은 6번이므로 −1, 가로줄은 4번이므로 +1, 사선은 10번이므로 −1입니다. "
            "각 부호에 F/2를 곱해 더하면 원본 밝기는 **0.50 − 0.30 + 0.10 − 0.10 = 0.20**입니다."
        )
    _layers()
    st.markdown(
        "반대로 사진 한 장에서 이런 물결의 크기와 시작 위치를 찾아내는 계산이 **2D Fourier Transform**입니다. "
        "무늬를 다시 합쳐 사진으로 바꾸는 계산은 **Inverse 2D Fourier Transform**입니다. "
        "실제로 복원할 때는 우리가 가진 **관측 사진**에서 무늬를 구합니다. "
        "글자의 획과 Noise가 같은 무늬에 들어갈 수 있어 이 계산만으로 둘을 구별할 수는 없습니다."
    )
    with st.expander("Fourier Transform · 한 점을 옮기는 Python 코드부터 보기"):
        st.markdown(
            "먼저 1초짜리 Signal에서 시작합니다. 시각 t마다 **방향**을 정하고 그 방향으로 **높이**만큼 이동합니다. "
            "같은 속도로 반복되는 큰 값들은 같은 쪽에 모입니다. 아래에서 한 줄씩 따라가 보세요."
        )
        fourier_lab.display("code")
        st.markdown(
            "이제 한 줄을 사진으로 펼칩니다. 시간 t 대신 열 n과 행 m으로 위치를 정하면, "
            "**f × t** 바퀴가 **u × n/8 + v × m/8** 바퀴로 바뀝니다. "
            "세로줄 (2, 0)은 오른쪽 한 칸마다 ¼바퀴씩 돌고 아래로 이동할 때는 돌지 않습니다."
        )
        with st.container(horizontal=True, vertical_alignment="center"):
            fourier_lab.link("clock", "시계부터 배우기")
            fourier_lab.link("image", "8×8 사진 · NumPy")
            fourier_lab.downloads(script=True)
    with ui.step(1, "세로줄에서 G = H·F + W 만들기", "forward-photo"):
        st.markdown(
            "**① F에서 H까지**　(2, 0) 세로줄만 남겨 봅시다. 위아래가 같은 색이라 세로로 섞어도 그대로입니다. "
            "좌우로는 밝은 칸과 어두운 칸 양옆에 모두 회색이 있습니다. 앞에서 쓴 ¼, ½, ¼로 섞어 보세요."
        )
        with st.container(key="pattern-derive"):
            before = 0.5 + 0.30 * BASIS[0]
            after = 0.5 + 0.15 * BASIS[0]
            _gallery(
                [
                    _tile("원래 세로줄", before, "0.80 − 0.20 = 0.60"),
                    _tile("흐려진 세로줄", after, "0.65 − 0.35 = 0.30"),
                ]
            )
            st.markdown(
                "| 위치 | 왼쪽 · 가운데 · 오른쪽 | 섞은 뒤 |\n"
                "|:--|:--|--:|\n"
                "| 밝은 칸 | (0.50 + 2 × 0.80 + 0.50) ÷ 4 | **0.65** |\n"
                "| 어두운 칸 | (0.50 + 2 × 0.20 + 0.50) ÷ 4 | **0.35** |"
            )
            st.markdown(
                "밝기 차이가 0.60에서 0.30으로 줄었습니다. 원래 무늬가 남은 비율이 "
                "**H = 0.30 ÷ 0.60 = 0.50**입니다. 회색 바탕은 그대로입니다."
            )
        st.markdown(
            "**② W를 더해 G 만들기**　여기서는 센서에 같은 위치에서 밝아지는 세로줄 Noise가 생겼다고 합시다. "
            "밝은 칸에는 0.01을 더하고 어두운 칸에서는 0.01을 뺍니다. 회색 칸은 그대로입니다."
        )
        with st.container(key="pattern-measure"):
            _gallery(
                [
                    _tile("Blur", after, "0.65 − 0.35"),
                    _tile("Noise 변화량", 0.5 + 0.01 * BASIS[0], "+0.01 / −0.01"),
                    _tile("관측 세로줄", 0.5 + 0.16 * BASIS[0], "0.66 − 0.34"),
                ]
            )
            st.caption("가운데 그림은 변화량 0을 회색으로 표시합니다. 실제 변화가 작아 거의 회색으로 보입니다.")
            st.markdown(
                "Noise가 밝기 차이에 보탠 양은 **W = 0.01 − (−0.01) = 0.02**입니다. "
                "관측한 밝기 차이는 **G = 0.66 − 0.34 = 0.32**입니다."
            )
            st.latex(r"\underbrace{0.32}_{G}=\underbrace{0.50}_{H}\times\underbrace{0.60}_{F}+\underbrace{0.02}_{W}")
            st.markdown("**관측한 무늬 = 카메라가 남긴 비율 × 원래 무늬 + 같은 무늬에 섞인 Noise**")
        st.markdown(
            "**③ 모든 무늬에 적용하기**　가로와 세로의 반복 횟수 $(u,v)$가 같은 값끼리만 계산합니다. "
            "카메라가 무늬마다 어떤 변화를 주는지 모아 둔 것이 **Frequency Response H**입니다."
        )
        st.latex(r"G(u,v)=H(u,v)\cdot F(u,v)+W(u,v)")
        st.markdown(
            "소문자 $g=h*f+w$의 별표는 **주변 칸을 섞는 Convolution**입니다. "
            "대문자 $G=H\\cdot F+W$의 점은 **같은 무늬에서 두 수를 곱하는 Multiplication**입니다. "
            "사진의 모든 칸을 똑같이 0.5배 하는 것이 아닙니다."
        )
        camera()
    with st.expander("사진 한 장에서 정말 G = 0.32를 읽을 수 있나요?"):
        st.markdown(
            "앞의 두 방향 Blur와 세로줄 Noise가 있는 사진을 씁니다. 각 열에서 여덟 칸을 세로로 평균 내면 "
            "가로줄과 사선은 밝고 어두운 부분이 서로 상쇄됩니다. 세로줄은 한 열 안에서 늘 같으니 남습니다."
        )
        st.markdown(
            "**각 열의 평균**　0.66, 0.50, 0.34, 0.50, 0.66, 0.50, 0.34, 0.50  \n"
            "따라서 **G(2, 0) = 0.66 − 0.34 = 0.32**입니다. 이 계산에는 원본도 Noise 값도 쓰지 않았습니다."
        )
        st.markdown(
            "세 물결이 같은 자리에서 시작하도록 만든 예라 밝기 차이만으로 계산할 수 있었습니다. "
            "일반 사진에서는 물결의 시작 위치인 **Phase**도 함께 기록합니다. 크기와 Phase를 한 쌍으로 나타내는 "
            "**Complex Number**를 쓰면 같은 곱셈 식이 성립합니다. 이때 W는 부호와 Phase가 있어 무늬를 약하게도 합니다."
        )
        st.caption(
            "가장자리에서 반대쪽으로 이어지는 사진에 같은 PSF를 적용했습니다. "
            "이 예의 F, G, W는 회색을 뺀 cosine 크기의 두 배로 통일했습니다. "
            "고른 바탕의 밝기 0.50은 별도로 더합니다."
        )
