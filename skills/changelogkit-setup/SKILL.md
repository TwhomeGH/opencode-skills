---
name: changelogkit-setup
description: >-
  在任一 repo 接入 changelogkit（`.changelog.toml`、變更歷史 `Docs/ChangeHistory.md`、主 `TODO.md`、
  GitHub Pages 唯讀靜態站），或重新驗證既有接入時使用。會先確認 Python 環境是否已安裝 changelogkit，
  或是否指定本地原始碼，再從實際來源的 `--help`／`capabilities`／`Docs/` 查當前指令與旗標；
  有 `info --json` 時用它確認目標 repo 實際解析的 config／history／features／assets／sources，
  不依賴技能內寫死的版本資訊或 README 猜測。
  Triggers: changelogkit, 接入變更歷史, ChangeHistory, Pages 靜態站, changelog 設定, 變更紀錄.
---

# 接入 changelogkit

把 changelogkit 裝進一個 repo：設定檔、變更歷史、主待辦、可選的 GitHub Pages 靜態站。
核心原則：**這份技能只放決策與地雷；旗標與行為一律在執行時向 changelogkit 本體查。**

## 為什麼是「薄技能」

changelogkit 持續改版，旗標與設定欄位會變。技能若抄一份旗標表，下次改版就會過期，還會與原始碼互相矛盾。

- 每次接入都先解析工具來源，執行 `--help`，必要時讀該來源的 `Docs/usage.md`／`Docs/pages.md`。
- 技能內只保留**跨版本穩定**的指令：`export`、`docs --check`、`--branch`、全域 `--locale` 的位置規則。
  `info` 是選配的路徑診斷介面；先嘗試，unknown command 就 fallback，不得假裝有這個指令。
- 原始碼文件若與本技能衝突（例如工具自身 repo 用 editable 安裝），**以本技能的模板為準**：
  `Docs/pages.md` 描述的是 changelogkit 自己 repo 的流程，不是任意目標 repo 的建議做法。
- 發現原始碼行為與技能描述不一致時，以原始碼為準，並在回報中指出落差。

## 步驟 0：確認目標 repo

- 以 `git -C <path> rev-parse --show-toplevel` 取得 repo 根。
- 判定分支，順序如下：
  1. `git symbolic-ref --short refs/remotes/origin/HEAD`（有 remote 時）
  2. 否則 `git branch --show-current`
  3. detached HEAD 或結果為空才問使用者
- **記下分支名**：`export --branch` 要用它，否則靜態站的 GitHub 連結會指向錯誤分支。
- 檢查既有檔案：`.changelog.toml`、`Docs/ChangeHistory.md`（或既有 `CHANGELOG.md`）、`TODO.md`、`.github/workflows/pages.yml`、`.gitignore`、首頁／`site/index.html`。
- **先探測目前狀態，再決定要不要改**：

  ```powershell
  git -C <repo> status --short
  git -C <repo> log -1 --oneline
  Select-String -Path <repo>\.github\workflows\pages.yml -Pattern 'changelogkit|setup-python|export|changelog'
  ```

  - 目標檔案已有未提交變更、或已被其他 session 修改時，**重新讀取目前內容**再做最小修改；不要用先前讀到的舊內容做字串替換。
  - 若 workflow 已經有 `changelogkit` 安裝、Python setup 或 changelog export，**只補缺少的部分**；不要新增第二個同名或同功能 step。
  - 若 `site/index.html` 已有 `changelog/` 連結、`.gitignore` 已有 `/site/changelog/`、`.changelog.toml` 已有 `project`，直接視為已接入，不要重複加。
  - 已經整合完成且 `git status` 乾淨時，先回報現況與版本，不要重跑一次接入。
- 有既有設定時**預設合併、不覆寫**：只補缺少的欄位，既有值（尤其 `title`）一律保留並在回報中列出。
  要改既有值（例如舊標題已不適用）時先停下、顯示 diff 並詢問，不要自行決定。
  `project` 未設定可留白（工具預設用 repo 目錄名），不必為了湊欄位而推論改寫。
  合併完成後用 `git diff`（或等效的檔案差異）呈現變更內容。

## 步驟 1：找到實際的 changelogkit

不要靠 `python -m changelogkit` 猜安裝。先執行技能目錄下的跨平台 discovery 腳本：

