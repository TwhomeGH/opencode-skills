# opencode-skills 安裝說明

## 下載

```bash
git clone https://github.com/TwhomeGH/opencode-skills.git
```

## 設定 opencode

opencode 會從以下位置（由近到遠）載入設定並合併：

| 範圍 | 路徑 |
|------|------|
| **專案** | `./opencode.json` 或 `./opencode.jsonc`（與專案程式碼同目錄） |
| **全域** | `~/.config/opencode/opencode.json` 或 `~/.config/opencode/opencode.jsonc` |

一般建議放在**專案目錄**下，跟著 Git 走；若是個人偏好，則放全域。

在選定的位置加入 `skills.paths`：

```json
{
  "$schema": "https://opencode.ai/config.json",
  "skills": {
    "paths": [
      "/path/to/opencode-skills/skills"
    ]
  }
}
```

### Windows 範例

**專案級**（與 `build.gradle.kts` 同層）：

```
C:\Users\你的帳號\animeko\
├── opencode.json          ← 放這裡
├── build.gradle.kts
├── settings.gradle.kts
└── ...
```

**全域級**：

```
C:\Users\你的帳號\.config\opencode\
├── opencode.jsonc          ← 或放這裡
└── skills\
```

內容：

```json
{
  "$schema": "https://opencode.ai/config.json",
  "skills": {
    "paths": [
      "C:\\Users\\你的帳號\\opencode-skills\\skills"
    ]
  }
}
```

### macOS / Linux 範例

```json
{
  "$schema": "https://opencode.ai/config.json",
  "skills": {
    "paths": [
      "/home/你的帳號/opencode-skills/skills"
    ]
  }
}
```

## 設定 Codex（選用）

本工具預設盤點兩個使用者技能位置。實際載入範圍以當前 Codex 的技能清單為準。

- `$CODEX_HOME/skills`（未設定時為 `~/.codex/skills`）
- `~/.agents/skills`

同一個 skill 不要同時連到兩邊，否則 skill 清單可能出現重複。這個 repo 的 helper 預設
管理 `$CODEX_HOME/skills`：

```powershell
# 只檢查
.\scripts\link-codex-skills.ps1

# 只讀結構化報告
.\scripts\link-codex-skills.ps1 -Json | ConvertFrom-Json

# 僅建立缺少的 junction，完成後重新盤點
.\scripts\link-codex-skills.ps1 -Apply
```

- `Plan` 依來源列出已連結、待建立、其他位置已有同名技能（elsewhere）與衝突。已存在的實體目錄或其他連結不會被覆蓋。若來源無效、已有同名衝突或重複識別，停止整批新增。若中途失敗，保留已建立項目，重新盤點。
- `Entries` 區分系統技能、實體技能、空目錄、其他項目與連結狀態。external-candidate 只表示存在 NOTICE.txt，來源與版本仍須另行核對。以簡單 YAML 標頭的 name 比對重複項，不執行技能或遞迴掃描整台機器。
- `Backups` 只列目標旁的同名前綴備份目錄，不比較內容或授權回收。失效、來源消失、未知的連結只報告。舊版的 `-Force` 替換及 `-Apply` 自動移除已停用。
- `-Target` 自訂時不自動加入其他位置，可用 `-AdditionalRoot` 傳入額外目錄陣列。這些目錄只比對、不寫入。
- 正常盤點結束碼為 0，缺少連結、衝突、重複或損壞為 1。空目錄和備份本身不算錯誤。檔案連結正常後，另在新會話確認技能是否可用。

`~/.agents/skills` 是另一個合法位置；若你選擇用它，請把 helper 的 `-Target` 指到
那裡，並避免同時在 `~/.codex/skills` 建立同名連結。

## 啟用

重新啟動 opencode，技能就會自動載入。

## 更新技能

```bash
cd /path/to/opencode-skills
git pull
```

重啟 opencode 即可套用最新版本。
