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
    manifest = json.loads((ASSETS / "timeline.json").read_text())
    assert len(parts) == manifest["parts"]
    digest = sha256()
    for part in parts:
        digest.update(part.read_bytes())
    assert digest.hexdigest() == manifest["digest"]
    for item in ("Fourier_Workbook_KO.pdf", "Fourier_Slides_KO.pdf"):
        assert (ASSETS / item).read_bytes().startswith(b"%PDF-")
    with ZipFile(ASSETS / "synced.zip") as slides:
        assert slides.namelist() == [f"{n:02d}.png" for n in range(1, 35)]
        assert slides.testzip() is None


def test_chapters_and_captions_stay_in_sync():
    vtt = (ASSETS / "Fourier_Discovery_KO.ko.vtt").read_text(encoding="utf-8")
    chapters = json.loads((ASSETS / "chapters.json").read_text(encoding="utf-8"))
    html, duration = transcript(vtt)
    timing = json.loads((ASSETS / "timeline.json").read_text())["pages"]
    steps = json.loads((ASSETS / "assumptions.json").read_text())
    assert len(timing) == html.count("<h3><button") == 76
    assert duration == "72:03"
    cues = [[seconds(x) for x in line.split(" --> ")] for line in vtt.splitlines() if " --> " in line]
    assert len(cues) == 401
    assert cues[0][0] == 0 and cues[-1][1] == timing[-1]["end"]
    assert all(a < b for a, b in cues)
    assert all(a[1] == b[0] for a, b in zip(cues, cues[1:]))
    notes = vtt.split("NOTE ")[1:]
    assert len(notes) == len(timing)
    for i, (ch, block) in enumerate(zip(timing, notes)):
        chapter = steps[ch["step"] - 1] if "step" in ch else chapters[ch["scene"] - 1]
        assert chapter["prompt"] and chapter["notes"]
        assert block.startswith(f"{i + 1:02d}　{chapter['title']}\n")
        rows = [l.split(" --> ") for l in block.splitlines() if " --> " in l]
        assert seconds(rows[0][0]) == ch["start"] and seconds(rows[-1][1]) == ch["end"]


def test_assumption_pages_keep_the_original_timeline_and_note_references():
    import re

    steps = json.loads((ASSETS / "assumptions.json").read_text())
    assert len(steps) == 42
    scenes = [step["scene"] for step in steps]
    assert scenes == sorted(scenes) and min(scenes) == 2 and max(scenes) == 33
    assert all(step[k] for step in steps for k in ("title", "tag", "desc", "why", "prompt", "notes", "hint"))
    assert [s["note_id"] for s in steps if s["scene"] == 6] == ["combine", "amplitude", "shared"]
    assert [s["note_id"] for s in steps if isinstance(s["note_id"], int)] == list(range(1, 19))
    ids = [s["note_id"] for s in steps]
    assert len(set(ids)) == len(ids)
    assert [s["note_id"] for s in steps if s["scene"] == 7] == [
        "inputs",
        "outputs",
        "proof",
        "miss",
        "scale",
        *(f"area{p}" for p in range(21, 30)),
    ]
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


def test_notes_are_aligned_and_have_separate_solution_pages():
    import re

    checkpoints = (ROOT / "tools/discovery/checkpoints.txt").read_text().splitlines()
    assert len(checkpoints) == 76
    for row in checkpoints:
        _, q, choices, answer = row.split("|")
        assert "____" in q and len(choices.split(", ")) >= 2
        assert answer.split(". ", 1)[0] in choices.split(", ")
    doc = (ASSETS / "Fourier_Workbook_KO.pdf").read_bytes()
    assert len(re.findall(rb"/Type\s*/Page\b", doc)) == 100


def test_sampling_rectangles_and_pairs():
    from math import cos, isclose, pi

    for n in (2, 4, 8, 16, 32, 128):
        values = [cos(2 * pi * i / n) ** 2 for i in range(n)]
        assert isclose(sum(values) / n, 1.0 if n == 2 else 0.5)
    pairs = [(i, i + 8) for i in (*range(8), *range(16, 24))]
    assert sorted(i for pair in pairs for i in pair) == list(range(32))
    assert all(isclose(sum(cos(2 * pi * j / 32) ** 2 for j in pair), 1) for pair in pairs)
    new_cues = (ROOT / "tools/discovery/area_speech.txt").read_text().splitlines()
    scripts = {int(line.split("|")[0]): line.split("|")[1:] for line in new_cues}
    vtt = (ASSETS / "Fourier_Discovery_KO.ko.vtt").read_text().split("NOTE ")[1:]
    for page, k in enumerate([80, *range(71, 80)], 21):
        actual = vtt[page - 1].strip().split("\n\n")[1:]
        assert [" ".join(cue.splitlines()[1:]) for cue in actual] == scripts[k]


def test_sensor_measurements_determine_components_from_all_twelve_candidates():
    from math import cos, isclose, pi, sin, sqrt

    # Only the record, sampling interval and band limit are given.
    a, b, q = sqrt(2 + sqrt(2)) / 2, sqrt(2 - sqrt(2)) / 2, sqrt(2) / 2
    u = sqrt(2)
    x = [2, u + a, -q, -u - b, -1, -u - b, -q, u + a, 2, u - a, q, -u + b, -3, -u + b, q, u - a]
    components = {}
    for k in range(1, 7):
        terms = []
        for basis in (cos, sin):
            r = [basis(2 * pi * k * n / 16) for n in range(16)]
            den = sum(v * v for v in r)
            num = sum(y * z for y, z in zip(x, r))
            assert isclose(den, 8)
            terms.append(round(num / den, 10))
        if any(terms):
            components[k] = terms
    assert components == {2: [2, 0], 5: [0, 1]}
    for n, value in enumerate(x):
        assert isclose(
            value,
            sum(a * cos(2 * pi * k * n / 16) + b * sin(2 * pi * k * n / 16) for k, (a, b) in components.items()),
            abs_tol=1e-12,
        )


def test_worked_examples_match_the_download():
    import re

    with ZipFile(ASSETS / "worked.zip") as z:
        titles = json.loads(z.read("titles.json"))
        assert len(titles) == 30
        assert {"34A", "38B", "38C", "39A", "39B", "39C", "40A"}.issubset(titles)
        assert all(z.read(k + ".png").startswith(b"\x89PNG") for k in titles)
    assert len(re.findall(rb"/Type\s*/Page\b", (ASSETS / "Fourier_Guided_KO.pdf").read_bytes())) == 76 + len(titles)
