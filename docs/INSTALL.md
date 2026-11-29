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

Codex 0.172 會讀兩個使用者 skill 位置：

- `$CODEX_HOME/skills`（未設定時為 `~/.codex/skills`）
- `~/.agents/skills`

同一個 skill 不要同時連到兩邊，否則 skill 清單可能出現重複。這個 repo 的 helper 預設
管理 `$CODEX_HOME/skills`：

```powershell
# 只檢查
.\scripts\link-codex-skills.ps1

# 建立缺少的 junction
.\scripts\link-codex-skills.ps1 -Apply
```

- 只建立 junction，不複製檔案；`git pull` 後內容立即更新。
- 不會覆蓋 Codex 自己的真實目錄；遇到同名目錄會列為 `Skipped`。
- 既有的 junction 指到別的位置會列為 `Conflicts`；確認後才用 `-Force` 替換。
- 來源 skill 被刪除時，`-Apply` 會清掉連到本 repo 的 stale junction。
- 完成後用 Codex 的 `/skills` 確認；Codex 會自動偵測 skill 變更。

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
