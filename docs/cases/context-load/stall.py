"""Synthetic traces: each step records action, result and optional evidence of progress."""

from collections import Counter

# Last field is the independent scenario label. A ping alone is not progress.
CASES = [
    ("same search", [("search", "empty")] * 3, False, True),
    ("same failure", [("test", "error")] * 4, False, True),
    ("alternating loop", [("read", "old"), ("search", "empty")] * 3, False, True),
    (
        "widening without gain",
        [("a", "empty"), ("b", "empty"), ("c", "empty")],
        False,
        True,
    ),
    ("planned polling", [("poll", "running")] * 4, True, False),
    ("unplanned polling", [("poll", "running")] * 4, False, True),
    ("independent reruns", [("test", "ok")] * 3, True, False),
    (
        "new evidence",
        [("search", "one"), ("search", "two"), ("search", "three")],
        False,
        False,
    ),
    (
        "edit and recheck",
        [("test", "failed"), ("edit", "changed"), ("test", "passed")],
        False,
        False,
    ),
    ("unmarked benchmark", [("test", "ok")] * 3, False, False),
    ("missing result", [("read", None)] * 3, False, None),
]


def classify(steps, planned, aware):
    if any(not action or result is None for action, result in steps):
        return None
    if aware and planned:
        return False
    keys = steps if aware else [action for action, _ in steps]
    return max(Counter(keys).values(), default=0) >= 3


def scores(aware):
    counts = Counter()
    for _, steps, planned, truth in CASES:
        guess = classify(steps, planned, aware)
        if truth is None or guess is None:
            counts["unknown"] += 1
        else:
            counts[("T" if guess == truth else "F") + ("P" if guess else "N")] += 1
    return dict(counts)


if __name__ == "__main__":
    for aware in (False, True):
        print(aware, scores(aware))
