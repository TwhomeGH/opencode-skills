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


def recover(path, kind, sid, limit):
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
                term="匯出",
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


def run(events):
    with tempfile.TemporaryDirectory() as tmp:
        for path, kind, sid in cases(Path(tmp).resolve(), events):
            evidence, used, complete = recover(path, kind, sid, 1024)
            driver.eq(complete, True)
            driver.eq(evidence, [EVENTS[i] for i in (0, 2, 3)])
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
