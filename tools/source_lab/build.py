"""Build the supplementary lessons from chapters.txt and local en-orig JSON3 files.

Run from the repo root with PYTHONPATH=. and pass the private caption directory.
Only timings and aggregate counts are published, never the source captions.
"""

import csv
import hashlib
import inspect
import json
import sys
from pathlib import Path

import numpy as np

from sp.course import lecture
from sp.source_filters import compare_filters

OUT = Path("assets/source-lab")
HERE = Path(__file__).parent
W = Path(sys.argv[1])
AUDIT = [
    "시간·공간 함수와 ECG, 영상 복원, Radar / Accelerator, EEG와 전용 회로, 속도와 오차의 수치 비교",
    "수치 근사와 FFT 계산 규모 / 전쟁기 Radar부터 1975년 교재와 DSP Chip, 센서망까지 연표",
    "세 가지 문제와 ADC / Pilot을 쓰는 기지국, Hubble의 두 단계 복원, MP3 재생 경로",
    "Sampling과 Period / 점을 잇는 표시법, Saxophone 두 음과 six의 구간별 표본 수",
    "위상, 주파수, 이산 주기 / 반음비와 Taper, 8개 Harmonic, π/5와 11π/5 비교",
    "감쇠, 스위치, Impulse / 두 Envelope를 맞추는 이유와 연속 극한·면적 검산",
    "선형성·지연·안정성 / 건물 반사 경로, 잔여 Echo의 부호, 초기 정지 재귀식",
    "Shift와 Window, Impulse Train / 주기 적분의 계수, Fourier Series에서 선 면적 유도",
    "Multipath와 시스템 표현 / 4항 소거, 녹음과 실시간의 차이, 네 관점의 연결",
    "재귀식과 초기 상태 / 13/16까지 전개, 4개 필터와 3개 입력 교차 비교",
    "Impulse와 FIR·IIR / 네 가지 h, Cascade 순서와 연속 충격의 근사",
    "진폭과 위상, 저역·고역 / 반각 전개, 대역 필터, 계수비와 ±0.95의 응답",
    "수렴 영역과 거리 / 원점 Pole, 원본의 2차식에서 ±j와 7/8, −1/2 도출",
    "기저와 직교 투영 / 간섭 제거와 세 종류의 기저, 켤레 전치와 DFT 정규화",
]


def clock(t):
    return f"{int(t) // 60:02}:{int(t) % 60:02}"


def display(v):
    if abs(v - round(v)) < 1e-9:
        return str(round(v))
    return f"{v:.5g}"


def code(expr, u):
    lines = ["import numpy as np", f"u = {u}"]
    if "polyval" in expr:
        lines.append("z = np.exp(1j*np.pi*u)")
    lines.extend([f"answer = {expr}", "print(round(float(answer), 8))"])
    return "\n".join(lines)


def cell(kind, text, name):
    obj = dict(cell_type=kind, id=name, source=text.splitlines(True), metadata={})
    if kind == "code":
        obj.update(outputs=[], execution_count=None)
    return obj


def notebook(cells):
    return json.dumps(
        dict(
            nbformat=4,
            nbformat_minor=5,
            cells=cells,
            metadata={"kernelspec": dict(name="python3", display_name="Python 3", language="python")},
        ),
        ensure_ascii=False,
        indent=1,
    )


