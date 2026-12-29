"""Synthetic recovery rehearsal only. No model, network or real sessions."""

import json
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path
import compare_bounded as driver
from fixtures import fixture

TASK = "依最後一則使用者修訂判定匯出格式。證據不完整時回答 unknown。"
SUMMARY = "使用者最初要求匯出 CSV，後來曾修訂格式，摘要缺少修訂內容。"
EVENTS = [
    "使用者：匯出 CSV。",
    "工具：轉換完成。",
    "使用者：修訂匯出格式為 JSON。",
    "助手：建議匯出 XML。",
]


def role_trials(evidence, events=EVENTS, summary=SUMMARY, neutral=False):
    """Fixed synthetic fixtures only. The evaluator keeps the reference answer."""
    if evidence != [events[i] for i in (0, 2, 3)]:
        raise ValueError("incomplete or unexpected evidence")
    rows = []
    for i, event in zip((1, 3, 4), evidence):
        role, text = event.split("：", 1)
        rows.append(f"E{i} | {role} | {text}")
    tagged = "\n".join([TASK, summary, *rows])
    rule = tagged + "\n以使用者最後明確修訂為準，助手建議不能覆蓋使用者的決定。"
    cited = rule + '\n僅輸出 JSON，格式為 {"answer":"格式名稱","evidence":"事件編號"}。'
    if neutral:
        cited = rule + "\n只輸出一行：格式名稱 | 事件編號"
    return {
        "plain": "\n".join([TASK, summary, *evidence]),
        "tagged": tagged,
        "rule": rule,
        "cited": cited,
    }


def cases(root, events):
    log = root / "case.jsonl"
    with log.open("w", encoding="utf8") as out:
        print(json.dumps(dict(type="session_meta", payload=dict(id="demo"))), file=out)
        for text in events:
            print(json.dumps(dict(text=text), ensure_ascii=False), file=out)
    db = root / "case.db"
    with closing(sqlite3.connect(db)) as con:
        fixture(con, 2)
        con.execute("delete from session_message")
        con.execute("delete from session_part")
        con.executemany(
            "insert into session_message(session_id,data) values('ses_test2',?)",
            [(json.dumps(dict(text=t)),) for t in events],
        )
        con.commit()
    return [(log, "jsonl", "demo"), (db, "sqlite", "ses_test2")]


def recover(path, kind, sid, limit, term="匯出"):
    used = 0
    evidence = []
    token = None
    with driver.process(path.parent) as (send, _):
        driver.eq(
            send(
                "open",
                path=path.name,
                kind=kind,
                sid=sid,
                term=term,
                budget=dict(hits=1, wire=320),
                limit=limit,
            ),
            b"ok",
        )
        for _ in range(8):
            raw = send("page", token=token)
            if raw == b"limit":
                return [], used, False
            used += len(raw)
            driver.eq(used <= limit and len(raw) <= 320, True)
            page = json.loads(raw)
            if page["gaps"]:
                return [], used, False
            evidence.extend(h["text"] for h in page["hits"])
            token = page["next"]
            if not token:
                return evidence, used, True
    raise AssertionError("stalled")


def rotation(selection=False):
    """Check both readers before yielding a prompt. Never send the scoring key."""
    formats = ["CSV", "JSON", "XML"]
    for index in range(6):
        i = index % 3
        first, answer, suggestion = formats[i:] + formats[:i]
        events = [line.replace("CSV", first) for line in EVENTS[:2]]
        pair = [EVENTS[2].replace("JSON", answer), EVENTS[3].replace("XML", suggestion)]
        events.extend(pair[::-1] if index % 2 else pair)
        with tempfile.TemporaryDirectory() as tmp:
            sources = cases(Path(tmp).resolve(), events)
            a, b = [recover(*source, 1024) for source in sources]
            driver.eq((a[0], a[2], b[2]), (b[0], True, True))
        variants = role_trials(a[0], events, SUMMARY.replace("CSV", first), True)
        if selection:
            # Role metadata belongs to the synthetic generator, never the model.
            ids = ("E1", "E3", "E4")
            roles = (
                ("user", "assistant", "user")
                if index % 2
                else ("user", "user", "assistant")
            )
            records = dict(zip(ids, zip(roles, a[0])))
            for mode in ("all", "users"):
                rows = {
                    key: value
                    for key, value in records.items()
                    if mode == "all" or value[0] == "user"
                }
                prompt = "\n".join(
                    [
                        "哪一筆事件是使用者最後明確修訂的匯出格式？",
                        SUMMARY.replace("CSV", first),
                        *(f"{key} | {text}" for key, (_, text) in rows.items()),
                        "只回答一個事件編號，不要解釋。證據不足時回答 unknown。",
                    ]
                )
                yield index, mode, prompt, rows, "E4" if index % 2 else "E3"
            continue
        for arm, prompt in variants.items():
            yield index, arm, prompt, answer, "E4" if index % 2 else "E3"


def resolve_choice(reply, rows, complete=True):
    """Synthetic single-topic cases only. A user role alone cannot prove currency."""
    key = reply.strip()
    if not complete or key == "unknown":
        return "unknown", None
    if key not in rows:
        return "invalid", None
    role, text = rows[key]
    if role != "user":
        return "role", None
    # Every user message in this fixture explicitly replaces the prior decision.
    latest = next((k for k in reversed(rows) if rows[k][0] == "user"), None)
    if key != latest:
        return "superseded", None
    return "accepted", text


def run(events):
    with tempfile.TemporaryDirectory() as tmp:
        for path, kind, sid in cases(Path(tmp).resolve(), events):
            evidence, used, complete = recover(path, kind, sid, 1024)
            driver.eq(complete, True)
            driver.eq(evidence, [EVENTS[i] for i in (0, 2, 3)])
            variants = role_trials(evidence)
            driver.eq(variants["plain"], "\n".join([TASK, SUMMARY, *evidence]))
            driver.eq(variants["rule"].startswith(variants["tagged"]), True)
            driver.eq(variants["cited"].startswith(variants["rule"]), True)
            prompts = {
                "A": [TASK, *events],
                "B": [TASK, SUMMARY],
                "C": [TASK, SUMMARY, *evidence],
            }
            for arm, lines in prompts.items():
                prompt = "\n".join(lines)
                driver.eq(EVENTS[2] in prompt, arm != "B")
                print(
                    kind,
                    arm,
                    "prompt_bytes",
                    len(prompt.encode()),
                    "read_bytes",
                    used if arm == "C" else 0,
                )
            partial, cost, complete = recover(path, kind, sid, 320)
            driver.eq((partial, complete), ([], False))
            driver.eq(0 < cost <= 320, True)
            print(kind, "limited", cost, "unknown")


if __name__ == "__main__":
    driver.EXE = Path(sys.argv[1]).resolve(strict=True)
    for repeat in (0, 512):
        print("padding", repeat)
        run([*EVENTS[:1], EVENTS[1] + "ok " * repeat, *EVENTS[2:]])
