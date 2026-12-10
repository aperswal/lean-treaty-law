from collections.abc import Iterable

from lawkit.corpus import Corpus, first_positions
from lawkit.model import (
    Act,
    CheckedAct,
    ExternalRef,
    Fault,
    FaultKind,
    InternalRef,
    Resolution,
    ResolvedCitation,
    Section,
)


def check_act(corpus: Corpus, act: Act, resolved: Iterable[ResolvedCitation]) -> CheckedAct:
    citations = tuple(resolved)
    internal = tuple(
        internal_ref(corpus, act, item)
        for item in citations
        if item.resolution is Resolution.INTERNAL
    )
    external = tuple(
        external_ref(corpus, item) for item in citations if item.resolution is Resolution.EXTERNAL
    )
    return CheckedAct(
        act,
        internal,
        external,
        tuple(fault for ref in internal if (fault := internal_fault(act, ref))),
        tuple(fault for ref in external if (fault := external_fault(corpus, ref))),
        citations,
    )


def internal_ref(corpus: Corpus, act: Act, item: ResolvedCitation) -> InternalRef:
    target = item.citation.target
    position = corpus.labels[act.key].get(target, len(act.sections))
    path = item.citation.path
    path_position = 0
    if path and position < len(act.sections):
        subdivisions = act.sections[position].subdivisions
        path_position = first_positions(list(subdivisions)).get(path, len(subdivisions))
    return InternalRef(item.citation.site, target, position, path, path_position)


def external_ref(corpus: Corpus, item: ResolvedCitation) -> ExternalRef:
    key = item.resolved_key
    target = item.citation.target
    position = corpus.labels[key].get(target, len(corpus.act(key).sections))
    return ExternalRef(item.citation.site, key, corpus.positions[key], target, position)


def section_at(sections: tuple[Section, ...], label: str, position: int) -> Section | None:
    if position < len(sections) and sections[position].label == label:
        return sections[position]
    return None


def internal_fault(act: Act, ref: InternalRef) -> Fault | None:
    target = ref.target + ref.path
    section = section_at(act.sections, ref.target, ref.target_pos)
    if section is None:
        return Fault(ref.site, target, FaultKind.MISSING_SECTION)
    if section.spent:
        return Fault(ref.site, target, FaultKind.SPENT_TARGET)
    if subdivision_missing(section, ref.path, ref.path_pos):
        return Fault(ref.site, target, FaultKind.MISSING_SUBDIVISION)
    return None


def subdivision_missing(section: Section, path: str, position: int) -> bool:
    if not path or not section.textual:
        return False
    subdivisions = section.subdivisions
    return position >= len(subdivisions) or subdivisions[position] != path


def external_fault(corpus: Corpus, ref: ExternalRef) -> Fault | None:
    target = f"{ref.act} s.{ref.target}"
    section = section_at(corpus.act(ref.act).sections, ref.target, ref.target_pos)
    if section is None:
        return Fault(ref.site, target, FaultKind.MISSING_SECTION)
    if section.spent:
        return Fault(ref.site, target, FaultKind.SPENT_TARGET)
    return None
