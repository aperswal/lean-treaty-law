import argparse
import csv
import os
from collections import Counter
from collections.abc import Callable, Sequence
from pathlib import Path

import structlog

from lawkit.lean import Shard, index_modules, shards
from lawkit.results import write_results
from untreaty.build import Parsed, check_all, parse_all
from untreaty.compare import compare_all, write_mismatches
from untreaty.ended import ended_all, write_reliances


class Arguments(argparse.Namespace):
    command: str = "generate"
    src: Path = Path("src-data/unts")
    out: Path = Path()
    workers: int = os.cpu_count() or 1


def parse_args(argv: Sequence[str] | None) -> Arguments:
    parser = argparse.ArgumentParser(prog="untreaty")
    parser.add_argument("command", choices=sorted(COMMANDS))
    parser.add_argument("--src", type=Path, default=Arguments.src)
    parser.add_argument("--out", type=Path, default=Arguments.out)
    parser.add_argument("--workers", type=int, default=Arguments.workers)
    return parser.parse_args(argv, namespace=Arguments())


def write_modules(folder: Path, stale_glob: str, modules: Sequence[Shard]) -> None:
    for stale in folder.glob(stale_glob):
        stale.unlink()
    for module in modules:
        path = folder / f"{module.name}.lean"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(module.text, encoding="utf-8")


def source_notes(parsed: list[Parsed]) -> dict[str, object]:
    return {
        "treaties": len(parsed),
        "complete": sum(item.complete for item in parsed),
        "byCompleteness": dict(Counter("complete" if p.complete else "partial" for p in parsed)),
    }


def write_treaties(path: Path, parsed: list[Parsed]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("act", "volume", "checked", "title"))
        writer.writerows((p.act.key, p.volume, p.complete, p.act.title) for p in parsed)


def generate(source: Path, out: Path, workers: int) -> dict[str, object]:
    parsed = parse_all(source, workers)
    checked = check_all(parsed)
    write_modules(out / "LawKit", "Index/*.lean", index_modules(checked))
    written = shards(checked)
    write_modules(out / "Gen", "*.lean", written)
    summary = write_results(out / "results", checked, source_notes(parsed))
    write_treaties(out / "results" / "treaties.csv", parsed)
    structlog.stdlib.get_logger().info("generated", shards=len(written), **summary)
    return summary


def compare(source: Path, out: Path, workers: int) -> int:
    found = compare_all(source, workers)
    write_mismatches(out / "results" / "language-mismatches.csv", found)
    structlog.stdlib.get_logger().info("compared", mismatches=len(found))
    return len(found)


def ended(source: Path, out: Path, workers: int) -> int:
    found = ended_all(source, workers)
    write_reliances(out / "results" / "ended-references.csv", found)
    structlog.stdlib.get_logger().info("ended", references=len(found))
    return len(found)


COMMANDS: dict[str, Callable[[Path, Path, int], object]] = {
    "generate": generate,
    "compare": compare,
    "ended": ended,
}


def main(argv: Sequence[str] | None = None) -> None:
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ]
    )
    arguments = parse_args(argv)
    COMMANDS[arguments.command](arguments.src, arguments.out, arguments.workers)