```powershell
# Windows
py -3 "<skill-dir>\scripts\discover_changelogkit.py"
# macOS / Linux
python3 "<skill-dir>/scripts/discover_changelogkit.py"
```

Windows 也可用 `scripts\discover-changelogkit.ps1` 包裝；它只是呼叫同一個 Python 腳本。

它會檢查 `CHANGELOGKIT_SRC`、PATH 上的 console script、`py -0p` 列出的每個 Python，以及目前的 `python -m`，輸出：

- `selected`：後續固定使用的 command／args／env／version
- `candidates`：所有找到的安裝，包含無效候選與錯誤訊息
- `notes`：多個安裝、找不到安裝或其他環境問題

使用 `selected` 執行後續命令；若候選帶有 `env`（例如本地原始碼的 `PYTHONPATH`），先設定再執行。**不要只用另一個 Python 的 `python -m` 驗證。** 多個有效安裝同時存在時，在回報中列出實際版本，不要混用。

若腳本不存在或無法執行，照 `references/windows.md` 手動檢查；`python -m changelogkit` 失敗不代表未安裝，可能只是 `python` 指向另一個直譯器。只有在明確要驗證本地原始碼時才使用 `CHANGELOGKIT_SRC`；不要假設固定磁碟或固定 checkout 路徑。

### 能力探測

以 `selected` 執行：

```powershell
changelogkit capabilities --json
```

（若 selected 是 `py -V:3.11 -m changelogkit`，就照該 command／args 執行，不要換成另一個 `python`。）

`capabilities` 是這個安裝版本的**已知功能索引**，不是完整規格：

- 先確認 `version`；`features[].since` 是工具回報的版本資訊，不要另外在技能裡維護版本表。
- 要使用某功能前先確認對應 `id` 存在；找不到時不要假設支援、也不要自行發明設定。
- 指令不存在或回 unknown command 時，不要用其他版本的 `features` 推論；改用 `--help`、`Docs/usage.md`、`Docs/pages.md` 與原始碼，並回報實際版本與限制。
- 清單是人工維護的；新功能未列在清單時，以目前原始碼與 `--help` 為準，並指出清單落差。

已安裝 wheel 可能隨附 `changelogkit/docs/usage.md` 與 `pages.md`；找得到就讀，找不到時用 `--help`／`capabilities`，不要要求使用者先拉原 repo。本地原始碼才讀 `<root>/Docs/usage.md`、`Docs/pages.md`。

### 確認實際解析的 repo 設定

在**目標 repo 目錄**用 selected command 執行：

```powershell
changelogkit info --json
```

若 selected 是本地原始碼，先依候選的 `env` 設定 `PYTHONPATH` 再執行。

判讀方式：

- `repoRoot` 必須等於目標 repo 根；不符表示目前工作目錄不對，或工具找到上層的設定檔，先修正 cwd。
- `config.found` 為 false 代表使用預設值，不是錯誤；`config.path` 為 null 時不要假裝有設定檔。
- `history.path`／`features.path`／`sources[].path` 是實際解析後的路徑；`exists: false` 要如實回報。
- `assets.override` 為 null 代表用套件預設；`default` 是實際套件資產目錄。
- `sources` 可能包含不存在的來源；不要像索引一樣默默略過，應列出 `missing`。
- `install` 是實際執行這個命令的版本、Python、module 與 PATH command；用於回報，不要拿它推論其他 Python 環境。

`info` 不存在或回 unknown command 時，**不要用其他版本的輸出推論**；改用 `git rev-parse --show-toplevel`、實際讀 `.changelog.toml`、`--help` 與 `Docs/usage.md` 確認，並在回報中說明 fallback。

## 步驟 2：建立或合併 `.changelog.toml`

最小可用設定見 `assets/changelog.toml.tpl`。決策順序：

- `history`：預設 `Docs/ChangeHistory.md`。若 repo 已有 `CHANGELOG.md` 且使用者要單一來源，才指向它；
  changelogkit 格式（問題／根因／修改）與 Keep a Changelog 不同，混用前先說明。
- `todo`：可省略（工具會自動找根目錄 `TODO.md`）。明確寫出只是讓意圖清楚；`TODO.md` 不存在時見步驟 4。
- `exclude`：排除 vendor／建置產物，否則文件與符號索引會被第三方內容淹沒。判斷方法見 `references/vendor-noise.md`。
  排除後以文件數變化驗證（例如 180+ → 20 內）。
