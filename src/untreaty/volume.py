import re
from collections import defaultdict
from dataclasses import dataclass

TAG = re.compile(r"^\s*No\.?\s*(\d{1,6})\.?\s*$", re.MULTILINE)
START = re.compile(r"\A\s*No\.?\s*(\d{1,6})\.?[ \t]*\n")
ANNEX = re.compile(r"^\s*ANNEX\s+A\b", re.MULTILINE)
WORD = re.compile(r"[a-z]+")
ENGLISH = frozenset({"the", "of", "and", "shall", "to", "which", "this", "with"})
OTHER = frozenset(
    {"le", "la", "les", "des", "du", "et", "el", "los", "las", "que", "der", "die", "und"}
)
ENGLISH_RATIO = 2
MIN_ENGLISH_WORDS = 5
TOC_ENTRY = re.compile(
    r"^No\. (\d{1,6})\.\s+(.+?)\s*(?:\.\s?){3,}.*?\d+\s*$", re.MULTILINE | re.DOTALL
)
FOOTNOTE_LEAD = r"^[ \t]*[\dIl]{1,2}[ \t]+"
FOOTNOTE_KIND = r"(?:See |Not printed|Translation|Registered|United Nations,? Trea\w* Series)"
FOOTNOTE = re.compile(FOOTNOTE_LEAD + FOOTNOTE_KIND + r".*$", re.MULTILINE)
SPACED_ARTICLE = re.compile(r"\bA ?r ?t ?i ?c ?l ?e\b")
HYPHEN = re.compile(r"(\w)-[ \t]*\n[ \t]*(\w)")
FOOTER = re.compile(r"^[ \t]*Vol\.?[ \t]*\d+[ \t]*,[ \t]*[IAl1]-\d+[ \t]*$", re.MULTILINE)
HEADER = re.compile(r"(?i)^\s*(?:\d+\s+)?(?:United Nations|Nations Unies)\s*-.*$", re.MULTILINE)


@dataclass(frozen=True)
class Treaty:
    number: int
    volume: int
    title: str
    text: str


def is_english(page: str) -> bool:
    words = [found.group(0) for found in WORD.finditer(page.lower())]
    english = sum(word in ENGLISH for word in words)
    other = sum(word in OTHER for word in words)
    return english >= MIN_ENGLISH_WORDS and english > ENGLISH_RATIO * other


def body(text: str) -> str:
    first = TAG.search(text)
    annex = ANNEX.search(text, first.end()) if first else None
    return text[: annex.start()] if annex else text


def english_pages(text: str) -> dict[int, list[str]]:
    pages: defaultdict[int, list[str]] = defaultdict(list)
    current = 0
    for page in body(text).split("\f"):
        start = START.match(page)
        current = int(start.group(1)) if start else current
        if current and is_english(page):
            pages[current].append(clean(page))
    return pages


def clean(page: str) -> str:
    joined = SPACED_ARTICLE.sub("Article", HYPHEN.sub(r"\1\2", page))
    return TAG.sub("", HEADER.sub("", FOOTER.sub("", FOOTNOTE.sub("", joined))))


def titles(text: str) -> dict[int, str]:
    found: dict[int, str] = {}
    first = TAG.search(text)
    for match in TOC_ENTRY.finditer(text[: first.start() if first else 0]):
        found.setdefault(int(match.group(1)), " ".join(match.group(2).split()))
    return found


def treaties(volume: int, text: str) -> list[Treaty]:
    names = titles(text)
    return [
        Treaty(number, volume, names.get(number, f"UNTS {number}"), "\n".join(pages))
        for number, pages in sorted(english_pages(text).items())
    ]
