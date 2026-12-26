"""Files linked from the seven interactive experiments and the chapter player."""

from pathlib import Path

from starlette.requests import Request
from starlette.responses import FileResponse, Response

MEDIA = Path(__file__).resolve().parents[2] / "assets" / "fourier"
TITLES = ("파동 합치기", "원과 파동", "주파수 찾기", "음의 주파수", "관측 시간", "소리 편집", "직접 그리기")


def stem(n: int) -> str:
    return "fourier-winding" if n == 3 else f"fourier-{n:02}"


def example(n: int) -> str:
    return "fourier_steps.py" if n == 3 else f"{stem(n)}.py"


# Only these specific lesson files are public. Resolve names before handling a request.
FILES: dict[str, tuple[Path, str]] = {}
for i in range(1, len(TITLES) + 1):
    for extension, mime in ((".mp4", "video/mp4"), (".ko.vtt", "text/vtt")):
        filename = stem(i) + extension
        FILES[filename] = (MEDIA / filename, mime)
    FILES[example(i)] = (MEDIA / (example(i) + ".txt"), "text/x-python")


async def lesson_file(request: Request) -> Response:
    """Serve just the selected file, supporting range requests for in-video seeking."""
    name = request.path_params["asset"]
    if name not in FILES:
        return Response(status_code=404)
    path, mime = FILES[name]
    if not path.is_file():
        return Response(status_code=404)
    return FileResponse(
        path,
        media_type=mime,
        filename=name,
        content_disposition_type="inline" if mime == "video/mp4" else "attachment",
        headers={"Cache-Control": "public, max-age=300", "X-Content-Type-Options": "nosniff"},
    )