- `docs.groups`：repo 的文件分組有意義時才加；`paths` 不得重疊，加完跑 `docs --check` 到無 ERROR
  （沒命中的 pattern 只是 WARN，代表該路徑要嘛刪掉、要嘛修正）。
- 歷史檔本身也會進文件索引（通常落在「其他」）。這是預期行為；不想顯示就用 `docs.entries` 或接受它。
- 不寫死使用者本機絕對路徑；repo 內的設定必須可移植。

## 步驟 3：變更歷史檔

- 不存在才用 `assets/ChangeHistory.md.tpl` 建立骨架。**不要捏造紀錄**。
- 解析規則（原始碼 `history.py`，跨版本大致穩定）：
  - 標題格式是 `## YYYY.MM.DD [HH:MM] 標題`。**有日期標題時，只有這種行是條目邊界**；內文的 `##` 會留在同一筆，不應再被當成新紀錄。
  - 內文子標題請用 `###`；完全沒有日期標題的舊檔才會 fallback 把所有 `##` 當成條目，供 `backfill-dates` 補日期。
  - HTML 註解會被移除，但別在註解裡放 `##`。
- 完成判準：檔案存在、`list` 能執行、筆數如實回報。**0 筆只能說「已建立骨架（0 筆）」**，不能說歷史已建立完成。
- 要從 git log 回填，必須先取得明確同意；只寫能從 commit 證實的內容，日期用 commit 日期。
- 有條目後用 `list`／`show <編號>` 確認解析內容與顯示一致。

## 步驟 4：主 `TODO.md`

- 已存在就**不要改寫**內容，只確認設定指向它。
- 不存在才建立，內容從 repo 既有文件（例如「已知限制與待辦事項」）遷移，保留分類與未完成項；
  不要為了湊數發明工作。
- 解析格式是 `- [ ]`／`- [x]`；說明文字不要用這兩個前綴。

## 步驟 5：GitHub Pages（可選）

先問使用者是否要；沒有 GitHub remote 就不提。要的話：

- **先讀目前 workflow**，不要直接複製模板覆蓋。既有 `.github/workflows/pages.yml` 只在缺少時補步驟：
  - 已有 `changelogkit` 安裝、Python setup 或 changelog export → 不要加第二份。
  - 已有自製首頁 → 匯出到子目錄（例如 `site/changelog/`），不要覆蓋首頁。
  - 若 workflow 曾被其他 session 修改，先 `git log -1`／重新讀檔，再基於目前內容修改。
- 只有「全新、沒有 Pages workflow」的 repo 才複製 `assets/pages.yml.tpl`，把 `<BRANCH>` 換成步驟 0 記下的實際分支。
- 安裝步驟優先使用已發布的 PyPI 套件，預設 `pip install --upgrade changelogkit`；需要可重現時用 repo 變數 `CHANGELOGKIT_REF=<version>` 覆寫。不要假設套件未上 PyPI，也不要固定本機來源路徑。
- `fetch-depth: 0` 必留（列 commits／diff 需要完整歷史）。
- `export --branch` 必須等於 workflow 觸發分支。
- **先匯出到暫存目錄，成功後再複製到部署目錄**（例如 `$RUNNER_TEMP/changelog` → `site/changelog`）。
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

## 步驟 6：驗證門檻（沒過不得回報完成）

