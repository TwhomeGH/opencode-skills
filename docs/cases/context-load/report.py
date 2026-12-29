"""Recompute strict and normalized matches from the saved synthetic run."""

from collections import Counter
from pathlib import Path
from statistics import median
import json
from load_cases import CASES, controls


def summarize(path, cases=CASES):
    rows = [json.loads(line) for line in path.read_text(encoding="utf8").splitlines()]
    for i, (row, (arm, case, pos, _, gold)) in enumerate(zip(rows, cases, strict=True)):
        if [row[k] for k in ("i", "arm", "case", "pos", "gold")] != [
            i,
            arm,
            case,
            pos,
            gold,
        ]:
            raise ValueError("case mismatch")
        row["strict"] = row["stop"] == "stop" and row["reply"].strip() == gold
        row["match"] = (
            row["stop"] == "stop" and row["reply"].strip().casefold() == gold.casefold()
        )
    print("replies", Counter(r["reply"] for r in rows))
    print("group n exact normalized median_tokens median_seconds non_stop")
    for key, values in [("arm", sorted({r["arm"] for r in rows})), ("pos", "024")]:
        for value in values:
            group = [r for r in rows if r[key] == value]
            if not group:
                continue
            print(
                value,
                len(group),
                sum(r["strict"] for r in group),
                sum(r["match"] for r in group),
                median(r["tokens"] for r in group),
                round(median(r["seconds"] for r in group), 3),
                sum(r["stop"] != "stop" for r in group),
            )
    return rows


if __name__ == "__main__":
    summarize(Path(__file__).with_name("load48.jsonl"))
    summarize(Path(__file__).with_name("load12.jsonl"), list(controls()))
