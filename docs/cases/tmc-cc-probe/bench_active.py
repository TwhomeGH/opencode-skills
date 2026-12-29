"""Run from the probe directory. No input paths or session discovery."""

import json
import statistics
import tracemalloc
from time import perf_counter
from test_active import ActiveTests


def run(kind, trace):
    case = ActiveTests()
    try:
        case.setUp()
        case.append(case.active, "x" * 1_800_000 + "hit" + "中" * 400 + "y" * 1_900_000)
        samples = []
        for i in range(6):
            case.append(case.active, f"round {i}")
            if trace:
                tracemalloc.start()
            start = perf_counter()
            reader = case.reader(kind)
            token = None
            count = 0
            while True:
                page = json.loads(reader.page(token))
                count += len(page["hits"])
                token = page["next"]
                if not token:
                    break
            elapsed = 1000 * (perf_counter() - start)
            if trace:
                peak = tracemalloc.get_traced_memory()[1]
                tracemalloc.stop()
            if count != 3:
                raise AssertionError(count)
            samples.append(peak / 2**20 if trace else elapsed)
        print(
            kind,
            "peak MiB" if trace else "ms",
            "min/median/max",
            *(
                round(x, 2)
                for x in (min(samples), statistics.median(samples), max(samples))
            ),
            "bytes",
            case.meter.used,
        )
    finally:
        case.doCleanups()


if __name__ == "__main__":
    for source in ("jsonl", "sqlite"):
        for trace in (False, True):
            run(source, trace)
