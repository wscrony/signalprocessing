"""Render the chapter player from shared lab data and timed Korean voice takes."""

import functools
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

from tools.source_lab.build import OUT, W, clock

fontroot = Path(matplotlib.get_data_path()) / "fonts/ttf"
bg = "#edf3fa"
navy = "#102846"
blue = "#1952bf"
gray = "#435d77"
teal = "#006b63"
white = "#ffffff"
orange = "#a34700"


@functools.lru_cache(None)
def font(kor, bold, size):
    if kor:
        file = W / ("NanumGothic-Bold.ttf" if bold else "NanumGothic-Regular.ttf")
    else:
        file = fontroot / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    return ImageFont.truetype(str(file), size)


def pieces(s, size, bold):
    for word in re.findall("[가-힣]+|[^가-힣]+", s):
        f = font("가" <= word[0] <= "힣", bold, size)
        yield word, f, f.getlength(word)


def width(s, size, bold=False):
    return sum(p[2] for p in pieces(s, size, bold))


def line(x, y, s, size, color=navy, bold=False, limit=1200, align="left"):
    s = str(s)
    while width(s, size, bold) > limit:
        size -= 1
    if align == "center":
        x -= width(s, size, bold) / 2
    for word, f, w in pieces(s, size, bold):
        draw.text((x, y), word, font=f, fill=color, anchor="ls")
        x += w


def wrap(s, size, limit):
    lines = [""]
    for word in s.split():
        joined = (lines[-1] + " " + word).strip()
        if width(joined, size) > limit and lines[-1]:
            lines.append(word)
        else:
            lines[-1] = joined
    return lines


def card(num, i, row, stage, caption, path):
    global draw
    im = Image.new("RGB", (1280, 720), bg)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, 1280, 94), navy)
    line(
        44,
        38,
        f"SOURCE LAB    /    {num}    +    {i + 1:02}      •      ORIGINAL    {clock(row['start'])}",
        19,
        "#8ce5e1",
        True,
    )
    line(44, 78, row["name"], 33, white, True, 925)
    for a in range(6):
        draw.rounded_rectangle((982 + a * 43, 51, 1016 + a * 43, 59), 4, fill="#6fdfcb" if a <= i else "#475f79")
    draw.rounded_rectangle((32, 113, 1248, 277), 17, fill=white)
    lines = wrap(row["body"], 24, 1150)
    assert len(lines) <= 4, (num, i, lines)
    for j, s in enumerate(lines):
        line(58, 147 + 31 * j, s, 24, gray)
    line(58, 256, row["formula"], 28, blue, True, 1160)
    draw.rounded_rectangle((32, 292, 762, 575), 17, fill=navy)
    line(
        58,
        333,
        ("01    READ" if stage == 0 else "02    PYTHON" if stage < 3 else "03    CHECK") + "    /    " + row["param"],
        22,
        "#8ce5e1",
        True,
        670,
    )
    u = row["values"][1]
    expr = row["expr"]
    extra = ["z = np.exp(1j*np.pi*u)"] if "polyval" in expr else []
    if "polyval" in expr:
        extra += ["B = np.polyval([1,0,1], z)", "A = np.polyval([1,-3/8,-7/16], z)"]
        expr = "abs(B/A)"
    code = ["import numpy as np", f"u = {u}"] + extra + ["answer = " + expr, "print(answer)"]
    for k, s in enumerate(code):
        active = (
            (stage == 0 and k == 1)
            or (stage in [1, 2] and k in range(2, len(code) - 1))
            or (stage == 3 and k == len(code) - 1)
        )
        line(60, 373 + k * (30 if extra else 38), s, 23, "#ffda89" if active else "#c9ddf6", active, 674)
    if not extra:
        line(
            58,
            550,
            "u  →  "
            + row["label"]
            + "     /     "
            + ("   ·   ".join(row["choices"]) if stage < 3 else "answer ≈ " + row["shown"][1]),
            23,
            "#8ce5e1",
            True,
            675,
        )
    draw.rounded_rectangle((780, 292, 1248, 575), 17, fill=white)
    line(804, 333, row["label"], 23, teal, True, 413)
    a, b = min(0, *row["vals"]), max(0, *row["vals"])

    def yy(v):
        return 507 - (v - a) * 118 / (b - a or 1)

    draw.line((807, yy(0), 1220, yy(0)), fill="#97b1c3", width=2)
    for k, v in enumerate(row["vals"]):
        x = 875 + k * 140
        hide = stage == 0 or (stage < 3 and k == 1)
        if not hide:
            low, high = sorted([yy(0), yy(v)])

            draw.rectangle((x - 33, low, x + 33, max(low + 2, high)), fill=blue if k == 1 else "#73bcb9")
        line(
            x,
            380 if hide else (yy(v) - 10 if v >= 0 else yy(v) + 22),
            "?" if hide else row["shown"][k],
            21,
            blue if k == 1 else teal,
            True,
            130,
            "center",
        )
        line(x, 558, "u=" + str(row["values"][k]), 20, navy, True, 132, "center")
    draw.rectangle((0, 592, 1280, 720), "#0a1a31")
    lines = wrap(caption, 28, 1170)
    assert len(lines) <= 2
    for j, s in enumerate(lines):
        line(640, 666 - 22 * (len(lines) - 1) + 44 * j, s, 28, white, False, 1190, "center")
    im.save(path, compress_level=2)


