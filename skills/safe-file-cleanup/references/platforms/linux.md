# Linux Trash

查核日期：2026-12-04。狀態：官方文件查核，未在各目標系統實測；適用版本與執行前重查規則見 [環境辨識](../environment.md)。

## Linux：使用桌面環境相容的 Trash

- 先確認已安裝且適用於目標檔案系統的回收工具，例如 `gio trash` 或遵循 freedesktop.org Trash 規格的工具；也可使用 GIO 的 `GFile.trash` API。檢查工具版本、使用方式及逐項結果；不支援回收時停止，不改用 `rm`。
- freedesktop.org 規格的使用者回收站是 `$XDG_DATA_HOME/Trash`，未設定時通常為 `~/.local/share/Trash`；其他磁碟可能使用掛載根目錄下的 `.Trash/<uid>` 或 `.Trash-<uid>`。這些是規格位置，不是可以任意搬入檔案的目的地：須由相容工具維護 `files`、`info` 與原始路徑等還原資料。
- 不因 Linux、SSH 或無桌面畫面就直接判定沒有回收功能，也不假設一定已安裝工具。以實際工具、使用者身分、權限與掛載支援為準，不使用 sudo 改成另一位使用者的回收站。無可用工具時保留檔案並依 [主文件](../../SKILL.md) 的無回收站規則處理。

## 適用性

- 查發行版、GIO／工具版本、後端與掛載權限，不以 Linux 核心版本推論 Trash 支援。
- `GFile.trash` 回報不支援或錯誤時停止；API 文件與 Trash 1.0 規格不是特定掛載點已支援的證據。
- 官方列明 GLib 2.66 起可由 `x-gvfs-notrash` 掛載選項停用回收，2.82 起可由 `x-gvfs-trash` 為特定系統掛載啟用；這些是需核對的環境條件，不授權代理修改掛載設定。

## 官方依據

- [GIO GFile.trash](https://docs.gtk.org/gio/method.File.trash.html)
- [freedesktop.org Trash 1.0](https://specifications.freedesktop.org/trash/1.0/)
