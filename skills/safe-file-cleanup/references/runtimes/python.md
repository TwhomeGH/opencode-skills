# Python 檔案操作

查核日期：2026-12-04。文件基準：Python 3.11；狀態：文件確認，未做跨平台檔案操作實測。其他版本先依 [環境辨識](../environment.md) 重查，並讀目標平台文件。

| API | 決策所需差異 |
|---|---|
| `os.rename` | Windows 遇既有目的項目會報錯；Unix 在文件列明條件下可替換，不能當跨平台禁止覆寫介面 |
| `os.replace` | 用於替換目的檔，不適用本技能預設的禁止覆寫整理 |
| `shutil.copyfile` | 既有目的檔會被替換；不能只因是 copy 就認為安全 |
| `shutil.move` | 跨檔案系統可變成複製後刪來源，不符合來源送回收站的要求 |
| `open(..., 'xb')` | 排他建立一般輸出檔的入口；仍需驗證父目錄／連結、完整內容及失敗產物 |
| `os.remove`、`unlink`、`shutil.rmtree` | 直接刪除，不能充當回收入口 |
| `zipfile.ZipFile(..., mode='x')` | 拒絕既有封存檔；不要用會截斷的 `w` 代替 |
| `ZipFile.testzip` | CRC／標頭檢查不能代替來源清單與解壓內容 SHA-256 比對 |

`copy2` 也不保證保留所有平台中繼資料。第三方回收套件需核對實際載入版本、後端與失敗行為；本頁不預設某套件已安裝或可用。不要在 exception／finally 直接 unlink 失敗產物。

## 官方依據

- [os（3.11）](https://docs.python.org/3.11/library/os.html#os.rename)
- [shutil（3.11）](https://docs.python.org/3.11/library/shutil.html)
- [open（3.11）](https://docs.python.org/3.11/library/functions.html#open)
- [zipfile（3.11）](https://docs.python.org/3.11/library/zipfile.html)
