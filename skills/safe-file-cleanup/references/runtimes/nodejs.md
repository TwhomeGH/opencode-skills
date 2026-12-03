# Node.js 檔案操作

查核日期：2026-12-04。來源為 Node.js 線上 fs 文件（浮動版本）；狀態：文件確認，未跨版本實測。執行前依 [環境辨識](../environment.md) 取得實際 Node 版本，查相應版本的 History／參數，並讀目標平台文件。

| API | 決策所需差異 |
|---|---|
| `fs.rename`／`renameSync` | 可覆寫目的檔，不是排他搬移；不能套用 Python Windows rename 的假設 |
| `fs.copyFile`／`copyFileSync` | 預設覆寫；使用 `constants.COPYFILE_EXCL` 拒絕既有目的檔 |
| `fs.cp` | 另有 `force`、`errorOnExist` 選項；不可把 copyFile 的 mode 用法直接套上，需查實際版本 |
| `fs.open` 的 `wx` | 排他建立入口；網路檔案系統等限制須查目標環境 |
| `fs.unlink`、`fs.rm` | 直接刪除，不是回收操作 |

copyFile 不保證整個複製過程具原子性，文件也描述錯誤時可能嘗試移除目的檔；因此保留來源、拒絕既有目的檔並記錄失敗，不能把任意 API 包成「安全複製」就省略驗證。第三方 trash／ZIP 套件各有後端與版本，需另查其官方文件，不把 Node fs 文件當作套件保證。

## 官方依據

- [Node.js fs：copyFile、cp、rename、open 與 History](https://nodejs.org/api/fs.html)
