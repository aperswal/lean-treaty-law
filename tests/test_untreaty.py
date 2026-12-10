from pathlib import Path

import pytest

from lawkit.model import FaultKind, Resolution
from tests.fixtures import VOLUME
from untreaty import cli
from untreaty.articles import INVALID, article_number, contiguous, roman, split_articles
from untreaty.build import Parsed, check_all, parse_all, parse_treaty, parse_volume, unique
from untreaty.citations import Context, classify, find_citations
from untreaty.volume import Treaty, body, is_english, titles, treaties


def test_english_detection() -> None:
    assert is_english("the Parties shall agree to this and the other of the terms")
    assert not is_english("le la les des et de la the of")
    assert not is_english("the of")


def test_body_ignores_contents_annex() -> None:
    assert "by Norway" not in body(VOLUME)
    assert body("ANNEX A only") == "ANNEX A only"


def test_titles_from_front_matter() -> None:
    assert titles(VOLUME) == {
        7: "Norway and Ireland: Agreement on trade. Dublin, 2 July 1951",
        8: "Peru and Chile: Protocol amending the Agreement on fisheries. Lima, 1 May 1951",
    }
    assert titles("No. 1. Untagged ......... 3") == {}


def test_treaties_keep_english_pages() -> None:
    found = treaties(12, VOLUME)
    assert [(item.number, item.volume) for item in found] == [(7, 12), (8, 12)]
    assert "Article III" in found[0].text
    assert "ACCORD" not in found[0].text


def test_roman_and_invalid_numbers() -> None:
    assert [roman(value) for value in ("IV", "IX", "XLII")] == [4, 9, 42]
    assert article_number("12") == 12
    assert article_number("iii") == 3
    assert article_number("IL") == INVALID


def test_contiguous_stops_at_gap() -> None:
    assert contiguous([1, 2, 4, 5]) == (1, 2)
    assert contiguous([2, 3]) == ()


def test_split_articles_completeness() -> None:
    whole = split_articles("Article 1\n\n1. Text.\n2. More.\n\nArticle 2\nDONE at Rome.\n")
    assert [(a.number, a.paragraphs) for a in whole.articles] == [(1, (1, 2)), (2, ())]
    assert whole.complete
    gap = split_articles("Article 1\nText.\nArticle 3\nDONE at Rome.\n")
    assert not gap.complete
    open_ended = split_articles("Article 1\nText.\n")
    assert not open_ended.complete
    assert not split_articles("No articles here.").complete
    assert split_articles("Article 1\nText.\nArtide 2\nDONE at Rome.\n").loose == {1, 2}


def test_citation_contexts() -> None:
    assert classify(" of this Agreement") is Context.SELF
    assert classify(", of the Convention") is Context.OTHER
    assert classify(" shall apply") is Context.BARE
    paragraph_of = "paragraph 2 of article 3 of the present Treaty, paragraph 1 of article IL, "
    plain = "article 4, paragraph 2, article 5 (3) and article IL"
    found = find_citations(paragraph_of + plain)
    assert [(f.article, f.paragraph, f.context) for f in found] == [
        (3, 2, Context.SELF),
        (4, 2, Context.BARE),
        (5, 3, Context.BARE),
    ]


def test_volume_faults_and_resolutions(tmp_path: Path) -> None:
    (tmp_path / "v12.txt").write_text(VOLUME, encoding="utf-8")
    (tmp_path / "notes.txt").write_text("skip", encoding="utf-8")
    parsed = parse_all(tmp_path, 1)
    assert [(item.act.key, item.complete) for item in parsed] == [
        ("UNTS 7", True),
        ("UNTS 8", False),
    ]
    seven, eight = check_all(parsed)
    assert [(f.target, f.kind) for f in seven.internal_faults] == [("4", FaultKind.MISSING_SECTION)]
    assert Resolution.OUTSIDE_CORPUS in {entry.resolution for entry in seven.citations}
    assert {entry.resolution for entry in eight.citations} == {Resolution.UNCHECKED}


def test_doubtful_targets_are_unchecked() -> None:
    text = "Article 1\nSee article 2.\nArtide 2\nDONE at Rome.\n"
    parsed = parse_treaty(Treaty(3, 1, "Agreement", text))
    assert parsed.doubtful == {"2"}
    assert not check_all([parsed])[0].internal_faults


def test_unique_keeps_first_with_articles(tmp_path: Path) -> None:
    path = tmp_path / "v12.txt"
    path.write_text(VOLUME, encoding="utf-8")
    first = parse_volume(path)
    empty = Parsed(
        parse_treaty(Treaty(9, 1, "Empty", "")).act, complete=False, doubtful=frozenset(), volume=1
    )
    assert [item.act.key for item in unique([*first, *first, empty])] == ["UNTS 7", "UNTS 8"]


def test_cli_generates_lean_and_results(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    source = tmp_path / "unts"
    source.mkdir()
    (source / "v12.txt").write_text(VOLUME, encoding="utf-8")
    stale = tmp_path / "Gen" / "Shard99.lean"
    stale.parent.mkdir()
    stale.write_text("old", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    cli.main(["generate", "--src", str(source), "--out", str(tmp_path), "--workers", "1"])
    assert not stale.exists()
    assert (tmp_path / "Gen" / "Shard01.lean").exists()
    assert (tmp_path / "LawKit" / "Index.lean").exists()
    assert "missingSection" in (tmp_path / "results" / "faults.csv").read_text()
    assert "UNTS 7,12,True" in (tmp_path / "results" / "treaties.csv").read_text()
