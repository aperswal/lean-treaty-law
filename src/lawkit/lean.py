from collections.abc import Callable, Sequence
from dataclasses import dataclass

from lawkit.model import CheckedAct, ExternalRef, Fault, InternalRef, Section

CHUNK = 250
SHARD_BUDGET = 120_000
INDEX_PART = 2_000
HEADER = "set_option maxRecDepth 8192\nset_option maxHeartbeats 0\n"


@dataclass(frozen=True)
class Shard:
    name: str
    text: str


def lean_string(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    cleaned = "".join(max(char, " ") for char in escaped)
    return f'"{cleaned}"'


def lean_list(items: Sequence[str]) -> str:
    return "[" + ", ".join(items) + "]"


def section_literal(section: Section) -> str:
    subs = lean_list([lean_string(sub) for sub in section.subdivisions])
    spent, textual = str(section.spent).lower(), str(section.textual).lower()
    return f".mk {lean_string(section.label)} {subs} {spent} {textual}"


def internal_literal(ref: InternalRef) -> str:
    site, target, path = (lean_string(x) for x in (ref.site, ref.target, ref.path))
    return f".mk {site} {target} {ref.target_pos} {path} {ref.path_pos}"


def external_literal(ref: ExternalRef, slot: int) -> str:
    site, act, target = (lean_string(x) for x in (ref.site, ref.act, ref.target))
    return f".mk {site} {act} {slot} {target} {ref.target_pos}"


def cited_slice(refs: Sequence[ExternalRef]) -> list[int]:
    return sorted({ref.act_pos for ref in refs})


def fault_literal(fault: Fault) -> str:
    return f".mk {lean_string(fault.site)} {lean_string(fault.target)} .{fault.kind.value}"


def chunked(name: str, kind: str, literals: list[str]) -> tuple[list[str], str]:
    if len(literals) <= CHUNK:
        return [], lean_list(literals)
    lines: list[str] = []
    names: list[str] = []
    for start in range(0, len(literals), CHUNK):
        part = f"{name}_{start // CHUNK}"
        lines.append(f"def {part} : List {kind} := {lean_list(literals[start : start + CHUNK])}")
        names.append(part)
    return lines, " ++ ".join(names)


def act_block(index: int, checked: CheckedAct) -> str:
    name = f"act_{index}"
    act = checked.act
    cited = cited_slice(checked.external_refs)
    slots = {position: slot for slot, position in enumerate(cited)}
    parts: list[tuple[str, str, Callable[[], list[str]]]] = [
        ("sections", "Section", lambda: [section_literal(s) for s in act.sections]),
        ("internal", "InternalRef", lambda: [internal_literal(r) for r in checked.internal_refs]),
        (
            "external",
            "ExternalRef",
            lambda: [external_literal(r, slots[r.act_pos]) for r in checked.external_refs],
        ),
    ]
    lines: list[str] = []
    expressions: list[str] = []
    for suffix, kind, render in parts:
        chunk_lines, expression = chunked(f"{name}_{suffix}", kind, render())
        lines += chunk_lines
        expressions.append(expression)
    fields = [
        f"key := {lean_string(act.key)}",
        f"title := {lean_string(act.title)}",
        f"sections := {expressions[0]}",
        f"internalRefs := {expressions[1]}",
        f"externalRefs := {expressions[2]}",
    ]
    lines.append(f"def {name} : Act := {{ {', '.join(fields)} }}")
    internal = lean_list([fault_literal(f) for f in checked.internal_faults])
    external = lean_list([fault_literal(f) for f in checked.external_faults])
    lines.append(f"theorem {name}_internal : internalFaults {name} = {internal} := by decide")
    targets = lean_list([f"entry_{position}" for position in cited])
    lines.append(
        f"theorem {name}_external : externalFaults {targets} {name} = {external} := by decide"
    )
    return "\n".join(lines)


def weight(checked: CheckedAct) -> int:
    act = checked.act
    subs = sum(len(section.subdivisions) for section in act.sections)
    refs = len(checked.internal_refs) + len(checked.external_refs)
    return 30 * len(act.sections) + subs + 15 * refs + 200


def shards(checked: Sequence[CheckedAct]) -> list[Shard]:
    groups: list[list[tuple[int, CheckedAct]]] = [[]]
    load = 0
    for index, item in enumerate(checked, 1):
        if groups[-1] and load + weight(item) > SHARD_BUDGET:
            groups.append([])
            load = 0
        groups[-1].append((index, item))
        load += weight(item)
    return [_shard(number, group) for number, group in enumerate(groups, 1)]


def _shard(number: int, group: list[tuple[int, CheckedAct]]) -> Shard:
    blocks = "\n\n".join(act_block(index, item) for index, item in group)
    text = (
        f"import LawKit.Basic\nimport LawKit.Index\n\n{HEADER}\n"
        f"namespace LawKit.Gen\nopen LawKit\n\n{blocks}\n\nend LawKit.Gen\n"
    )
    return Shard(f"Shard{number:02d}", text)


def entry_literal(item: CheckedAct) -> str:
    pairs = [f"({lean_string(s.label)}, {str(s.spent).lower()})" for s in item.act.sections]
    return f".mk {lean_string(item.act.key)} {lean_list(pairs)}"


def index_part(number: int, entries: list[str]) -> Shard:
    body = "\n".join(entries)
    text = f"import LawKit.Basic\n\n{HEADER}\nnamespace LawKit\n\n{body}\n\nend LawKit\n"
    return Shard(f"Index/Part{number:02d}", text)


def index_modules(checked: Sequence[CheckedAct]) -> list[Shard]:
    entries = [
        f"def entry_{i} : IndexEntry := {entry_literal(item)}" for i, item in enumerate(checked)
    ]
    parts = [
        index_part(number, entries[start : start + INDEX_PART])
        for number, start in enumerate(range(0, len(entries), INDEX_PART))
    ]
    chunk_lines, expression = chunked(
        "corpus", "IndexEntry", [f"entry_{i}" for i in range(len(checked))]
    )
    imports = "".join(f"import LawKit.{part.name.replace('/', '.')}\n" for part in parts)
    body = "\n".join(chunk_lines)
    root = (
        f"import LawKit.Basic\n{imports}\n{HEADER}\nnamespace LawKit\n\n{body}\n\n"
        f"def corpus : List IndexEntry := {expression}\n\nend LawKit\n"
    )
    return [*parts, Shard("Index", root)]
