# 真實案例摘要

保存實際操作失誤的背景、證據、原因與防護改進，供維護技能及回顧決策使用。案例不是必須隨技能載入的執行指令；可重用規則應整理到對應技能。

原始會話留在本機 `_tmp/`，不納入版本控制。摘要需可獨立閱讀，不複製冗長推理、完整對話、私人路徑或無關素材內容；必要時保留來源檔名、雜湊及定位資訊，供持有原文者追查。

| 案例 | 問題 | 對應技能 |
|---|---|---|
| [CASE-001：批次匯入檔名映射錯誤造成覆寫](case-001-batch-import-overwrite.md) | 錯誤索引、多來源指向相同目的檔、直接搬移與驗證不足 | [safe-file-cleanup](../../skills/safe-file-cleanup/SKILL.md) |
| [CASE-002：驗證產物改放系統暫存](case-002-system-temp-artifacts.md) | 混淆產物保存與 Git 追蹤，造成追溯及清理邊界不清 | [project-artifact-management](../../skills/project-artifact-management/SKILL.md) |
| [CASE-003：跨專案搜尋超長單行](case-003-context-overflow.md) | 搜尋輸出超限與依賴快取誤寫 | [subagent-orchestration](../../skills/subagent-orchestration/SKILL.md)、[swift-test](../../skills/swift-test/SKILL.md) |

## 新增案例的記錄方式

- 每個案例獨立一份 Markdown，以穩定編號與可讀名稱命名。
- 記錄背景、操作鏈、影響、直接原因與缺少的防護，再連結修正規則。
- 分開標示可見程式碼／工具輸出、當時代理的說法、整理者的推論及尚未驗證事項。來源互相矛盾時明列，不把中途推測當成定論。
- 區分事故日期與整理日期；不知道事故日期就標未知，不用檔案時間代替。
- 不把修正方案寫成已完成復原或已通過實機測試。原文不在版本庫時，不建立指向它的必要相對連結。
