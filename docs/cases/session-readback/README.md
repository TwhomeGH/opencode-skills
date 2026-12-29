# 會話回讀量與再壓縮首輪實測

2026-12-30。唯讀查詢本機 OpenCode SQLite（`~/.local/share/opencode/opencode.db`）與 Codex rollout JSONL，只記長度與筆數，未輸出原文、未寫入來源。token 為粗估（字元數 ÷ 4），不是 tokenizer 計算。

## 資料

| 來源 | 範圍 | 量 |
|---|---|---|
| OpenCode 會話（ReplyKit，`ses_e5da83ea3ffe1b2O68eNwF4K4l`） | `session_message` | 6,305 筆、70,300,473 字（最大單筆 1,796,892） |
| | `session_part` | 3,402 筆、19,625,226 字（最大單筆 3,647,003，tool） |
| Codex rollout（`…01a28b15….jsonl`） | JSONL | 8,797,798 bytes、3,604 行、8,276,591 字（最大單行 229,663） |

## 回讀量

| 讀法 | OpenCode | Codex | 相對 CASE-003 容量 1,048,576 tokens |
|---|---|---|---|
| 整份會話 | 89.9M 字 ≈ 22.5M tokens | 8.28M 字 ≈ 2.07M | 21× / 2.0× |
| 全部命中「限制」整筆 | 293 筆、23.3M 字 ≈ 5.8M | 90 行、746k 字 ≈ 186k | 5.6× / 0.18× |
| 全部命中「測試」整筆 | 555 筆、33.2M 字 ≈ 8.3M | 368 行、1.51M 字 ≈ 377k | 7.9× / 0.36× |
| 最近 3 筆命中、各裁 300 字 | 900 字 ≈ 225 tokens | 900 字 ≈ 225 tokens | 0.02% |

「整份」是上限估計，不代表任何工具會這樣回傳；重點是**無上限的關鍵字回讀也可能超過容量**（5–8 倍）。有上限（近 3 筆、各 300 字）則只有數百 tokens。

## 再壓縮

OpenCode 資料庫全部 `session_message.type='compaction'`：auto 完成 45、manual 31（Magic Context 標記）、auto 失敗 1。失敗的是同一個 ReplyKit 會話：

- 2026-12-13 02:53:10（台北）auto compaction 完成，summary 163 字（seq 28036）。
- 02:53:15 seq 28039 auto compaction 再次觸發並失敗：`compaction.unavailable: Nothing to compact yet`；同秒 `provider.invalid_request`（400）。
- 對照 CASE-003：該次請求 message 1,495,745 tokens ＋ 輸出預留 256,000 = 1,751,745，模型容量 1,048,576；最大單筆 tool part 3,647,003 字。

也就是宿主確實再嘗試壓縮，但單筆超大內容讓壓縮後仍超限。壓縮不是容量保證，讀取器必須有硬上限。

## 重跑方式

唯讀連線（`file:…?mode=ro`、`pragma query_only=on`），SQLite 查詢範例：

```sql
select count(*), sum(length(data)), max(length(data))
from session_message where session_id = :sid;

select count(*), sum(length(data))
from session_message where session_id = :sid and instr(data, :term) > 0;

select json_extract(data,'$.status'), json_extract(data,'$.reason'), count(*)
from session_message where type = 'compaction' group by 1,2;
```

Codex 檔案以 UTF-8 逐行讀取，累加行長與含關鍵字的行數。

## 限制

- 字元→token 為粗估，未用實際 tokenizer 重算。
- 只量 1 個 OpenCode 會話與 1 個 Codex 檔；未量其他會話、媒體、活躍會話快照。
- 未在本機重現宿主自動壓縮的觸發閾值；「再壓縮」為資料庫既存事件。
- 只確認讀取連線唯讀；未證明所有附屬檔及存取時間完全不變。
