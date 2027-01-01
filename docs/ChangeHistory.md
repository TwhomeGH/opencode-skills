# ChangeHistory

## 2027.01.01 17:49 H0 研究收尾與跨模型交接提案

- [研究規劃](research-agenda.md) 補上低負荷基準，暫停單一小模型調參。[選用推論交接](inference-handoff.md) 列出供應端可接手的能力核對、重播條件與回交證據。尚未派送。

---

## 2027.01.01 17:23 H0 工具格式與指令交叉回放

- [隔離對照](cases/context-load-isolation/README.md) 補記四組配對結果及跨輪輸入長度與回答差異。TODO 加入重播一致性檢查。

---

## 2027.01.01 17:12 H0 宿主隔離與指令配對

- [隔離對照](cases/context-load-isolation/README.md) 記錄兩端模擬讀檔的可行條件，以及三筆 CPU 回放由附加說明轉為保留行號的現象。同步 TODO。

---

## 2027.01.01 17:04 H0 工具輸出格式對照

- [隔離對照](cases/context-load-isolation/README.md) 補記五種格式的單例結果，區分字串命中與逐字相等。OpenCode 純文字模擬也重現退出逾時，已同步 TODO。

---

## 2026.12.31 08:25 H0 CPU 讀檔複測

- [隔離對照](cases/context-load-isolation/README.md) 補記 OpenCode 工具讀取成功、逐字回答失敗及退出逾時，另列 Codex 沙箱初始化線索。同步 TODO。

---

## 2026.12.31 01:34 H0 本機相容性初測

- 在 [隔離對照](cases/context-load-isolation/README.md) 分列兩個宿主的模擬讀檔與 CPU 模型首輪回放，TODO 保留端到端驗收。未變更全域設定或技能。

---

## 2026.12.31 01:04 H2 離線評分修正

**類型**: 研究驗收 · **檔案**: `docs/cases/context-load-isolation/`、`docs/research-agenda.md`、`TODO.md`

- 格式題逐次核對正解，另列忽略大小寫的結果。權限、技能與驗收題要求觀測或獨立複核證據，區分失敗與未知。拒絕重複題次。
- 13 項單元測試通過，五筆合成紀錄經 CLI 驗證為兩筆通過、兩筆失敗、一筆未知。尚未執行真實宿主對照。

---

## 2026.12.30 03:45 自主查證第二輪：選項順序、宿主缺口訊號與撤回回溯

**類型**: 受控實驗 · **檔案**: `docs/cases/tmc-cc-probe/`、`docs/session-audit-plan.md`、`TODO.md`

- 六種選項順序各 9 題：動作命中 3–6/9、應查三題 lookup 0–1/3，順序影響命中但未改善漏查（`order64.jsonl`）。
- 宿主缺口訊號 9 題：動作命中 1/9、答案 1/9，低於無訊號基線 4/9（`gap64.jsonl`）。
- `evidence_window`：`inspect(before=N)` 回傳命中前記錄與 `prior` 旗標；`decision` 新增 `restore`；撤回後回溯測試通過。
- 新增 policy 排列、order／gap 重播測試；tmc-cc-probe 相關測試共 21 項通過。

---

## 2026.12.30 03:36 新增研究命題（H1–H5）、H2 隔離對照離線規格與 TODO 佇列標記

**類型**: 研究規劃 · **檔案**: `docs/research-agenda.md`、`docs/cases/context-load-isolation/`、`TODO.md`

- 新增研究命題與 H1–H5（含現況證據與下一步）、討論問題、交接備註、A/B/C/D 實驗卡。
- 新增 H2 離線規格：組別 A/B/C/D1/D2/E、任務集、指標、記錄格式、隔離與停止條件；`rules.json`、`score.py`、10 項測試通過。
- `TODO.md` 未完成項改標 `〔owner；blocked_by〕`，新增佇列規則。

---

## 2026.12.30 02:59 資訊負荷與停滯對照

**類型**: 研究與合成驗收 · **檔案**: `docs/context-load.md`、`docs/cases/context-load/`、`docs/session-audit-plan.md`、`TODO.md`

- 記錄兩批共 60 筆本機合成推論與 11 條停滯軌跡，提供離線統計與指引盤點。分開常駐規則、技能庫存和實際載入，未改動全域指令或技能。

---

## 2026.12.30 02:48 自主查證第一輪

**類型**: 受控實驗 · **檔案**: `docs/cases/tmc-cc-probe/`、`docs/session-audit-plan.md`、`TODO.md`

- 新增九題合成查證決策、原始結果與離線重播，分列漏查、誤查及未查證卻碰巧答對的案例。程序峰值缺失。

---

## 2026.12.30 02:43 命中後受限查證與證據狀態

**類型**: 離線驗收 · **檔案**: `docs/cases/tmc-cc-probe/evidence_window.py`、`test_window.py`、需求規劃與 TODO

- 在 Python 合成原型驗證另行授權的後續回讀與拒絕處理。將範圍完整性、外部標註與模型判讀分開。

---

## 2026.12.30 02:39 語意反例與拒答驗收

**類型**: 受控實驗 · **檔案**: `docs/cases/tmc-cc-probe/`、`docs/session-audit-plan.md`、`TODO.md`

