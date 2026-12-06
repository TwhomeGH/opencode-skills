---
name: file-fix
description: >-
  只在原生 edit／write 工具真的無法寫入檔案，或使用者要求手動替換內容時使用。
  先診斷路徑、權限、檔案鎖定與編碼；路徑不存在、shell 語法錯誤、測試失敗不要用本技能。
  不用來建立臨時的 shell／Python 腳本，只為了繞過檔案修改問題。
---

# File Fix 技能

## 何時使用

- 原生 edit／write 工具失敗，且錯誤與寫入有關：
  - permission denied、`EACCES`、`EPERM`
  - read-only file／filesystem
  - 檔案被其他程序鎖定
  - 編碼、BOM、CRLF 造成內容損壞或工具拒絕寫入
  - 工具無法套用 patch，但檔案內容本身可讀
- 使用者明確要求「給我手動替換的段落」。

## 不適用

- `ENOENT`、路徑拼錯、工作目錄錯誤：先修正路徑。
- shell 語法錯誤、命令 timeout、測試失敗：不是檔案寫入問題。
- 只是讀取或 review `.swift`、`.py` 等原始碼。
- 為了改一個檔案而新建臨時 shell／Python 腳本。

## 流程

1. 停止重複嘗試寫入，先蒐集證據：
   - 完整錯誤訊息
   - 目標路徑與目前工作目錄
   - 檔案是否存在、大小、是否唯讀
   - 是否有程序持有該檔案
2. 先重試原生 edit／write；必要時改用較小的 patch 範圍。
3. 若仍需手動替換，提供最小差異：
   - 精確的 before block，附 3–10 行上下文
   - 精確的 after block
   - 保留縮排、行尾與原檔編碼
   - 除非檔案很小，不要貼整份檔案
4. Windows 編碼檢查：
   - 以 UTF-8 為預設
   - 不要用 ANSI／cp950 寫入含中文的檔案
   - 只有消費端明確要求時才加 BOM
   - 出現亂碼時先確認 encoding、BOM、CRLF，不要先改內容
5. 大範圍修改前先備份或建立 checkpoint；不要直接刪除原檔。
6. 使用者套用後要驗證：
   - diff 是否只包含預期變更
   - 語法／parser 檢查
   - 相關 build 或測試

## 輸出格式

```text
檔案：<path>
原生工具失敗原因：<error>

替換前：
<exact before block>

替換後：
<exact after block>

變更說明：
<why this is the minimal fix>

驗證：
<command>
```

## 邊界

- 不要寫死使用者目錄；用 `<repo-root>` 或目前工作目錄表示。
- 不要要求使用者貼上 token、密碼或完整私密檔案。
- 沒有驗證前不要聲稱修復完成。
- 刪除、搬移或清理檔案時，遵循安全清理流程；本技能只處理內容替換。
