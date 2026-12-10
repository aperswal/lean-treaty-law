from dataclasses import dataclass
from enum import StrEnum


class Resolution(StrEnum):
    INTERNAL = "internal"
    EXTERNAL = "external"
    OUTSIDE_CORPUS = "outsideCorpus"
    UNCHECKED = "unchecked"


class FaultKind(StrEnum):
    MISSING_SECTION = "missingSection"
    MISSING_SUBDIVISION = "missingSubdivision"
    SPENT_TARGET = "spentTarget"


@dataclass(frozen=True)
class Citation:
    site: str
    target: str
    path: str
    context: str
    text: str


@dataclass(frozen=True)
class Section:
    label: str
    subdivisions: tuple[str, ...]
    spent: bool
    textual: bool = True


@dataclass(frozen=True)
class Act:
    key: str
    title: str
    sections: tuple[Section, ...]
    citations: tuple[Citation, ...]


@dataclass(frozen=True)
class InternalRef:
    site: str
    target: str
    target_pos: int
    path: str
    path_pos: int


@dataclass(frozen=True)
class ExternalRef:
    site: str
    act: str
    act_pos: int
    target: str
    target_pos: int


@dataclass(frozen=True)
class Fault:
    site: str
    target: str
    kind: FaultKind


@dataclass(frozen=True)
class ResolvedCitation:
    citation: Citation
    resolution: Resolution
    resolved_key: str


@dataclass(frozen=True)
class CheckedAct:
    act: Act
    internal_refs: tuple[InternalRef, ...]
    external_refs: tuple[ExternalRef, ...]
    internal_faults: tuple[Fault, ...]
    external_faults: tuple[Fault, ...]
    citations: tuple[ResolvedCitation, ...]
