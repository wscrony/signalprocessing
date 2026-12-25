"""Executable, self-contained NumPy walkthrough of the 8 × 8 photograph."""

from inspect import getsource

import numpy as np
import streamlit as st


def make_image(noisy):
    # m은 행, n은 열. 각 무늬는 4칸마다 반복된다.
    m, n = np.indices((8, 8))
    wave = np.array([1, 0, -1, 0])
    vertical = wave[n % 4]
    horizontal = wave[m % 4]
    diagonal = wave[(m + n) % 4]
    f = 0.50 + (0.60 * vertical + 0.20 * horizontal + 0.20 * diagonal) / 2
    w = 0.01 * vertical if noisy else np.zeros_like(f)
    return f, w


def mix_pixels(f, w, axis):
    smooth = [1, 2, 1]
    keep = [0, 4, 0]
    rows = smooth if axis in ("세로", "둘 다") else keep
    cols = smooth if axis in ("가로", "둘 다") else keep
    weights = np.outer(rows, cols)
    b = np.zeros_like(f)
    h = np.zeros_like(f)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            # i, j는 가운데에서 떨어진 행과 열의 수
            h[i, j] = weights[i + 1, j + 1] / 16
            # 각 칸 [m, n]으로 원본 [m-i, n-j]를 옮긴다.
            b += h[i, j] * np.roll(f, (i, j), axis=(0, 1))
    return weights, h, b + w


def by_frequency(f, h, w):
    # 같은 무늬의 F와 H를 곱하고 그 무늬의 Noise W를 더한다.
    F = np.fft.fft2(f)
    H = np.fft.fft2(h)
    W = np.fft.fft2(w)
    G = H * F + W
    g = np.fft.ifft2(G).real
    return F, H, W, G, g


def wind(g, u, v):
    # (u, v) 무늬 한 개의 합을 구한다. 배열에서는 [v, u]에 들어간다.
    m, n = np.indices(g.shape)
    turns = (u * n + v * m) / 8
    arrow = np.exp(-2j * np.pi * turns)
    return (g * arrow).sum()


def source(axis: str, noisy: bool, u: int, v: int) -> str:
    """Use the actual functions shown in the lesson, without Streamlit dependencies."""
    functions = "\n\n".join(getsource(fn) for fn in (make_image, mix_pixels, wind, by_frequency))
    return f"""import numpy as np

{functions}
# Blur 방향, Noise 유무, 가로와 세로의 반복 횟수를 바꾸어 보세요.
axis = {axis!r}
noisy = {noisy!r}
u, v = {u}, {v}
f, w = make_image(noisy)
weights, h, pixels = mix_pixels(f, w, axis)
F, H, W, G, g = by_frequency(f, h, w)

print("Weights / 16", weights, sep="\\n")
for n in (4, 6):
    print("Pixel", (4, n), round(pixels[4, n], 3), round(g[4, n], 3))
print("Winding", np.round(wind(pixels, u, v), 10))
print("FFT", np.round(G[v, u], 10))
print("H", H[v, u].real)
# 현재 예제의 3가지 무늬는 시작 위치가 같고 각자 양·음 한 쌍이다.
for name, spectrum in [("F", F), ("W", W), ("G", G)]:
    print(name, round(4 * spectrum[v, u].real / g.size, 4))

np.testing.assert_allclose(wind(pixels, u, v), G[v, u], rtol=0, atol=1e-12)
np.testing.assert_allclose(pixels, g, rtol=0, atol=1e-12)
"""


def _code(fn) -> None:
    st.code(getsource(fn), language="python", wrap_lines=True)


