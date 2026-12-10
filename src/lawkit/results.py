import csv
import json
from collections import Counter
from collections.abc import Iterable, Sequence
from pathlib import Path

from lawkit.model import CheckedAct

type Row = Sequence[str | int]

FAULT_HEADER = ("scope", "act", "title", "site", "target", "kind")
CITATION_HEADER = ("act", "site", "target", "path", "context", "resolution", "resolvedAct", "text")


def write_csv(path: Path, header: Row, rows: Iterable[Row]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def fault_rows(checked: Sequence[CheckedAct]) -> list[Row]:
    return [
        (scope, item.act.key, item.act.title, fault.site, fault.target, fault.kind.value)
        for item in checked
        for scope, faults in (
            ("internal", item.internal_faults),
            ("external", item.external_faults),
        )
        for fault in faults
    ]


def citation_rows(checked: Sequence[CheckedAct]) -> list[Row]:
    return [
        (
            item.act.key,
            entry.citation.site,
            entry.citation.target,
            entry.citation.path,
            entry.citation.context,
            entry.resolution.value,
            entry.resolved_key,
            entry.citation.text,
        )
        for item in checked
        for entry in item.citations
    ]


def duplicate_section_rows(checked: Sequence[CheckedAct]) -> list[Row]:
    rows: list[Row] = []
    for item in checked:
        counts = Counter(section.label for section in item.act.sections)
        rows += [(item.act.key, label, count) for label, count in counts.items() if count > 1]
    return rows


def counts(checked: Sequence[CheckedAct], duplicates: int) -> dict[str, object]:
    sections = [section for item in checked for section in item.act.sections]
    citations = [entry for item in checked for entry in item.citations]
    faults = [fault for item in checked for fault in (*item.internal_faults, *item.external_faults)]
    return {
        "acts": len(checked),
        "sections": len(sections),
        "subdivisions": sum(len(section.subdivisions) for section in sections),
        "spentSections": sum(section.spent for section in sections),
        "citations": len(citations),
        "citationsByContext": dict(Counter(e.citation.context for e in citations)),
        "citationsByResolution": dict(Counter(e.resolution.value for e in citations)),
        "internalRefs": sum(len(item.internal_refs) for item in checked),
        "externalRefs": sum(len(item.external_refs) for item in checked),
        "kernelFaultsByKind": dict(Counter(fault.kind.value for fault in faults)),
        "duplicateSections": duplicates,
    }


def write_results(
    directory: Path, checked: Sequence[CheckedAct], source: dict[str, object]
) -> dict[str, object]:
    directory.mkdir(parents=True, exist_ok=True)
    duplicates = duplicate_section_rows(checked)
    write_csv(directory / "faults.csv", FAULT_HEADER, fault_rows(checked))
    write_csv(directory / "citations.csv", CITATION_HEADER, citation_rows(checked))
    write_csv(directory / "duplicate-sections.csv", ("act", "label", "count"), duplicates)
    summary = {**counts(checked, len(duplicates)), "source": source}
    (directory / "counts.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    return summary
