import re
from collections import Counter, defaultdict
from dataclasses import dataclass

from untreaty.articles import HEADING_END, article_number
from untreaty.volume import START, WORD, body, clean

STOPWORDS: dict[str, frozenset[str]] = {
    "en": frozenset({"the", "of", "and", "shall", "to", "which", "this", "with"}),
    "fr": frozenset({"le", "la", "les", "des", "du", "et", "aux", "dans", "sont"}),
    "es": frozenset({"el", "los", "las", "del", "y", "por", "para", "con"}),
    "pt": frozenset({"os", "do", "da", "dos", "das", "ao", "com", "nao"}),
    "it": frozenset({"il", "gli", "della", "delle", "che", "nel", "degli", "sono"}),
    "de": frozenset({"der", "die", "das", "und", "dem", "den", "nicht", "wird"}),
    "nl": frozenset({"het", "van", "een", "voor", "zijn", "wordt", "en"}),
    "da": frozenset({"af", "mellem", "nogen", "efter", "og", "ikke", "skal", "denne"}),
    "no": frozenset({"av", "mellom", "noen", "etter", "og", "ikke", "skal", "denne"}),
    "sv": frozenset({"och", "av", "mellan", "efter", "inte", "skall", "ska", "denna"}),
    "ms": frozenset({"dan", "yang", "di", "untuk", "dalam", "ini", "oleh", "kepada"}),
}
MIN_WORDS = 5
LEAD = 5
TRANSLATION_MARKS = (
    r"\[\s*(?:TRANSLATION|T?R?ADUCTION)\b",
    r"^\s*(?:TRANSLATION|TRADUCTION)\s*[-\u2014]",
    r"(?i:translation by the|traduction (?:du|de la|par le) (?:secr|gouv))",
)
TRANSLATED = re.compile("|".join(TRANSLATION_MARKS), re.MULTILINE)
KEYWORD = (
    r"(?:ARTICLE|Article|ARTIKEL|Artikel|ARTIKKEL|Artikkel|ART[I\u00cd]CULO|Art[i\u00ed]culo"
    r"|ARTIGO|Artigo|ARTICOLO|Articolo|PERKARA|Perkara)"
)
NUMBER = r"(\d{1,3}|[IVXLC]{1,7}|premier|PREMIER|1er)"
FIRST = frozenset({"premier", "1er"})
HEADING = re.compile(
    r"^[ \t]*\[?" + KEYWORD + r"[ \t]+" + NUMBER + r"\.?[\u00ba\u00b0]?\.?\]?" + HEADING_END,
    re.MULTILINE,
)
CITE_WORD = (
    r"(?:[Aa]rt(?:icles?|ikel\w*|ikkel\w*|ikl\w*|[i\u00ed]culos?|igos?|icol[oi])"
    r"|ARTICLES?|[Pp]erkara)"
)
INLINE_HEADING = r"(?!\.\s*(?:\(?\d\)?[.)]?\s|[A-Z]))"
CITE = re.compile(
    r"\b" + CITE_WORD + r"\s+" + NUMBER + r"\b(?![.,\-/]\d)(?![ \t][IVXl1]\b)" + INLINE_HEADING
)
FINAL_WORDS = (
    "into force",
    "en vigueur",
    "in kraft",
    "en vigor",
    "em vigor",
    "in vigore",
    "signature",
    "ratifica",
    "fulfilled",
    "took place",
    "procedur",
    "formalit",
    "requirements",
    "Recueil",
    "Treaty Series",
)
FINAL = re.compile("(?i)" + "|".join(FINAL_WORDS))
SNIPPET = 50
ARTICLE = "article"
PERCENT = (
    r"per\s?cent",
    "percent",
    "%",
    r"p\.\s?100",
    r"pour\s?cent",
    r"por\s?ciento",
    r"vom\s?Hundert",
    "Prozent",
    r"per\s?cento",
    "procent",
    "prosent",
)
UNITS = {
    "percent": "(?:" + "|".join(PERCENT) + ")",
    "days": r"(?:days?|jours?|d[i\u00ed]as|Tagen?|giorni|dagen|dage|dager|dagar)",
    "months": r"(?:months?|mois|meses|Monaten?|mesi|maanden|m\w{1,2}neder|m\w{1,2}nader)",
    "years": r"(?:years?|ans|ann\w{1,2}es|a\w{1,2}os|Jahren?|anos|anni|jaar|[a\u00e5]r)",
}
TABLE = re.compile(r"\.{4,}|(?:\.\s){3,}")
DATE_TAIL = r"(?!\s+(?:of|d[eo]l?|do\s+m\w+)\b)"
QUANTITIES = {
    kind: re.compile(r"(?<![\w.,/])(\d{1,3}(?:[.,]\d{1,2})?)\s?" + unit + r"(?!\w)" + DATE_TAIL)
    for kind, unit in UNITS.items()
}


