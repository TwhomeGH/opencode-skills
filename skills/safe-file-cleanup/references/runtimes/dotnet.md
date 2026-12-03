# .NET／C# 檔案操作

查核日期：2026-12-04。狀態：官方文件確認，未實測各 Framework／.NET 版本。Microsoft Learn 預設頁可能跳到新版本或預覽版本；依 [環境辨識](../environment.md) 選目標框架文件，不以 C# 語法版本推論多載存在。

| API | 決策所需差異 |
|---|---|
| `File.Move(source, destination)` | 與帶 `overwrite` 的多載分開看；跨卷行為不等於系統回收 |
| `File.Move(source, destination, overwrite)` | 明確具有覆寫選項，使用前核對目標框架是否提供；禁止自行改 true 解衝突 |
| `File.Delete`／`Directory.Delete` | 直接刪除，不是回收站 |
| `FileSystem.DeleteFile(path, UIOption, RecycleOption, UICancelOption)` | Windows 回收用途需明確指定 SendToRecycleBin 與 ThrowException；不能誤用僅 path 的多載 |

VisualBasic FileIO 可由 C# 或 PowerShell 呼叫；回收及 UI 選項不支援 Windows Service 等非互動程式。先確認組件、多載、平台與互動環境，再依 [Windows](../platforms/windows.md) 檢查結果。DeleteDirectory 需另外核對其完整簽章，不直接照搬 DeleteFile 參數。

新增複製實作時，查目標框架的 File.Copy／FileStream 排他建立選項；本頁不提供未驗證的通用包裝器。錯誤不得轉成直接刪除重試。

## 官方依據

- [File.Move：多載與跨卷說明](https://learn.microsoft.com/en-us/dotnet/api/system.io.file.move)
- [FileSystem.DeleteFile：回收、取消與非互動限制](https://learn.microsoft.com/en-us/dotnet/api/microsoft.visualbasic.fileio.filesystem.deletefile)
