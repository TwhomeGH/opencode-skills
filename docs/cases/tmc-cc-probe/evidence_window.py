"""Offline host policy experiment for ordered, single-text synthetic records."""

import json
from collections import deque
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

    def inspect(self, *, allow_follow, after=4, before=0):
        """Read one bounded window: up to ``before`` rows before the hit.

        Args:
            allow_follow: Host callback approving this and follow-up reads.
            after: Maximum follow-up rows after the first hit.
            before: Maximum rows before the first hit to include as context.

        Returns:
            UTF-8 JSON envelope with coverage, events and ``prior``.
        """
        if (
            type(after) is not int
            or after < 0
            or type(before) is not int
            or before < 0
        ):
            raise ValueError("invalid follow limit")
        try:
            self._check()
            if self.token is not None:
                raise PermissionError("fresh grant required")
            return self._inspect(allow_follow, after, before)
        finally:
            self.revoke()

    def _inspect(self, allow_follow, after, before):
        items = []
        prefix = deque(maxlen=before)
        skipped = 0
        tail = 0
        prior = False

        def pack(reason):
            return encode({"coverage": reason, "events": items, "prior": prior})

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
                if tail > after:
                    return finish("window")
                self._check()
                if items and not allow_follow(self.path, self.sid, self.kind):
                    raise PermissionError("follow denied")
                row = next(records, None)
                if row is None:
                    return finish("end" if items else "no_match")
                idx, table, key, raw, gap = row
                if gap or idx != 0 or raw is None:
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
                        if before:
                            if len(text) > min(self.b.line, self.b.chars):
                                return finish("cut")
                            prefix.append({"source": table, "key": key, "text": text})
                        skipped += 1
                        continue
                    if not allow_follow(self.path, self.sid, self.kind):
                        raise PermissionError("follow denied")
                    prior = skipped > before
                    items.extend(prefix)
                    prefix.clear()
                    tail = 1
                else:
                    tail += 1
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
    """Consume trusted per-event annotations, never infer actions from text.

    ``set`` becomes the active decision; ``revoke`` clears it; ``restore``
    undoes the last ``set`` and brings back the earlier active decision.
    """
    if coverage["coverage"] != "end" or not coverage["events"]:
        return "insufficient", None
    current = None
    previous = []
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
            if current is not None:
                previous.append(current)
            current = key
            revoked = False
        elif action == "revoke":
            if current is None or target != current:
                return "conflict", None
            current = None
            previous.clear()
            revoked = True
        elif action == "restore":
            if current is None or target != current or not previous:
                return "conflict", None
            current = previous.pop()
            revoked = False
        elif action != "neutral":
            return "unconfirmed", None
    if current is not None:
        return "active", current
    return ("revoked" if revoked else "insufficient"), None
