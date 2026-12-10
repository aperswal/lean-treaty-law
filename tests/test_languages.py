import csv
from pathlib import Path

from untreaty import cli
from untreaty.compare import (
    Mismatch,
    compare_all,
    compare_versions,
    compare_volume,
    differing,
    ocr_twins,
    roman_twins,
)
from untreaty.languages import (
    TRANSLATED,
    Cited,
    Version,
    by_number,
    cited,
    language,
    quantities,
    versions,
)

ENGLISH = (
    "No. 9\nAGREEMENT\n[TRANSLATION - TRADUCTION]\n"
    "The Parties shall agree to this and the other of the terms with which.\n"
    "    Article 1\nThe Parties shall apply this subject to article 3 of the terms.\n"
    "    Article 2\nThe Parties shall apply article 1 of this and the other with which.\n"
    "    Article 3\nThe end of the terms to which this shall apply and the other.\n"
)
DANISH = (
    "[DANISH TEXT - TEXTE DANOIS]\nog af denne skal ikke efter og af denne mellem nogen.\n"
    "    Artikel 1\nog af denne skal ikke efter artikel 4 og af denne mellem.\n"
    "    Artikel 2\nog af artikel 1 skal ikke efter og af denne.\n"
    "    Artikel 3\nog af ikke skal denne efter og af denne.\n"
)
GERMAN = (
    "[GERMAN TEXT - TEXTE ALLEMAND]\nder die das und dem den nicht wird der die das.\n"
    "    Artikel 1\nder die das und Artikel 3 dem den nicht wird.\n"
    "    Artikel 2\nder die das und Artikel 1 dem den nicht wird.\n"
    "    Artikel 3\nder die das und dem den nicht wird.\n"
)
FRENCH = (
    "[TRADUCTION - TRANSLATION]\nle la les des du et aux dans sont le la les.\n"
    "    Article premier\nle la les des l'article 4 et aux dans.\n"
    "    Article 2\nle la les des l'article premier et aux dans.\n"
    "    Article 3\nle la les des du et aux dans.\n"
)
ONLY_FRENCH = "No. 10\nACCORD\nle la les des du et aux dans sont le la les des du et.\n"
PAGES = (ENGLISH, DANISH, GERMAN, FRENCH, "12 34 56", ONLY_FRENCH)
VOLUME = "\f".join(PAGES)


def test_language_needs_clear_lead() -> None:
    assert language(DANISH) == "da"
    assert language("og af ikke") == ""
    assert language("og ikke skal denne og ikke skal denne") == ""


def test_versions_group_pages_by_language() -> None:
    found = versions(VOLUME)
    assert sorted(found) == [9, 10]
    assert sorted(found[9]) == ["da", "de", "en", "fr"]
    assert found[9]["en"].translated
    assert not found[9]["da"].translated
    assert list(found[10]) == ["fr"]


def test_by_number_keeps_well_bounded_articles() -> None:
    assert sorted(by_number(DANISH)) == [1, 2, 3]
    assert by_number("no headings here") == {}
    gapped = "  Article 1\nx\n  Article 3\ny\n  Article 4\nz\n"
    assert sorted(by_number(gapped)) == [3, 4]
    doubled = "  Article 1\nx\n  Article 1\ny\n"
    assert by_number(doubled) == {}


def test_cited_reads_words_and_numbers() -> None:
    assert [item.value for item in cited("l'article premier et artikel 8, stykke 2")] == ["1", "8"]
    assert cited("Article I I of the Treaty") == ()
    assert cited("Article XVIL. Next") == ()
    assert cited("came into force in accordance with article 12") == ()
    assert cited("articles 45,000,000") == ()
    assert cited("had been fulfilled, in accordance with article 8") == ()
    assert cited("abgibt. Artikel 17. (1) Dieses Abkommen") == ()
    assert cited("Handicraft articles 33. Refrigerators") == ()


