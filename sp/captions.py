"""Turn a chaptered WebVTT file into the clickable transcript beside a video."""

from html import escape


def seconds(stamp: str) -> float:
    h, m, s = stamp.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def transcript(vtt: str) -> tuple[str, str]:
    """Use the last cue's end time so only the chosen MP4 has to be loaded."""
    parts = []
    chapter = ""
    end = 0
    for block in vtt.strip().split("\n\n")[1:]:
        header, _, body = block.partition("\n")
        if header.startswith("NOTE "):
            chapter = escape(header[5:])
            continue
        start, _, finish = header.partition(" --> ")
        at = seconds(start)
        end = round(seconds(finish))
        clock = f"{int(at) // 60:02}:{int(at) % 60:02}"
        if chapter:
            parts.append(f'<h3><button data-time="{at}"><time>{clock}</time>{chapter}</button></h3>')
            chapter = ""
        sentence = escape(" ".join(body.splitlines()))
        parts.append(f'<button class="sentence" data-time="{at}"><time>{clock}</time><span>{sentence}</span></button>')
    return "\n".join(parts), f"{end // 60}:{end % 60:02d}"
