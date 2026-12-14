# CASE-003：ReplyKit 的 OpenCode 上下文稽核

2026-12-14 唯讀查詢本機 SQLite，按 session.directory 指向 ReplyKit 篩選，事件時間使用台北時間。舊版 session 有 225 筆，V2 session_v2 有 226 筆（80 主、146 子），歷史重疊，不相加。未保存會話原文。以下為歷史觀測，不能推定當前模型設定。

## 可重現的失敗條件

1. 舊版 message 中同一會話兩次要求保留 8,944 tokens，模型容量 4,096。尚無工具讀取。先檢查初始提示與實際載入容量，避免原樣重試。
2. V2 session_part 在 12 月 13 日 02:53:05 記錄跨到 另一個服務專案 搜尋 DTS／PTS 的 bash。命令限制前 120 行，工具標註截斷且只展示 1 行結果，dash.all.min.js.map 單行仍有 3,521,223 字元。session_message 於 02:53:10 自動壓縮完成，02:53:15 再壓縮失敗（Nothing to compact yet），同秒 provider 回報 400。訊息 1,495,745 加輸出預留 256,000，共 1,751,745 tokens，容量 1,048,576。訊息本身已超限。單行是最直接的風險證據，無逐項 token 歸因。
3. 12 月 12 日 20:17–20:21 另有四次 read 的 state.content JSON 各超過 20 萬字元。不能據此斷言全部進入失敗請求。

## 技能與委派

舊版 part 有 116 次完成的 task、6 次失敗，另有 6 次 edit 和 1 次 write 對 HaishinKit 快取回報完成。不能推定修改仍存在。V2 系統訊息於 12 月 10、11 日列出或更新 subagent-orchestration。自 12 月 10 日 08:00 起，session_part 的 1,074 筆 tool 中沒有直接 task 或 skill 呼叫。技能被列出無法證明已載入正文，歷史派工也不能證明事故當時開放派工。無法從紀錄判定未派工原因。

## 兩組技能的驗收案例

對應規則見 [探索範圍與輸出限制](../../skills/subagent-orchestration/references/exploration-budget.md) 和 [來源與平台判斷](../../skills/swift-test/references/apple-scope.md)。下列為預期行為，尚未驗證新會話會自行載入技能。

| 情境 | 預期行為 |
|---|---|
| 搜尋含超長單行的生成檔 | 先列檔名、限定來源目錄及副檔名，預設排除 *.map、壓縮產物與快取。內容搜尋用 rg -M 240，另限總字元。用合成長行測試，確認工具回傳也受限。 |
| 從 App 追到底層及伺服器 | 先保存問題、證據、未知與下一步。授權及工具允許時獨立派工，只收證據位置與短結論。無法派工時逐段查，每段同樣限量。 |
| ReplyKit 只找到快取 | 比對依賴宣告、remote、解析版本及本機 HEAD。來源不明先問。快取預設排除，必要時唯讀比對。 |
| iOS 修正進入共用 Mixer | 分別追 ReplayKit、ScreenCaptureKit 呼叫端，確認格式、時間戳與生命週期。分列 iOS、macOS 的靜態、建置、實機證據。 |
| 壓縮後仍超限 | 停止重送相同請求。排除大輸出，以精簡交接恢復。初始提示已超限時另查模型容量。 |
