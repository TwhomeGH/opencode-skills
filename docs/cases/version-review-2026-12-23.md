# 技能庫版本提示複核紀錄

本次依原始檔案與行號追溯 25 筆提醒。以下是當次觀測，不能當作未來的安裝要求。沒有修改檢查器的版本判定規則或加入豁免。

| 原始位置 | 筆數 | 判斷與處理 |
|---|---:|---|
| changelogkit-setup 的 Pages 模板 25、30、56、59、89 | 5 | 五個主要版本均有官方發行。改由套用時核對實際 ref 與 runner，避免模板日後默默沿用舊版。 |
| 同模板 32 | 1 | [PyPI 套件資料](https://pypi.org/pypi/changelogkit/json) 當時的發行版 0.20.0 要求 Python ≥3.10。原範例 3.12 符合這一項條件，無法據此要求所有環境使用同一版本。 |
| changelogkit-setup 的 windows.md 23、30、74 和 capabilities.md 9 | 4 | 特定直譯器範例改成沿用實際探測結果。 |
| changelogkit-setup 主文件 133 | 1 | 改成核對解析後的觸發鍵與結構，避免把 YAML 解析成功當成工作流程驗收。 |
| safe-file-cleanup 的 environment.md 9、runtimes/powershell.md 3、11、15 | 4 | 保留版本差異、文件基準和[指定版本的命令文件](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/move-item?view=powershell-7.4)。 |
| 同技能的 runtimes/python.md 3、20–23 | 5 | 保留歷史基準和對應的 [Python 標準庫文件](https://docs.python.org/3.11/library/)。沒有將該版本設為執行要求。 |
| 同技能的 platforms/linux.md 14、15、20 | 3 | 保留 [Trash 規格](https://specifications.freedesktop.org/trash/1.0/) 及 [GIO 掛載選項的版本界線](https://docs.gtk.org/gio/method.File.trash.html)。不能推定磁碟可回收。 |
| 同技能的 platforms/macos.md 13 | 1 | 保留 [Apple API](https://developer.apple.com/documentation/foundation/filemanager/trashitem%28at%3Aresultingitemurl%3A%29) 的引入版本，實際部署仍需確認。 |
| subagent-orchestration 的 backends/lmstudio.md 11 | 1 | 保留 [LM Studio 原生 REST API](https://lmstudio.ai/docs/developer/rest) 的引入版本，實際服務仍需探測。 |

## Pages 的執行環境

當次核對 [checkout](https://github.com/actions/checkout/blob/v7/action.yml)、[setup-python](https://github.com/actions/setup-python/blob/v7/action.yml)、[configure-pages](https://github.com/actions/configure-pages/blob/v6/action.yml) 與 [deploy-pages](https://github.com/actions/deploy-pages/blob/v5/action.yml) 的執行宣告均為 Node.js 24。[upload-pages-artifact](https://github.com/actions/upload-pages-artifact/blob/v5/action.yml) 使用 composite，其[固定提交的上傳步驟](https://github.com/actions/upload-artifact/blob/043fb46d1a93c77aae656e7c1c64a875d1fc6a0a/action.yml) 亦宣告 Node.js 24。主要版本標籤可移動，後續套用時重新核對。

剩餘 14 筆保留供複核。測試只在記憶體替換欄位與解析結構，沒有部署站台、測試真實回收或啟動模型。
