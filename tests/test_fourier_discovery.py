"""Check the public Fourier lesson against its chapter and download assets."""

import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from sp.captions import seconds, transcript

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "fourier" / "discovery"


def test_discovery_assets_match_the_recording():
    parts = sorted((ASSETS / "media").glob("Fourier_Discovery_KO.mp4.*"))
    assert len(parts) == 10
    digest = sha256()
    for part in parts:
        digest.update(part.read_bytes())
    assert digest.hexdigest() == "e10dcbb798d75b4a3c5d327a243cfbd74522f521112237df0ba3d10823551532"
    for item in ("Fourier_Workbook_KO.pdf", "Fourier_Slides_KO.pdf"):
        assert (ASSETS / item).read_bytes().startswith(b"%PDF-")
    with ZipFile(ASSETS / "slides.zip") as slides:
        assert slides.namelist() == [f"{n:02d}.png" for n in range(1, 35)]
        assert slides.testzip() is None


def test_chapters_and_captions_stay_in_sync():
    vtt = (ASSETS / "Fourier_Discovery_KO.ko.vtt").read_text(encoding="utf-8")
    chapters = json.loads((ASSETS / "chapters.json").read_text(encoding="utf-8"))
    html, duration = transcript(vtt)
    assert len(chapters) == html.count("<h3><button") == 34
    assert duration == "27:14"
    cues = [[seconds(x) for x in line.split(" --> ")] for line in vtt.splitlines() if " --> " in line]
    assert len(cues) == 136
    assert cues[0][0] == 0 and cues[-1][1] == 1634.2
    assert all(a < b for a, b in cues)
    assert all(a[1] == b[0] for a, b in zip(cues, cues[1:]))
    for i, chapter in enumerate(chapters):
        assert chapter["start"] == cues[i * 4][0]
        assert chapter["prompt"] and chapter["notes"]
        assert f"NOTE {i + 1:02d}　{chapter['title']}" in vtt


def test_assumption_pages_keep_the_original_timeline_and_note_references():
    import re

    steps = json.loads((ASSETS / "assumptions.json").read_text())
    assert len(steps) == 33
    scenes = [step["scene"] for step in steps]
    assert scenes == sorted(scenes) and min(scenes) == 2 and max(scenes) == 33
    assert all(step[k] for step in steps for k in ("title", "tag", "desc", "why", "prompt", "notes", "hint"))
    assert [s["note_id"] for s in steps if s["scene"] == 6] == ["combine", "amplitude", "shared"]
    assert [s["note_id"] for s in steps if isinstance(s["note_id"], int)] == list(range(1, 19))
    ids = [s["note_id"] for s in steps]
    assert len(set(ids)) == len(ids)
    assert [s["note_id"] for s in steps if s["scene"] == 7] == ["inputs", "outputs", "proof", "miss", "scale"]
    assert ids.index("scale") < ids.index("area") < ids.index("recover") < ids.index("series")
    assert ids.index("series") < ids.index("synthesis") < ids.index("density") < ids.index("recap")
    assert scenes.count(3) == 3
    assert [s["tag"] for s in steps if s["scene"] == 3] == ["기준 파동", "DC Offset", "Phase"]
    with ZipFile(ASSETS / "assumptions.zip") as z:
        assert z.namelist() == [f"{n:02d}.png" for n in range(1, len(steps) + 1)]
        assert z.testzip() is None
    pdf = (ASSETS / "Fourier_Slides_KO.pdf").read_bytes()
    assert len(re.findall(rb"/Type\s*/Page\b", pdf)) == 34 + len(steps)
    html = (ROOT / "lectures/fourier/discovery.html").read_text()
    assert "'step.' + ch.note_id : ch.scene - 1" in html


def test_frequency_comparison_and_sampling_example():
    from math import cos, isclose, pi, sin

    def mixed(t):
        return 3 * cos(2 * pi * t) + 4 * sin(4 * pi * t)

    assert isclose(mixed(0.125) + mixed(0.625), 8)
    for n in (4, 8, 32):
        times = [j / n for j in range(n)]
        y = [mixed(t) for t in times]
        c = [cos(2 * pi * t) for t in times]
        s = [sin(4 * pi * t) for t in times]
        assert isclose(sum(v**2 for v in c) / n, 0.5)
        assert isclose(sum(a * b for a, b in zip(y, c)) / n, 1.5)
        if n == 4:
            assert all(abs(v) < 1e-12 for v in s)
        else:
            assert isclose(sum(a * b for a, b in zip(y, s)), 2 * n)
            assert isclose(sum(v**2 for v in s), n / 2)
