# macOS 垃圾桶

查核日期：2026-12-04。狀態：官方文件查核，未在各目標系統實測；適用版本與執行前重查規則見 [環境辨識](../environment.md)。

## macOS：使用系統垃圾桶

- 優先使用 Foundation 的 `FileManager.trashItem(at:resultingItemURL:)`，或引導使用者在 Finder 選擇「移到垃圾桶」。檢查 API 的錯誤及傳回的垃圾桶位置，不以 `removeItem` 或 `rm` 代替。
- 垃圾桶位置由系統依使用者與目標磁碟決定；需要查詢時使用 FileManager 的 `.trashDirectory` 與適用目標 URL，不硬編碼單一路徑。不要自行搬進 `~/.Trash` 就宣稱已完成系統回收，也不要假設外接磁碟與網路磁碟都支援。

## 版本與適用性

- 取得完整 macOS 版本及 build；`10.x` 不是足夠的相容性條件，不能把 macOS 15 的驗證結果套用到所有 10.x。
- 官方 `trashItem(at:resultingItemURL:)` availability 標示 macOS 10.8 起；仍須查實際 SDK 與部署目標，不能推論所有 10.x 都支援。核對沙箱權限、目標卷與錯誤，能編譯不等於目標環境已驗證。
- 保存回傳的 resultingItemURL，回收後名稱可能改變，不自行拼接垃圾桶目的檔名。
- 本頁未建立各 macOS 小版本的實機相容矩陣；遇到未確認版本，先核對 SDK／官方文件，無法確認就保留來源，不改用 `removeItem`。

## 官方依據

- [FileManager.trashItem](https://developer.apple.com/documentation/foundation/filemanager/trashitem%28at%3Aresultingitemurl%3A%29)
- [官方 Markdown 版本](https://developer.apple.com/documentation/foundation/filemanager/trashitem%28at%3Aresultingitemurl%3A%29.md)
