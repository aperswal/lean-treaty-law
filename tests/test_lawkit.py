import json
from pathlib import Path

import pytest

from lawkit import lean
from lawkit.check import check_act
from lawkit.corpus import build_corpus
from lawkit.model import (
    Act,
    CheckedAct,
    Citation,
    FaultKind,
    Resolution,
    ResolvedCitation,
    Section,
)
from lawkit.results import write_results

TARGET = Act(
    "B",
    "Target",
    (
        Section("1", ("1", "2"), spent=False),
        Section("2", (), spent=True),
        Section("3", (), spent=False, textual=False),
    ),
    (),
)


def cite(target: str, path: str = "") -> Citation:
    return Citation("art.1", target, path, "bare", f"article {target}")


def resolved(citation: Citation, resolution: Resolution, key: str = "") -> ResolvedCitation:
    return ResolvedCitation(citation, resolution, key)


def checked_target() -> CheckedAct:
    corpus = build_corpus((TARGET,))
    citations = (
        resolved(cite("1", "2"), Resolution.INTERNAL, "B"),
        resolved(cite("1", "9"), Resolution.INTERNAL, "B"),
        resolved(cite("1", "1"), Resolution.INTERNAL, "B"),
        resolved(cite("2"), Resolution.INTERNAL, "B"),
        resolved(cite("3", "4"), Resolution.INTERNAL, "B"),
        resolved(cite("7", "1"), Resolution.INTERNAL, "B"),
        resolved(cite("1", "5"), Resolution.UNCHECKED),
    )
    return check_act(corpus, TARGET, citations)


def test_internal_faults_cover_every_kind() -> None:
    kinds = [(fault.target, fault.kind) for fault in checked_target().internal_faults]
    assert kinds == [
        ("19", FaultKind.MISSING_SUBDIVISION),
        ("2", FaultKind.SPENT_TARGET),
        ("71", FaultKind.MISSING_SECTION),
    ]


def test_external_faults() -> None:
    source = Act("A", "Source", (Section("1", (), spent=False),), ())
    corpus = build_corpus((source, TARGET))
    citations = [resolved(cite(target), Resolution.EXTERNAL, "B") for target in ("1", "2", "9")]
    result = check_act(corpus, source, citations)
    assert [(f.target, f.kind) for f in result.external_faults] == [
        ("B s.2", FaultKind.SPENT_TARGET),
        ("B s.9", FaultKind.MISSING_SECTION),
    ]
    assert [ref.act_pos for ref in result.external_refs] == [1, 1, 1]


def test_lean_output_chunks_and_shards(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(lean, "CHUNK", 2)
    monkeypatch.setattr(lean, "SHARD_BUDGET", 1)
    monkeypatch.setattr(lean, "INDEX_PART", 1)
    source = Act("A", 'Say "hi"\n', (Section("1", (), spent=False),), ())
    corpus = build_corpus((source, TARGET))
    external = check_act(corpus, source, [resolved(cite("9"), Resolution.EXTERNAL, "B")])
    written = lean.shards([external, checked_target()])
    assert [shard.name for shard in written] == ["Shard01", "Shard02"]
    assert "externalFaults [entry_1] act_1" in written[0].text
    assert 'Say \\"hi\\" ' in written[0].text
    assert "def act_2_sections_0" in written[1].text
    modules = lean.index_modules([external, checked_target()])
    assert [module.name for module in modules] == ["Index/Part00", "Index/Part01", "Index"]
    assert "import LawKit.Index.Part01" in modules[-1].text


def test_results_files(tmp_path: Path) -> None:
    twice = Section("1", (), spent=False)
    duplicate = Act("D", "Dup", (twice, twice), ())
    corpus = build_corpus((duplicate,))
    items = [checked_target(), check_act(corpus, duplicate, ())]
    summary = write_results(tmp_path, items, {"note": 1})
    assert summary["duplicateSections"] == 1
    assert json.loads((tmp_path / "counts.json").read_text())["source"] == {"note": 1}
    assert (tmp_path / "faults.csv").read_text().count("\n") == 4
