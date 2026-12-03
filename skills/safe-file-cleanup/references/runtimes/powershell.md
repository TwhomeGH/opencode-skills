# PowerShell 檔案操作

查核日期：2026-12-04。文件基準：Move-Item 7.4、Compress-Archive 線上文件；狀態：文件確認，未做 5.1／7.x 各平台實測。先依 [環境辨識](../environment.md) 確認版本、模組與 provider。

- 檔案目標使用已核對的 FileSystem 路徑與 `-LiteralPath`；不要把 registry 等 provider 的行為套到檔案上。來源與目的地完整路徑須明確，目的地為目錄時可能變成移入其中。
- Move-Item 衝突不能靠加 `-Force` 解決；錯誤可能讓批次繼續，逐項變更使用可捕捉的錯誤並停止該批。Move-Item 不是送來源到回收站的介面。
- `Remove-Item` 是直接移除，不提供本技能所需的系統回收保證。呼叫 .NET 回收 API 時讀 [.NET](dotnet.md) 與目標平台文件。
- `-WhatIf` 只能預覽，不證明實際回收可用或目的地沒有競態衝突。`-ErrorAction Stop` 不代替外部程式退出碼檢查。
- Compress-Archive 文件明列會忽略隱藏檔／資料夾，非 Windows 上包含以點開頭名稱；也列有單檔大小限制。不能僅看命令成功就當完整備份；核對實際模組版本與來源清單，必要時換適合的封存工具。
- 不用 `-Force`／`-Update` 覆寫或混入既有備份；按 [備份驗證](../backup-verification.md) 建新副本並驗證內容。
- Windows PowerShell 5.1 的非 ASCII 腳本注意編碼；不得跨 shell 拼接刪除指令，也不以修改 profile 或同名 alias 掩蓋刪除行為。

## 官方依據

- [Move-Item（7.4）](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/move-item?view=powershell-7.4)
- [Compress-Archive 與限制](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.archive/compress-archive)
