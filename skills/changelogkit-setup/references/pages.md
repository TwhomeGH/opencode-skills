## 步驟 5：GitHub Pages（可選）

只有已選用 Pages 時才進行。先確認目標儲存庫和實際分支。

- **先讀目前 workflow**，不要直接複製模板覆蓋。既有 `.github/workflows/pages.yml` 只在缺少時補步驟：
  - 已有 `changelogkit` 安裝、Python setup 或 changelog export → 不要加第二份。
  - 已有自製首頁 → 匯出到子目錄（例如 `site/changelog/`），不要覆蓋首頁。
  - 若 workflow 曾被其他 session 修改，先 `git log -1`／重新讀檔，再基於目前內容修改。
- 只有缺少 Pages workflow 時才使用 [Pages 模板](../assets/pages.yml.tpl)。先在記憶體完成替換，資訊不足時列出待確認項，不寫入半成品。
  - `<BRANCH>` 兩處使用同一個已核對的分支名。單引號按 YAML 及 Actions 字串規則加倍。若分支含樣式比對或運算式特殊字元，先按對應語法處理並驗證只符合指定分支。手動觸發也限制在該分支，shell 透過有引號的環境變數取得實際名稱。
  - `<PYTHON_VERSION>` 取專案、套件 Requires-Python 和 runner 可用版本的交集。語系依工具及專案設定，需覆寫時先核對全域參數位置。
  - 五個 `<…_REF>` 分別查同一行 Action 的官方發布、對應 ref 的 action.yml、runner 要求與組織政策。複合 Action 追到實際子步驟。按專案政策填入已驗證的發行參照或完整提交識別，不要把 Python 版本當作 Action runtime。
  - 輸出前確認所有欄位已替換，檢查觸發條件與最小權限。模板預期 Pages 已啟用，只有部署工作取得發布及身分權限。
- 安裝步驟優先使用已發布的 PyPI 套件，預設 `pip install --upgrade changelogkit`；需要可重現時用 repo 變數 `CHANGELOGKIT_REF=<version>` 覆寫。不要假設套件未上 PyPI，也不要固定本機來源路徑。
- `fetch-depth: 0` 必留（列 commits／diff 需要完整歷史）。
- `export --branch` 必須等於 workflow 觸發分支。
- CI 先匯出到本次工作獨立的空目錄。獨立站可直接上傳該目錄，合併既有站台時成功後才複製到預定子目錄。
  changelogkit 匯出前會清理目標；直接寫入已部署目錄時，匯出失敗會把舊頁刪掉。
- **export step 必須設 `GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}`**，否則 `development/workflows.html` 的 runtime 會全部是 `unknown`（頁面本身沒錯，是查不到 `action.yml`）。Actions 不會自動提供這個環境變數，**也不要放進 `.changelog.toml`**。沒有 workflows 目錄時可省略。
- 本機先跑一次 `export` 驗證，再交給 CI。
- 提醒使用者手動設定：repo **Settings → Pages → Source = GitHub Actions**。
- **上傳 artifact 後先確認 `github-pages` artifact 可見，再 `deploy-pages`。** GitHub artifact API 可能短暫延遲；即使 upload step 已 finalized，deploy 仍可能回 `Found 0 artifact(s)`。workflow 需要 `actions: read`，並用 `gh api .../artifacts?name=github-pages` 輪詢（模板已內建）。第一次部署失敗時先看 upload step 是否真的成功，不要直接重貼 workflow。
- **將 build（產生／上傳）與 deploy（查 artifact／部署）分成兩個 job。** `deploy-pages` 使用 Actions artifact 服務，與 REST 可見性不同步；同一 job 內立即查詢可能仍是 0 筆，job 邊界可避開。模板已採此結構。
- **修改後先檢查 YAML 結構**：step 名稱不得重複；`with:` 只能掛在 `uses:` action step，不能掛在 `run:` step；再解析一次 YAML。CI 失敗時先讀失敗 run 的目前 workflow，不要用舊內容重貼步驟。

### 選配：外部 API 文件站

repo 已有 Doxygen、Sphinx、Go doc、pdoc 等產生的 HTML 或外部 API 站時，可選擇接入；沒有設定就完全維持現狀。

- 使用 `[[tool.changelog.api]]`，可同時設定多個站點；`html` 指向本機 HTML 目錄，`url` 指向外部站（二選一）。
- `embed` 預設 `false`；靜態站預設只外連，要複製本機產物才設 `true`。多個站點會收成「API 文件」下拉。
- `kind` 是選填的 adapter 提示，純掛載不需要；目前只有掛載，tagfile／`objects.inv` 的符號深連結尚未內建，實際欄位以來源 `Docs/usage.md` 為準。
- **Doxygen 產物不可放在 export 輸出目錄內**（例如 `_site/api`），否則匯出前清理會刪掉它；請輸出到獨立目錄（例如 `build/doxygen/html`）。
- 若 Pages 要 `embed`：先產生 API，再跑 `export`；CI 先 `mkdir -p` 輸出父目錄（舊版 Doxygen 不會自動建立巢狀目錄），最後確認 `_site/api-docs/<mount>/index.html`。