def test_differing_needs_one_swap() -> None:
    first, eighth = Cited("article", "1", "a"), Cited("article", "8", "b")
    fourteenth = Cited("article", "14", "c")
    assert differing((fourteenth,), (eighth,)) == (fourteenth, eighth)
    assert differing((fourteenth, first), (eighth,)) is None
    assert differing((first, fourteenth), (eighth, first)) is None
    far = Cited("article", "8", "b", "8", 0.9)
    assert differing((fourteenth,), (far,)) is None
    assert differing((first,), (first,)) is None
    assert differing((Cited("article", "2", "x"),), (Cited("article", "11", "y"),)) is None
    assert ocr_twins("3", "111")
    assert ocr_twins("7", "70")
    assert ocr_twins("35", "85")
    assert not ocr_twins("8", "14")
    assert not ocr_twins("58", "62")
    assert not ocr_twins("16", "26")
    assert not ocr_twins("2.5", "4")
    roman_one = Cited("article", "1", "under Article I", "I")
    roman_two = Cited("article", "2", "under article II", "II")
    assert differing((roman_one,), (roman_two,)) is None
    assert not roman_twins("IV", "VI")
    swapped = (
        Cited("article", "2", "articles 2 and 4", "2"),
        Cited("article", "4", "articles 4 et 2", "4"),
    )
    assert differing((swapped[0],), (swapped[1],)) is None


def test_compare_volume_flags_the_swap(tmp_path: Path) -> None:
    path = tmp_path / "v12.txt"
    path.write_text(VOLUME, encoding="utf-8")
    found = compare_volume(path)
    assert [(m.treaty, m.volume, m.article, m.language) for m in found] == [(9, 12, 1, "da")]
    assert (found[0].kind, found[0].english_value, found[0].other_value) == ("article", "3", "4")
    assert found[0].english_translated
    assert not found[0].other_translated
    assert "article 3" in found[0].english_text
    assert "artikel 4" in found[0].other_text
    assert found == compare_all(tmp_path, 1)


def test_quantities_in_several_languages() -> None:
    text = (
        "10 per cent, 15 %, 2,5 pour cent, 30 days, 6 mois, 3 Jahren, 5 \u00e5r,"
        " 1/2 p. 100, this 4 day of May\n2 % ........ 3 years\n4 % at end"
    )
    found = [(item.kind, item.value) for item in quantities(text)]
    assert found == [
        ("percent", "10"),
        ("percent", "15"),
        ("percent", "2.5"),
        ("percent", "4"),
        ("days", "30"),
        ("months", "6"),
        ("years", "3"),
        ("years", "5"),
    ]
    assert [(item.kind, item.value) for item in quantities("2 % . . . . x")] == []
    assert quantities("son s6jour, aos 14 dias do mes, a los 26 dias del mes") == ()


def test_old_translation_markers() -> None:
    for marker in ("[TADUCTION]", "TRADUCTION - TRANSLATION", "1 Translation by the Secretariat"):
        assert TRANSLATED.search("Article 1\n" + marker + "\nText")
    assert not TRANSLATED.search("Article 1\nthe translation of the text")


def test_rates_that_differ_are_flagged() -> None:
    english = Version(
        "en", translated=False, text="  Article 1\nTax shall not exceed 10 per cent.\n"
    )
    french = Version(
        "fr", translated=False, text="  Article 1\nL'imp\u00f4t ne peut exc\u00e9der 20 %.\n"
    )
    found = list(compare_versions((9, 12), english, french))
    assert [(m.kind, m.english_value, m.other_value) for m in found] == [("percent", "10", "20")]


def test_two_translations_are_not_compared() -> None:
    english = Version("en", translated=True, text=ENGLISH)
    french = Version("fr", translated=True, text=FRENCH)
    assert list(compare_versions((9, 12), english, french)) == []


def test_cli_writes_mismatches(tmp_path: Path) -> None:
    source = tmp_path / "unts"
    source.mkdir()
    (source / "v12.txt").write_text(VOLUME, encoding="utf-8")
    cli.main(["compare", "--src", str(source), "--out", str(tmp_path), "--workers", "1"])
    with (tmp_path / "results" / "language-mismatches.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert [row["treaty"] for row in rows] == ["9"]
    assert list(rows[0]) == list(Mismatch.__dataclass_fields__)
