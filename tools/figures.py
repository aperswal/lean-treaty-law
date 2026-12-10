import html
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import cast

import structlog

WORD = re.compile(
    r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>'
)
PAGE = re.compile(r"<page [^>]*>(.*?)</page>", re.DOTALL)
DPI = 200
POINT = 72
MARGIN = 42.0
SIDE = 12.0
LINE = 4.0
log = structlog.stdlib.get_logger()
HIGHLIGHT = "rgba(255,200,0,0.38)"


@dataclass(frozen=True)
class Word:
    x0: float
    y0: float
    x1: float
    y1: float
    text: str


@dataclass(frozen=True)
class Figure:
    name: str
    volume: int
    words: tuple[str, ...]
    occurrence: int


def norm(text: str) -> str:
    return re.sub(r"[^0-9a-z]", "", html.unescape(text).lower())


def pages(pdf: Path) -> list[list[Word]]:
    out = subprocess.run(
        ["pdftotext", "-bbox", str(pdf), "-"], check=True, capture_output=True, text=True
    ).stdout
    return [
        [
            Word(
                float(m.group(1)),
                float(m.group(2)),
                float(m.group(3)),
                float(m.group(4)),
                norm(m.group(5)),
            )
            for m in WORD.finditer(page.group(1))
        ]
        for page in PAGE.finditer(out)
    ]


def matches(words: list[Word], wanted: tuple[str, ...]) -> list[list[Word]]:
    texts = [w.text for w in words if w.text]
    kept = [w for w in words if w.text]
    size = len(wanted)
    return [
        kept[i : i + size]
        for i in range(len(texts) - size + 1)
        if tuple(texts[i : i + size]) == wanted
    ]


def locate(book: list[list[Word]], figure: Figure) -> tuple[int, list[Word]] | None:
    found = [
        (number, hit)
        for number, words in enumerate(book, 1)
        for hit in matches(words, figure.words)
    ]
    if len(found) < figure.occurrence:
        log.warning("figure.missing", name=figure.name, matches=len(found))
        return None
    return found[figure.occurrence - 1]


def lines(hit: list[Word]) -> list[tuple[float, float, float, float]]:
    rows: dict[int, list[Word]] = {}
    for word in hit:
        rows.setdefault(round(word.y0 / LINE), []).append(word)
    return [
        (
            min(w.x0 for w in row),
            min(w.y0 for w in row),
            max(w.x1 for w in row),
            max(w.y1 for w in row),
        )
        for row in rows.values()
    ]


def render(pdf: Path, out: Path, number: int, page: list[Word], hit: list[Word]) -> list[list[int]]:
    top = min(w.y0 for w in hit) - MARGIN
    bottom = max(w.y1 for w in hit) + MARGIN
    near = [w for w in page if top <= w.y0 <= bottom] or hit
    left = min(w.x0 for w in near) - SIDE
    right = max(w.x1 for w in near) + SIDE
    scale = DPI / POINT
    box = [round(v * scale) for v in (left, top, right - left, bottom - top)]
    stem = out.with_suffix("")
    subprocess.run(
        [
            "pdftoppm",
            "-f",
            str(number),
            "-l",
            str(number),
            "-r",
            str(DPI),
            "-singlefile",
            "-png",
            "-x",
            str(box[0]),
            "-y",
            str(box[1]),
            "-W",
            str(box[2]),
            "-H",
            str(box[3]),
            str(pdf),
            str(stem),
        ],
        check=True,
    )
    boxes = [
        [
            round((x0 - left) * scale) - 4,
            round((y0 - top) * scale) - 3,
            round((x1 - left) * scale) + 4,
            round((y1 - top) * scale) + 3,
        ]
        for x0, y0, x1, y1 in lines(hit)
    ]
    plain = out.with_name(out.stem + "-plain.png")
    subprocess.run(["cp", str(out), str(plain)], check=True)
    command = ["convert", str(out), "-fill", HIGHLIGHT]
    for a, b, c, d in boxes:
        command += ["-draw", f"rectangle {a},{b} {c},{d}"]
    subprocess.run([*command, str(out)], check=True)
    return boxes


def main() -> None:
    spec, pdfs, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    raw = cast("list[dict[str, object]]", json.loads(spec.read_text()))
    figures = [
        Figure(
            str(f["name"]),
            int(str(f["volume"])),
            tuple(str(f["words"]).split()),
            int(str(f["occurrence"])),
        )
        for f in raw
    ]
    books: dict[int, list[list[Word]]] = {}
    index: dict[str, dict[str, object]] = {}
    for figure in figures:
        pdf = pdfs / f"v{figure.volume}.pdf"
        book = books.setdefault(figure.volume, pages(pdf))
        located = locate(book, figure)
        if located is None:
            continue
        number, hit = located
        boxes = render(pdf, out / f"{figure.name}.png", number, book[number - 1], hit)
        index[figure.name] = {"volume": figure.volume, "page": number, "boxes": boxes}
        log.info("figure.done", name=figure.name, page=number)
    (out / "pages.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    main()
