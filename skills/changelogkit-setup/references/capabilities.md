### 能力探測

以 `selected` 執行：

```powershell
changelogkit capabilities --json
```

若選定的是特定直譯器的模組入口，沿用探測出的執行檔、參數與環境，勿改用 PATH 上的另一個 Python。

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
