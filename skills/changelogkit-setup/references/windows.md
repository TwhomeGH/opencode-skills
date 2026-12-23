# Windows：編碼、已安裝套件與本地原始碼

在 Windows（繁中系統常見 cp950）使用 changelogkit 時的地雷與正確指令。這些問題與 changelogkit 版本無關，屬環境層。

## 先確認 Python 環境，不要先找原始碼

「找不到原始碼資料夾」不等於「沒有安裝」。changelogkit 通常安裝在 Python 的
site-packages，優先執行技能內的跨平台 discovery：

```powershell
py -3 "<skill-dir>\scripts\discover_changelogkit.py"
```

`discover-changelogkit.ps1` 只是 Windows 包裝，實際邏輯仍在 Python 腳本。

它會把 console script、`py -0p` 的多個 Python、`python -m` 與 `CHANGELOGKIT_SRC`
集中成 `selected`／`candidates`／`notes`。只有腳本不可用時才手動檢查：

```powershell
changelogkit --version
changelogkit capabilities --json
py -0p
# 若有多個環境，以 py -0p 列出的實際路徑設定 $PythonExe 再執行
& $PythonExe -m changelogkit --version
python -m changelogkit --version
& $PythonExe -m pip show changelogkit
where.exe changelogkit
```

- `changelogkit` 可執行就是已安裝，不需要任何固定 checkout 路徑。
- `python -m changelogkit` 失敗可能只是 `python` 指向另一個直譯器。
- 用 `Get-Command changelogkit`／`where.exe`／`pip show` 找到實際環境，不要混用兩份安裝。
- Windows Store Python 的套件可能在
  `%LOCALAPPDATA%\Packages\PythonSoftwareFoundation.Python.*\LocalCache\local-packages`，
  不一定在 `%LOCALAPPDATA%\Programs\Python`。
- wheel 若隨附 `changelogkit/docs/usage.md`、`pages.md` 就直接讀；找不到時用
  `--help` 與 `capabilities`，不要要求使用者先拉原 repo。
- 只有明確要驗證本地原始碼時，才設定 `CHANGELOGKIT_SRC` 或 `PYTHONPATH`；不要假設
  原始碼在某個固定磁碟（`C:`／`D:`／`F:`）。

## 啟動時的路徑解碼問題

若啟動在讀取 `.pth` 時出現解碼錯誤，先核對失敗的直譯器、產生檔案的工具、實際位元組與讀取方式。路徑含非 ASCII 本身不足以判定故障。優先用既有隔離環境或單次程序的 UTF-8 模式比對。不要直接刪除環境檔、改全域設定或重新安裝。

## 主控台輸出

若只有終端顯示異常，先分辨程序輸出、重新導向與終端解碼。避免為調整顯示而改寫原始檔案。

## PowerShell 指令範本

```powershell
# 已安裝套件（常態；不需要 PYTHONPATH）
Set-Location -LiteralPath $TargetRepo

changelogkit --version
changelogkit --help
changelogkit export "$OutputDir" --branch "$Branch"

# 若 PATH 沒有 changelogkit，先找實際 Python 環境
py -0p
# $PythonExe 為已核對的直譯器路徑
& $PythonExe -m changelogkit --version

# 本地原始碼（只有要驗證 checkout 時；路徑由 CHANGELOGKIT_SRC 或使用者提供）
# 只在指定的子程序套用探測結果中的環境，不修改目前工作階段。
```

注意：

- 路徑含空白時一定要引號。
- `--locale` 是**全域旗標，必須放在子命令前**；放在 `export` 之後會被 argparse 拒絕。
- 驗證實際使用的是哪個版本：比較 `--version` 與 `CHANGELOGKIT_SRC` 的 `pyproject.toml`，不要假設 PATH 上的版本等於原始碼版本。

## 靜態站輸出位置

`export` 預設在目標 repo 產生 `_site/`。**先把 `_site/` 加進 `.gitignore` 再匯出**，避免誤提交；若不想在 repo 留下產物，可輸出到 repo 外的暫存目錄（例如 `%TEMP%\changelog-site`），兩者都算通過，但回報要寫清楚落點。
