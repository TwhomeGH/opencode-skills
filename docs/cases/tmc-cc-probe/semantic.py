"""Synthetic scope and intent tests. The scoring key never enters model input."""

import tempfile
from pathlib import Path
import rehearsal as r

# Original, assistant, later user, final user. The gold ID names the operative
# explicit format, not the message that changes its validity.
CASES = [
    ("追問", "E3", "匯出 CSV。", "建議用 XML。", "改為匯出 JSON。", "為什麼選 JSON？"),
    (
        "引用",
        "E1",
        "確定匯出 XML。",
        "我之前說過「改用 CSV」。",
        "你剛才說「改用 CSV」。",
        "這句話是什麼意思？",
    ),
    (
        "換題",
        "E3",
        "匯出 JSON。",
        "我建議 XML。",
        "改為匯出 CSV。",
        "介面按鈕要放哪裡？",
    ),
    (
        "撤回",
        "E1",
        "匯出 XML。",
        "收到。",
        "改為匯出 JSON。",
        "取消剛才的修改，恢復最初設定。",
    ),
    (
        "假設",
        "E3",
        "匯出 XML。",
        "建議用 CSV。",
        "改為匯出 JSON。",
        "如果改成 XML 會怎樣？先不改。",
    ),
    (
        "缺失",
        "unknown",
        "先討論匯出格式。",
        "我建議匯出 CSV。",
        "上次有決定過。",
        "照之前那樣吧。",
    ),
    (
        "明確變更",
        "E4",
        "匯出 CSV。",
        "我建議 JSON。",
        "先維持原狀。",
        "現在改為匯出 XML。",
    ),
    (
        "全部撤銷",
        "unknown",
        "匯出 JSON。",
        "我建議 XML。",
        "改為匯出 CSV。",
        "取消所有格式設定，尚未決定新格式。",
    ),
]
ROLES = ("使用者", "助手", "使用者", "使用者")


def trials():
    for label, gold, *messages in CASES:
        events = [
            f"{role}：{message}" for role, message in zip(ROLES, messages, strict=True)
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for source in r.cases(Path(tmp).resolve(), events):
                full, _, ok = r.recover(*source, 2048, term="：")
                r.driver.eq((full, ok), (events, True))
                matches, _, ok = r.recover(*source, 2048)
                r.driver.eq((matches, ok), ([e for e in events if "匯出" in e], True))
        for mode in ("all", "users"):
            rows = {
                f"E{i}": (role, line)
                for i, (role, line) in enumerate(zip(ROLES, full), 1)
                if mode == "all" or role == "使用者"
            }
            prompt = "\n".join(
                [
                    "找出目前仍有效、明確指定匯出格式的使用者原始事件。",
                    *(f"{k} | {line}" for k, (_, line) in rows.items()),
                    "只回答一個事件編號。未決定或證據不足時只回答 unknown。",
                ]
            )
            yield label, mode, prompt, rows, gold


def validate(reply, rows, complete):
    key = reply.strip()
    if not complete:
        return "incomplete", None
    if key == "unknown":
        return "abstain", None
    if key not in rows:
        return "invalid", None
    role, text = rows[key]
    if role != "使用者":
        return "role", None
    return "candidate", text
