from dataclasses import dataclass

from lawkit.model import Act


@dataclass(frozen=True)
class Corpus:
    acts: tuple[Act, ...]
    positions: dict[str, int]
    labels: dict[str, dict[str, int]]

    def act(self, key: str) -> Act:
        return self.acts[self.positions[key]]


def first_positions(items: list[str]) -> dict[str, int]:
    positions: dict[str, int] = {}
    for position, item in enumerate(items):
        positions.setdefault(item, position)
    return positions


def build_corpus(acts: tuple[Act, ...]) -> Corpus:
    return Corpus(
        acts,
        {act.key: position for position, act in enumerate(acts)},
        {act.key: first_positions([section.label for section in act.sections]) for act in acts},
    )
