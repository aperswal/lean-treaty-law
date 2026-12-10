import csv
import re
from collections import defaultdict
from collections.abc import Iterable, Iterator
from concurrent.futures import ProcessPoolExecutor
from dataclasses import astuple, dataclass, fields
from pathlib import Path

from untreaty.build import volume_number, volume_paths
from untreaty.volume import TAG, treaties

MONTH_NAMES: tuple[str, ...] = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
MONTHS = "|".join(MONTH_NAMES)
DAY_FIRST = re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+({MONTHS}),?\s+(\d{{4}})\b")
MONTH_FIRST = re.compile(rf"\b({MONTHS})\s+(\d{{1,2}})(?:st|nd|rd|th)?,\s+(\d{{4}})\b")
ENTRY = re.compile(r"^\s*No\.?\s*(\d{1,6})\.", re.MULTILINE)
ENDED = re.compile(r"^\s*(?:Termination|Abrogation)\b", re.MULTILINE)
YEAR = re.compile(
    r"^\s*(\d{4})\s+(?:United Nations|Nations Unies)|(?:Series|Trait\w*)\s+(\d{4})\s*$",
    re.MULTILINE,
)
SPLIT = re.compile(r",\s*|\s+and\s+")
SNIPPET = 80
ENDING_WORDS = re.compile(
    r"(?i)ceas|terminat|supersed|replac|rescind|abrogat|repeal|no longer|expir|previous|former"
)
MIN_PARTIES = 2


@dataclass(frozen=True)
class Mention:
    date: str
    snippet: str


@dataclass(frozen=True)
class Info:
    number: int
    volume: int
    parties: frozenset[str]
    signed: str
    mentions: tuple[Mention, ...]


@dataclass(frozen=True)
class Ending:
    number: int
    year: int
    dates: frozenset[str]
    volume: int = 0


@dataclass(frozen=True)
class Reliance:
    treaty: int
    volume: int
    signed: str
    ended_treaty: int
    ended_signed: str
    ended_by_year: int
    note_volume: int
    snippet: str


def iso(day: str, month: str, year: str) -> str:
    return f"{year}-{MONTH_NAMES.index(month) + 1:02d}-{int(day):02d}"


def dates(text: str) -> Iterator[Mention]:
    for found in DAY_FIRST.finditer(text):
        yield Mention(iso(*found.groups()), around(text, found))
    for found in MONTH_FIRST.finditer(text):
        month, day, year = found.groups()
        yield Mention(iso(day, month, year), around(text, found))


def around(text: str, found: re.Match[str]) -> str:
    return " ".join(text[max(0, found.start() - SNIPPET) : found.end() + SNIPPET].split())


def parties(title: str) -> frozenset[str]:
    head, _, _ = title.partition(":")
    return frozenset(name.strip() for name in SPLIT.split(head) if name.strip())


def info(volume: int, number: int, title: str, text: str) -> Info:
    signed = [mention.date for mention in dates(title)]
    return Info(number, volume, parties(title), max(signed, default=""), tuple(dates(text)))


def endings(text: str, volume: int = 0) -> list[Ending]:
    first = TAG.search(text)
    contents = text[: first.start() if first else 0]
    year = YEAR.search(text)
    entries = list(ENTRY.finditer(contents))
    ends = [found.start() for found in entries[1:]] + [len(contents)]
    if not entries:
        return []
    return [
        Ending(
            int(found.group(1)),
            int(year.group(1) or year.group(2)) if year else 0,
            frozenset(item.date for item in dates(contents[found.end() : end])),
            volume,
        )
        for found, end in zip(entries, ends, strict=True)
        if ENDED.search(contents, found.end(), end)
    ]


def read_volume(path: Path) -> tuple[list[Info], list[Ending]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    volume = volume_number(path)
    found = [info(volume, t.number, t.title, t.text) for t in treaties(volume, text)]
    return found, endings(text, volume)


def relying(infos: list[Info], ended: list[Ending]) -> Iterator[Reliance]:
    by_parties: defaultdict[frozenset[str], list[Info]] = defaultdict(list)
    for item in infos:
        by_parties[item.parties].append(item)
    known = {item.number: item for item in infos}
    for ending in ended:
        target = known.get(ending.number)
        if target is not None and matches(target, ending):
            yield from later_mentions(target, ending, by_parties[target.parties])


def matches(target: Info, ending: Ending) -> bool:
    dated = not ending.dates or target.signed in ending.dates
    named = dated and bool(target.signed) and len(target.parties) >= MIN_PARTIES
    return named and ending.year > 0


def later_mentions(target: Info, ending: Ending, peers: Iterable[Info]) -> Iterator[Reliance]:
    for peer in peers:
        if peer.number == target.number or peer.signed[:4] <= str(ending.year):
            continue
        for mention in peer.mentions:
            if mention.date == target.signed and not ENDING_WORDS.search(mention.snippet):
                yield Reliance(
                    peer.number,
                    peer.volume,
                    peer.signed,
                    target.number,
                    target.signed,
                    ending.year,
                    ending.volume,
                    mention.snippet,
                )


def ended_all(source: Path, workers: int) -> list[Reliance]:
    with ProcessPoolExecutor(workers) as pool:
        read = list(pool.map(read_volume, volume_paths(source), chunksize=8))
    infos = [item for found, _ in read for item in found]
    ended = [item for _, found in read for item in found]
    return list(dict.fromkeys(relying(infos, ended)))


def write_reliances(path: Path, found: list[Reliance]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(field.name for field in fields(Reliance))
        writer.writerows(astuple(item) for item in found)
