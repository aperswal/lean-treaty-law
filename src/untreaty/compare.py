import csv
import re
from collections import Counter
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from dataclasses import astuple, dataclass, fields
from pathlib import Path

from untreaty.build import volume_number, volume_paths
from untreaty.languages import UNITS, Cited, Version, by_number, cited, quantities, versions

ENGLISH = "en"
KINDS = ("article", *UNITS)
ROMAN = re.compile(r"[IVXLC]+")
NEAR = 0.25


@dataclass(frozen=True)
class Mismatch:
    treaty: int
    volume: int
    article: int
    language: str
    kind: str
    english_translated: bool
    other_translated: bool
    english_value: str
    other_value: str
    english_text: str
    other_text: str


CONFUSABLE = frozenset(
    {frozenset(pair) for pair in ("38", "56", "17", "08", "68", "06", "14", "49", "29", "59")}
)


def one_digit_apart(low: str, high: str) -> bool:
    pairs = [frozenset((a, b)) for a, b in zip(low, high, strict=True) if a != b]
    return len(pairs) == 1 and pairs[0] in CONFUSABLE


def ocr_twins(left: str, right: str) -> bool:
    low, high = sorted((left, right), key=len)
    if low in high or (low.isdigit() and high == "1" * int(low)):
        return True
    return len(low) == len(high) and one_digit_apart(low, high)


def differing(left: tuple[Cited, ...], right: tuple[Cited, ...]) -> tuple[Cited, Cited] | None:
    ours = Counter(item.value for item in left)
    theirs = Counter(item.value for item in right)
    only_ours, only_theirs = ours - theirs, theirs - ours
    if only_ours.total() != 1 or only_theirs.total() != 1:
        return None
    mine = next(index for index, item in enumerate(left) if item.value in only_ours)
    other = next(index for index, item in enumerate(right) if item.value in only_theirs)
    apart = abs(left[mine].at - right[other].at) > NEAR
    if mine != other or apart or misread(left[mine], right[other]):
        return None
    return left[mine], right[other]


def roman_twins(left: str, right: str) -> bool:
    short, long = sorted((left, right), key=len)
    romans = ROMAN.fullmatch(short) and ROMAN.fullmatch(long)
    return bool(romans) and long.startswith(short) and set(long[len(short) :]) <= {"I"}


def reordered(mine: Cited, other: Cited) -> bool:
    ours = re.search(rf"\b{re.escape(other.value)}\b", mine.snippet)
    theirs = re.search(rf"\b{re.escape(mine.value)}\b", other.snippet)
    return bool(ours and theirs)


def misread(mine: Cited, other: Cited) -> bool:
    twins = ocr_twins(mine.value, other.value) or roman_twins(mine.raw, other.raw)
    return twins or reordered(mine, other)


def of_kind(text: str, kind: str) -> tuple[Cited, ...]:
    return tuple(item for item in (*cited(text), *quantities(text)) if item.kind == kind)


def compare_versions(
    where: tuple[int, int], english: Version, other: Version
) -> Iterator[Mismatch]:
    if english.translated and other.translated:
        return
    ours, theirs = by_number(english.text), by_number(other.text)
    pairs = (
        (number, kind, differing(of_kind(ours[number], kind), of_kind(theirs[number], kind)))
        for number in sorted(ours.keys() & theirs.keys())
        for kind in KINDS
    )
    for number, kind, found in pairs:
        if found:
            yield Mismatch(
                *where,
                number,
                other.language,
                kind,
                english.translated,
                other.translated,
                found[0].value,
                found[1].value,
                found[0].snippet,
                found[1].snippet,
            )


def compare_volume(path: Path) -> list[Mismatch]:
    text = path.read_text(encoding="utf-8", errors="replace")
    found: list[Mismatch] = []
    for number, by_language in sorted(versions(text).items()):
        english = by_language.get(ENGLISH)
        if english is None:
            continue
        for name, other in sorted(by_language.items()):
            if name != ENGLISH:
                found.extend(compare_versions((number, volume_number(path)), english, other))
    return found


def compare_all(source: Path, workers: int) -> list[Mismatch]:
    with ProcessPoolExecutor(workers) as pool:
        volumes = pool.map(compare_volume, volume_paths(source), chunksize=8)
        return [item for items in volumes for item in items]


def write_mismatches(path: Path, found: list[Mismatch]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(field.name for field in fields(Mismatch))
        writer.writerows(astuple(item) for item in found)
