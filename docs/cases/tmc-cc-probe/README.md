# tmc/cc 在 Windows 的合成會話實驗

2026-12-30。固定 [80fec72d40bc](https://github.com/tmc/cc/tree/80fec72d40bc33403791ee5caf66e8898085cc52)，Windows amd64、Go 1.27.0、CGO 關閉，測試資料由 Python 標準庫合成。建議暫緩直接採用，先確認上游能否解決兩個 Windows 問題。測試程式會輸出未遮罩的完整資料，僅供合成測試，勿接私人紀錄。

## 分層結果

1. 原版 `cmd/cccat` 及只匯入公開根套件的程式都編譯失敗。[ccfs/fs.go](https://github.com/tmc/cc/blob/80fec72d40bc/ccfs/fs.go#L46) 使用 Windows 缺少的 syscall.Flock。即使不呼叫索引功能，根套件仍會編譯這段相依程式。
2. 用 Go overlay 在隔離副本改用 Windows 位元組範圍鎖後可編譯。Codex 可讀，但 OpenCode 絕對及相對路徑都報 SQL logic error: out of memory。只改 [SQLite URI](https://github.com/tmc/cc/blob/80fec72d40bc/internal/opencoderead/database.go) 的路徑為帶前導斜線的正斜線格式，同一資料即可讀取。這是路徑處理的對照證據，沒有做底層驅動根因分析。
3. 兩項替換只為驗證後續能力。未驗證併發鎖、網路磁碟、特殊字元路徑與其他系統，不能直接發布替換版本。

## 公開介面與限制

使用 `ReadFileWithNative`、`WriteNative` 和 `ReadFileFrom`。比較移除 Data 與 Native 後的標準事件、原生匯出及合成輸入。另以套用相同替換的 cccat 核對七個主要案例的成功或失敗及關鍵文字。

| 合成輸入 | 實測及對產品的影響 |
|---|---|
| Codex 七筆 JSONL | 初始限制、修訂、工具配對、壓縮邊界、用量均可辨認。摘要文字在原生匯出可找回。圖片欄位包在工具結果字串內，須解析後分開計量。測試用敏感標記仍可見，必須另做遮罩。 |
| 追加半行、無效整行或未知事件 | 完整讀取遇到前兩者報第八行錯誤。增量讀取兩者均回七筆且無錯，偏移不同，不能靠成功狀態判斷完整性。未知的合法 JSON 可由原生資料找回。 |
| OpenCode 舊表、v2 分開讀 | 分別得到 5、6 筆，使用者修訂與工具結果可定位。v2 壓縮成功及失敗都成為邊界，失敗有 isApiErrorMessage，具體原因須查原生匯出。額外放在 session_part.call_id 欄位、未包含在 JSON 的辨識標記在兩種結果都未出現。匯出無法取代原資料庫。 |
| 同庫兩代資料 | v2 可讀，但指定只存在舊表的會話回報找不到。[資料表選擇](https://github.com/tmc/cc/blob/80fec72d40bc/internal/opencoderead/database.go#L60) 優先 v2。需先查覆蓋範圍，不能把舊會話算成零。 |
| 同一份 v2 改名 backup.db | 帶會話選擇符時找不到檔案。應顯式辨識格式，不能要求使用者重新命名正式資料庫。 |
| v2 持續連線且有 WAL | 可見已提交的新文字。七個主要案例比較前後主檔 SHA-256，未發現主檔改動。未證明所有附屬檔及存取時間均不變。 |

## 成本

兩項替換後，基本測試程式在依賴已下載、編譯快取空白時建置 28.16 秒，重建 1.12 秒，各一次。加入增量 API 後的測試檔為 8,278,528 bytes，cccat 為 8,338,432 bytes，兩者是替代入口。測試時只把 probe.exe 複製到臨時案例目錄，使用空 PATH 和隔離的使用者目錄。Python 只負責造樣本和比對，不由 exe 啟動。未在全新 Windows 虛擬機測試。

基本程式的 Go 建置資訊列出 tmc/cc 與 10 個間接模組。11 個模組壓縮檔共 65,192,762 bytes，其中 SQLite 與 libc 約占 92%。這是建置端快取，並非用戶下載量。未測整套工具、大型會話、峰值記憶體、完全禁止網路或發行簽署。上游採 MIT，散布前還需核對相依套件授權。

## 重現方式

只在新建的測試目錄操作。下列 PowerShell 範例從本文件所在目錄起步，需 Go 和 Python，首次下載會連網。不要在此目錄執行 go mod tidy 或將第三方來源加入 Git。

```powershell
$lab = New-Item -ItemType Directory -Path "../../../_tmp/cc-$([guid]::NewGuid())" -ErrorAction Stop
Copy-Item main.go,go.mod,go.sum,overlay.py,test.py,fixtures.py -Destination $lab.FullName
Set-Location $lab.FullName
$env:GOWORK='off'
$env:GOTOOLCHAIN='local'
$env:CGO_ENABLED='0'
$env:GOPATH="$PWD/gopath"
$env:GOMODCACHE="$PWD/mod"
$env:GOCACHE="$PWD/cache"
go mod download
go mod verify
$src = go list -m -f '{{.Dir}}' github.com/tmc/cc
if (!$src) { throw 'Missing pinned module' }
go build -o stock.exe .
# 僅在確認上游仍缺 Windows 檔案鎖支援後，做隔離對照
Copy-Item -Recurse -LiteralPath $src -Destination upstream
go mod edit '-replace=github.com/tmc/cc=./upstream'
python -B overlay.py
go build -overlay overlay.json -trimpath -buildvcs=false -ldflags '-s -w' -o probe.exe .
go build -overlay overlay.json -trimpath -buildvcs=false -ldflags '-s -w' -o cccat.exe github.com/tmc/cc/cmd/cccat
python -B test.py
```

這是行為快照。測試刻意檢查已知失敗，升版後若失敗消失，應重新審查預期。不要把測試腳本正常結束解讀為產品驗收全數通過。

## 同源直接讀取對照

2026-12-30 將資料產生器抽至 [fixtures.py](fixtures.py)。兩套測試各自建立相同邏輯輸入，使用上次已套用兩項 Windows 替換的 probe.exe 和 cccat.exe 重跑對照。資料表只模擬所需欄位，不代表完整宿主資料庫。未讀取真實會話。

從此目錄執行 `python -B -S test_direct.py` 即可重跑直接讀取的五組測試。需要有 sqlite3 的 Python，不需要第三方套件、Go 或上述兩個執行檔。測試目錄需可寫以建立及回收合成檔案。[direct.py](direct.py) 僅供受信任的合成資料實驗，不是可直接交給使用者的私密會話工具。

| 證據 | tmc/cc 實驗版 | 直接讀取 |
|---|---|---|
| 七筆 Codex 訊息、工具配對與媒體 | 標準化輸出保留工具關聯，圖片混在結果字串，摘要需查原生匯出 | 保留每行位元組位置與原始物件，圖片類型、壓縮文字及用量可直接分取 |
| 同一尾端的半行、完整壞行、未知類型 | 完整讀取前兩種報錯，增量介面都回七筆，未知類型可保留 | 半行不推進游標，完整壞行附位置並標 invalid，未知物件保留。額外驗證半行補齊後僅回一次 |
| 舊版與 v2 分開 | 皆可讀，標準化失敗旗標與原生錯誤文字需對照 | 保留表名、訊息 ID、片段鍵、獨立 call_id、壓縮狀態及錯誤原因 |
| 混合庫、改名備份 | v2 可讀，混合庫的舊會話與改名備份各失敗一次 | 兩代及改名備份均可讀。同 ID 同時存在時拒絕猜測，指定世代後才選取 |
| WAL | 讀到已提交更新 | 讀到已提交更新，額外驗證未提交不可見、同序號片段改寫、插入和撤回 |

直接讀取的額外案例未在 Go 端逐項測試，不能據此推斷上游缺少相應能力。兩邊主要案例均核對來源主檔雜湊，未發現變更。未驗證附屬檔案完全不變。

### 適用範圍

- JSONL 在追蹤模式等待換行，單次預設 64 筆、每行 64 KiB。超長完整行只回位置及 oversize，無法藉此還原其內容。尾端尚未完成的超長行可能被多次掃描。游標檢查檔案身分與前 256 bytes，無法識別更早位置的所有原地修改。
- SQLite 每次以唯讀交易重讀選定會話，比較兩份記憶體快照。回傳的差異是增量，讀取成本仍隨會話大小成長。無法保證捕捉輪詢間所有短暫變化。尚未處理所有 schema、內嵌資料和大型欄位。
- 兩條路線都沒有完成正式的授權、遮罩、跨宿主語意對齊或大規模量測。直接讀取傳回原始物件，不能直接送給模型。優先保留直接讀取作證據基準，下一步用相同資料規模比較讀取成本和發行方案。