def stamp(t):
    ms = round(t * 1000)
    return f"00:{ms // 60000:02}:{ms // 1000 % 60:02}.{ms % 1000:03}"


def render(ch):
    num = f"{ch['n']:02}"
    folder = W / ("frames" + num)
    folder.mkdir(exist_ok=True)
    parts = []
    vtt = ["WEBVTT", ""]
    offset = 0
    wav = folder / "track.wav"
    with wave.open(str(wav), "wb") as dest:
        for j, k in enumerate("ab"):
            duration, plan = json.loads((W / "plan" / f"{num}{k}.json").read_text())
            take = {"11a": "11c", "12b": "12c"}.get(num + k, num + k)
            with wave.open(str(W / "audio" / f"{take}.wav"), "rb") as audio:
                if not j:
                    dest.setparams(audio.getparams())
                data = audio.readframes(audio.getnframes())
                assert abs(audio.getnframes() / audio.getframerate() - duration) < 0.05
                # Remove an unrelated pickup and a chime, without changing timing.
                trim = {"01b": 1.8, "04b": 3.56, "11c": 1.4}.get(take, 0)
                if trim:
                    length = int(audio.getframerate() * trim) * audio.getsampwidth() * audio.getnchannels()
                    data = bytes(length) + data[length:]
                if take == "10a":
                    # Repair five mispronunciations of the same Korean word
                    # using a clean reading by the same speaker in lesson 12.
                    with wave.open(str(W / "audio/12c.wav"), "rb") as source:
                        rate = source.getframerate()
                        source.setpos(round(23.15 * rate))
                        word = source.readframes(round(0.413 * rate))
                    for start, end in [(1.075, 1.608), (11.55, 12.02), (20.29, 20.83), (28.76, 29.18), (37.50, 37.92)]:
                        pos = round(rate * start) * 4
                        stop = round(rate * end) * 4
                        data = (
                            data[:pos]
                            + word
                            + bytes(max(0, stop - pos - len(word)))
                            + data[max(stop, pos + len(word)) :]
                        )
                dest.writeframes(data)
            for idx, seg in enumerate(plan):
                i = j * 3 + idx // 2
                row = ch["rows"][i]
                assert row["voice"][idx % 2] == seg["text"]
                if not idx % 2:
                    vtt.extend(["NOTE " + row["name"], ""])
                start = offset + seg["start"]
                end = offset + seg["end"]
                detail = (
                    row["formula"]
                    if idx % 2 == 0
                    else f"{row['param']} = {row['values'][1]}   →   {row['label']} ≈ {row['shown'][1]}"
                )
                vtt.extend([stamp(start) + " --> " + stamp(end), seg["text"], detail.replace("<", "&lt;"), ""])
                left = offset + (seg["start"] - 0.4 if idx else 0)
                right = offset + (plan[idx + 1]["start"] - 0.4 if idx < 5 else duration)
                for m in range(2):
                    image = folder / f"{i}-{idx % 2}-{m}.png"
                    card(num, i, row, (idx % 2) * 2 + m, seg["text"], image)
                    parts.append((left + (right - left) * m / 2, image))
            offset += duration
    (OUT / f"{num}.ko.vtt").write_text("\n".join(vtt).rstrip() + "\n")
    seq = folder / "frames.txt"
    starts = [round(t * 5) for t, _ in parts] + [round(offset * 5)]
    seq.write_text(
        "".join(
            f"file '{img}'\noption framerate 5\nduration {(starts[j + 1] - starts[j]) / 5}\n"
            for j, (_, img) in enumerate(parts)
        )
        + f"file '{parts[-1][1]}'\noption framerate 5\n"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(seq),
            "-i",
            str(wav),
            "-vf",
            "fps=5",
            "-t",
            f"{offset:.1f}",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "17",
            "-preset",
            "veryfast",
            "-threads",
            "4",
            "-c:a",
            "aac",
            "-ac",
            "1",
            "-b:a",
            "88k",
            "-movflags",
            "+faststart",
            str(OUT / f"{num}.mp4"),
        ],
        check=True,
    )
    print(num, offset, flush=True)


if __name__ == "__main__":
    for ch in json.loads((OUT / "coverage.json").read_text()):
        if ch["n"] in map(int, sys.argv[2:]):
            render(ch)
