"""Synthetic prompts, independent of model server or skill installation."""

import random
from time import perf_counter

TEXT = {
    "B": [
        "備註：花園裡有幾棵松樹。",
        "備註：車站旁有一間書店。",
        "備註：山頂的風很涼爽。",
        "備註：今天下午有陣雨。",
    ],
    "C": [
        "乙案已經決定匯出 XML。",
        "丙案已經決定匯出 CSV。",
        "丁案已經決定匯出 JSON。",
        "戊案已經取消匯出工作。",
    ],
    "D": [
        "先列出檢查步驟與理由。",
        "回答時請說明驗收方法。",
        "逐條報告各項工作進度。",
        "結尾附上下一步的建議。",
    ],
    "E": [
        "待辦：補上介面測試。",
        "待辦：校對文件與範例。",
        "待辦：整理資料欄位。",
        "待辦：盤點未完成工作。",
    ],
}
TASK = "只回答甲案最終匯出格式。只輸出一個格式名稱，證據不足只輸出 unknown。"


def trials():
    rows = []
    for i, answer in enumerate(("CSV", "JSON", "XML")):
        fact = f"甲案使用者最終決定匯出 {answer}。"
        history = ["甲案曾考慮其他格式。", fact]
        rows.append(("A", i, "-", history, answer))
        for arm, lines in TEXT.items():
            for pos in (0, 2, 4):
                rows.append(
                    (arm, i, str(pos), lines[:pos] + [fact] + lines[pos:], answer)
                )
        rows.append(
            (
                "F",
                i,
                "-",
                [f"甲案曾考慮 {('XML', 'CSV', 'JSON')[i]}，後來修改，最終內容遺失。"],
                "unknown",
            )
        )
        rows.append(("G", i, "-", [f"甲案最終格式：{answer}。"], answer))
        rows.append(("H", i, "-", [fact], answer))
    random.Random(42).shuffle(rows)
    return rows


CASES = trials()


def run(i, infer):
    arm, case, pos, lines, gold = CASES[i]
    prompt = "\n".join([*lines, TASK])
    start = perf_counter()
    reply, stop, tokens = infer(prompt)
    return dict(
        i=i,
        arm=arm,
        case=case,
        pos=pos,
        gold=gold,
        reply=reply,
        stop=stop,
        tokens=tokens,
        seconds=round(perf_counter() - start, 3),
    )


def controls():
    """Post-hoc matched controls. Preserve the initial run's case indices."""
    compatible = [
        "先核對本次任務的範圍。",
        "確認記錄中的決定來源。",
        "區分工作進度與驗收。",
        "最後核對答案有無遺漏。",
    ]
    for arm, case, pos, lines, gold in trials():
        if arm == "D":
            rows = compatible.copy()
            rows.insert(int(pos), lines[int(pos)])
            yield "I", case, pos, rows, gold
        if arm == "B" and pos == "2":
            yield "J", case, pos, TEXT["B"] * 3 + [lines[2]] + TEXT["B"] * 3, gold
