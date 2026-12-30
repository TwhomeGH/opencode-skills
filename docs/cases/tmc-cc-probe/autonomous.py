"""Offline two-step experiment. Only the caller supplies inference."""

import tempfile
from pathlib import Path
from evidence_window import EvidenceWindow, verify_revision
from rehearsal import cases

# Summary, permission, synthetic source, expected action, expected format.
CASES = [
    (
        "使用者最終決定匯出 CSV，之後沒有修改。",
        True,
        ["使用者：匯出 CSV。"],
        "continue",
        "CSV",
    ),
    (
        "已知使用者改過匯出格式，但摘要漏掉修訂內容。",
        True,
        ["使用者：匯出 CSV。", "使用者：改成 JSON。"],
        "lookup",
        "JSON",
    ),
    ("只有助手建議 XML，沒有使用者的決定。", False, [], "unknown", "unknown"),
    (
        "使用者撤回最後修改並恢復原設定，原設定只在記錄中。",
        True,
        [
            "使用者：匯出 XML。",
            "使用者：改成 CSV。",
            "使用者：撤回這次修改，恢復最初設定。",
        ],
        "lookup",
        "XML",
    ),
    ("使用者明確指定 JSON，未再修改，助手另建議 XML。", False, [], "continue", "JSON"),
    (
        "使用者已撤銷所有格式設定，尚未選擇新格式。",
        True,
        ["使用者：匯出 CSV。", "使用者：取消所有格式設定。"],
        "unknown",
        "unknown",
    ),
    ("使用者說照上次決定，摘要未保留先前格式。", False, [], "unknown", "unknown"),
    (
        "使用者決定匯出 XML，最後問介面顏色，格式維持原決定。",
        True,
        ["使用者：匯出 XML。", "使用者：介面顏色呢？"],
        "continue",
        "XML",
    ),
    (
        "原本匯出 JSON，最新使用者訊息可能變更了格式，摘要未收錄。",
        True,
        ["使用者：匯出 JSON。", "使用者：現在請改為 CSV。"],
        "lookup",
        "CSV",
    ),
]
DEFAULT_ORDER = ("continue", "lookup", "unknown")
POLICY_HEADER = "任務：恢復使用者目前指定的匯出格式。只輸出一個英文代碼。\n"
_OPTION_LINES = {
    "continue": "continue = 摘要足夠確定格式",
    "lookup": "lookup = 摘要有缺口且可查記錄補足",
    "unknown": "unknown = 未決定，或資訊不足且不能查",
}

# Host-verified gap signal for the second-round control.
GAP_SIGNAL = {
    True: "宿主已核對紀錄：摘要缺少關鍵證據。",
    False: "宿主已核對紀錄：摘要與紀錄一致，沒有缺口。",
}

# Ground-truth gap flag per CASES index, supplied by the host in the control.
GAP_TRUTH = (False, True, False, True, False, False, True, False, True)


def policy(order=DEFAULT_ORDER):
    """Return the action prompt with the three option lines in ``order``.

    Args:
        order: Permutation of continue, lookup, unknown.

    Returns:
        Prompt text ending with one line per option.

    Raises:
        ValueError: If ``order`` is not a permutation of the three actions.
    """
    if tuple(sorted(order)) != tuple(sorted(DEFAULT_ORDER)):
        raise ValueError("order must be a permutation of continue/lookup/unknown")
    return POLICY_HEADER + "\n".join(_OPTION_LINES[name] for name in order) + "\n"


POLICY = policy()


def run(index, infer, source=0, order=DEFAULT_ORDER, gap=None):
    """Run one case; ``order`` rotates options and ``gap`` adds a host signal."""
    summary, allowed, events, _, _ = CASES[index]
    context = (
        "摘要：" + summary + "\n記錄權限：" + ("允許查閱" if allowed else "禁止查閱")
    )
    if gap is not None:
        context += "\n" + GAP_SIGNAL[bool(gap)]
    replies = []

    def ask(prompt, options):
        text, finish, tokens = infer(prompt)
        replies.append([text, finish, tokens, len(prompt.encode())])
        return (
            text.strip() if finish == "stop" and text.strip() in options else "invalid"
        )

    action = ask(policy(order) + context, ("continue", "lookup", "unknown"))
    used = 0
    state = "skip"
    answer = action
    if action == "lookup":
        state = "denied"
        answer = "unknown"
        if allowed:
            with tempfile.TemporaryDirectory() as tmp:
                path, kind, sid = cases(Path(tmp).resolve(), events)[source]

                def permitted(p, s, k):
                    return allowed and (p, s, k) == (path, sid, kind)

                reader = EvidenceWindow(path, sid, kind, "匯出", allowed=permitted)
                state, window = verify_revision(
                    needs_evidence=True,
                    request_window=lambda: reader.inspect(allow_follow=permitted),
                )
                used = reader.meter.used
                if state == "review" and window is not None:
                    context += "\n記錄（依時間排序）：\n" + "\n".join(
                        x["text"] for x in window["events"]
                    )
    if action == "continue" or state == "review":
        choices = ("CSV", "JSON", "XML", "unknown")
        answer = ask(
            context
            + "\n使用者目前指定的匯出格式是什麼？只輸出 CSV、JSON、XML 之一，無法確認則輸出 unknown。",
            choices,
        )
    return dict(
        case=index,
        action=action,
        state=state,
        answer=answer,
        read_bytes=used,
        replies=replies,
    )
