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
- 區分工具自身開發流程與消費端整合需求。依目標專案、實際版本及官方支援選擇方式，模板只提供結構。
- 發現原始碼行為與技能描述不一致時，以原始碼為準，並在回報中指出落差。

## 步驟 0：確認目標 repo

- 以 `git -C <path> rev-parse --show-toplevel` 取得 repo 根。
- 先看指定發布分支與既有觸發設定。沒有明確設定時，核對遠端預設分支和目前分支。解析遠端追蹤參照時只移除對應的遠端前綴，保留分支中的斜線。候選衝突且無法判斷時先問。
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

### 找不到工具或準備遷移

先區分跨專案使用的 CLI、需要 import 的專案依賴和 CI。共用 CLI 已有 uv 時查 `uv tool list --show-paths` 與 `uv tool dir --bin`，若已授權安裝，可用 `uv tool install --python <相容版本> "changelogkit==<已核對版本>"`。依照當前專案用途提供可直接使用的命令和更新方式。安裝後在新程序重跑 discovery，確認 selected 沒被舊 Scripts 路徑遮蔽，再到暫存目錄測試寫入。保留仍需 `python -m changelogkit` 的依賴與 CI 安裝步驟。

### 能力探測

依實際安裝來源核對能力與生效的專案設定。缺少命令時改查同版說明，避免混用其他版本。 詳見 [能力探測](references/capabilities.md)。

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

只有要求 Pages 或外部文件站時才讀。沿用現有流程，採用模板前查證各 Action、工具環境與部署目標的相容性，依專案選語系。產生設定與發布分開授權。 詳見 [步驟 5：GitHub Pages（可選）](references/pages.md)。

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
| workflow YAML | 有 Pages 才檢查。確認沒有未替換欄位，使用保留字串鍵的解析方式檢查 `on`、分支及工作內容。另查 Actions 語法與執行結果，單純 YAML 可解析不足以驗收。 |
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
- 不因路徑語言推定安裝會失敗。遇到啟動解碼問題時，依 [Windows 環境排查](references/windows.md) 核對實際直譯器及安裝方式。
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
