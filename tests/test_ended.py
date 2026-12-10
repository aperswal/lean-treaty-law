import csv
from pathlib import Path

from untreaty import cli
from untreaty.ended import (
    Ending,
    Info,
    Mention,
    dates,
    ended_all,
    endings,
    info,
    parties,
    read_volume,
    relying,
)

FRONT = (
    "No. 5. France and Japan:\n    Agreement on trade. Signed at Tokyo on 2 July 1974 ...... 3\n"
    "    Termination (Note by the Secretariat) ...... 9\n"
    "No. 6. France and Japan:\n    Protocol. Signed at Paris on 1 June 1995 ...... 11\n"
    "1992    United Nations - Treaty Series\n"
)
FIRST = (
    "No. 5\nFRANCE and JAPAN\n"
    "The Parties shall agree to this and the other of the terms with which.\n"
    "Article 1\nThe Parties shall trade with this and the other of the terms.\n"
)
SECOND = (
    "No. 6\nFRANCE and JAPAN\nThe Parties shall apply to this and the other with which.\n"
    "Article 1\nThe Agreement signed on July 2, 1974 shall apply to this and the other.\n"
)
PAIR = frozenset({"France", "Japan"})
SIGNED = frozenset({"1974-07-02"})
PAGES = (FRONT, FIRST, SECOND)
VOLUME = "\f".join(PAGES)


def test_dates_read_both_orders() -> None:
    found = [item.date for item in dates("on 2nd July, 1974 and on June 1, 1995")]
    assert found == ["1974-07-02", "1995-06-01"]


def test_parties_from_title() -> None:
    assert parties("France, Japan and Peru: Agreement") == {"France", "Japan", "Peru"}
    assert parties("Multilateral:") == {"Multilateral"}


def test_info_takes_last_title_date() -> None:
    found = info(3, 5, "France and Japan: Agreement. Paris, 1 May 1970 and 2 July 1974", "")
    assert found.signed == "1974-07-02"
    assert info(3, 5, "No date", "").signed == ""


def test_endings_from_contents() -> None:
    assert endings(VOLUME) == [Ending(5, 1992, SIGNED)]
    assert endings("No. 5. A\n  Termination ... 3\n") == []
    assert endings("No. 5. A and B: 2 July 1974\n  Termination ... 3\nNo. 5\nx") == [
        Ending(5, 0, SIGNED)
    ]


def test_relying_needs_known_dated_bilateral_target() -> None:
    pair = PAIR
    target = Info(5, 3, pair, "1974-07-02", ())
    early = Info(7, 3, pair, "1990-01-01", (Mention("1974-07-02", "early"),))
    late = Info(
        6, 3, pair, "1995-06-01", (Mention("1974-07-02", "late"), Mention("1980-01-01", "x"))
    )
    undated = Info(8, 3, pair, "", ())
    single = Info(9, 3, frozenset({"France"}), "1974-07-02", ())
    found = list(relying([target, early, late, undated, single], [Ending(5, 1992, SIGNED)]))
    assert [(item.treaty, item.ended_treaty, item.snippet) for item in found] == [(6, 5, "late")]
    endings_list = [
        Ending(8, 1992, SIGNED),
        Ending(9, 1992, SIGNED),
        Ending(99, 1992, SIGNED),
        Ending(5, 0, SIGNED),
        Ending(5, 1992, frozenset({"1980-01-01"})),
    ]
    assert list(relying([target, undated, single], endings_list)) == []
    loose = list(relying([target, late], [Ending(5, 1992, frozenset())]))
    assert [item.treaty for item in loose] == [6]
    replaced = Info(
        10, 3, pair, "1996-01-01", (Mention("1974-07-02", "shall cease to have effect"),)
    )
    assert list(relying([target, replaced], [Ending(5, 1992, SIGNED)])) == []


def test_ended_all_and_cli(tmp_path: Path) -> None:
    source = tmp_path / "unts"
    source.mkdir()
    (source / "v3.txt").write_text(VOLUME, encoding="utf-8")
    infos, ends = read_volume(source / "v3.txt")
    assert [item.number for item in infos] == [5, 6]
    assert ends == [Ending(5, 1992, SIGNED, 3)]
    found = ended_all(source, 1)
    assert [(item.treaty, item.ended_treaty, item.volume) for item in found] == [(6, 5, 3)]
    assert found[0].signed == "1995-06-01"
    assert found[0].ended_signed == "1974-07-02"
    assert found[0].ended_by_year == 1992
    assert found[0].note_volume == 3
    cli.main(["ended", "--src", str(source), "--out", str(tmp_path), "--workers", "1"])
    with (tmp_path / "results" / "ended-references.csv").open(encoding="utf-8") as handle:
        assert [row["treaty"] for row in csv.DictReader(handle)] == ["6"]
