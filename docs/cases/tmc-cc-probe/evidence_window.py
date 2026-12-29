"""Offline host policy experiment for ordered, single-text synthetic records."""

import json
from contextlib import closing
from readback import Readback, _PRIVATE, encode
from readback import OutputLimit


def verify_revision(*, needs_evidence, request_window):
    """A trusted host supplies the gap signal and owns all access decisions."""
    if not needs_evidence:
        return "skip", None
    try:
        window = json.loads(request_window())
    except PermissionError:
        return "denied", None
    except (OutputLimit, OSError, ValueError):
        return "insufficient", None
    if window["coverage"] != "end" or not window["events"]:
        return "insufficient", None
    return "review", window


class EvidenceWindow(Readback):
    """One-shot grant. Only the host may approve following a keyword match."""

    def inspect(self, *, allow_follow, after=4):
        if type(after) is not int or after < 0:
            raise ValueError("invalid follow limit")
        try:
            self._check()
            if self.token is not None:
                raise PermissionError("fresh grant required")
            return self._inspect(allow_follow, after)
        finally:
            self.revoke()

    def _inspect(self, allow_follow, after):
        items = []

        def pack(reason):
            return encode({"coverage": reason, "events": items})

        def finish(reason):
            if items and not allow_follow(self.path, self.sid, self.kind):
                raise PermissionError("follow denied")
            self._check()
            raw = pack(reason)
            if len(raw) > self.b.wire:
                raise ValueError("wire too small")
            self.meter.check(len(raw))
            self.meter.used += len(raw)
            return raw

        source = self._lines if self.kind == "jsonl" else self._database
        with closing(source()) as records:
            for _ in range(self.b.records):
                if len(items) > after:
                    return finish("window")
                self._check()
                if items and not allow_follow(self.path, self.sid, self.kind):
                    raise PermissionError("follow denied")
                row = next(records, None)
                if row is None:
                    return finish("end" if items else "no_match")
                idx, table, key, raw, gap = row
                if gap or idx != 0:
                    return finish("gap")
                try:
                    obj = json.loads(raw)
                except (ValueError, RecursionError):
                    return finish("gap")
                if (
                    not isinstance(obj, dict)
                    or set(obj) != {"text"}
                    or not isinstance(obj["text"], str)
                ):
                    return finish("gap")
                text = _PRIVATE.sub("[MASK]", obj["text"])
                if not items:
                    if self.term not in text:
                        continue
                    if not allow_follow(self.path, self.sid, self.kind):
                        raise PermissionError("follow denied")
                if len(text) > min(self.b.line, self.b.chars):
                    return finish("cut")
                items.append({"source": table, "key": key, "text": text})
                # Reserve enough metadata for the longest terminal status.
                if len(pack("no_match")) > min(
                    self.b.wire, self.meter.limit - self.meter.used
                ):
                    items.pop()
                    return finish("budget")
        # Do not read beyond the scan budget just to prove EOF.
        return finish("scan")


def decision(coverage, reviews):
    """Consume trusted per-event annotations, never infer actions from text."""
    if coverage["coverage"] != "end" or not coverage["events"]:
        return "insufficient", None
    current = None
    revoked = False
    for row in coverage["events"]:
        key = (row["source"], row["key"])
        review = reviews.get((*key, row["text"]))
        if review is None:
            return "unconfirmed", None
        action, target = review
        if action == "conflict":
            return "conflict", None
        if action == "set":
            current = key
            revoked = False
        elif action == "revoke":
            if current is None or target != current:
                return "conflict", None
            current = None
            revoked = True
        elif action != "neutral":
            return "unconfirmed", None
    if current is not None:
        return "active", current
    return ("revoked" if revoked else "insufficient"), None
