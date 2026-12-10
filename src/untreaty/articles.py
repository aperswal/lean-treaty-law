import re
from dataclasses import dataclass

HEADING_LEAD = r"^[ \t]*\[?(?:ARTICLE|Article)[ \t]+(\d{1,3}|[IVXLC]{1,7})\.?\]?"
HEADING_END = r"(?:(?<=\])|(?=[ \t]*$|[ \t]{2,}\S|[ \t]*[-:][ \t]|[ \t]+[A-Z]{2}|\.[ \t]+[A-Z]))"
HEADING = re.compile(HEADING_LEAD + HEADING_END, re.MULTILINE)
LOOSE = re.compile(r"^[ \t]*[A-Za-z]{5,9}[ \t]+(\d{1,3}|[IVXLCl1]{1,7})\b", re.MULTILINE)
INLINE = re.compile(
    r"(?:[.:;][ \t]+|-)(?:ARTICLE|Article)[ \t]+(\d{1,3}|[IVXLC]{1,7})\.?\s+(?=[A-Z0-9\"(])"
)
COLUMN_LEAD = r"(?:\w-[ \t]+|\S[ \t]{10,})(?:ARTICLE|Article)[ \t]+(\d{1,3}|[IVXLC]{1,7})"
COLUMN = re.compile(COLUMN_LEAD + r"(?:[ \t]+[a-z]|\.?[ \t]*$)", re.MULTILINE)
LOOSE_PARAGRAPH = re.compile(r"(?:^|\s)\(?(\d{1,2})(?:[.)]\s+|[ \t]{3,})[A-Z(\"]", re.MULTILINE)
PARAGRAPH = re.compile(r"^[ \t]{0,12}(\d{1,2})\.[ \t]+\S", re.MULTILINE)
CLOSING = re.compile(r"IN WITNESS WHEREOF|IN FAITH WHEREOF|DONE (?:at|in)\b", re.IGNORECASE)
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
CANONICAL = re.compile(r"C{0,3}(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})")
INVALID = 0


@dataclass(frozen=True)
class Article:
    number: int
    paragraphs: tuple[int, ...]
    text: str


@dataclass(frozen=True)
class Body:
    articles: tuple[Article, ...]
    complete: bool
    loose: frozenset[int]


def roman(numeral: str) -> int:
    values = [ROMAN[char] for char in numeral]
    pairs = zip(values, [*values[1:], 0], strict=True)
    return sum(-value if value < following else value for value, following in pairs)


def article_number(raw: str) -> int:
    if raw.isdigit():
        return int(raw)
    upper = raw.upper()
    return roman(upper) if CANONICAL.fullmatch(upper) else INVALID


def contiguous(numbers: list[int]) -> tuple[int, ...]:
    run: list[int] = []
    for number in numbers:
        if number != len(run) + 1:
            break
        run.append(number)
    return tuple(run)


def article(number: int, text: str) -> Article:
    run = contiguous([int(found.group(1)) for found in PARAGRAPH.finditer(text)])
    seen = {int(found.group(1)) for found in LOOSE_PARAGRAPH.finditer(text)}
    trusted = seen <= set(run) and len(run) != 1
    return Article(number, run if trusted else (), text)


def split_articles(text: str) -> Body:
    headings = list(HEADING.finditer(text))
    numbers = [article_number(match.group(1)) for match in headings]
    run = contiguous(numbers)
    ends = [match.start() for match in headings[1:]] + [len(text)]
    articles = tuple(
        article(number, text[headings[index].end() : ends[index]])
        for index, number in enumerate(run)
    )
    closed = bool(articles) and bool(CLOSING.search(articles[-1].text))
    loose = frozenset(
        article_number(found.group(1).replace("l", "I")) for found in LOOSE.finditer(text)
    ) | frozenset(
        article_number(found.group(1))
        for pattern in (INLINE, COLUMN)
        for found in pattern.finditer(text)
    )
    return Body(articles, complete=closed and len(numbers) == len(run), loose=loose)