@dataclass(frozen=True)
class Version:
    language: str
    translated: bool
    text: str


@dataclass(frozen=True)
class Cited:
    kind: str
    value: str
    snippet: str
    raw: str = ""
    at: float = 0.0


def language(page: str) -> str:
    words = Counter(found.group(0) for found in WORD.finditer(page.lower()))
    scores = sorted(
        ((sum(words[word] for word in stop), name) for name, stop in STOPWORDS.items()),
        reverse=True,
    )
    (best, name), (second, _) = scores[0], scores[1]
    return name if best >= MIN_WORDS and best - second >= LEAD else ""


def pages_by_language(text: str) -> dict[tuple[int, str], list[str]]:
    pages: defaultdict[tuple[int, str], list[str]] = defaultdict(list)
    current = 0
    for page in body(text).split("\f"):
        start = START.match(page)
        current = int(start.group(1)) if start else current
        name = language(page)
        if current and name:
            pages[current, name].append(page)
    return pages


def versions(text: str) -> dict[int, dict[str, Version]]:
    found: defaultdict[int, dict[str, Version]] = defaultdict(dict)
    for (number, name), pages in pages_by_language(text).items():
        translated = any(TRANSLATED.search(page) for page in pages)
        found[number][name] = Version(name, translated, "\n".join(clean(p) for p in pages))
    return dict(found)


def number_of(raw: str) -> int:
    return 1 if raw.lower() in FIRST else article_number(raw)


def by_number(text: str) -> dict[int, str]:
    headings = list(HEADING.finditer(text))
    numbers = [number_of(found.group(1)) for found in headings]
    counts = Counter(numbers)
    following = [*numbers[1:], 0]
    ends = [found.start() for found in headings[1:]] + [len(text)]
    if not headings:
        return {}
    return {
        number: text[found.end() : end]
        for found, number, after, end in zip(headings, numbers, following, ends, strict=True)
        if counts[number] == 1 and after in {number + 1, 0}
    }


def around(text: str, found: re.Match[str]) -> str:
    return " ".join(text[max(0, found.start() - SNIPPET) : found.end() + SNIPPET].split())


def cited(text: str) -> tuple[Cited, ...]:
    found = (
        Cited(
            ARTICLE,
            str(number_of(item.group(1))),
            around(text, item),
            item.group(1),
            item.start() / len(text),
        )
        for item in CITE.finditer(text)
    )
    return tuple(item for item in found if item.value != "0" and not FINAL.search(item.snippet))


def in_table(text: str, found: re.Match[str]) -> bool:
    start = text.rfind("\n", 0, found.start()) + 1
    end = text.find("\n", found.end())
    return TABLE.search(text, start, end if end >= 0 else len(text)) is not None


def quantities(text: str) -> tuple[Cited, ...]:
    return tuple(
        Cited(
            kind,
            found.group(1).replace(",", "."),
            around(text, found),
            found.group(1),
            found.start() / len(text),
        )
        for kind, pattern in QUANTITIES.items()
        for found in pattern.finditer(text)
        if not in_table(text, found)
    )