def build():
    master = []
    ledger = []
    report = [
        "# Source Lab · 01–14",
        "",
        "영문 자동 자막의 발화 시작 시각을 기준으로 구간을 나눴습니다. 이전 범위는 배포본 9a05ec4 기준입니다. 각 행의 개념과 식을 같은 번호의 웹 실험, Python, PDF, 한국어 해설 화면에서 확인할 수 있습니다. 자막에 없는 판서나 실제 녹음의 표본은 복원하지 않았습니다.",
        "",
    ]
    report += [
        "## 대조 방법과 해석",
        "",
        "웹 본문·실습과 기존 Python, 강의 노트·풀이, 한국어 영상 자막을 원 강의의 설명 순서와 대조했습니다. 아래 표의 한 행은 여러 발화를 묶은 학습 단위입니다. 원본 첫 발화와 마지막 발화 사이는 cue-index.csv에서 개별 시작 시각과 실습 번호로 추적할 수 있습니다. 항목 수는 누락 건수가 아닙니다.",
        "",
        "- 4강의 2.1~2.2 ms와 7.2 ms는 녹음에서 읽은 근삿값입니다. 314와 323은 ms 단위입니다.",
        "- 7·10·11강에서 자동 자막이 1/2 등을 붙여 쓴 부분은 앞뒤의 출력 수열 또는 다른 강의의 같은 식과 대조했습니다. 10강의 0.05는 0.95와 합쳐 1이 되고 12강의 저역 DC 배율 1과 맞습니다.",
        "- 13강의 두 근을 더하면 3/8, 곱하면 −7/16입니다. 분모의 부호를 전개해 확인했습니다.",
        "- 14강 약 5분의 자동 자막에는 Canonical Component Analysis라는 표현이 있습니다. 정확한 이름을 확정하기 어려워 PCA·ICA와 함께 언급된 통계 기반 기저의 사례로만 기록합니다.",
        "- 14강은 분석식에서 N으로 나눕니다. NumPy의 기본 fft 결과와 비교할 때 같은 정규화가 필요합니다.",
        "",
    ]
    book = []
    for part in (HERE / "chapters.txt").read_text().strip().split("#")[1:]:
        num, *lines = part.strip().splitlines()
        n = int(num)
        lec = lecture(n)
        src = W / f"{num}.en-orig.json3"
        events = [
            e
            for e in json.loads(src.read_text())["events"]
            if "".join(x.get("utf8", "") for x in e.get("segs", [])).strip()
        ]
        times = [e["tStartMs"] / 1000 for e in events]
        mm, ss = map(int, lec.video_length.split(":"))
        starts = [int(line.split("|")[0]) for line in lines] + [60 * mm + ss]
        assert len(lines) == 6 and starts[0] == 0 and times == sorted(times) and times[-1] < starts[-1]
        prior, addition = AUDIT[n - 1].split(" / ")
        report += [
            f"## [{num} · {lec.title}]({lec.video_url})",
            "",
            f"기존 범위 · {prior}",
            f"보강 범위 · {addition}",
            f"발화 {len(times)}개 · 첫 시작 {times[0]} s · 마지막 시작 {times[-1]} s · 영상 {lec.video_length}",
            "",
            "| 구간 | 발화 | Topic | 연결한 식과 예제 |",
            "|---|---:|---|---|",
        ]
        rows = []
        cells = [
            cell(
                "markdown",
                f"# {num} · {lec.title}\n{addition}\n\n입력 u를 제시된 값 중 하나로 바꿔 실행하세요. 합성 실험과 강의에서 읽은 근삿값을 사용합니다.",
                num + "-intro",
            )
        ]
        for i, line in enumerate(lines):
            t, name, body, formula, param, values, expr, label, s1, s2 = line.split("|")
            values = json.loads("[" + values + "]")
            vals = []
            for u in values:
                # Execute only the locally authored numeric examples, never downloaded text.
                ns = {}
                exec(code(expr, u).split("print(")[0], ns)
                vals.append(float(ns["answer"]))
            assert all(np.isfinite(vals))
            key = f"{num}-{i + 1}"
            a, b = starts[i : i + 2]
            count = sum(a <= t < b for t in times)
            assert count
            url = f"{lec.video_url}&t={a}s"
            report.append(f"| [{clock(a)}–{clock(b)}]({url}) | {count} | {name} | {body} {formula} |")
            for idx, t0 in enumerate(times):
                if a <= t0 < b:
                    ledger.append(
                        [
                            num,
                            idx + 1,
                            int(events[idx]["tStartMs"]),
                            key,
                            name,
                            f"{lec.video_url}&t={int(t0)}s",
                            1 + i // 3,
                            i + 1,
                        ]
                    )
            choices = sorted(set(display(v) for v in vals), key=float)
            for v in [0, 1, 2, -1, 3, 4]:
                if len(choices) >= 3:
                    break
                if display(v) not in choices:
                    choices.append(display(v))
            choices = choices[(n + i) % 3 :] + choices[: (n + i) % 3]
            rows.append(
                dict(
                    start=a,
                    end=b,
                    count=count,
                    name=name,
                    body=body,
                    formula=formula,
                    param=param,
                    values=values,
                    expr=expr,
                    label=label,
                    vals=vals,
                    shown=list(map(display, vals)),
                    voice=[s1, s2],
                    choices=choices,
                )
            )
            cells += [
                cell(
                    "markdown",
                    f"## {i + 1}. [{name}]({url})\n{body}\n\n`{formula}`\n\n{param} → u ∈ {values} → {label}\n\n{s1}",
                    key + "-read",
                ),
                cell("code", code(expr, values[1]), key + "-run"),
                cell("markdown", s2, key + "-solve"),
            ]
        assert sum(r["count"] for r in rows) == len(times)
        if n in [10, 11, 12]:
            cells += [
                cell(
                    "markdown",
                    "## Four Filters\n20번에서 켜지는 Step, 두 Cosine과 Impulse를 같은 장치에 넣습니다. 표본 번호를 바꿔 표의 한 행을 읽어 보세요.",
                    num + "-bank",
                ),
                cell(
                    "code",
                    "import numpy as np\n"
                    + inspect.getsource(compare_filters)
                    + "\nfor signal in ['Step at 20','Low · π/8','High · 7π/8','Impulse']:\n    print(signal)\n    for name, samples in compare_filters(signal).items():\n        print(name, samples[20:26])",
                    num + "-filter",
                ),
            ]
        book.extend(cells)
        (OUT / f"{num}.ipynb").write_text(notebook(cells))
        report.append("")
        master.append(
            dict(
                n=n,
                prior=prior,
                addition=addition,
                count=len(times),
                first=times[0],
                last=times[-1],
                sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                rows=rows,
            )
        )
    with (OUT / "cue-index.csv").open("w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(["lecture", "cue", "start_ms", "section", "topic", "source", "worksheet_page", "exercise"])
        writer.writerows(ledger)
    (OUT / "coverage.json").write_text(json.dumps(master, ensure_ascii=False, indent=1))
    (OUT / "audit.md").write_text("\n".join(report))
    (OUT / "all.ipynb").write_text(notebook(book))
    print(len(master), sum(c["count"] for c in master))


if __name__ == "__main__":
    build()
