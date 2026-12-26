"""Files linked from the seven interactive experiments and the chapter player."""

from pathlib import Path

from streamlit import runtime

MEDIA = Path(__file__).resolve().parents[2] / "assets" / "fourier"
TITLES = ("파동 합치기", "원과 파동", "주파수 찾기", "음의 주파수", "관측 시간", "소리 편집", "직접 그리기")


def stem(n: int) -> str:
    return "fourier-winding" if n == 3 else f"fourier-{n:02}"


def example(n: int) -> str:
    return "fourier_steps.py" if n == 3 else f"{stem(n)}.py"


# Only make the seven lessons and their companion files available to the simulator.
FILES: dict[str, tuple[Path, str]] = {}
for i in range(1, len(TITLES) + 1):
    for extension, mime in ((".mp4", "video/mp4"), (".ko.vtt", "text/vtt")):
        filename = stem(i) + extension
        FILES[filename] = (MEDIA / filename, mime)
    FILES[example(i)] = (MEDIA / (example(i) + ".txt"), "text/x-python")


def media_urls() -> dict[str, str]:
    """Use the same media service as st.video, including on Community Cloud."""
    manager = runtime.get_instance().media_file_mgr
    urls = {}
    for name, (path, mime) in FILES.items():
        download = mime != "video/mp4"
        url = manager.add(
            str(path),
            mime,
            f"fourier-explorer-{name}",
            file_name=name if download else None,
            is_for_static_download=download,
        )
        # srcdoc inherits the public app's /~/+/ prefix when URLs are relative.
        urls[name] = "." + url if url.startswith("/") else url
    return urls