- 新增八個合成案例、16 筆回覆與離線測試。分開記錄字面搜尋漏掉撤銷與模型已看見撤銷仍誤選的情況。

---

## 2026.12.30 02:36 事件編號選擇與證據回填

**類型**: 受控實驗 · **檔案**: `docs/cases/tmc-cc-probe/`、`docs/session-audit-plan.md`、`TODO.md`

- 對照全部候選、僅使用者和無模型基準。保存 12 筆合成結果，測試拒絕錯誤角色、失效要求及無效編號。

---

## 2026.12.30 02:32 輪換修訂位置與正解

**類型**: 受控實驗 · **檔案**: `docs/cases/tmc-cc-probe/rehearsal.py`、`rotation64.jsonl`、`docs/session-audit-plan.md`、`TODO.md`

- 對照四種提示，分列格式命中及正確事件引用，保留 24 筆合成回覆和量測限制。

---

## 2026.12.30 02:27 本機角色與引用對照

**類型**: 受控實驗 · **檔案**: `docs/cases/tmc-cc-probe/rehearsal.py`、`docs/session-audit-plan.md`、`TODO.md`

- 增加四組提示產生與離線核對。記錄 CPU 判讀結果、截斷、引用缺漏及前景視窗取樣限制。

---

## 2026.12.30 02:22 本機 CPU 單筆恢復實驗

**類型**: 受控實驗 · **檔案**: `docs/session-audit-plan.md`、`TODO.md`

- 記錄合成 C 組單次推論的耗時、資源及判讀錯誤。未追加推論、派送節點任務或驗證主動查證。

---

## 2026.12.30 02:18 選用節點推論的跨專案交接

**類型**: 需求與驗收 · **檔案**: `docs/inference-handoff.md`、`docs/session-audit-plan.md`、`TODO.md`

- 分開本機證據、選用轉接器與供應端職責，提供離線樣本、資源准入、拒絕與中斷驗收。未變更供應端契約或部署服務。

---

## 2026.12.30 02:14 受控恢復演練與節點分工

**類型**: 合成驗收與規劃 · **檔案**: `docs/cases/tmc-cc-probe/rehearsal.py`、`docs/session-audit-plan.md`、`TODO.md`

- 核對兩種來源的完整歷史、遺漏摘要與預先回讀三組輸入，額度不足時不採用局部答案。未呼叫模型或提交節點工作。
- 記錄顯存餘量、前景影響與可選節點准入條件，分開需求端評分和供應端資源管理。

---

## 2026.12.30 02:06 回讀審查與獨立工具交付範圍

**類型**: 修正與規劃 · **檔案**: `docs/cases/tmc-cc-probe/bounded/`、實驗報告、`docs/session-audit-plan.md`、`TODO.md`

- 修正 Go 將 JSONL 的 ID 當成 id 而誤認會話的問題，新增回歸測試並重跑跨語言對照。
- 首版聚焦使用者指定會話的限制修訂，列出可信宿主、來源讀取器及回讀交付的責任與發行條件。

---

## 2026.12.30 02:00 Go 受限回讀與跨語言對照

**類型**: 技術驗證 · **檔案**: `docs/cases/tmc-cc-probe/bounded/`、`docs/cases/tmc-cc-probe/compare_bounded.py`、實驗報告與 TODO

- 移植文字篩選、遮罩、票證、撤權、來源檢查及共享輸出預算，限定可信合成測試。使用 UTF-8 局部擷取降低大筆文字的工作集峰值。
- 以 Python 作對照，分開量測小型、活躍、大型純文字與含密碼欄位的合成資料。尚未建立獨立產品或公開命令介面。

---

## 2026.12.30 01:51 Windows 單檔發行成本對照

**類型**: 技術驗證 · **檔案**: `docs/cases/tmc-cc-probe/distribution/`、`bench_distribution.py`、`README.md`、`TODO.md`

- 用兩種合成來源比較 Python 單檔、精簡 Go 和套用隔離修正的 tmc/cc，36 次命中，分列首次啟動、中位數與工作集峰值。Go 僅驗證搜尋入口，未達完整回讀功能對等。

---

## 2026.12.30 01:45 活躍會話與累計回讀預算

**類型**: 技術驗證 · **檔案**: `docs/cases/tmc-cc-probe/`、`TODO.md`

- 合成 JSONL 與 SQLite WAL 測試追加、等長改寫和切換授權。宿主可跨重查及切換共用輸出額度。
- 分開量測六輪查詢耗時與 Python 配置峰值，記錄重讀大筆文字的成本和限制。

---

## 2026.12.30 01:40 第二版會話證據受限回讀

**類型**: 技術驗證 · **檔案**: `docs/cases/tmc-cc-probe/`、`TODO.md`

- 新增 Python 標準庫唯讀原型，用合成 JSONL 與 SQLite 驗證先遮罩再搜尋、整頁位元組上限、單次續查與撤權。
- 370 萬字元案例兩端均找回三處命中。尚未驗證活躍會話與單檔發行，未接入真實會話。

---

## 2026.12.30 01:25 version-verification 補「寫查法而非寫死查到的值」

