"""Build the synchronized lesson from the approved narration takes and the first edition.

Use python -m tools.discovery.recording WORK_DIRECTORY FONT_DIRECTORY.
WORK_DIRECTORY contains original.wav (48 kHz mono PCM), old.vtt and audio/01a.wav
through 33a.wav and 71a.wav through 85a.wav. The release manifest supplies the packaged movie checksum.
"""

import hashlib
import json
import math
import re
import subprocess
import sys
import wave
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pymupdf as fitz
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from sp.captions import seconds
from tools.discovery.area import draw as draw_area
from tools.discovery.build import ASSET
from tools.notes.layout import register_fonts, runs, width


def stamp(t):
    t = round(t * 10)
    return f"{t // 36000:02}:{t // 600 % 60:02}:{t // 10 % 60:02}.{t % 10}00"


def source(w):
    return [
        [(seconds(a), seconds(b), s) for a, b, s in re.findall(r"([\d:.]+) --> ([\d:.]+)\n([^\n]+)", block)]
        for block in (w / "old.vtt").read_text().split("NOTE ")[1:]
    ]


def ordered():
    orig = json.loads((ASSET / "chapters.json").read_text())
    steps = json.loads((ASSET / "assumptions.json").read_text())
    seq = []
    for n, ch in enumerate(orig, 1):
        for k, item in enumerate(steps, 1):
            if item["scene"] == n:
                seq.append(dict(item, step=k, links=[]))
        seq.append(dict(ch, scene=n))
    return seq


