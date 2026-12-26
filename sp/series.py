"""Cross-references shared by the 13 lectures, their handouts and the player."""

import json
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path

from sp.course import lecture
from sp.practice import all_practice, notebook
from sp.quick_checks import PYTHON_CHECKS

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "assets" / "series"
SITE = "https://sigprocessing.streamlit.app"
TERMS = {
    2: "Frequency|Amplitude|Harmonic|Sampling|Aliasing|Discrete Fourier Transform (DFT)|Fast Fourier Transform (FFT)",
    3: "Sensor|Analog Filter|Quantization|Gain|Clipping|Moving Average|False Alarm|Detection Delay",
    4: "Time Origin|Sampling Interval|Delay|Pixel|Cross Section|Fundamental Period|Counterexample",
    5: "Complex Plane|Amplitude|Initial Phase|Angular Frequency|Reduced Fraction|Cancellation",
    6: "Sample Index|Exponential Sequence|Decay|Unit Step|Window|Discrete Unit Impulse|Area",
    7: "Additivity|Homogeneity|Superposition|Time Invariance|Causality|Boundedness|BIBO Stability|Counterexample",
    8: "Angular Frequency|Spectrum|DTFT|DFT|Complex Conjugate|Modulo|Convolution|Circular Convolution",
    9: "Direct Path|Reflected Path|Delay Element|Unit Impulse|Impulse Response|Frequency Response|Gain|Cancellation",
    10: "Difference Equation|Feedback|Initial State|Zero-Input Response|Zero-State Response|Damping|Resonance",
    11: "Unit Impulse|Impulse Response|Convolution|Delay|Causality|Absolute Sum|BIBO Stability",
    12: "Amplitude|Magnitude Response|Phase|Angular Frequency|Pure Delay|DC|Steady-State Response",
    13: "Complex Plane|Unit Circle|Zero|Pole|Region of Convergence (ROC)|Complex Conjugate|Notch Filter",
    14: "Vector|Basis|Inner Product|Orthonormal Basis|Residual|Orthogonal Projection|Haar Basis",
}


def module(number, file):
    return import_module(f"lectures.lec{number:02}.{file}")


def episode_name(i):
    if i <= 3:
        return f"실험 {i}"
    if i <= 6:
        return f"확인 {i - 3}"
    if i <= 12:
        return f"종합 {i - 6}"
    return "서술형 응용"


@dataclass(frozen=True)
class Episode:
    n: int
    i: int

    @property
    def stem(self):
        return MEDIA / f"{self.n:02}" / f"{self.i:02}"

    @property
    def slug(self):
        return f"{self.n:02}-{self.i:02}"

    @property
    def url(self):
        return f"{SITE}/{lecture(self.n).url_path}?watch={self.i}"

    @property
    def page(self):
        return (self.i - 1) % 3 + 1 if self.i <= 6 else 4 + (self.i - 7) // 3

    @property
    def label(self):
        return episode_name(self.i)


def demo_book(n=None):
    """Package the short examples alongside the larger, independently runnable experiment."""
    doc = json.loads(notebook(n) if n else all_practice())
    cells = doc["cells"]
    for number in [n] if n else range(2, 15):
        for j, (term, question, _, lines, _) in enumerate(module(number, "walk").LABS, 1):
            label = f"demo-{number:02}-{j}"
            cells.append(
                {
                    "cell_type": "markdown",
                    "id": label,
                    "metadata": {},
                    "source": [f"## {number}강 · {term}\n\n{question}\n\n[실험 영상]({Episode(number, j).url})"],
                }
            )
            code = ["import numpy as np\n"]
            for line, explanation in lines:
                code.extend([f"# {explanation}\n", line + "\n"])
            expr, prompt, _ = PYTHON_CHECKS[number][j - 1]
            code.extend([f"# 노트 6쪽 · 필기 {j}　{prompt}\n", f"print({expr})\n"])
            cells.append(
                {
                    "cell_type": "code",
                    "id": label + "-code",
                    "metadata": {},
                    "execution_count": None,
                    "outputs": [],
                    "source": code,
                }
            )
    return json.dumps(doc, ensure_ascii=False, indent=1).encode()


def trace(number, index):
    path = ROOT / "lectures" / f"lec{number:02}" / "trace.json"
    return json.loads(path.read_text(encoding="utf-8"))[index - 1]


def board(n, i):
    """Teaching steps from the recorded lab. Keep widget values in their original types."""
    data = json.loads((ROOT / "sp" / "board.json").read_text(encoding="utf-8"))
    return data[Episode(n, i).slug]
