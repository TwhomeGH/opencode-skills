# Git 追蹤與忽略

查核日期：2026-12-04。依據為 Git 官方文件；以下為語意查核，未在使用者專案執行取消追蹤或旗標變更。實際命令先核對 Git 版本、repo 與精確路徑。

## 先讀狀態再決定

可使用 `git status --short -- <path>`、`git ls-files -- <path>`、`git diff --cached -- <path>` 判斷追蹤與暫存狀態；用 `git check-ignore -v -- <path>` 查未追蹤檔案命中的忽略規則。未命中忽略規則不等於沒有被追蹤。

| 狀態與目的 | 適用方式 | 注意事項 |
|---|---|---|
| 未追蹤產物，團隊都不需提交 | 精確 `.gitignore` 規則 | 不影響已追蹤檔案，不搬動工作區檔案 |
| 未追蹤產物，只有本機需排除 | repo 的 `info/exclude` | 不是共享設定；可用 `git rev-parse --git-path info/exclude` 找實際位置，不假設 .git 是目錄 |
| 只是誤暫存，保留工作區修改 | 有 HEAD 時 `git restore --staged -- <path>` | 只取消暫存；不得省略 --staged 或加 --worktree，避免改動工作區內容 |
| 已追蹤，已決定退出版本控制 | `git rm --cached -- <path>` 並加適用忽略規則 | 下一筆提交會記錄移除，本機工作區檔案保留，歷史仍有內容；先確認這是使用者要的追蹤變更 |
| 已追蹤，只有本機設定不同 | 採設定範本與被忽略的本機覆寫檔 | 須符合程式既有設定機制，不擅自修改應用程式架構 |

沒有初始提交的 repo 不直接套用以 HEAD 為來源的 restore；先確認索引與檔案內容，再選符合該狀態的取消暫存方式。命令失敗不能追加 -f 或擴大到整個 repo。Git 忽略只處理版本控制選取，不是檔案存取控制，也不是防止其他工具清理的保護。

官方依據：[gitignore](https://git-scm.com/docs/gitignore)、[git restore](https://git-scm.com/docs/git-restore)、[git rm --cached](https://git-scm.com/docs/git-rm#Documentation/git-rm.txt---cached)。

## assume-unchanged 與 skip-worktree 的界線

- `git update-index --assume-unchanged -- <path>` 是告知 Git 可假設工作區檔案未變，以減少檢查；檔案仍在索引內，並未停止追蹤。它不是「保證不提交本機修改」的機制，也不會取消已暫存變更。
- `git update-index --no-assume-unchanged -- <path>` 取消該假設，恢復正常檢查，不還原或刪除工作區內容。旗標屬本機索引狀態，不會像 .gitignore 一樣隨提交分享。
- `skip-worktree` 主要服務稀疏工作樹需求，也不能當作一般本機修改忽略方案。官方 Notes 明確指出兩者都不應用來達成忽略已追蹤檔案修改的需求。
- 不為讓 status 看起來乾淨而自動設置任一旗標。使用者明確要求時，先說明實際作用、記錄精確路徑及解除方式，避免將旗標偽裝成專案忽略規則。

官方依據：[git update-index：Assume unchanged、Skip-worktree 與 Notes](https://git-scm.com/docs/git-update-index#_notes)。
