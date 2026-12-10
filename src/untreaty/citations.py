import re
from dataclasses import dataclass
from enum import StrEnum

from untreaty.articles import INVALID, article_number

NUMERAL = r"(\d{1,3}|[IVXLC]{1,7})\b(?![.\-/]\d)"
PARAGRAPH_OF = re.compile(
    rf"\b[Pp]aragraphs?\s+(\d{{1,2}})\s+of\s+(?:article|Article|ARTICLE)\s+{NUMERAL}"
)
LIST_LEAD = r"(?:articles|Articles|ARTICLES)(?=\s+\w+\s*(?:,|and\b|or\b|to\b))"
ARTICLE_LEAD = rf"\b(?:article|Article|ARTICLE|{LIST_LEAD})\s+{NUMERAL}"
ARTICLE_PARAGRAPH = r"(?:\s*,\s*paragraph\s+(\d{1,2})\b(?!\s+of\s+[Aa]rticle)|\s*\((\d{1,2})\))?"
ARTICLE = re.compile(ARTICLE_LEAD + ARTICLE_PARAGRAPH)
QUALIFIER_PARTS = (
    r"\b[A-Z]\b(?![.\w])",
    r"\([^()]{1,40}\)",
    r"(?:sub-?)?paragraphs?\s+\(?\w{1,8}\)?",
    r"paras?\.\s*\w{1,4}",
    r"and\b",
    r"or\b",
    r"\d{1,3}\b(?![.\w])",
    r"respectively\b",
    r"in\s+conjunction\s+with\s+(?:articles?\s+)?\w{1,4}",
)
QUALIFIERS = re.compile(r"^(?:[\s,'\"]*(?:" + "|".join(QUALIFIER_PARTS) + r"))*")
POINTER = re.compile(r"^(?:\s*thereof\b|-\d|[a-z]\)|\s*[\"'](?!of)|\s*\([a-z]\)\s*\([ivx]+\))")
SELF = re.compile(r"^\s*,?\s*(?:hereof\b|(?:of|in|under|to)\s+(?:this|the present)\b)")
OTHER = re.compile(
    r"^\s*[,.]?\s*(?:of|in|under|to)\s+(?:the|that|said|such|an?|its|annex|law|decree\w*)\b",
    re.IGNORECASE,
)
ACRONYM = re.compile(r"^\s*,?\s*of\s+(?!THIS\b|THE\b)[A-Z]{2,6}\b")
INSTRUMENT_NAME = r"\b(?:[A-Z][\w-]+\s+){0,6}?"
INSTRUMENT_KIND = (
    r"(?:Charter|Convention|Treaty|Protocol|Agreement|Covenant|Statute|Constitution"
    r"|Law|Act|Code|Regulations?|Decree|Ordinance)"
)
INSTRUMENT = re.compile(INSTRUMENT_NAME + INSTRUMENT_KIND + r"\b")
OWN = re.compile(r"\b(?:this|the present)\s+(?:[A-Z][\w-]+\s+){0,3}?[A-Z]\w+")
CLAUSE_END = re.compile(r"[.;:](?:\s|$)")
CLAUSE_START = re.compile(r"[.;:]\s(?!.*[.;:]\s)", re.DOTALL)
PRIOR = re.compile(
    INSTRUMENT_KIND
    + r"\b(?:[^.;]|No\.){0,80}?\b(?:signed|concluded|dated|of (?:\d{1,2} \w+ )?\d{4}|\(\d{4}\))"
)
NUMBERED = re.compile(INSTRUMENT_KIND + r"\s+No\.?\s*[\w/.-]+(?:\s+of\s+\d{4})?,?\s*$")
NAMED_OF = re.compile(
    INSTRUMENT_KIND + r"\s+(?:on|for|of|concerning|relating\s+to)\s+(?:the\s+)?[A-Z]"
)
PARENTHESIZED = re.compile(r"(?<!this )(?<!present )" + INSTRUMENT_KIND + r"\s*,?\s*\([^()]*$")
SENTENCE_START = re.compile(r"[.:]\s(?!.*[.:]\s)", re.DOTALL)
SAID = re.compile(r"\b(?:said|aforementioned|above-mentioned|aforesaid)\s+" + INSTRUMENT_KIND)
ANAPHORA = re.compile(r"\b(?:said|aforementioned|above-mentioned|aforesaid|its)\s*$", re.IGNORECASE)
PREFIX = 160
TAIL = 90
LIST_TAIL = 240


class Context(StrEnum):
    BARE = "bare"
    SELF = "self"
    OTHER = "otherInstrument"


@dataclass(frozen=True)
class Found:
    article: int
    paragraph: int
    context: Context
    text: str


def last_part(prefix: str, start_pattern: re.Pattern[str]) -> str:
    start = start_pattern.search(prefix)
    return prefix[start.end() :] if start else prefix


def names_other(part: str, pattern: re.Pattern[str]) -> bool:
    return pattern.search(part) is not None and OWN.search(part) is None


def named_before(prefix: str) -> bool:
    prior = names_other(last_part(prefix, CLAUSE_START), PRIOR)
    sentence = last_part(prefix, SENTENCE_START)
    named = names_other(sentence, NAMED_OF) or names_other(sentence, SAID)
    marked = any(mark.search(prefix) for mark in (ANAPHORA, NUMBERED, PARENTHESIZED))
    return prior or named or marked


def classify(tail: str, prefix: str = "") -> Context:
    if POINTER.match(tail) or named_before(prefix):
        return Context.OTHER
    tail = QUALIFIERS.sub("", tail, count=1)
    if SELF.match(tail):
        return Context.SELF
    end = CLAUSE_END.search(tail)
    clause = tail[: end.start()] if end else tail
    if (
        OTHER.match(tail)
        or ACRONYM.match(tail)
        or (INSTRUMENT.search(clause) and not OWN.search(clause))
    ):
        return Context.OTHER
    return Context.BARE


def surrounding(text: str, start: int, end: int) -> Context:
    tail = LIST_TAIL if text[start:end].lower().startswith("articles") else TAIL
    return classify(text[end : end + tail], text[max(0, start - PREFIX) : start])


def inside(position: int, spans: list[tuple[int, int]]) -> bool:
    return any(start <= position < end for start, end in spans)


def find_citations(text: str) -> list[Found]:
    found: list[Found] = []
    spans: list[tuple[int, int]] = []
    for match in PARAGRAPH_OF.finditer(text):
        spans.append(match.span())
        number = article_number(match.group(2))
        if number != INVALID:
            context = surrounding(text, match.start(), match.end())
            found.append(Found(number, int(match.group(1)), context, match.group(0)))
    for match in ARTICLE.finditer(text):
        number = article_number(match.group(1))
        if number == INVALID or inside(match.start(), spans):
            continue
        context = surrounding(text, match.start(), match.end())
        found.append(Found(number, paragraph_of(text, match), context, match.group(0)))
    return found


def paragraph_of(text: str, match: re.Match[str]) -> int:
    if match.group(2):
        return int(match.group(2))
    if not match.group(3):
        return 0
    paragraph = int(match.group(3))
    listed = f"({paragraph - 1})" in text[max(0, match.start() - PREFIX) : match.start()]
    return 0 if listed else paragraph