| 檢查 | 通過條件 |
| --- | --- |
| 安裝狀態 | 先用 `changelogkit --version`／正確 Python 的 `-m changelogkit --version` 確認；原始碼資料夾不存在不等於未安裝 |
| 文件來源 | wheel 若隨附 `changelogkit/docs/` 就讀；沒有時改用 `--help`／`capabilities`，不得要求先拉原 repo |
| `capabilities --json` | 命令存在才檢查：可解析 JSON；`version` 與 `--version` 一致；需要的功能 `id` 存在（不存在時已查 --help／Docs）。指令不存在時記為 fallback，不得假設能力 |
| `info --json` | 命令存在才檢查：在目標 repo 執行；`repoRoot` 等於目標、`history`／`features`／`sources` 與實際檔案一致，缺少的項目已如實回報。指令不存在時記為 fallback |
| `docs --check` | exit 0、無 ERROR；WARN 逐條說明（輸出格式為 `WARN  <訊息>`） |
| 歷史檔 | 檔案存在；`list` 可執行；筆數如實回報（0 筆＝骨架） |
| `export` | exit 0；首頁 `<h1>` 等於設定的 `title`；`<title>` 以 `project` 開頭 |
| 文件索引 | 文件頁數與 `docs --check` 的文件數一致；vendor 已排除，不是 0 |
| 待辦頁 | 有 `TODO.md` 項目時，`development/todo.html` 存在且解析到數量 |
| API 文件站 | 有設定時，動態／靜態的 `/api-docs/<mount>/index.html` 可取得且導覽有入口；`url` 外部站只需確認連結；Doxygen 產物不得位於 export 輸出目錄內 |
| Pages artifact | 使用 `upload-pages-artifact` 後，`github-pages` artifact 已可見（或 workflow 有等待步驟與 `actions: read`）；不可只憑 upload step 綠燈就假設 deploy 一定找得到 |
| Workflow health | 有 workflows 且啟用 runtime 查詢時，export step 有 `GITHUB_TOKEN`；`development/workflows.html` 的 unknown 為 0，或已如實記錄 no-auth／runtime-disabled |
| workflow YAML | **有 Pages 才檢查**：用 YAML 解析器（例如 PyYAML）載入無語法錯誤；YAML 1.1 會把 `on:` 讀成 `True`，不影響判定；沒有 Pages 記為 N/A |
| workflow 結構 | step 名稱唯一；沒有重複的 setup／install／export；`with:` 只出現在 `uses:` action step，不可掛在 `run:` step |
| 接入狀態 | 只補缺少步驟；既有 `changelogkit` 安裝／匯出／首頁連結／`.gitignore`／`project` 不重複加，回報前先讀目前檔案 |
| `git status` | 只有預期的新增／修改檔；`_site/` 不得出現（已 gitignore 或輸出到 repo 外） |

**常見誤判**：`<title>` 是「`project` · 頁面名稱」，不是 `title` 欄位；`title` 只出現在 `<h1>`。
拿 `<title>` 比對 `title` 會永遠失敗。

`deploy-pages` 回 `Found 0 artifact(s)` 時，先確認 `upload-pages-artifact` 的 step 是否真的 finalized，並等待 artifact API；這通常是延遲，不是沒有 upload。

`development/workflows.html` 全部顯示 `unknown` 時，先檢查 export step 是否帶 `GITHUB_TOKEN`；不要直接改 action 版本或判定 workflow 有問題。

`info` 在錯誤的工作目錄執行時，會顯示上層 repo 或預設值；先確認 `repoRoot`，不要用錯誤的 config／history 繼續接入。

`export` 預設寫 repo 內 `_site/`：先把它加進 `.gitignore`。不想留產物就輸出到 repo 外的暫存目錄，
兩種都算通過，但回報要說明實際落點。

回報要帶實際數字（文件數、頁數、歷史筆數、tag），不要只說「已完成」。

## 明確不做

- 不代替使用者決定歷史內容、不改既有 TODO 條目、不把 `_site` 提交進 repo。
- 不自動產生 `Docs/community.md`（工具刻意維持唯讀，需明示 `community-init`）。
- 不在中文路徑做 `pip install -e`（會產生含非 ASCII 的 `.pth`，cp950 下 Python 直接起不來）。
- 不假設 repo 一定有 Pages，也不把 Pages 當成接入的必要條件。
- 不把「某個固定原始碼路徑不存在」當成「changelogkit 未安裝」；
  先查 Python 環境的 `python -m changelogkit`。
- 不因 repo 沒有 Pages workflow 就說「沒有站台產生流程」；本機 `export` 與 GitHub Pages
  是不同層次，前者不需要 workflow。
- 不用舊的檔案內容做字串替換；每次修改前重讀目前檔案，避免把已存在的步驟再加一次。
- 不在同一個 workflow 放第二個 setup／install／export；若已存在，只補缺少欄位並回報。

## 官方參考

- [ChangeLogKit 原始碼](https://github.com/TwhomeGH/ChangeLogKit)
- [用法文件](https://github.com/TwhomeGH/ChangeLogKit/blob/main/Docs/usage.md)
- [Pages 靜態匯出](https://github.com/TwhomeGH/ChangeLogKit/blob/main/Docs/pages.md)