def narration(w, steps, original, lines):
    sensor = {34: 81, 35: 82, 36: 83, 39: 84, 40: 85}
    with wave.open(str(w / "original.wav")) as audio:
        for p, ch in enumerate(steps, 1):
            if "step" in ch or 21 <= p <= 30 or p in sensor:
                if p in sensor:
                    k = sensor[p]
                elif 21 <= p <= 30:
                    k = 80 if p == 21 else p + 49
                else:
                    k = ch["step"] - (9 if p > 30 else 0)
                num, *words = lines[k - 1].split("|")
                assert int(num) == k
                cues = []
                t = 0
                for s in words:
                    cues.append((t, s))
                    duration = len(re.sub("[^가-힣]", "", s)) / 4.9 + 1.25
                    t += math.floor(duration * 10 + 0.5) / 10 if k >= 71 else round(duration, 1)
                take = w / "takes" / f"{k:02}a.wav"
                if not take.exists():
                    take = w / "audio" / take.name
                with wave.open(str(take)) as v:
                    assert v.getframerate() == 48000 and v.getsampwidth() == 2
                    samples = (
                        np.frombuffer(v.readframes(v.getnframes()), "<i2")
                        .astype(float)
                        .reshape(-1, v.getnchannels())
                        .mean(axis=1)
                    )
                    assert abs(len(samples) / 48000 - t - 0.5) < 0.11, (k, t, len(samples) / 48000)
                # Use the quietest boundary near each scheduled sentence.
                env = np.sqrt((samples[: len(samples) // 480 * 480].reshape(-1, 480) ** 2).mean(axis=1))
                for j, (tt, s) in enumerate(cues[1:], 1):
                    ts = np.arange(round(tt * 100) - 130, round(tt * 100) + 131)
                    costs = np.convolve(env, np.ones(21) / 21, mode="same")[ts] + 0.45 * abs(ts - tt * 100)
                    cues[j] = (round(ts[costs.argmin()] / 10) / 10, s)
            else:
                cs = original[ch["scene"] - 1]
                start = cs[0][0]
                cues = [(round(a - start, 1), s) for a, _, s in cs]
                audio.setpos(round(start * 48000))
                samples = np.frombuffer(audio.readframes(round((cs[-1][1] - start) * 48000)), "<i2").astype(float)
            # Normalize the active speech level, with a soft peak limiter.
            rms = np.sqrt(np.mean(samples**2))
            assert rms > 50, (p, rms)
            samples *= 2350 / rms
            loud = abs(samples) > 25500
            samples[loud] = np.sign(samples[loud]) * (25500 + 6100 * np.tanh((abs(samples[loud]) - 25500) / 6100))
            samples[:480] *= np.linspace(0, 1, 480)
            samples[-480:] *= np.linspace(1, 0, 480)
            yield samples.astype("<i2"), cues


def wrap(s, size, maxw):
    lines = [""]
    for word in s.split():
        tmp = (lines[-1] + " " + word).strip()
        if width(tmp, size) > maxw:
            lines.append(word)
        else:
            lines[-1] = tmp
    return lines


def draw(cv, x, y, s, sz, c, b=False):
    cv.setFillColor(HexColor(c))
    for f, r in runs(s, b):
        cv.setFont(f, sz)
        cv.drawString(x, y, r)
        x += cv.stringWidth(r, f, sz)


def strips(w, seq, timeline):
    buf = BytesIO()
    cv = Canvas(buf, pagesize=(1280, 152), invariant=True)
    for page, _j, _a, _b, s in timeline:
        cv.setFillColor(HexColor("#102740"))
        cv.rect(0, 0, 1280, 152, fill=1, stroke=0)
        cv.setFillColor(HexColor("#40daca"))
        cv.rect(0, 147, 1280 * page / 76, 5, fill=1, stroke=0)
        draw(cv, 40, 112, f"{page:02} / 76     {seq[page - 1]['title']}", 19, "#87e3d7", True)
        draw(cv, 1060, 112, f"필기노트  {page:02}쪽", 18, "#c5d8ea")
        sz = 29
        lines = wrap(s, sz, 1190)
        while len(lines) > 2:
            sz -= 1
            lines = wrap(s, sz, 1190)
        assert sz >= 21
        for i, line in enumerate(lines):
            draw(cv, 640 - width(line, sz) / 2, 51 + 19 * (len(lines) - 1) - 41 * i, line, sz, "#ffffff")
        cv.showPage()
    cv.save()
    doc = fitz.open(stream=buf.getvalue(), filetype="pdf")
    slides = fitz.open(ASSET / "Fourier_Slides_KO.pdf")
    with ZipFile(ASSET / "worked.zip") as z:
        worked = {}
        for key in ("34A", "35A", "38B", "38C", "39B", "39C"):
            raw = fitz.Pixmap(z.read(key + ".png"))
            worked[key] = fitz.Pixmap(raw, 1280, 720, None)
    path = w / "frames"
    path.mkdir(exist_ok=True)
    prev = 0
    listing = []
    for idx, (page, _j, a, b, _s) in enumerate(timeline):
        if page != prev:
            pg = slides[page - 1].get_pixmap(matrix=fitz.Matrix(4 / 3, 4 / 3))
            prev = page
        pic = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 1280, 872), False)
        focus = {
            34: {4: "34A", 5: "34A", 6: "34A"},
            35: {3: "35A", 4: "35A"},
            39: {1: "38B", 2: "38B", 3: "38C", 4: "38C", 5: "38C"},
            40: {0: "39B", 3: "39C", 4: "39C"},
        }.get(page, {}).get(_j)
        visual = worked[focus] if focus else pg
        pic.copy(visual, visual.irect)
        strip = doc[idx].get_pixmap()
        strip.set_origin(0, 720)
        pic.copy(strip, strip.irect)
        frame = path / f"{idx:03}.png"
        if 21 <= page <= 30:
            # One vector drawing per animation frame. Hold static scenes for the full cue.
            ticks = round((b - a) * 10)
            rate = 2 if page in (22, 24, 25, 26, 27, 28, 29) else ticks
            batch = BytesIO()
            cv = Canvas(batch, pagesize=(960, 540), invariant=True)
            for tick in range(0, ticks, rate):
                draw_area(cv, seq[page - 1], page, _j + tick / ticks)
                cv.showPage()
            cv.save()
            last = None
            total = 0
            with fitz.open(stream=batch.getvalue(), filetype="pdf") as frames:
                for k, anim in enumerate(frames):
                    tick = k * rate
                    length = min(rate, ticks - tick)
                    image = anim.get_pixmap(matrix=fitz.Matrix(4 / 3, 4 / 3))
                    pic.copy(image, image.irect)
                    if tick <= ticks / 2 < tick + length:
                        pic.save(frame)
                    digest = image.digest
                    if last == digest:
                        total += length
                        listing[-1] = f"duration {total / 10:.1f}"
                        continue
                    total = length
                    last = digest
                    target = path / f"{idx:03}-{tick:03}.png"
                    pic.save(target)
                    listing += ["file " + str(target), "option framerate 10", f"duration {total / 10:.1f}"]
            continue
        pic.save(frame)
        listing += ["file " + str(frame), "option framerate 10", f"duration {b - a:.1f}"]
    listing += ["file " + str(frame), "option framerate 10"]
    (w / "frames.txt").write_text("\n".join(listing) + "\n")


def build(w):
    seq = ordered()
    vtt = ["WEBVTT"]
    info = [";FFMETADATA1", "title=푸리에 변환을 처음부터 발견하기 · 76장"]
    timeline = []
    start = 0
    lines = Path(__file__).with_name("narration.txt").read_text().splitlines()
    lines.extend([""] * (70 - len(lines)))
    lines.extend(Path(__file__).with_name("area_speech.txt").read_text().splitlines())
    lines.extend(Path(__file__).with_name("sensor_speech.txt").read_text().splitlines())
    with wave.open(str(w / "narration.wav"), "wb") as dest:
        dest.setparams((1, 2, 48000, 0, "NONE", ""))
        for p, (samples, cues) in enumerate(narration(w, seq, source(w), lines), 1):
            ch = seq[p - 1]
            end = round(start + len(samples) / 48000, 1)
            dest.writeframes(samples.tobytes())
            ch.update(start=start, end=end, page=p)
            title = f"{p:02}　{ch['title']}"
            vtt.append("NOTE " + title)
            info += [
                "[CHAPTER]",
                "TIMEBASE=1/1000",
                f"START={round(1000 * start)}",
                f"END={round(1000 * end)}",
                "title=" + title,
            ]
            for j, (a, s) in enumerate(cues):
                stop = round(start + cues[j + 1][0], 1) if j < len(cues) - 1 else end
                at = round(start + a, 1)
                timeline.append((p, j, at, stop, s))
                vtt.append(f"{stamp(at)} --> {stamp(stop)}\n" + "\n".join(wrap(s, 27, 1160)))
            start = end
    (ASSET / "Fourier_Discovery_KO.ko.vtt").write_text("\n\n".join(vtt) + "\n")
    (w / "meta.txt").write_text("\n".join(info) + "\n")
    (w / "sequence.json").write_text(json.dumps(seq, ensure_ascii=False))
    (w / "timing.json").write_text(json.dumps(timeline, ensure_ascii=False))
    print(start, len(timeline), flush=True)
    strips(w, seq, timeline)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(w / "frames.txt"),
            "-i",
            str(w / "narration.wav"),
            "-i",
            str(w / "meta.txt"),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map_metadata",
            "2",
            "-map_chapters",
            "2",
            "-t",
            str(start),
            "-vf",
            "fps=10,format=yuv420p",
            "-c:v",
            "libx264",
            "-threads",
            "6",
            "-preset",
            "veryfast",
            "-crf",
            "23",
            "-g",
            "180",
            "-c:a",
            "aac",
            "-b:a",
            "56k",
            "-movflags",
            "+faststart",
            str(w / "lecture.mp4"),
        ],
        check=True,
    )


def package(w):
    seq = json.loads((w / "sequence.json").read_text())
    movie = (w / "lecture.mp4").read_bytes()
    # Keep part sizes small for the Streamlit deployment.
    chunk = min(7300000, math.ceil(len(movie) / 10))
    parts = math.ceil(len(movie) / chunk)
    for i in range(parts):
        (ASSET / "media" / f"Fourier_Discovery_KO.mp4.{i + 1:03}").write_bytes(movie[chunk * i : chunk * (i + 1)])
    manifest = dict(
        digest=hashlib.sha256(movie).hexdigest(),
        parts=parts,
        pages=[{k: ch[k] for k in ("scene", "step", "start", "end") if k in ch} for ch in seq],
    )
    (ASSET / "timeline.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(len(movie), parts)


if __name__ == "__main__":
    register_fonts(Path(sys.argv[2]))
    (package if "--package" in sys.argv else build)(Path(sys.argv[1]))
