---
name: repo-development-tutorial
description: >-
  在任一 repo 建立、更新或稽核「開發教程／onboarding 教學」時使用。教程內容留在
  該 repo 的 docs 目錄，這個技能負責結構、練習設計、指令驗證、baseline、狀態表與
  drift 稽核。適合 Docs/development/tutorial、developer guide、learn-by-doing
  教材與新進成員手冊。Triggers: 開發教程, 開發教學, tutorial, onboarding,
  developer guide, 新進教學, learn by doing, 建置教學, 教學稽核.
---

# Repo 開發教程

## 適用範圍

這個技能處理 **repo 專屬的開發教程**：讓讀者從建置、啟動到完成第一個可驗證改動。

它不負責：

- API reference、完整架構文件或變更歷史。
- 特定 repo 的建置指令本身；那些指令必須留在該 repo。
- 把教程全文寫進跨專案知識庫或 skill 本身。

核心原則：

```text
教程內容跟 code 一起版控；
教程撰寫流程才是可重用的 skill。
```

## 第一步：先找既有慣例

在目標 repo 根目錄確認：

```text
git rev-parse --show-toplevel
```

然後找既有文件，不要先發明新目錄：

```text
Docs/development/tutorial/
docs/development/tutorial/
docs/tutorial/
CONTRIBUTING.md
README.md
docs/README.md
```

若已有教程：

- 沿用既有目錄、檔名、語言與格式。
- 只補缺口，不要為了套模板而重寫已完成內容。
- 先讀入口 README 與最近一課，確認目前 baseline 與狀態。

若沒有：

- 預設建立在 `Docs/development/tutorial/`；若 repo 的 docs 目錄已用 `docs/`，跟隨既有大小寫。
- 先在 README 建立索引，再新增第一課。

## 第二步：確認教程不是 API reference

教程要能回答：

```text
我改了哪個檔案
為什麼改這裡
怎麼驗證
下一個功能會重用哪個部分
```

API reference 要能回答：

```text
這個型別／參數／回傳值是什麼
```

不要把 API reference 複製進教程。教程只保留完成練習所需的最小片段，其餘用連結指向既有文件。

## 第三步：建立入口 README

入口 README 至少包含：

1. 一句話說明這系列是「照著做」的練習，不是參考手冊。
2. 題目表：題目、類型、狀態。
3. 練習模式：建議使用個人分支或 `git worktree`，不要直接改部署分支。
4. baseline：建立教程時的 commit，以及如何查目前 HEAD。
5. 學習順序：先建置，再啟動，再做小改動，最後才進大型功能。
6. 指令速查表。
7. 完成標準：可勾選、可驗證的項目。
8. 清理方式：練習用暫存檔與 worktree 如何安全收尾。

題目表狀態只用可維護的值：

```text
完成
規劃中
過期
```

不要用模糊的「大致完成」或沒有日期的百分比。

## 第四步：每一課的固定結構

每課都應包含：

```text
# 課名

## 目標
完成後能回答什麼、能做什麼。

## 前置條件
工具、版本、branch、資料、權限。

## 起點
baseline commit 或目前 HEAD 的檢查方式。

## 會改到的檔案
用 repo-relative 路徑，不要寫本機絕對路徑。

## 步驟
每一步都要有指令與預期結果。

## 驗證
至少一個可執行的檢查，而不是「看起來正常」。

## 清理
暫存檔、測試資料、worktree、服務程序。

## 下一步
連結到下一課，不重複整份內容。
```

若某一課沒有程式改動，仍然要有「驗證」與「清理」。

## 第五步：指令必須可執行

寫進教程的每個指令都要符合：

- 在目前 repo 可以執行，不是舊版本殘留。
- 路徑是 repo-relative，或使用讀者自己設定的變數／`<repo-root>`。
- 沒有寫死任何使用者名稱、磁碟機或家目錄形式的本機絕對路徑。
- 旗標與子命令已用來源確認：優先用 `--help`、官方文件或實際執行。
- 有預期輸出或失敗時的判讀方式。
- 破壞性操作（刪除、force、clean、reset）必須有警告與安全替代方案。

