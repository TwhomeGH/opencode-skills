---
name: github-actions
description: >-
  設計、修改、審查或診斷 GitHub Actions 工作流程、事件觸發、執行環境、權限、快取與產物時使用。
  包含 Action runtime 棄用與 runner 相容性。一般 Git 操作、純本機測試及其他 CI 平台不觸發。
  Use for GitHub Actions workflows, runner compatibility and CI failure diagnosis.
---

# GitHub Actions 工作流程

## 確認問題所在

- 找到生效的工作流程、觸發事件、來源提交與目標環境。確認是雲端服務或自管版本、託管或自建 runner。先看既有專案命令、組織政策和共用流程，避免平行建立重複工作。
- 只看與問題相關的檔案與紀錄。若無法取得遠端結果，保留待查項，繼續本機檢查。不可將建立設定視為已觸發工作，或自行授權重跑、發布、部署及變更權限。
- 選擇或更新工具鏈時，查正式版與受支援分支，分開檢查 Action 自身 runtime、runner 預裝工具、專案設定及容器各階段。用工作日誌與最終產物核實差異，保留刻意設計的相容性矩陣。
- 版本、執行環境或棄用問題見 [追查實際執行來源](references/runtime.md)。失敗、重試及驗收見 [依階段排查](references/diagnostics.md)。單純修正專案測試時，先重現失敗的專案命令。

## 設計與審查

1. 從預期事件反推 `on`、篩選條件與工作層的 `if`。至少推演一個該執行和一個不該執行的情境。核對分支、標籤、來源及目標的差別，以及略過時對必要檢查的影響。
2. 依工作間真正的依賴設計 `needs`、輸入與輸出。矩陣只覆蓋有相容性需求的組合。考慮單項失敗、略過、併發上限、費用及取消舊工作是否會中斷發布。
3. 將來自外部的程式碼、事件文字及產物視為未受信任。依工作授予最小權限，隔離驗證與發布。不要在能取得秘密、寫入權限或敏感自建環境的工作中執行未受信任的提交。事件資料經環境變數傳入並依 shell 正確引用，不直接拼進腳本。不要輸出權杖或完整事件。
4. 核對外部 Action 維護者與來源。依組織政策選擇可追溯的參照，優先核驗來源倉庫的完整提交識別。共用流程只傳必要的輸入與秘密。使用身分聯邦時核對接收端信任條件，僅在需要的工作開放身分權限。
5. 快取只加速可重建資料，鍵值反映實際相容條件，未命中也要能完成。工作交付物另用產物機制，核對來源、路徑、矩陣命名、保存需求與消費端。不得把秘密放進快取或產物。

## 交付

說明改動影響哪些事件和工作、保留了哪些限制、執行過哪些驗證，以及尚未覆蓋的環境。若無法確認支援狀態，保留未知與查證入口，不憑記憶填入版本。涉及平台規則時查對應部署版本的 [工作流程語法](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)、[安全使用指南](https://docs.github.com/en/actions/reference/security/secure-use) 或 [快取規則](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching)。
