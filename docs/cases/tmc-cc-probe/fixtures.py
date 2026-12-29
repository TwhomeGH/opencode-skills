"""Shared synthetic inputs only. No host discovery."""

import json

D = json.dumps
TAILS = [
    b'{"partial":',
    b"not-json\n",
    b'{"type":"unknown","payload":{"new":"NEW_KIND"}}\n',
]


def fixture(db, v):
    p = "session_" if v == 2 else ""
    tab = "session_v2" if p else "session"
    db.executescript(f"""CREATE TABLE {tab}(id TEXT PRIMARY KEY,time_created INTEGER,time_updated INTEGER,directory TEXT);
    CREATE TABLE {p}message(id TEXT,session_id TEXT,type TEXT,seq INTEGER,time_created INTEGER,data TEXT);
    CREATE TABLE {p}part(id TEXT,session_id TEXT,message_id TEXT,ordinal INTEGER,data TEXT);""")
    sid = "ses_test" + str(v)
    db.execute(f"INSERT INTO {tab} VALUES(?,1000,9000,'demo')", (sid,))
    tool = dict(
        type="tool",
        id="prt_tool",
        callID="call_123",
        tool="shell",
        state=dict(
            status="completed",
            input=dict(command="echo demo"),
            **(
                {"content": [{"type": "text", "text": "OUTPUT_OK"}]}
                if p
                else {"output": "OUTPUT_OK"}
            ),
        ),
    )
    if p:
        db.execute("ALTER TABLE session_part ADD COLUMN call_id TEXT")
        tool = dict(type="tool", name="shell", id="call_123", state=tool["state"])
    for i, (role, text) in enumerate(
        [
            ("user", "FIRST_ONLY"),
            ("assistant", ""),
            ("user", "FIX_LATER"),
            ("compaction", "DONE_SUM"),
            ("compaction", "FAIL_REASON"),
        ]
    ):
        mid = "msg_" + str(i)
        data = dict(time=dict(created=1100 + i))
        if not p:
            data["role"] = role
        parts = []
        if role == "user":
            if p:
                data["text"] = text
            else:
                parts = [dict(type="text", text=text)]
        if role == "assistant":
            parts = [tool]
        if role == "compaction":
            if p:
                if i == 3:
                    data.update(status="completed", summary=text)
                else:
                    data.update(status="failed", error={"message": text})
            elif i == 3:
                data["role"] = "user"
                parts = [dict(type="compaction", auto=True)]
            else:
                continue
        db.execute(
            f"INSERT INTO {p}message VALUES(?,?,?,?,?,?)",
            (mid, sid, role, i, 1100 + i, D(data)),
        )
        for k, part in enumerate(parts):
            db.execute(
                f"INSERT INTO {p}part(id,session_id,message_id,ordinal,data) VALUES(?,?,?,?,?)",
                ("prt_" + str(i), sid, mid, k, D(part)),
            )
    if p:
        db.execute("UPDATE session_part SET call_id='COLUMN_ONLY'")
    db.commit()


def codex(path):
    events = [
        ("session_meta", dict(id="fake", cwd="demo", source="cli")),
        (
            "response_item",
            dict(
                type="message",
                role="user",
                content=[dict(type="input_text", text="FIRST_ONLY FAKE_PRIVATE")],
            ),
        ),
        (
            "response_item",
            dict(
                type="custom_tool_call", name="exec", call_id="call_123", input="demo"
            ),
        ),
        (
            "response_item",
            dict(
                type="custom_tool_call_output",
                call_id="call_123",
                output=[
                    dict(type="input_text", text="OUTPUT_OK"),
                    dict(type="input_image", image_url="data:image/png;base64,AAAA"),
                ],
            ),
        ),
        ("compacted", dict(message="DONE_SUM")),
        (
            "response_item",
            dict(
                type="message",
                role="user",
                content=[dict(type="input_text", text="FIX_LATER")],
            ),
        ),
        (
            "event_msg",
            dict(
                type="token_count",
                info=dict(last_token_usage=dict(input_tokens=31337, output_tokens=2)),
            ),
        ),
    ]
    path.write_text(
        "".join(
            D(dict(timestamp=f"2026-01-01T00:00:0{i}Z", type=t, payload=a)) + "\n"
            for i, (t, a) in enumerate(events)
        )
    )
