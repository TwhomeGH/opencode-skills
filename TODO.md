# opencode-skills TODO

> 佇列標記（2026-12-30 起）：未完成項以 `〔owner: …；blocked_by: …〕` 開頭；使用中的 agent 只取下一個 `blocked_by: 無` 的項目，交接前先 commit。owner 為 Codex／OpenCode／供應端（OpenBuildNet）／使用者。研究命題與假設見 [docs/research-agenda.md](docs/research-agenda.md)。

## 工具與環境管理

- [x] 加入跨語言安裝方式判斷、Python CLI 隔離遷移及 ChangelogKit 入口驗收指引。
- [x] [工具環境驗收案例](docs/skill-acceptance.md#工具環境驗收案例) 已確認 CLI、專案匯入和舊服務入口分流。未指定管理器時漏查現況已補強，三次重測均提供查詢步驟。
- [x] `version-verification` 補上「寫入說明、腳本或設定時寫查法、用佔位符、不寫死當次版本」；驗收表新增對應案例。全域 AGENTS 的 operational state 例子已補。

## 接手與驗收

- [x] [資訊負荷、指令競爭與工作停滯](docs/context-load.md)：盤點兩端指引與 23 份技能，完成 60 筆合成推論及 11 條軌跡對照。
- [x] [研究命題](docs/research-agenda.md) 的 H1–H5 與 [H2 隔離對照離線規格](docs/cases/context-load-isolation/README.md)（`rules.json`、`score.py`＋10 項測試）；TODO 改為含 owner／blocked_by 的佇列。
- [x] H2 離線評分依題次核對正解，區分失敗與證據不足，補權限、技能讀取及必要驗收反例。
- [x] H0 OpenCode 原樣轉送後離線評分，單例五種工具格式均包含答案但未逐字符合。純文字模擬也重現退出逾時。
- [x] H0 兩端模擬讀檔在替代隔離條件下正常退出。三筆配對回放完成，兩組逐字相等均為 0/3。
- [x] H0 三筆合成字串完成四組交叉回放。12 筆包含答案，逐字相等 0 筆。
- [ ] 〔owner: Codex；blocked_by: 無〕H0 暫停單一小模型調參。建立版本化合成請求與低負荷評分基準，另驗兩端真實模型完整流程，原沙箱限制仍待確認。
- [ ] 〔owner: 供應端（OpenBuildNet）；blocked_by: 待供應端接手〕依[跨模型交接](docs/inference-handoff.md)核對 P0／P1 證據與節點能力。P2 驗收後再評估跨模型重播，本機研究可獨立進行。
- [ ] 〔owner: Codex（宿主執行）／OpenCode（離線規格）；blocked_by: 本機組待 H0〕依 [H2 隔離對照](docs/cases/context-load-isolation/README.md)在隔離宿主比較原版與按需引導（A/B/C/D1/D2/E），量測實際注入、格式遵循、交接漏項和停滯誤報。驗證前保持全域設定不變。

- [x] 補上跨專案成果歸屬、受影響端驗收及壓縮後按需回讀的判斷步驟。
- [x] [跨專案與回讀](docs/skill-acceptance.md#2026-12-29-跨專案與回讀) 三個獨立唯讀情境通過。實際跨端寫入與壓縮後恢復仍待觀察。
- [x] 整理[會話稽核與恢復工具規劃](docs/session-audit-plan.md)，已建立合成原型。
- [x] 排除 SessionLens 命名衝突，記錄首版範圍、部署方案與選用整合契約。
- [x] [現成方案初篩](docs/session-audit-plan.md#現成方案初篩) 已比對公開文件及讀取器。先試用既有工具，基本使用不增加 MCP 或常駐服務。
- [x] [tmc/cc Windows 合成驗證](docs/cases/tmc-cc-probe/README.md) 完成。原版編譯失敗，隔離替換後能讀兩種來源並產生單檔，仍有證據缺漏。
- [x] 補入會話定位、權限邊界、增量讀取及選用視窗操作規格。截圖與捲動需分別授權。
- [x] [同源讀取對照](docs/cases/tmc-cc-probe/README.md#同源直接讀取對照) 完成。直接讀取五組測試通過，重跑 tmc/cc 仍重現混合庫與改名限制。
- [x] 壓縮後缺口自覺驗收（3 個獨立臨時唯讀會話：無舊紀錄／有舊紀錄／摘要自足）通過。詳見 [技能行為驗收](docs/skill-acceptance.md#2026-12-30-壓縮後缺口自覺)。模擬摘要，非宿主實際壓縮。
- [x] [回讀量與再壓縮實測](docs/cases/session-readback/README.md) 完成：OpenCode 無上限關鍵字回讀達容量 5.6–7.9 倍；限幅約 225 tokens；實際 auto compaction 後 5 秒再壓縮失敗。
- [x] [第二版唯讀實驗](docs/cases/tmc-cc-probe/README.md#第二版受限回讀)：兩種合成來源已驗證大型記錄、每頁輸出預算、指定格式遮罩、撤權與證據續查。
- [x] [合成活躍會話驗收](docs/cases/tmc-cc-probe/README.md#活躍會話)：追加、原地改寫、會話切換、跨重查累計輸出與資源量測。
- [x] [Windows 單檔比較](docs/cases/tmc-cc-probe/README.md#單檔比較)：三個入口的大小、啟動至命中耗時和程序工作集。
- [x] [Go 受限回讀對照](docs/cases/tmc-cc-probe/README.md#go-受限回讀對照)：合成案例、活躍會話及大型資料的單檔成本。
- [x] [首版交付決策](docs/session-audit-plan.md#首版交付決策)：先在本庫驗證獨立單檔，暫緩另建倉庫。
- [x] [受控恢復演練](docs/session-audit-plan.md#受控恢復演練)：合成兩種來源，驗證提示組裝、修訂證據及額度不足時停止。未執行模型。
- [x] [OpenBuildNet 選用推論交接](docs/inference-handoff.md) 已整理需求端樣本、雙方責任及驗收條件，供應端尚未驗收。
- [x] [本機 CPU 首筆觀察](docs/session-audit-plan.md#本機-cpu-首筆觀察)：單筆 C 組成功送達，模型誤採助手建議，已停止程序。
- [x] [角色與證據對照](docs/session-audit-plan.md#角色與證據對照)：四組各一筆，分列判讀、截斷及引用缺漏，補測前景訊息回應。
- [x] [正解與位置輪換](docs/session-audit-plan.md#正解與位置輪換)：三種正解、兩種順序、四種提示共 24 筆，無截斷。
- [x] [只選事件編號](docs/session-audit-plan.md#只選事件編號) 12 筆，攔下錯誤角色，另驗證無模型基準。
- [x] [語意反例與拒答](docs/session-audit-plan.md#語意反例與拒答)：八題兩組，四次應拒答皆誤選。
- [x] [命中後的受限查證](docs/session-audit-plan.md#命中後的受限查證)：兩種合成來源、缺口訊號、單次請求、證據不足停止與可信標註測試。
- [x] [自主查證第二輪](docs/session-audit-plan.md#自主查證第二輪)：六種選項順序動作命中 3–6/9、查閱 0–1/3；宿主缺口訊號 1/9 未改善；撤回後回溯（`before`／`prior`、`restore`）測試通過。
- [x] [自主查證第一輪](docs/session-audit-plan.md#自主查證第一輪)：九題漏查 3/3，誤查 0/6，未觸發模型主動回讀。
- [ ] 〔owner: 供應端（OpenBuildNet）／OpenCode；blocked_by: 供應端授權與資源驗收〕依 [inference-handoff.md](docs/inference-handoff.md) 的 P0／P1 回交後驗收節點推論（H4／H5）。
- [ ] 〔owner: OpenCode；blocked_by: 無〕驗收指定會話限制修訂的查找流程，涵蓋可信宿主授權、跨程序預算、長文字遮罩與離線單檔。視窗操作維持預設關閉。

- [x] 補上選型與升級前的版本比較規則，涵蓋 CI、容器與歷史版本邊界。
- [x] [版本選擇案例](docs/skill-acceptance.md#版本選擇驗收案例) 已確認離線比較、指定分支及正式映像檢查。
- [ ] 〔owner: OpenCode；blocked_by: 可連網環境〕在可連網的實際升級任務驗證是否主動核對官方發布、維護期限及來源日期。

- [x] 補登遺漏變更，建立 `project-continuity`、技能索引與本庫接手演練。
- [x] 完成兩輪[中斷恢復演練](docs/skill-acceptance.md)。指定技能與不點名兩種情況都辨識出歷史與工作樹的差異，保留未驗收項目。
- [ ] 〔owner: OpenCode／Codex；blocked_by: 需新會話〕下一步在獨立會話只給「接續上次的技能維護，先核對進度」，確認平台自動載入與唯讀接手結果。工作區直接讀檔與平台自動載入分開記錄。
- [ ] 〔owner: OpenCode；blocked_by: 需新會話〕依 [技能行為驗收](docs/skill-acceptance.md) 在新會話分開記錄技能可見、實際載入與行為結果。靜態檢查和清單查詢不能代替這項驗收。
- [ ] 〔owner: 使用者／OpenCode；blocked_by: 使用者授權的部署測試專案〕在有部署授權的測試專案驗證 Pages 工作流程與實際產物。目前只測過模板結構與腳本語法。

## 後續規劃

- [x] 以靜態文件站驗證 `technology-selection` 能查近期發布及語言支援。獨立拼字修正未選用此技能。案例未做實際效能測試。
- [ ] 〔owner: OpenCode；blocked_by: 需新會話〕在新會話以未點名的選型與 CI 案例檢查自動選用，另以一般 Git 查詢確認不誤觸發 CI 技能。
- [x] 確認遊戲引擎整合與歷史建置重現分開處理，舊引擎專案依風險搭配使用。
- [x] 補上兩組 Codex 技能連結，重新盤點 22 組，無缺失、衝突或失效。
- [x] 完成[引擎與歷史工具鏈獨立會話驗收](docs/skill-acceptance.md#引擎與歷史環境的邊界)。完整庫 10 例符合預期，另重測兩個正例。
- [ ] 〔owner: OpenCode；blocked_by: 等實際案例〕遇到實際引擎或舊工具鏈維護案例時，另記錄場景載入、目標平台或原環境重建結果。

## Skills

- [x] 建立 `game-engine-development` 與 `legacy-toolchain-maintenance`、五份按需參考文件及[行為案例](docs/skill-acceptance.md)。兩組格式及技能庫結構檢查通過，實際引擎與舊工具鏈未執行。

- [x] 建立 `github-actions` 與按需參考文件，完成共用流程、執行引擎與缺失產物的離線診斷演練。

- [x] 建立 `technology-selection`、索引及行為案例。指定載入的離線報表案例已驗證能依新證據調整建議。

- [x] 強化檔案清理與工作樹回收規則，建立專案產物管理及[事故案例](docs/cases/README.md)。
- [x] 建立子代理分工與交接指引，擴充 Apple 來源核對、平台影響及驗收流程。
- [x] 改善程式與測試註釋，建立程式碼驗證、版本查證及進度說明技能。
- [x] 調整翻譯、HTML、KMP、Windows 與寫入故障的適用範圍，拆分 changelogkit 接入說明。
- [x] 建立技能品質檢查、模板回歸測試與 Codex 連結盤點。詳見 [README](README.md) 和 [安裝說明](docs/INSTALL.md)。

- [x] `repo-development-tutorial`：repo 開發教程的結構、驗證與 drift 稽核
- [x] 用既有 repo 教學實際跑一次 `repo-development-tutorial` 稽核（SRS：移除 11 處本機絕對路徑）
- [ ] 〔owner: OpenCode；blocked_by: 無〕評估 `tutorial` 指令／連結／狀態表稽核腳本；先確認是否值得，不先寫死格式
- [ ] 〔owner: 使用者／OpenCode；blocked_by: 使用者決定〕評估是否把 repo 教學的 path／baseline／status 接入既有記憶工具（可選；skill 本身不依賴它）

## Maintenance

以下為每次維護時重做的檢查，不作為一次性待辦。

- 新增技能時同步 README、行為驗收表及必要的安裝說明。執行技能品質、回歸與路徑檢查，依結果決定是否修改檢查工具。
- 若預設 Python 缺少 PyYAML，依 [README 驗收指令](README.md#技能驗收) 使用 uv 或已有依賴的環境。工具未啟動時保留未驗證狀態。
- 核對適用條件、文件及範例，避免依賴特定專案或本機路徑。
- 提交前比對實際差異、此清單與 [變更歷史](docs/ChangeHistory.md)。有新成果、阻礙或待驗證項目時更新相應位置。
