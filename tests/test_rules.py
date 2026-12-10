from lawkit.model import Resolution
from untreaty.articles import split_articles
from untreaty.build import check_all, parse_treaty
from untreaty.citations import Context, classify, find_citations
from untreaty.volume import Treaty, clean

CLOSE = "\nDONE at Bern.\n"


def resolutions(text: str, title: str = "Convention") -> list[tuple[str, Resolution]]:
    checked = check_all([parse_treaty(Treaty(1, 1, title, text))])[0]
    return [(entry.citation.target, entry.resolution) for entry in checked.citations]


def test_clean_joins_words_and_headings() -> None:
    page = "the denun-\nciation\nA rticle 2\n1 See p. 3 of this volume.\n"
    assert clean(page) == "the denunciation\nArticle 2\n\n"


def test_classify_reads_around_the_citation() -> None:
    assert classify(" thereof") is Context.OTHER
    assert classify("-2 of the Code") is Context.OTHER
    assert classify(' "1. The present') is Context.OTHER
    assert classify("'of the Old Banks Act") is Context.OTHER
    assert classify(" hereof shall") is Context.SELF
    assert classify(" (cf. article 57) of the National Insurance Act") is Context.OTHER
    assert classify(", paras. 1 and 3, of the Act") is Context.OTHER
    assert classify(" of law 14 of 1939") is Context.OTHER
    prior = "the Agreement of the Conference signed in Rio (1945) contained in "
    assert classify(" the following", prior) is Context.OTHER
    assert classify(" shall apply", "Parties agree. Under this Agreement and ") is Context.BARE
    assert classify(" shall read", "paragraph 1 of the said ") is Context.OTHER


def test_paragraph_runs_are_trusted_only_when_whole() -> None:
    single = split_articles("Article 1\n1. Only one.\nArticle 2\nText." + CLOSE)
    assert single.articles[0].paragraphs == ()
    missed = split_articles("Article 1\n1. One.\n2. Two.\n  3    Three.\n" + CLOSE)
    assert missed.articles[0].paragraphs == ()
    whole = split_articles("Article 1\n1. One.\n2. Two.\n" + CLOSE)
    assert whole.articles[0].paragraphs == (1, 2)


def test_inline_heading_makes_target_doubtful() -> None:
    text = "Article 1\nSee article 2.\nText. Article 2 Upon signature." + CLOSE
    assert split_articles(text).loose == {1, 2}


def test_translation_fault_is_found() -> None:
    text = "Article 1\nDenunciation under article 5 hereof.\nArticle 2\nText." + CLOSE
    assert resolutions(text) == [("5", Resolution.INTERNAL)]
    assert check_all([parse_treaty(Treaty(1, 1, "Convention", text))])[0].internal_faults


def test_unchecked_rules() -> None:
    note = "Article 1\nCame into force, in accordance with article 3.\nArticle 2\nText." + CLOSE
    assert resolutions(note) == [("3", Resolution.UNCHECKED)]
    amended = "Article 1\nArticle 9 is hereby amended.\nArticle 2\nText." + CLOSE
    assert resolutions(amended) == [("9", Resolution.UNCHECKED)]
    ones = "Article 1\nSee article 11 (b).\nArticle 2\nText." + CLOSE
    assert resolutions(ones) == [("11", Resolution.UNCHECKED)]
    parts = "PART I\nArticle 1\nSee article 3.\nPART II\nArticle 2\nText." + CLOSE
    assert resolutions(parts) == [("3", Resolution.UNCHECKED)]
    far = "Article 1\nSee article 40.\nArticle 2\nText." + CLOSE
    assert resolutions(far) == [("40", Resolution.UNCHECKED)]


def test_other_instruments_are_not_this_treaty() -> None:
    assert classify(" of CIV. 2.") is Context.OTHER
    assert classify(" of DecreeLaw 477/71") is Context.OTHER
    assert classify(" of THIS AGREEMENT") is Context.BARE
    assert classify(", paragraphs 3 and 4, of the SMGS") is Context.OTHER
    assert classify(" shall", "provided in Decree No. 535 of 1980, ") is Context.OTHER
    assert classify(" shall", "and Supreme Decree No. 25055, ") is Context.OTHER
    assert (
        classify(")", "the Agreement of 23 June 1978, including the Berlin clause (")
        is Context.OTHER
    )
    assert classify(" and", "in particular its ") is Context.OTHER


def test_neighbouring_articles_keep_their_own_paragraphs() -> None:
    text = "See Article 2, paragraph 7 of Article 3 and article L.633-1."
    found = [(c.article, c.paragraph) for c in find_citations(text)]
    assert sorted(found) == [(2, 0), (3, 7)]


def test_footnote_without_came_reveals_missed_article() -> None:
    footnote = "Article 1\nPut into force 1977, i.e. at signing, in accordance with article 3.\n"
    note = footnote + "Article 2\nText." + CLOSE
    assert resolutions(note) == [("3", Resolution.UNCHECKED)]


def test_more_outside_instruments() -> None:
    assert classify(" in conjunction with article 21 of the agreement") is Context.OTHER
    assert classify(" respectively of the Convention") is Context.OTHER
    assert classify(" (2). of the General Assembly regulations") is Context.OTHER
    assert classify("(a)(i), or") is Context.OTHER
    assert classify(")", "the provisions of the Treaty (") is Context.OTHER
    assert classify(")", "the provisions of this Agreement (") is Context.BARE
    assert classify(")", "the Parcels Agreement, (article 19 and ") is Context.OTHER
    assert (
        classify(" and", "the Convention on Biological Diversity; especially in ") is Context.OTHER
    )


def test_list_items_and_plurals() -> None:
    listed = "(5) compensation under Article 5 (6) payments made"
    assert [(c.article, c.paragraph) for c in find_citations(listed)] == [(5, 0)]
    plain = "under Article 5 (2). See articles 7 and 9 of the Convention"
    found = [(c.article, c.paragraph, c.context) for c in find_citations(plain)]
    assert found == [(5, 2, Context.BARE), (7, 0, Context.OTHER)]


def test_bracketed_and_column_headings() -> None:
    bracketed = split_articles("Article 1\nText.\n[Article II]\nText." + CLOSE)
    assert [a.number for a in bracketed.articles] == [1, 2]
    column = split_articles("Article 1\nfrom any distur- Article 3 bing acts." + CLOSE)
    assert 3 in column.loose
    right = split_articles("Article 1\nthe disaster, from any          Article 4\n" + CLOSE)
    assert 4 in right.loose


def test_footnote_and_footer_lines_are_dropped() -> None:
    page = (
        "as in Article 28 or\n   I United Nations, Treay Series, vol. 575.\n  Vol. 1887, 1-32130\n"
    )
    assert clean(page) == "as in Article 28 or\n\n\n"


def test_plural_lists_and_said_instruments() -> None:
    goods = "22. Handicraft and sport articles 23. Books and publications"
    assert find_citations(goods) == []
    lists = (
        "in Articles 8, 11, 14, 19 paragraph 3, and in Articles 20, 21 and 22 of the UNV Agreement;"
    )
    assert {c.context for c in find_citations(lists)} == {Context.OTHER}
    said = "reservations in the said Agreement and in particular those in "
    assert classify(" and 15.", said) is Context.OTHER