不要為了讓教程看起來完整而發明指令。無法確認時，標記為「待驗證」並保留實際查證來源。

## 第六步：練習環境與 worktree

需要改 code 的練習預設使用：

```text
個人分支，或
git worktree
```

不要要求讀者直接在已部署分支上練習。

教程應說明：

- 如何建立 worktree／分支。
- baseline 是哪個 commit。
- 練習只改 worktree。
- 完成後如何安全清理；不要把 `git worktree remove --force` 當成預設。
- 清理前先檢查 `status` 與未合併 commit。

若環境或專案另有 worktree 安全規範，以該規範為權威；本技能不依賴其他技能存在。

## 第七步：更新與 drift 稽核

程式碼變更後，教程可能安靜地過期。每次修改相關功能時，至少檢查：

- 建置指令是否仍存在。
- 啟動方式與 port／URL 是否仍正確。
- 檔案路徑與類別／函式名稱是否仍存在。
- baseline commit 與狀態表是否誠實。
- 截圖、範例輸出與版本是否過期。
- API reference 連結是否仍有效。

稽核結果分三類：

| 結果 | 處理 |
| --- | --- |
| 可直接修正 | 當次修正並驗證 |
| 需要功能決策 | 標記 `過期`，連到 issue／TODO，不假裝完成 |
| 與目前 code 無關 | 移到歷史或移除，不要留著誤導 |

不要只改文字讓它「看起來合理」；能用指令驗證的就要驗證。

## 第八步：與其他文件的邊界

| 內容 | 去哪裡 |
| --- | --- |
| 教程全文、建置指令、repo 路徑 | 該 repo 的 tutorial 目錄 |
| 通用教程格式、稽核流程 | 本 skill |
| 專案決策、baseline、狀態事實 | repo 的入口 README；若專案已有記憶工具，只放薄事實 |
| 跨專案且穩定的文件慣例 | 本 skill 或共用文件；不要與 skill 重複 |
| API 細節 | 既有 API reference |

本 skill **不要求任何特定記憶工具存在**。若 host 或專案已有記憶工具（例如既有的 MCP 記憶服務），只適合存薄事實：

```text
project:<name>  docs.tutorial / path = Docs/development/tutorial
project:<name>  docs.tutorial / baseline = <commit>
project:<name>  docs.tutorial / status = learn1-done
```

沒有這類工具時，path／baseline／status 直接留在 repo 的入口 README 或 status 表。不要把整份教程貼進跨專案記憶，也不要把特定 repo 的指令寫進 skill。

## 驗證清單

- [ ] 入口 README 有題目表與狀態
- [ ] 每課有目標、前置條件、步驟、驗證、清理、下一步
- [ ] 所有指令可在目前 repo 執行
- [ ] 沒有本機絕對路徑
- [ ] 沒有把 API reference 複製進來
- [ ] baseline commit 與目前 HEAD 的關係已說明
- [ ] 破壞性操作有警告與安全替代
- [ ] 狀態表沒有假完成
- [ ] 教程使用的路徑與檔名仍存在
- [ ] 練習環境與清理流程完整

## 常見錯誤

| 錯誤 | 修正 |
| --- | --- |
| 把教程寫成 API 手冊 | 只保留完成練習所需內容，其餘連結 |
| 指令是舊版或憑記憶寫的 | 用 `--help`／實際執行／官方文件確認 |
| 寫死本機磁碟路徑 | 改成 repo-relative 或讀者設定的變數 |
| 直接叫讀者改部署分支 | 改用個人分支或 worktree |
| 只寫「應該會成功」 | 補可執行驗證與預期輸出 |
| code 改了但教程沒改 | 把 drift 稽核列入功能變更流程 |
| 把所有知識塞進跨專案記憶 | 教程留 repo；記憶工具只存 path／baseline／status |

## 參考模板

可依 repo 語言與文件風格調整：

- `references/lesson-template.md`
- `references/audit-checklist.md`