**類型**: 技能與慣例 · **檔案**: `skills/version-verification/SKILL.md`、`docs/skill-acceptance.md`

### 問題 - changelogkit 執行方式的記憶過時

先前 fact 寫了 `py -3.11 -m changelogkit`；環境改用 uv tool 管理的 Python 3.15 後失效。版本、解譯器與安裝方式屬 operational state，卻被寫成通用規則。

### 根因 - 缺少「寫入說明時寫查法、不寫死當次值」的規則

### 修改

- `version-verification` 新增「寫入說明、腳本或設定時」：附先核對入口的命令、通用說明用佔位符並附查證日期與來源；operational state 不寫進長期記憶或通用文件。
- `skill-acceptance.md` 版本選擇驗收案例補一列（寫安裝說明給同事）。
- 全域 AGENTS（opencode 與 codex）的 operational state 例子補「工具安裝方式、預設解譯器／版本、可執行檔路徑」（本機設定，不在本 repo）。

---

## 2026.12.30 01:17 補上壓縮後缺口自覺驗收與回讀量實測

**類型**: 驗收與量測 · **檔案**: `docs/skill-acceptance.md`、`docs/cases/session-readback/README.md`、`docs/session-audit-plan.md`、`TODO.md`

- 3 個獨立臨時唯讀會話（無舊紀錄／有舊紀錄／摘要自足）：摘要只剩可見的「第三項限制」時，模型會察覺缺口，分別請使用者補原文、去舊紀錄找到更正後採用、資訊足夠時不讀歷史。模擬情境，非宿主實際壓縮。
- 唯讀量測 OpenCode 與 Codex 大型會話：OpenCode 無上限關鍵字回讀達容量 5.6–7.9 倍（Codex 該檔 0.18–0.36 倍）；限幅（近 3 筆、各 300 字）約 225 tokens。
- 同一個 OpenCode 會話在 auto compaction 完成 5 秒後再次自動壓縮失敗（Nothing to compact yet），單筆 3.65M 字 tool part 仍超限。只計長度、未輸出原文。

---

## 2026.12.30 00:56 補充會話授權與增量規格，完成直接讀取對照

**類型**: 規劃與實驗 · **檔案**: `docs/session-audit-plan.md`、`docs/cases/tmc-cc-probe/`、`TODO.md`

- 定義會話定位、增量讀取與選用視窗擷取的權限邊界，區分可見位置、捲動及復位。未實作視窗操作。
- 抽出共用合成樣本，以標準庫唯讀原型比對 Windows 實驗版 tmc/cc，記錄證據保留、已知失敗及快照成本。

---

## 2026.12.30 00:32 驗證 tmc/cc 公開介面及 Windows 建置

**類型**: 技術驗證 · **檔案**: `docs/cases/tmc-cc-probe/`、`docs/session-audit-plan.md`、`TODO.md`

- 新增合成資料、公開 API 與 CLI 對照測試。區分原版編譯限制與兩處隔離替換後的讀取結果，保留混合資料表等已知失敗。未加入正式執行依賴。

## 2026.12.30 00:22 收斂會話稽核工具的安裝需求與重用判準

**類型**: 規劃 · **檔案**: `docs/session-audit-plan.md`、`TODO.md`

- 比對現成工具的讀取、搜尋、回讀和用量統計能力。加入離線單一入口、可選整合及停止自行開發的條件。尚未執行候選工具或測量效能。

---

## 2026.12.30 00:09 補充會話稽核與恢復工具的需求和選型

**類型**: 規劃 · **檔案**: `docs/session-audit-plan.md`、`TODO.md`

- 記錄同名工具、單獨執行與分庫的取捨、可選記憶來源及離線驗收案例。尚未建庫、安裝套件或實作工具。

---

## 2026.12.29 23:53 補強跨專案交接及壓縮後按需回讀

**類型**: 技能與驗收 · **檔案**: `skills/project-continuity/SKILL.md`、`README.md`、`TODO.md`、`docs/skill-acceptance.md`、`docs/session-audit-plan.md`

- 交接前核對成果歸屬及實際紀錄位置，分開維護端與使用端驗收。只有資訊缺口影響下一步時才定位歷史片段。
- 三個唯讀模擬案例符合預期。另整理[會話稽核與恢復規劃](session-audit-plan.md)，尚未建立讀取器或修改平台行為。

---

## 2026.12.29 23:18 補強未指定管理器時的工具查詢與離線驗收

**類型**: 技能與驗收 · **檔案**: `skills/tool-environment-management/SKILL.md`、`docs/skill-acceptance.md`、`TODO.md`

