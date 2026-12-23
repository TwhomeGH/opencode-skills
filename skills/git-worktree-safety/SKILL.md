---
name: git-worktree-safety
description: >-
  建立、檢視與清理 Git worktree 時使用，尤其是教學文件、清理腳本或專案既有
  worktree 指南可能要求 `git worktree remove`、`--force`、`rm -rf`、`git clean`
  或 `reset --hard` 的情況。檢查目標、回收證據與 Git 管理資料的影響範圍。
---

# Git worktree 安全生命週期

## 適用範圍

這個技能處理 **worktree 的建立、檢查、移除與分支收尾**，不是一般檔案清理的完整替代品。

- 清理單一檔案、快取或暫存目錄時，仍以系統回收站為預設。
- 若環境另有「安全清理」規則或技能（以系統回收站為預設、回收失敗不降級為永久刪除），以該規則作為 OS 回收 API 的權威；本技能仍要能獨立運作，不依賴任何特定技能名稱或安裝狀態。
- 不要假設專案已有 worktree 指南；先找、再判斷是否安全。

## 第一步：稽核既有 worktree 文件與腳本

在目標 repo 根目錄執行（用專案現有搜尋工具）：

```text
git worktree remove
worktree remove
--force
git clean
reset --hard
Remove-Item
rm -rf
Shift+Delete
```

同時檢查：

```powershell
git worktree list
git -C <worktree> status --short
git -C <worktree> log --oneline <base>..HEAD
```

把發現分成四類：

| 類型 | 例子 | 風險 |
| --- | --- | --- |
| 直接刪除 worktree | `git worktree remove`、`--force` | 不進回收站，可能丟未提交內容 |
| 直接刪檔案／目錄 | `Remove-Item -Recurse`、`rm -rf` | 不可還原 |
| 直接丟分支 | `git branch -D` | 分支及其 reflog 可能消失，不能保證救援 |
| 沒有 prune | 手動刪目錄後未 `git worktree prune` | Git metadata 殘留 |

**先回報，不要自動大改既有教學。** 若是使用者要求修正，才逐段替換成回收站優先流程；不要把不同專案的慣例硬套進去。

## 建立與移動

建立前確認基底、分支名稱、目標路徑與目前註冊清單，使用 `git worktree add`，避免覆蓋已有目錄或強制重用已檢出分支。建立後在目標核對 HEAD、分支與狀態。移動或暫時離線的目錄不可當作已刪除。

## 移除流程

1. 僅在要求移除時操作。從保留的工作樹執行 `git worktree list --porcelain`，核對實際絕對路徑與所屬倉庫。拒絕主工作樹、鎖定項、歸屬不明、路徑重導或疑似離線項。
2. 檢查暫存區、未提交、未追蹤、忽略檔、子模組及未合併提交，包含 detached HEAD。記錄完整提交識別。若有待保留內容，先確認處置方式與可復原副本，不能假設可重建就能刪除。辨識占用來源，未獲授權不停止服務。
3. 預設整個目錄送系統回收站。用平台可驗證的回收機制，檢查取消、錯誤及實際回收項目。若提示永久移除、結果不明或失敗，立即停止，不重試、不清管理資料。原路徑消失本身不是回收證據。
4. 回收確認後，先執行 `git worktree prune --dry-run --verbose`。這是整個倉庫的操作。若另有候選、狀態可能變動、需保留還原資訊或不能確認範圍，保留管理資料並回報。沒有候選時不必執行。只在授權涵蓋且再次核對僅有預定目標時執行 `git worktree prune`，以清單確認其他工作樹未受影響。
5. 分支預設保留。只有另有刪分支授權、確認合併目標及可恢復性時才考慮 `git branch -d`。拒絕時查明原因，不自動強制刪除。刪分支也會刪其 reflog，其他紀錄未必能救援。需要保留的提交先確保有獨立可用參照。
6. 分開回報回收、管理資料和分支的結果。回收站取回檔案不保證 Git 關聯與索引也能恢復。

`git worktree remove` 不經回收站。即使狀態乾淨也可能含忽略檔。不得把它或強制選項當作回收失敗的替代方案。

## 移動後用 repair，不要 prune

目錄還在、只是換路徑時，從主 repo 執行：

```powershell
git worktree repair <new-path>
git worktree list
git -C <new-path> status --short
```

用 `git worktree list`、實際路徑、HEAD 與 `status` 驗證修復結果。移動後關聯失效時保留管理資料。

## 查證來源

先查 Git 本身，再查線上文件：

```powershell
git worktree -h
git help worktree
git worktree repair -h
```

官方文件：[worktree](https://git-scm.com/docs/git-worktree)、[branch](https://git-scm.com/docs/git-branch)

## 剛 checkout 也可能顯示 modified

Windows 的 CRLF／BOM 可能讓新 worktree 出現只差行尾的 modified：

```powershell
git -C <worktree> diff --ignore-space-at-eol --stat
git -C <worktree> diff --numstat
```

不要因為看到 `M` 就直接 `--force`。先確認不是自己的修改；即使只差行尾，也要核對暫存區與未保存內容，沿用上述移除流程。

## 建議專案文件結構

若專案還沒有 worktree 指南，建議新增 `Docs/development/git-worktree.md`，至少包含：

1. worktree 與 clone 的差別。
2. 建立與 `git worktree list`。
3. 清理前檢查（status、未合併 commit、執行中程序）。
4. 回收證據與失敗停止條件。
5. `git worktree remove`／`--force` 的破壞性。
6. prune、分支刪除、reflog。
7. Windows／macOS／Linux 的回收入口。
8. 一個完整的安全收尾範例。

教學文件若提到 worktree 清理，應連到這份指南，不要各自複製 `git worktree remove`。

## 清理腳本與教學驗收

- 提供唯讀預演，列出目標、變更、占用與影響範圍。預演不應觸發任何修改。
- 覆蓋主工作樹、鎖定、未保存、暫時離線、回收取消及多個待清項目等拒絕案例。
- 驗證腳本遵守上述各步，尤其是確認回收、限制 prune 範圍與保留分支。使用隔離測試資料或模擬回收結果，不在使用者工作樹試刪。
