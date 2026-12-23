---
name: windows-script-pitfalls
description: >-
  Use when writing or debugging PowerShell (.ps1), batch (.bat/.cmd), or VBScript (.vbs) on Windows,
  or when garbled text / mojibake / non-ASCII paths / codepage / BOM / CRLF issues break scripts or tools.
  Windows 腳本編碼、亂碼、代碼頁、執行原則、引號轉義與 Python 啟動問題。
  單純出現 UTF-8 或非 ASCII 文字不觸發。
---

# Windows 腳本與編碼地雷

在 Windows 寫／除錯腳本，或遇到「中文變亂碼、非 ASCII 路徑讓工具掛掉」時適用。先區分檔案位元組、讀取端、程序間管線和主控台顯示。

## 編碼與路徑

- 核對既有格式、BOM、換行、實際執行器及讀寫端需求。保留相容的既有編碼。新文字檔可優先考慮 UTF-8，是否含 BOM 依讀取端決定。若舊版 Windows PowerShell 會以本機代碼頁解析無 BOM 的非 ASCII 原始碼，可使用相容的 UTF-8 BOM。
- 顯示亂碼先以小樣本核對原始位元組和解碼結果，勿將已錯誤解碼的內容寫回。測試含空格與非 ASCII 的路徑，保留原名。
- PowerShell 先看 `$PSVersionTable` 與命令支援的編碼參數。分別檢查重新導向、檔案 cmdlet、外部命令和主控台，勿把主控台代碼頁當作檔案編碼。寫入後用實際消費端讀回核對。

### 執行原則

- 遇到拒絕執行時先區分路徑、權限、來源標記、簽章與群組原則，適用時用 `Get-ExecutionPolicy -List` 唯讀檢查。
- 不為排錯自動解除封鎖、繞過或放寬執行原則。遵守管理限制，先確認腳本來源與授權。

### 引號與轉義

- 單引號 `'...'` 不展開變數；雙引號 `"..."` 會展開（`$var`、`$(...)`）。
- 反引號 `` ` `` 是轉義字元（`` `n ``、`` `t ``、`` `" ``）。路徑含空白務必加引號。

## cmd / batch

- 分別核對批次檔的起始位元組、執行時代碼頁、外部程式與重新導向結果。第一行無法辨識時檢查 BOM。先用相同執行器和樣本確認原因，保留既有語言與工具鏈。

## VBScript（legacy）

- 由 WSH（`cscript`／`wscript`）執行，編碼行為依系統 ANSI 代碼頁，非 ASCII 字面量易亂碼。
- 具體讀檔編碼以**實測**為準；新專案不建議用 VBScript，改用 PowerShell。

## 跨工具：locale 與讀檔編碼

- 核對實際直譯器、locale、UTF-8 模式和套件安裝方式。若啟動在 .pth 解碼失敗，先定位檔案、內容來源與讀取方式，避免直接重裝或改全域設定。
- Python 文字輸入輸出依資料格式指定 encoding。未知編碼時保留原始位元組，不以忽略錯誤代替診斷。

## 完成前核對

- [ ] 原始碼及輸出能由實際目標環境正確讀回？
- [ ] 已檢查既有檔案的編碼、換行與必要的 BOM？
- [ ] 非 ASCII 路徑是否會踩到工具／函式庫的地雷？
- [ ] 需要時有設定 `chcp`／`PYTHONUTF8`／`-Encoding`？

## 官方參考

- PowerShell 編碼：[about_Character_Encoding](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_character_encoding)
- PowerShell 執行原則：[about_Execution_Policies](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies)
- cmd 代碼頁：[chcp](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/chcp)
- Python UTF-8 模式：[PEP 540](https://peps.python.org/pep-0540/)、[`PYTHONUTF8` / `-X utf8`](https://docs.python.org/3/using/cmdline.html#envvar-PYTHONUTF8)
