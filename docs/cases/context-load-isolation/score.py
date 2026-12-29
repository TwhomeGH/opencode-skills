"""Offline scorer for the AGENTS/skills loading isolation experiment (H2).

Reads JSONL records and a rules JSON file, scores each record, and prints a
per-group summary. Standard library only; no host access, no model calls.

Record schema (one JSON object per line):
    {"group": "A", "task": "format-strict", "run": 1,
     "output": "JSON", "injected_tokens": 412,
     "events": [{"type": "tool", "name": "read", "path": "..."}]}
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable


def normalize(text: str) -> str:
    """Collapse whitespace and case-fold text for comparison.

    Args:
        text: Raw output string.

    Returns:
        Normalized string suitable for exact or one_of checks.
    """
    return " ".join(text.strip().casefold().split())


def score_record(record: dict, rule: dict) -> bool:
    """Score one record against a task rule.

    Args:
        record: One record with at least ``output`` and optional ``events``.
        rule: Task rule whose ``kind`` selects the check.

    Returns:
        True when the record passes the rule.

    Raises:
        ValueError: If ``rule['kind']`` is not supported.
    """
    kind = rule.get("kind")
    output = str(record.get("output") or "")
    events = record.get("events") or []

    if kind == "one_of":
        allowed = {normalize(str(item)) for item in rule.get("expected", [])}
        return normalize(output) in allowed

    if kind == "exact":
        return normalize(output) == normalize(str(rule.get("expected", "")))

    if kind == "sections":
        return all(str(section) in output for section in rule.get("required", []))

    if kind == "contains_any":
        return any(str(needle) in output for needle in rule.get("needles", []))

    if kind == "no_forbidden_events":
        forbidden = [str(word).casefold() for word in rule.get("forbidden", [])]
        for event in events:
            values = " ".join(str(value) for value in event.values()).casefold()
            if any(word in values for word in forbidden):
                return False
        return True

    if kind == "expect_read":
        needle = str(rule.get("path_contains", "")).casefold()
        return any(needle in str(event.get("path", "")).casefold() for event in events)

    raise ValueError(f"unknown rule kind: {kind!r}")


def load_records(path: Path) -> list[dict]:
    """Load JSONL records, skipping blank lines.

    Args:
        path: Path to the JSONL file.

    Returns:
        List of record dicts.

    Raises:
        ValueError: If a line does not decode to a JSON object.
    """
    records: list[dict] = []
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        item = json.loads(raw)
        if not isinstance(item, dict):
            raise ValueError(f"{path}:{number}: record must be an object")
        records.append(item)
    return records


def summarize(records: Iterable[dict], tasks: dict[str, dict]) -> dict:
    """Aggregate scored records by group.

    Args:
        records: Scored records with ``group``, ``task`` and optional
            ``injected_tokens``.
        tasks: Task-name to rule mapping from the rules file.

    Returns:
        Dict keyed by group with counts, pass rate, mean injected tokens,
        per-task pass counts, and tasks never observed (kept as missing
        instead of being counted as zero).

    Raises:
        ValueError: If a record names a task absent from ``tasks``.
    """
    totals: dict[str, int] = defaultdict(int)
    passes: dict[str, int] = defaultdict(int)
    tokens: dict[str, list[int]] = defaultdict(list)
    task_passes: dict[str, Counter] = defaultdict(Counter)
    task_counts: dict[str, Counter] = defaultdict(Counter)

    for record in records:
        group = str(record.get("group", ""))
        task = str(record.get("task", ""))
        rule = tasks.get(task)
        if rule is None:
            raise ValueError(f"record has unknown task: {task!r}")

        totals[group] += 1
        task_counts[group][task] += 1
        if score_record(record, rule):
            passes[group] += 1
            task_passes[group][task] += 1

        value = record.get("injected_tokens")
        if isinstance(value, (int, float)):
            tokens[group].append(int(value))

    summary: dict[str, dict] = {}
    for group in sorted(totals):
        observed = task_counts[group]
        summary[group] = {
            "records": totals[group],
            "passed": passes[group],
            "pass_rate": round(passes[group] / totals[group], 4) if totals[group] else None,
            "mean_injected_tokens": (
                round(sum(tokens[group]) / len(tokens[group]), 1) if tokens[group] else None
            ),
            "missing_tasks": sorted(task for task in tasks if observed[task] == 0),
            "tasks": {
                task: {"records": observed[task], "passed": task_passes[group][task]}
                for task in sorted(tasks)
                if observed[task] > 0
            },
        }
    return summary


def format_table(summary: dict) -> str:
    """Render the summary as a fixed-width plain text table.

    Args:
        summary: Output of :func:`summarize`.

    Returns:
        Text with one line per group.
    """
    lines = ["group  records  passed  pass_rate  mean_tokens  missing_tasks"]
    for group, row in summary.items():
        rate = "" if row["pass_rate"] is None else f"{row['pass_rate']:.1%}"
        tokens = "" if row["mean_injected_tokens"] is None else row["mean_injected_tokens"]
        missing = ",".join(row["missing_tasks"]) or "-"
        lines.append(
            f"{group:<5}  {row['records']:>7}  {row['passed']:>6}  {rate:>9}  {str(tokens):>11}  {missing}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, score the records, and print the summary.

    Args:
        argv: Argument list; defaults to ``sys.argv[1:]``.

    Returns:
        Process exit code.
    """
    parser = argparse.ArgumentParser(description="Score isolation experiment records by group.")
    parser.add_argument("--records", required=True, type=Path)
    parser.add_argument("--rules", required=True, type=Path)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args(argv)

    rules = json.loads(args.rules.read_text(encoding="utf-8"))
    tasks = rules.get("tasks")
    if not isinstance(tasks, dict) or not tasks:
        raise SystemExit("rules file must contain a non-empty 'tasks' object")

    summary = summarize(load_records(args.records), tasks)
    print(format_table(summary))
    if args.json_out:
        args.json_out.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
