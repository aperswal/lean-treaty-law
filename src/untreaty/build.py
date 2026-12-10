import re
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from lawkit.check import check_act
from lawkit.corpus import build_corpus
from lawkit.model import Act, CheckedAct, Citation, Resolution, ResolvedCitation, Section
from untreaty.articles import Body, article_number, split_articles
from untreaty.citations import Context, Found, find_citations
from untreaty.volume import Treaty, treaties

VOLUME_FILE = re.compile(r"^v(\d+)\.txt$")
AMENDING = re.compile(r"(?i)\b(?:amend|modif|revis|extend|prolong)")
AMENDING_PHRASES = (
    r"shall (?:henceforth )?read as follows",
    r"(?:is|are) hereby (?:amended|modified)",
    r"shall be substituted",
    r"striking out",
    r"in lieu thereof",
    r"amended to read",
    r"(?:is|are) (?:hereby )?added to",
)
AMENDING_TEXT = re.compile("|".join(AMENDING_PHRASES), re.IGNORECASE)
ENTRY_NOTE = re.compile(r"into force[\s\S]{0,400}?\barticle\s+(\d{1,3}|[IVXLC]{1,7})\b")
PART = re.compile(r"^[ \t]*PART[ \t]+\S", re.MULTILINE)
MAX_PARTS = 1
OCR_ONES = re.compile(r"\b1{2,3}\b")
PLAUSIBLE_FACTOR = 2
PLAUSIBLE_SLACK = 5


@dataclass(frozen=True)
class Parsed:
    act: Act
    complete: bool
    doubtful: frozenset[str]
    volume: int


def section(article_number: int, paragraphs: tuple[int, ...]) -> Section:
    subs = tuple(str(paragraph) for paragraph in paragraphs)
    return Section(str(article_number), subs, spent=False, textual=bool(subs))


def context_of(found: Found, foreign: set[int]) -> Context:
    if found.context is Context.BARE and found.article in foreign:
        return Context.OTHER
    return found.context


def citations(body: Body) -> tuple[Citation, ...]:
    found = [
        (article.number, item) for article in body.articles for item in find_citations(article.text)
    ]
    foreign = {item.article for _, item in found if item.context is Context.OTHER}
    return tuple(
        Citation(
            f"art.{site}",
            str(item.article),
            str(item.paragraph) if item.paragraph else "",
            context_of(item, foreign).value,
            item.text,
        )
        for site, item in found
    )


def parse_treaty(treaty: Treaty) -> Parsed:
    body = split_articles(treaty.text)
    sections = tuple(section(a.number, a.paragraphs) for a in body.articles)
    act = Act(f"UNTS {treaty.number}", treaty.title, sections, citations(body))
    present = {str(item.number) for item in body.articles}
    doubtful = frozenset(str(number) for number in body.loose) - present
    return Parsed(act, checkable(treaty, body, present), doubtful, treaty.volume)


def checkable(treaty: Treaty, body: Body, present: set[str]) -> bool:
    noted = {str(article_number(note.group(1))) for note in ENTRY_NOTE.finditer(treaty.text)}
    amending = AMENDING.search(treaty.title) or AMENDING_TEXT.search(treaty.text)
    parts = len(PART.findall(treaty.text))
    return body.complete and not amending and noted <= present and parts <= MAX_PARTS


def doubtful(parsed: Parsed, citation: Citation) -> bool:
    limit = PLAUSIBLE_FACTOR * len(parsed.act.sections) + PLAUSIBLE_SLACK
    ones = OCR_ONES.search(citation.text) is not None
    return citation.target in parsed.doubtful or ones or int(citation.target) > limit


def resolution(parsed: Parsed, citation: Citation) -> ResolvedCitation:
    if not parsed.complete or doubtful(parsed, citation):
        return ResolvedCitation(citation, Resolution.UNCHECKED, "")
    if citation.context == Context.OTHER.value:
        return ResolvedCitation(citation, Resolution.OUTSIDE_CORPUS, "")
    return ResolvedCitation(citation, Resolution.INTERNAL, parsed.act.key)


def volume_number(path: Path) -> int:
    match = VOLUME_FILE.match(path.name)
    return int(match.group(1)) if match else 0


def parse_volume(path: Path) -> list[Parsed]:
    text = path.read_text(encoding="utf-8", errors="replace")
    return [parse_treaty(treaty) for treaty in treaties(volume_number(path), text)]


def volume_paths(source: Path) -> list[Path]:
    paths = [path for path in source.iterdir() if volume_number(path)]
    return sorted(paths, key=volume_number)


def unique(parsed: Iterable[Parsed]) -> list[Parsed]:
    seen: dict[str, Parsed] = {}
    for item in parsed:
        if item.act.sections:
            seen.setdefault(item.act.key, item)
    return list(seen.values())


def check_all(parsed: list[Parsed]) -> list[CheckedAct]:
    corpus = build_corpus(tuple(item.act for item in parsed))
    return [
        check_act(corpus, item.act, (resolution(item, c) for c in item.act.citations))
        for item in parsed
    ]


def parse_all(source: Path, workers: int) -> list[Parsed]:
    with ProcessPoolExecutor(workers) as pool:
        volumes = pool.map(parse_volume, volume_paths(source), chunksize=8)
        return unique(item for items in volumes for item in items)
