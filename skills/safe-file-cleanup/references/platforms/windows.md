# Windows 回收

查核日期：2026-12-04。狀態：官方文件查核，未在各目標系統實測；適用版本與執行前重查規則見 [環境辨識](../environment.md)。

## Windows：預設送進系統回收站

- 使用 Windows Shell 正式的回收站操作，例如 IFileOperation；Windows 8 以上可明確指定 FOFX_RECYCLEONDELETE。回收旗標不是所有磁碟與執行情境下的成功保證；須處理取消、錯誤及永久刪除警告，不使用自動答應所有提示的設定。
- 亦可使用 Microsoft.VisualBasic.FileIO.FileSystem 的 DeleteFile／DeleteDirectory，明確指定 RecycleOption.SendToRecycleBin，並使用 UICancelOption.ThrowException 辨識取消。這些 API 仍有官方文件，並未標示棄用；使用前確認目前 .NET 可載入相關方法，且在互動式 Windows 使用者環境執行。官方不支援在 Windows Service 等非互動程式使用這些回收與 UI 選項；不得將此方法當成跨平台回收介面。
- `$RECYCLE.BIN` 是系統管理的儲存位置。不要自行建立同名資料夾，也不要直接 Move-Item 到其中；那樣不保證有原始路徑與還原中繼資料。
- 不以 Remove-Item、del、rmdir、rm、Python unlink/rmtree 等永久刪除方式代替回收站。不得因回收失敗、權限不足或磁碟不支援而自動降級為永久刪除。
- 選擇能回報取消與失敗、且不會無提示永久刪除的回收操作。若 API 或環境無法保證此行為，改由使用者在檔案總管操作：選取已列明的目標，使用一般 Delete／移至回收站，避免 Shift+Delete；如系統提示永久刪除，先取消。
- 操作後確認原位置與回收操作結果；可行時核對回收站項目的原始位置。原路徑消失不等於已成功回收。只回報已驗證的結果，取消或部分完成時明確列出狀態。
- 既有清理授權足以進行可還原的回收，不需重複確認。只有使用者明確指定永久刪除並涵蓋確切目標時，才可按該例外處理；不得自行清空回收站。

## API 與版本界線

- `FOFX_RECYCLEONDELETE` 自 Windows 8 引入，不能以 IFileOperation 本身存在就推論此旗標可用。Windows／Server 版本與 build、互動桌面、磁碟及執行身分都須確認。
- `PerformOperations` 返回後，不論成功或失敗，都檢查 `GetAnyOperationsAborted`；成功 HRESULT 不代表使用者或系統未中止。另保存逐項結果，不能只看整批返回值。
- VisualBasic FileIO 的多載與互動限制見 [.NET](../runtimes/dotnet.md)，不在不同語言檔重複定義。

## 官方依據

- [SetOperationFlags](https://learn.microsoft.com/en-us/windows/win32/api/shobjidl_core/nf-shobjidl_core-ifileoperation-setoperationflags)
- [GetAnyOperationsAborted](https://learn.microsoft.com/en-us/windows/win32/api/shobjidl_core/nf-shobjidl_core-ifileoperation-getanyoperationsaborted)
- [FileSystem.DeleteFile](https://learn.microsoft.com/en-us/dotnet/api/microsoft.visualbasic.fileio.filesystem.deletefile)
