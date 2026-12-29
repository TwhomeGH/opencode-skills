# opencode-skills

可獨立安裝與組合使用的開發技能集。

## 技能列表

| 技能 | 說明 |
| ------ | ------ |
| **kotlin-multiplatform-workspace** | 辨識多平台建置、模組與來源集，依實際目標限定搜尋 |
| **translate-to-chinese** | 依指定讀者與地區進行中文翻譯及在地化 |
| **filter-html-noise** | 依分析目的精簡 HTML，保留互動、版面或語義證據 |
| **explain-command-progress** | 依使用者要求說明操作目的、可驗證進度與重試方向 |
| **clean-code** | 依修改內容核對公開契約、註釋、可讀性、模組化及單元測試意圖 |
| **code-validation** | 依影響範圍選擇靜態分析、型別檢查、建置及行為測試，比對變更前後診斷 |
| **tool-environment-management** | 安裝或遷移前先找出實際命令與管理器，區分共用 CLI、臨時命令和專案依賴，示範 uv tool 等管理方式 |
| **version-verification** | 新選型與升級前主動比較現用、最新正式與長期支援版本，核對生命週期、相容性與指定版本限制 |
| **technology-selection** | 比較既有做法與替代技術，按需求、維護週期、總成本與退出風險決定是否採用 |
| **github-actions** | 設計與診斷 GitHub Actions，核對觸發、權限、Action 與專案工具鏈版本、產物交接及驗收證據 |
| **game-engine-development** | 追查遊戲場景、資源引用、生命週期、物理步進與匯出平台差異 |
| **legacy-toolchain-maintenance** | 重建歷史建置環境、維護舊版相容性，保留遷移前的行為基準 |
| **windows-script-pitfalls** | Windows 腳本與編碼地雷。UTF-8/ANSI（cp950）編碼、BOM 需求、chcp、PowerShell 執行原則、引號轉義，以及 Python locale/.pth 陷阱 |
| **safe-file-cleanup** | 準備刪除 / 清理本機檔案或資料夾時使用。依 Windows / macOS / Linux 送入系統回收站；無回收站時先確認永久刪除範圍 |
| **project-artifact-management** | 檢查腳本、截圖、報告與中間產物的專案內選址及交接；區分保存位置與 Git 忽略／追蹤，避免可追溯成果散落系統 TEMP |
| **project-continuity** | 多階段任務提早保存進度，跨專案核對成果歸屬，接手時查證現況並按需回讀缺失資訊 |
| **subagent-orchestration** | 確認探索目標、限制輸出、分段委派與驗收、上下文交接及 LM Studio 實驗 |
| **git-worktree-safety** | Git worktree 生命週期與清理。核對回收結果、預演管理資料清理並保留分支；稽核教學與腳本中的 `worktree remove`／`--force`／`rm -rf` 等直接刪除行為 |
| **file-fix** | 原生寫入工具失敗時的 fallback。先診斷路徑／權限／鎖定／編碼，再提供最小 before／after；不用於路徑不存在、shell 錯誤或只是 review 原始碼 |
| **swift-test** | Swift 建置與測試、Apple 專案的來源辨識、共享契約與受影響目標驗收 |
| **changelogkit-setup** | 在任一新專案接入 changelogkit（設定、變更歷史、主待辦、Pages 靜態站）。旗標一律向來源的 `--help`／`Docs/` 查，避免版本漂移 |
| **aft-bash-inspector** | 檢視 AFT／OpenCode 背景 bash：列出執行中工作、看程序樹與輸出尾巴、即時跟隨 stdout／stderr（唯讀） |
| **repo-development-tutorial** | repo 開發教程的結構、練習設計、指令驗證與 drift 稽核；教程內容留在各 repo，不寫死專案路徑 |

## 真實案例

[案例摘要索引](docs/cases/README.md) 記錄實際失誤、證據範圍與技能改進。原始會話保留於本機 `_tmp/`，不納入版本控制。

## 技能撰寫原則

技能彼此**獨立載入**，agent 也無法得知使用者裝了哪些同儕技能。因此：

1. **自足（self-contained）**：技能不得假設其他技能存在；跨技能引用只能是「額外參考」，絕不能是唯一資訊來源。
2. **需要同儕技能的知識時，把最關鍵的一兩條直接內聯**，而不是指向它——否則對方沒安裝時就懸空。
3. 引用外部資源用**官方 URL**，不要指向可能不存在的本地技能名。
4. 每個技能在 `description` 自述觸發條件（因為它們是各自獨立被載入的）。
5. 語言慣例等細節用 `references/<lang>.md` 拆分並**按需載入**，不要一次讀取全部。
6. **不得寫死本機絕對路徑**：SKILL.md 不可出現 `C:\Users\...`、`F:\...`、`/Users/`、`/home/` 這類路徑。
   - skill 自己的檔案：用 harness 載入時提供的 base directory
   - 目標專案：用 cwd／`git rev-parse --show-toplevel` 偵測，或確認專案類型
   - 需要可設定時：才用環境變數（例如 `OPENCODE_SKILLS_ROOT`）作第二順位
   - 都找不到：停用該 skill 並回報缺少的路徑，改用內建工具；不要猜路徑或全碟搜尋，必要時才詢問使用者
   - 以 `scripts/check-skill-paths.ps1` 驗證