- 未指定管理器時先查現有入口。禁止下載時，先排除包裝腳本自動取得工具或同步依賴的可能。
- [獨立會話驗收](skill-acceptance.md#工具環境驗收案例) 涵蓋工具環境與版本選擇。保留首次漏查、修正與重測結果，官方發布的即時核對仍待實例驗證。

---

## 2026.12.25 13:41 新增工具與執行環境管理指引

**類型**: 技能與驗收 · **檔案**: `skills/tool-environment-management/SKILL.md、skills/changelogkit-setup/SKILL.md、skills/version-verification/SKILL.md、README.md、docs/skill-acceptance.md、TODO.md`

### 修改 - 依用途選擇套件管理方式，驗證入口、上游套件與實際依賴，示範 uv tool 的使用與退場

---

## 2026.12.25 12:38 選型與升級前主動核對版本生命週期

**類型**: 技能與驗收 · **檔案**: `skills/version-verification/SKILL.md、skills/technology-selection/SKILL.md、skills/github-actions/SKILL.md、README.md、docs/skill-acceptance.md、TODO.md`

### 修改 - 比較現用、最新正式與受支援分支，區分指定版本和範例，核對 CI、容器及最終執行環境

- 補充離線、歷史分支、環境差異和不觸發案例。

---

## 2026.12.24 12:23 新增遊戲引擎開發與歷史工具鏈維護技能

**類型**: 技能與驗收 · **檔案**: `skills/game-engine-development/`、`skills/legacy-toolchain-maintenance/`、`docs/skill-acceptance.md`、`README.md`、`TODO.md`

- 遊戲引擎技能追查場景、資源與執行行為，按需載入 Unity、Godot 或 Cocos 說明。
- 歷史工具鏈技能涵蓋環境重現、相容性與遷移基準，另附環境差異定位及 Flash、ActionScript 與 AIR 指引。
- 補齊 Codex 連結，完整庫 10 個獨立會話案例符合選用與行為預期，另重測兩個正例。詳見[驗收紀錄](skill-acceptance.md#引擎與歷史環境的邊界)。尚未執行真實引擎或重建歷史工具鏈。

---

## 2026.12.24 12:07 新增 GitHub Actions 工作流程指引與跨技能驗收

**類型**: 技能與驗收 · **檔案**: `skills/github-actions/`、`docs/skill-acceptance.md`、`TODO.md`

- 主文件涵蓋事件、工作依賴、信任邊界與交付。另按需查閱執行來源和分階段診斷，未指定固定版本或專案工具。
- 指定載入的離線案例能區分專案語言和 Action 引擎，辨認重跑成功但產物缺失仍無法驗收。未觸發真實工作流程。
- 補測技術選型。新文件站案例比較整包延遲載入與分片搜尋，查證近期發布及中文支援，保留跨語查詢和實測缺口。一般拼字修正未選用選型技能。

---

## 2026.12.24 12:00 新增技術選型與替代方案評估

**類型**: 技能與驗收 · **檔案**: `skills/technology-selection/SKILL.md`、`docs/skill-acceptance.md`

- 以現有做法或最簡可行方案為基準，依硬限制、導入與維護成本、退出風險和驗收門檻比較。未指定產品或固定候選數量。
- 11 項回歸測試通過。獨立唯讀演練中，接手者根據新增的上游等待時間，先釐清計時起點，再判斷是否需要改架構。未驗證新會話自動選用及連網探索。

---

## 2026.12.23 21:36 建立專案進度維護與交接技能

**類型**: 技能與文件 · **檔案**: `skills/project-continuity/SKILL.md`、`TODO.md`、`README.md`、`docs/skill-acceptance.md`

- 新增獨立的階段保存、文件同步與中斷恢復流程。沒有先前對話或外部工具時，可依本地證據恢復。
- 依 Git 歷史補登 11 月 30 日至 12 月 23 日間遺漏的六組變更，保留既有紀錄。主待辦分開列出實作成果、待驗證事項與規劃。
- 以本庫演練中斷恢復，區分歷史數量、當前工作樹和實際選用結果。

### 驗證

- 兩輪獨立唯讀接手均辨認出先前提交的 17 組技能與本次工作樹的 18 組。未點名的一輪主動讀取工作區技能，指出預設 Python 缺少 PyYAML，且未誤報通過。主流程使用已備妥依賴的環境完成 11 項回歸測試。
- Codex 清單辨識 18 組，沒有缺漏或重複。這項結果未驗證獨立會話的平台自動載入。

---

## 2026.12.23 21:15 擴充技能庫、驗收工具及 Codex 連結盤點

**類型**: 功能與維護 · **檔案**: `skills/`、`scripts/`、`docs/INSTALL.md`、`docs/skill-acceptance.md`

- `4921e71` 新增程式碼驗證、版本查證與指令進度說明。改善註釋及測試意圖，收斂翻譯、HTML、KMP 和 Windows 技能，分開工作樹回收、管理資料與分支處置。
- `0fe06eb` 拆分工具能力與 Pages 文件，套用模板時核對版本，限制部署權限並隔離匯出。另見 [版本提示複核](cases/version-review-2026-12-23.md)。
- `3725fb0` 新增技能庫靜態檢查、回歸測試及行為驗收表。`cf719b9` 增加備份、重複及失效連結盤點。`-Apply` 只補缺項，不再自動清除或強制覆蓋。
- 當時 11 項回歸測試通過，Codex 清單辨識 17 組技能。模型實際選用與 Pages 部署仍待驗證。

---

## 2026.12.14 16:33 加入分段委派與 Apple 開發範圍判斷

**類型**: 技能與案例 · **檔案**: `skills/subagent-orchestration/`、`skills/swift-test/`、`docs/cases/`

- `6902cea` 加入探索範圍、輸出限制、委派及交接方法。Swift 技能擴大到依賴來源、實際建置目標與共享行為驗收。
- `640db34` 將超長搜尋結果與快取誤寫整理成 [CASE-003](cases/case-003-context-overflow.md)，個案資料與通用方法分開。

---

## 2026.12.07 04:58 收斂 swift-test 與 file-fix 觸發條件

**類型**: 技能修正 · **檔案**: `skills/swift-test/SKILL.md`、`skills/file-fix/SKILL.md`、`README.md`

### 問題

- `swift-test` 的舊描述沒有排除「只是讀取或修改 `.swift` 檔案」，實際操作中一次 shell 指令失敗後，因路徑含 `.swift` 而載入無關的 Swift 測試技能，增加 context 噪音，也沒有先診斷原始錯誤。
- `file-fix` 的舊描述過廣，任何「寫入文件問題」都可能觸發；沒有區分路徑不存在、shell 語法、權限、鎖定與編碼問題，也沒有要求修改後驗證。

### 修改

- `swift-test`：明定只用於 Swift build／test／compile 或工具鏈錯誤；不以副檔名觸發；非 macOS 的 Apple framework 專案只做靜態檢查並標記未執行；補上專案型態、最小驗證指令、失敗分類與回報邊界。
- `file-fix`：只作為原生 edit／write 失敗後的 fallback；先診斷路徑、權限、鎖定與編碼；路徑不存在、shell 錯誤、測試失敗不適用；提供最小 before／after、Windows 編碼檢查與修改後驗證。
- 同步更新 README 技能列表描述。

### 驗證

- `scripts/check-skill-paths.ps1`：13 個 SKILL.md 無 hardcoded paths。
- 兩個技能的 frontmatter 已由 harness 重新載入，描述符合新的觸發範圍。
- 未執行 Swift 編譯或檔案寫入實測；本次只修改技能觸發條件與流程。

---

## 2026.12.04 05:00 改善清理防護與專案產物管理

**類型**: 技能與案例 · **檔案**: `skills/safe-file-cleanup/`、`skills/project-artifact-management/`、`docs/cases/`

- `36faa0b` 補上批次覆寫防護、回收證據及平台參考文件。`e9a47a8` 區分產物保存、Git 追蹤和清理授權，並記錄兩起事故的教訓。

---

## 2026.12.02 01:10 建立開發教程技能與主待辦清單

**類型**: 技能與文件 · **檔案**: `skills/repo-development-tutorial/`、`TODO.md`

- `c2cb1b4` 建立教程指引與待辦清單，`eede0d7` 移除對特定記憶工具的依賴，`ebc7ee1` 記錄首次外部專案稽核結果。

---

## 2026.12.01 13:16 改善 Pages 產物交接與工作流程診斷

**類型**: 工具整合 · **檔案**: `skills/changelogkit-setup/`

- `1bffb9d` 修正產物與套件安裝說明，`dd1b312` 分開建置和部署工作，`c7dd4c7` 補充工作流程狀態查詢的權杖檢查。

---

## 2026.11.30 09:44 加入跨平台工具來源探測

**類型**: 工具整合 · **檔案**: `skills/changelogkit-setup/`

- `961f3ce` 增加生效路徑診斷，`45e6ddc` 與 `28549aa` 將來源探測整理為可跨平台執行的腳本。

---

## 2026.11.29 08:37 link-codex-skills 新增 -Source 參數

**類型**: 改進 · **檔案**: `scripts/link-codex-skills.ps1`

### 問題 - source 寫死，無法手動指定

`-Target` 可指定，但 source 只能從腳本位置推導（`$PSScriptRoot` 的父層 + `skills`），移動腳本或連結其他 repo 的技能時無法覆寫。

### 根因 - 只有 Target 提供參數，Source 為隱含推導

### 修改

- 新增 `-Source` 參數；未給時沿用 `<repo>\skills`（在腳本本體解析，避免 `$PSScriptRoot` 在 param 預設值為空的問題）。
- 以 `[IO.Path]::GetFullPath` 正規化，支援相對路徑。

### 驗證

- `-Source` 指向自訂目錄只列出該目錄的技能（1 筆 alpha）。
- 不給 `-Source` 時行為不變（11 筆 linked）。

---

## 2026.11.29 08:24 link-codex-skills 腳本逐項列出技能與功能說明

**類型**: 改進 · **檔案**: `scripts/link-codex-skills.ps1`

### 問題 - 只輸出計數，無法確認連了哪些、各自做什麼

腳本結尾只印 `Linked / Missing / Conflicts / Skipped / Stale` 的數量；使用者無法從輸出確認到底連接了哪 11 個技能，也看不到每個技能的功能。

### 根因 - 只彙總計數，未逐項輸出，也沒讀取 SKILL.md 的描述

### 修改

- 新增 `Get-SkillDescription`：從 `SKILL.md` frontmatter 取 `description`，支援行內值與 YAML 區塊純量（`>-`／`|`）；以 `-Encoding UTF8` 讀檔，避免 Windows PowerShell 以 ANSI 讀取造成亂碼。
- 逐項輸出「狀態｜技能名｜功能說明」，狀態為 `linked`／`to-link`（`-Apply` 會建立）／`conflict`／`skipped`。
- 描述預設截斷 100 字，新增 `-Full` 顯示完整描述；摘要改為單行。
- 腳本維持 ASCII-only（避免 PS 5.1 無 BOM 時以 ANSI 解讀原始碼）。

### 驗證

- 實際目標：11 筆全部 `linked`，描述中文完整。
- 空目標：11 筆全部 `to-link`，exit 1；`-Full` 輸出完整描述。

---

## 2026.11.29 08:09 新增 Codex skill 連結腳本

**類型**: 新增 · **檔案**: `scripts/link-codex-skills.ps1`、`docs/INSTALL.md`

### 問題 - Codex 只讀到 3 個 skill，其餘 8 個沒有 junction

### 根因 - 手工 mklink，新增 skill 時沒有同步；且 Codex 0.172 同時讀 `$CODEX_HOME/skills` 與 `~/.agents/skills`

### 修改

- 新增 `scripts/link-codex-skills.ps1`：預設只檢查，`-Apply` 建立缺少的 junction，支援 `-Target` 與 `-Force`。
- 只管理指向本 repo 的 junction；不覆蓋 Codex 真實目錄，會清掉 stale link。
- INSTALL.md 補 Codex 段，說明兩個位置與避免重複連結。
- 修復 `scripts/check-skill-paths.ps1`：ASCII 輸出避免 PowerShell 5.1 UTF-8 亂碼，並修正 `$PSScriptRoot` 在 param default 為空的問題。

### 驗證

- 執行前：Linked 3、Missing 8。
- `-Apply` 後：Linked 11、Missing 0；`dir /AL` 確認 11 個 junction。
- `-Check` 重跑 exit 0。
- `check-skill-paths.ps1`：11 個 SKILL.md 沒有寫死路徑。

---

## 2026.11.15 00:14 技能移除寫死路徑，改由 base directory 與專案偵測解析

**類型**: 修正 · **檔案**: `skills/aft-bash-inspector/SKILL.md`

### 問題 - SKILL.md 寫死 F:\opencode-skills 與 C:\Users\Co 這類本機路徑，換機器或換使用者就失效

### 根因 - 範例直接複製作者機器的安裝路徑，沒有區分「skill 自身資源」與「目標專案」

### 修改 - aft-bash-inspector 改用 harness 提供的 base directory；缺少時退回 OPENCODE_SKILLS_ROOT，再沒有就停用並回報缺少的路徑

- kotlin-multiplatform-workspace 改由 cwd／git root 偵測專案與 KMP 特徵，不再假設家目錄位置。
- 新增 scripts/check-skill-paths.ps1，README 撰寫原則加入「不得寫死本機絕對路徑」。

**相關文件**: README.md

---

## 2026.11.13 16:35 aft-bash-inspector 加上 cmd 包裝並修正用法說明

**類型**: 修正 · **檔案**: `skills/aft-bash-inspector/`

### 問題 - 使用者從 cmd／PowerShell 呼叫時語法錯誤，且 list 掃描全部任務很慢

`$tool list` 會 ParserError、`& tool list` 少了 `$`；cmd 不認得 PowerShell 變數。`list` 還會為數百個已完成任務逐一解析 metadata。

### 根因 - 文件只給一種呼叫方式，且枚舉沒有先用便宜的條件過濾

### 修改

- 新增 `scripts/aft-bash.cmd`：cmd 直接執行，內部轉給 `pwsh -File`。
- `list` 先用 `io\exit` 是否存在跳過已完成任務，只解析執行中的 metadata（實測 0.72 秒）。
- `SKILL.md` 補上 `& $tool list`、`.cmd` 用法與常見語法錯誤對照表。

---

## 2026.11.13 16:10 新增 aft-bash-inspector 技能（唯讀任務檢視器）

**類型**: 新增 · **檔案**: `skills/aft-bash-inspector/`、`README.md`

### 問題 - 背景 bash 只有 taskId 才能查，沒有「列出全部」的介面

Agent 的 `bash_status`／`bash_watch`／`bash_kill` 都要先知道 taskId；工作一多或忘記 ID 時，只能猜或翻訊息。也看不到工作內部的程序樹（例如 cargo→rustc 誰在吃記憶體）。

### 根因 - AFT 沒有暴露 session-wide 的任務清單

`bash_owned_tasks` 是內部清理用；對外只提供單一 taskId 的查詢。任務狀態其實已寫在磁碟上的 `metadata.json`，但沒有工具去讀。

### 修改 - 以 AFT 的任務目錄實作唯讀檢視器

- `scripts/aft-bash.ps1`：`list`（執行中工作）、`show`（metadata＋程序樹＋輸出尾巴）、`watch`（輪詢跟隨輸出到結束）。
- 支援 `AFT_STORAGE_DIR` 與 `%LOCALAPPDATA%\cortexkit\aft\<harness>\bash-tasks`；taskId 可用唯一前綴。
- 唯讀、不提供 kill；ANSI 色碼在顯示時剝除，原始輸出保留。
- `SKILL.md` 說明資料來源、判讀技巧與邊界。

---

## 2026.11.13 15:20 以端到端測試修正 changelogkit-setup 的驗證判準

**類型**: 修正 · **檔案**: `skills/changelogkit-setup/SKILL.md`、`assets/ChangeHistory.md.tpl`、`references/windows.md`

### 問題 - 首版技能只驗證了模板，照文件實際執行會卡住

獨立 agent 依 SKILL.md 接入測試 repo 時發現 10 項問題；其中 `<title>` 驗證判準永遠不可能通過（`title` 只出現在 `<h1>`），歷史檔骨架也缺少解析規則。

### 根因 - 用「模板能跑」代替「流程能跑」

模板（`.changelog.toml`／Pages YAML）確實實測過，但技能本體的步驟、判準與分支處理沒有被執行；`<title>` 與 `title` 的關係憑印象寫入，未對照 `static_history.html`。

### 修改 - 以第二輪端到端測試逐項驗證

- 驗證判準改為首頁 `<h1>` 等於 `title`、`<title>` 以 `project` 開頭，並加「常見誤判」說明。
- 新增 `assets/ChangeHistory.md.tpl`；寫明「任何 `##` 行都會被解析成條目」與 0 筆只能回報骨架。
- 分支判定補上「remote HEAD → 當前分支 → 詢問」三順位，並要求 `export --branch` 與 workflow 一致。
- Pages 門檻加註 N/A；`_site` 落點統一（repo 內先 gitignore，或輸出 repo 外）。
- 補上合併規則（保留既有值、要改先問）與 YAML 解析器說明。
- 第二輪測試：`docs --check`、`list`、`export`、`<h1>`／`<title>`、待辦頁、workflow YAML、`git status` 全數通過。

---

## 2026.11.13 14:45 新增 changelogkit-setup 技能（薄技能設計）

**類型**: 新增 · **檔案**: `skills/changelogkit-setup/`、`README.md`

### 問題 - 每次把 changelogkit 接入新專案都要重踩同一批坑

cp950 中文路徑不能 editable 安裝、`--locale` 必須放在子命令前、vendor 文件會淹沒索引、Pages 需要 `fetch-depth: 0`——這些只留在對話裡，換一個專案就要重新發現。

### 根因 - 接入流程沒有可重用的技能，而工具旗標會隨版本變動

把旗標抄進技能會立刻過期，還會與原始碼互相矛盾；需要把「流程與決策」和「工具本體」分離。

### 修改 - 新增薄技能，旗標一律向來源查

- `SKILL.md`：來源解析順序（`CHANGELOGKIT_SRC` → 詢問使用者 → PATH → 最新 tag）、7 步接入流程、自動偵測與必須詢問的分界、驗證門檻、明確不做清單。
- `references/windows.md`：PYTHONPATH 用法、禁止 editable 安裝的原因、UTF-8 主控台、`--locale` 位置規則。
- `references/vendor-noise.md`：以 `git ls-files '*.md'` 量測目錄占比，排除前後用 `docs --check` 驗證。
- `assets/`：`.changelog.toml` 與 Pages workflow 模板；Pages 每次解析最新 tag，不釘死版本，可用 `CHANGELOGKIT_REF` 覆寫。
- `README.md` 技能表補列。

---

## 2026.10.14 16:03 修正 clean-code references 的裸 URL（markdownlint MD034）

**類型**: 修正 · **檔案**: `skills/clean-code/references/*.md`

### 問題 - 官方參考用裸 URL，觸發 markdownlint MD034

`clean-code/references/` 各檔的「官方」清單直接貼上裸 URL（如 `- https://go.dev/doc/comment`），markdownlint 報 MD034/no-bare-urls；在非 GFM 的渲染器（如 changelogkit 的 markdown.js）可能不會自動變成可點連結。

### 根因 - 撰寫參考檔時直接貼 URL，未改成連結語法

### 修改 - 統一改成 `[文字](url)` 連結

- 8 個 references 檔（swift／kotlin-java／typescript-javascript／python／rust／go／csharp／windows-scripts）的「官方」清單改為 `[標題](url)`，與 repo 其他處（各 SKILL.md 的官方參考）一致。
- 同一修正已同步到 `~/.codex/skills/clean-code/references/`（該處為 repo 的複本）。

---

## 2026.10.14 15:40 校正 README 技能表與實際目錄一致

**類型**: 修正 · **檔案**: `README.md`

### 問題 - 技能列表與 skills/ 目錄不符

表格列了 repo 已移除的 `context-cleanup`，卻漏列實際存在的 `file-fix`、`safe-file-cleanup`、`swift-test`。

### 根因 - 移除／新增技能時未同步 README

先前「移除省 token 技能」只刪了技能目錄，未更新 README 的技能表，之後新增技能也未補列。

### 修改 - 以實際目錄為準重列

- 移除 `context-cleanup` 一列。
- 補上 `safe-file-cleanup`、`file-fix`、`swift-test` 三列；全表改以 `skills/` 目錄實際內容為準（8 個技能）。

---

## 2026.10.14 15:38 修正 clean-code 的懸空跨技能引用；README 新增技能撰寫原則

**類型**: 修正 · **檔案**: `skills/clean-code/references/windows-scripts.md`、`README.md`

### 問題 - 技能互相依賴，未安裝同儕技能時資訊懸空

`windows-scripts.md` 用「見 `windows-script-pitfalls` 技能」帶過腳本編碼地雷；但技能是獨立安裝的，agent 也無法得知使用者裝了哪些同儕技能——對方沒裝就等於沒有資訊。

### 根因 - 把跨技能引用當成資訊來源，而非額外參考

技能之間沒有依賴機制，卻在文件裡預設另一個技能存在。

### 修改 - 改為自足內容並明訂原則

- `windows-scripts.md` 的指標改為**自足**：直接內聯最關鍵兩條（文字檔存 UTF-8；含非 ASCII 的 `.ps1` 存 UTF-8 with BOM），不再指向技能名。
- `README.md` 新增「技能撰寫原則」：技能須自足、需要同儕知識時內聯、外部資源用官方 URL、`description` 自述觸發、細節用 `references/` 按需載入。
- 全 repo 檢查後，僅此一處交叉引用，其餘皆為自我指涉。

---

## 2026.10.14 15:33 新增 windows-script-pitfalls 技能；clean-code 補腳本註釋慣例

**類型**: 功能 · **檔案**: `skills/windows-script-pitfalls/SKILL.md`、`skills/clean-code/references/windows-scripts.md`、`skills/clean-code/SKILL.md`、`README.md`

### 問題 - 腳本語言與 Windows 編碼地雷沒有著落

`clean-code` 只涵蓋一般語言的 doc comment，未含腳本語言；而 PowerShell／cmd／VBScript 的編碼與平台地雷（cp950、BOM、chcp、執行原則）屬「正確性／環境」議題，放進註釋／可讀性技能會失焦。

### 修改 - 註釋慣例進 clean-code，編碼地雷另立技能

- `clean-code`：新增 `references/windows-scripts.md`（PowerShell comment-based help、cmd `REM`／`::`、VBScript `'`／`Rem`），語言分派表補兩列，官方參考補 PowerShell／cmd 連結。
- 新增 `windows-script-pitfalls` 技能：PowerShell 編碼（無 BOM 用 ANSI、5.1 輸出 UTF-16LE／ANSI 不一致）、BOM 的雙面刃、執行原則、引號轉義、cmd/bat 代碼頁與 BOM、VBScript legacy，以及 Python locale／`.pth` 陷阱（解法 `PYTHONUTF8=1` 或避免 `-e` 安裝）。
- 事實均對照官方文件：about_Character_Encoding、about_Execution_Policies、chcp、rem、PEP 540。
- `README.md` 技能表新增 windows-script-pitfalls 一列，並更新 clean-code 說明。

---

## 2026.10.14 15:29 接入 changelogkit 管理變更歷史

**類型**: 功能 · **檔案**: `.changelog.toml`、`docs/ChangeHistory.md`

### 問題 - 變更歷史散在 commit，無從瀏覽

專案沒有結構化的變更歷史（問題／根因／修改），想了解某項改動的來龍去脈只能翻 `git log`，也沒有可瀏覽的網頁或開發索引。

### 修改 - 以 changelogkit 建立變更歷史與開發索引

- 新增 `.changelog.toml`：`title = "opencode-skills 變更歷史"`、`history = "docs/ChangeHistory.md"`，開發索引來源為本 repo（`name = "opencode-skills"`、`path = "."`）。
- 新增 `docs/ChangeHistory.md` 作為變更歷史；之後以 `changelogkit add` 或網頁 GUI 維護。
- 執行方式：`py -3.11 -m changelogkit`（已全域安裝於 Python 3.11；注意 `python` 指向 3.10，勿混用）。

---

## 2026.10.14 15:27 新增 clean-code 技能：註釋、可讀性與模塊化準則

**類型**: 功能 · **檔案**: `skills/clean-code/SKILL.md`、`skills/clean-code/references/*.md`、`README.md`

### 問題 - 缺少統一的註釋與可讀性準則

技能集只涵蓋個別工具用法，沒有「寫程式時的習慣」：文件註釋（參數／回傳說明）、行內註釋、可讀性排版與模塊化判斷，全憑當下臨場決定、沒有一致準則。

### 修改 - 新增 clean-code 技能，語言格式以參考檔按需載入

- 新增 `skills/clean-code/SKILL.md`：把註釋拆成兩類分開講——「文件註釋（對外契約）」與「行內註釋（why not what）」；並含適用範圍與例外、可讀性規則、模塊化判斷、完成前自檢清單，且明寫「過度註釋＝噪音」的反例。
- 文件註釋格式**不寫死**：主檔只放「語言 → 慣例」分派表，細節拆到 `references/`（Swift-DocC、KDoc／Javadoc、JSDoc／TSDoc、PEP 257 docstring、rustdoc、godoc、C# XML），只載入當前語言那份。
- 未列入的語言訂出查找流程：專案既有風格優先 → 查該語言官方文件確認格式 → 用中性形式 → 提議補一份參考檔；不憑印象編造。
- `README.md` 技能表新增 clean-code 一列。

---