def render(axis: str, noisy: bool, *, expanded: bool = False) -> None:
    with st.expander(
        "NumPy 코드로 확인하기 · 아홉 칸을 섞어도, 무늬를 곱해도 같을까요?", key="image-code", expanded=expanded
    ):
        f, w = make_image(noisy)
        weights, h, pixels = mix_pixels(f, w, axis)
        F, H, W, G, g = by_frequency(f, h, w)
        options = {"세로줄": (2, 0), "가로줄": (0, 2), "사선": (2, 2)}
        label = st.segmented_control(
            "코드에서 따라갈 무늬", list(options), default="세로줄", required=True, key="image_code_mode"
        )
        u, v = options[label]
        script = source(axis, noisy, u, v)
        st.caption(
            f"현재 Blur 방향은 ‘{axis}’, Noise는 {'켜짐' if noisy else '꺼짐'}입니다. 위 실험을 바꾸면 코드와 결과도 바뀝니다."
        )
        st.download_button(
            "지금 설정으로 Python 코드 받기",
            data=script,
            file_name="image_fourier.py",
            mime="text/x-python",
            key="image_code_download",
            on_click="ignore",
        )
        st.caption(
            "Python과 NumPy가 설치된 환경에서 python image_fourier.py로 실행하세요. 아래 함수는 파일에 순서대로 들어 있습니다."
        )
        if st.toggle("전체 코드 한 번에 복사하기", key="image_code_all"):
            st.code(script, language="python", line_numbers=True, wrap_lines=True)
            return
        st.markdown(
            "**1 · 원본을 만듭니다**　각 칸에 행 번호 m과 열 번호 n을 붙입니다. "
            "`% 4`는 4로 나눈 나머지입니다. 0, 1, 2, 3을 반복하며 표에서 밝기 변화 +1, 0, −1, 0을 읽습니다."
        )
        _code(make_image)
        st.markdown(
            "**2 · 이웃을 섞습니다**　`outer`는 세로와 가로의 비율을 하나씩 곱해 아홉 개를 만듭니다. "
            "`keep`은 가운데만 남깁니다. `roll`로 사진을 한 칸씩 밀면 가장자리는 반대편으로 이어집니다. "
            "h의 [0, 0]은 이동이 없는 자리이고 −1은 배열의 마지막 칸입니다."
        )
        _code(mix_pixels)
        terms = (f[3:6, 3:6] * weights).sum(axis=1)
        st.markdown("원본 [4, 4] 주변에 곱할 숫자입니다. 같은 자리끼리 곱하고 행별로 더한 다음 전체를 16으로 나눕니다.")
        st.code(
            "f[3:6, 3:6]         weights\n"
            + "\n".join(
                f"{row[0]:.1f} {row[1]:.1f} {row[2]:.1f}    ×    {coeffs}" for row, coeffs in zip(f[3:6, 3:6], weights)
            ),
            language=None,
        )
        st.markdown(
            f"**[4, 4]**　({terms[0]:.1f} + {terms[1]:.1f} + {terms[2]:.1f}) ÷ 16 "
            f"+ {w[4, 4]:.3f} = **{pixels[4, 4]:.3f}**"
        )
        st.markdown(
            "**3 · 한 무늬로 감습니다**　시간 대신 사진의 위치를 씁니다. 오른쪽으로 n칸 갈 때 u×n/8바퀴, "
            "아래로 m칸 갈 때 v×m/8바퀴를 더합니다. 한 바퀴의 각도는 2π입니다. `2j`는 2에 허수 단위 i를 곱한 값입니다. "
            "시계 방향으로 돌린 화살표에 각 칸의 밝기를 곱하고 64개를 모두 더합니다."
        )
        _code(wind)
        st.markdown(
            f"**{label}**　가로로 {u}번, 세로로 {v}번 반복됩니다. "
            f"배열은 행부터 세므로 (u, v) = ({u}, {v})의 합은 `G[{v}, {u}]`에 들어갑니다. "
            f"관측 사진을 직접 감은 합은 **{wind(pixels, u, v).real:.2f}**입니다. 이 예에서 합한 화살표의 세로 성분은 0입니다."
        )
        st.markdown(
            "**4 · 모든 무늬를 한 번에 계산합니다**　`fft2`는 모든 (u, v)에 대해 방금 구한 합을 계산합니다. "
            "`H * F`는 같은 위치끼리 곱합니다. `ifft2`로 무늬를 다시 합치면 관측 사진이 됩니다. "
            "`.real`은 계산 과정에서 생긴 미세한 허수 오차를 제외합니다."
        )
        _code(by_frequency)
        raw_f, gain, raw_w, raw_g = (a[v, u].real for a in (F, H, W, G))
        st.markdown(
            f"**NumPy의 합**　{gain:.2f} × {raw_f:.2f} + {raw_w:.2f} = **{raw_g:.2f}**  \n"
            f"**화면의 밝기 차이**　{gain:.2f} × {raw_f / 16:.2f} + {raw_w / 16:.2f} = **{raw_g / 16:.2f}**"
        )
        st.markdown(
            "왜 두 줄의 숫자가 다를까요? `fft2`의 합을 64로 나누면 평균입니다. "
            "이 물결은 반대 방향으로 도는 화살표 두 개로 나뉘어 있어 한쪽 크기를 2배 하면 회색에서 밝아진 양이 됩니다. "
            "가장 밝은 칸과 어두운 칸의 차이는 그 양의 2배입니다. 그래서 **F, W, G에 4/64**를 곱합니다. "
            "H는 남는 비율이어서 그대로 씁니다. 이 환산은 여기서 고른 세 무늬에 적용합니다."
        )
        st.markdown(
            "| 위치 | 이웃을 섞은 값 | 무늬를 합친 값 |\n|:--|--:|--:|\n"
            + "\n".join(f"| [4, {n}] | {pixels[4, n]:.3f} | {g[4, n]:.3f} |" for n in (4, 6))
        )
        matches = np.count_nonzero(np.abs(pixels - g) <= 1e-12)
        st.caption(
            f"소수점 아래 12자리 기준으로 {matches} / 64칸이 일치합니다. "
            "이 실험에서는 원본과 Noise를 정해 사진이 찍히는 과정을 계산했습니다. "
            "실제 관측 사진만으로는 F와 W를 각각 알 수 없습니다."
        )