## 技能驗收

- 每組技能單獨安裝時，應能依任務與專案證據運作。避免預設使用者語言、個人全域指令、已啟用的服務或同儕技能。工具不可用時說明替代檢查與缺口。
- 以一個應觸發、一個不應觸發及一個缺少工具的案例審查。多組技能同時適用時重用仍有效的證據。版本條件應標明適用範圍，涉及變動時重查。
- 下列工具只供維護者檢查技能庫，使用單一技能不需安裝。使用具備 PyYAML 的 Python 3.9 以上環境，或以 uv 執行內含依賴宣告的腳本。

```sh
uv run scripts/check_skills.py
uv run --with PyYAML scripts/test_check_skills.py
# 已有 PyYAML 時
python scripts/check_skills.py
python scripts/test_check_skills.py
```

預設以腳本所在儲存庫為根，另可傳入 `--root`。唯讀檢查技能目錄、YAML 名稱與描述、README 技能列表、Markdown 行內相對連結與常見本機路徑。範本中的路徑與版本、文件中的疑似版本、跨技能連結與部分強制載入措辭列為人工複核。退出碼 0 表示無阻斷錯誤，1 表示規則失敗，2 表示環境或輸入問題。

這是靜態檢查，未涵蓋完整 Markdown 語法、錨點、線上資源、版本有效性或模型實際觸發行為。不要以提醒數量直接判定技能品質。另見[技能行為驗收](docs/skill-acceptance.md)及[版本提示複核紀錄](docs/cases/version-review-2026-12-23.md)。

## 安裝

```bash
git clone https://github.com/TwhomeGH/opencode-skills.git
```

在 `opencode.json`（**專案目錄**或 `~/.config/opencode/`）加入：

```json
{
  "skills": {
    "paths": ["/path/to/opencode-skills/skills"]
  }
}
```

詳細說明見 [docs/INSTALL.md](docs/INSTALL.md)，包含各平台路徑範例。

## 完整設定範例

搭配本技能集的 `~/.config/opencode/opencode.jsonc` 完整範例：

```jsonc
{
  "$schema": "https://opencode.ai/config.json",

  "skills": {
    "paths": ["F:/opencode-skills/skills"]
  },

  "plugin": ["opencode-lmstudio"],

  "provider": {
    "lmstudio": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "LM Studio",
      "options": {
        "baseURL": "http://192.168.0.102:1234/v1",
        "apiKey": "sk-lm-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
      }
    }
  },

  "references": {
    "playwright-mcp": {
      "repository": "microsoft/playwright-mcp",
      "description": "Use for Playwright MCP browser automation server configuration and usage"
    },
    "mcp-memory": {
      "repository": "modelcontextprotocol/servers",
      "description": "Use for MCP memory/knowledge graph server configuration"
    },
    "mcp-filesystem": {
      "repository": "modelcontextprotocol/servers",
      "description": "Use for MCP filesystem server for secure file operations"
    },
    "mcp-git": {
      "repository": "modelcontextprotocol/servers",
      "description": "Use for MCP git server for repository operations"
    },
    "mcp-github": {
      "repository": "github/github-mcp-server",
      "description": "Use for GitHub MCP server for PR, issue, and repo management"
    },
    "mcp-fetch": {
      "repository": "modelcontextprotocol/servers",
      "description": "Use for MCP fetch server for web content retrieval"
    },
    "mcp-sequential-thinking": {
      "repository": "modelcontextprotocol/servers",
      "description": "Use for MCP sequential thinking server for structured reasoning"
    }
  },

  "mcp": {
    "playwright": {
      "type": "local",
      "command": ["npx", "-y", "@playwright/mcp"],
      "enabled": true
    },
    "memory": {
      "type": "local",
      "command": ["npx", "-y", "@modelcontextprotocol/server-memory"],
      "enabled": true
    },
    "filesystem": {
      "type": "local",
      "command": ["npx", "-y", "@modelcontextprotocol/server-filesystem", "F:/opencode-skills"],
      "enabled": false
    },
    "git": {
      "type": "local",
      "command": ["npx", "-y", "mcp-server-git", "--repository", "."],
      "enabled": false
    },
    "github": {
      "type": "local",
      "command": ["npx", "-y", "@github/github-mcp-server"],
      "enabled": false,
      "env": {
        "GITHUB_TOKEN": "ghp_xxxxxxxxxxxxxxxxxxxx"
      }
    },
    "fetch": {
      "type": "local",
      "command": ["uvx", "mcp-server-fetch"],
      "enabled": false
    },
    "sequential-thinking": {
      "type": "local",
      "command": ["npx", "-y", "@modelcontextprotocol/server-sequential-thinking"],
      "enabled": false
    }
  }
}
```

> `model` 與 `small_model` 未指定，由 opencode 啟動時選擇或手動切換。

## License

[MIT](LICENSE)
