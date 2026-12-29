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

## 第二版受限回讀

`readback.py` 獨立驗證指定會話內的一次文字查詢，保留第一版追蹤實驗供比較。在本目錄執行 `python -B -S -m unittest -v test_direct test_readback`。只使用 Python 標準庫和測試建立的合成資料，不需要 MCP、MemoryKit 或外部服務。

宿主以明確檔案、會話、格式、搜尋詞、授權回呼和 Budget 建立 Readback，保留物件。首次呼叫 `page()`，後續將回傳的 next 交給同一物件的 `page(next)`。每張票只能用一次。即使 hits 為空也要檢查 next 和 gaps，缺漏不能當作查無資料。位置由來源記錄、欄位序號和遮罩後的字元偏移組成。

合成單筆文字約 370 萬字元，每頁限一筆命中、120 字元、單行 90 字元、完整 UTF-8 JSON 320 bytes。兩端依序找回位置 1800000、1800402、3700404。

| 來源 | 第 1 頁 bytes | 第 2 頁 bytes | 第 3 頁 bytes |
| --- | ---: | ---: | ---: |
| Codex JSONL | 250 | 248 | 221 |
| OpenCode SQLite | 254 | 252 | 225 |

限制與後續驗收

- 預設每頁 4096 bytes、最多三處命中、檢查最多 64 筆，單筆上限 8 MiB。單筆可能整筆解碼，續查可能重讀。累計輸出另由 OutputMeter 控制。
- 僅選取指定文字欄位，搜尋及裁切前遮罩已知憑證格式。未標記個資和未知格式仍可能外露。只適用可信合成資料。
- 宿主可呼叫 `revoke()` 或讓授權回呼拒絕。讀取中和交付前重查，已交付內容無法收回。這是協作式控制，沒有作業系統隔離。
- 偵測到檔案或 SQLite WAL 狀態變動時須重新查詢，包含追加資料。檔案屬性不能識別所有原地修改。續查票不跨程序保存。

## 活躍會話

在本目錄執行 `python -B -S -m unittest test_direct test_readback test_active` 和 `python -B -S bench_active.py`。只需標準庫。寫入端只操作臨時合成資料。

六輪逐次追加後逐筆核對重查結果，再等長覆寫 JSONL 文字與更新 SQLite WAL 資料列。另在讀取中插入寫入，驗證拒絕交付。宿主切換授權後，舊票不能在新會話使用。變動偵測依賴檔案屬性，持續寫入可能使查詢反覆失效，沒有保證即時追蹤或恰好交付一次。

宿主為同一任務建立一個 `meter = OutputMeter(limit=65536)`，每次重查或切換時傳入 `Readback(..., meter=meter)`。省略時每個實例各有 64 KiB。只計成功交付的完整 JSON 位元組，含重查重複內容。整頁放不下時拒絕該頁並關閉讀取器，宿主收到 OutputLimit 應停止。僅適用循序呼叫，不限制 CPU、讀入量或模型 token。

本機合成測量每輪先追加一筆，再重查三個命中，每頁一筆，包含一筆約 370 萬字元的文字。建檔和寫入不計時。耗時及 tracemalloc 各跑六輪，耗時包含建立讀取器及解析回應。峰值僅涵蓋 Python 追蹤的配置，不含完整程序和 SQLite 原生記憶體。

| 來源 | 耗時最小／中位／最大 ms | 最大配置峰值 MiB | 六輪累計 bytes |
| --- | --- | ---: | ---: |
| JSONL | 563.31 / 600.39 / 666.81 | 17.78 | 6282 |
| SQLite WAL | 582.28 / 690.01 / 815.99 | 14.13 | 6444 |

## 單檔比較

Windows x64，每個入口先讀小型合成 JSONL，再讀 v2 SQLite，各啟動六個新程序。清空 PATH，使用臨時使用者目錄。從建程序前計時至找到 FIX_LATER 並回傳 PID，不含退出清理。未清系統快取，只有 JSONL 第一輪是複製後首啟。工作集取回報時 GetProcessMemoryInfo 的 PeakWorkingSetSize，再取六輪最大值。

| 入口 | bytes | JSONL 首次／中位 ms | SQLite 首次／中位 ms | 讀取程序峰值 MiB（JSONL／SQLite） |
| --- | ---: | ---: | ---: | ---: |
| 精簡 Go | 7098368 | 410.82 / 30.60 | 41.08 / 35.69 | 12.89 / 14.02 |
| tmc/cc 加兩項替換 | 8233472 | 363.09 / 36.85 | 41.03 / 41.45 | 15.25 / 16.29 |
| Python 3.15.3 + PyInstaller 6.22.3 | 11378798 | 651.36 / 516.51 | 587.57 / 572.32 | 25.33 / 29.43 |

Python 啟動器另為 11.41 / 11.39 MiB，峰值時點不同，不能直接加總。單檔需解包。Go 兩版都使用純 Go SQLite，建置資訊分別列出 10、11 個依賴模組。打包工具只用於建置端，尚未在乾淨機器驗證，也未簽署。

精簡 Go 只解析合成 JSONL 或 v2 message 並搜尋固定字串。tmc/cc 讀完整事件並序列化後搜尋，仍需維護 Windows 替換。Python 使用完整 Readback 一頁。這些差異使數據只適合評估發行與啟動成本。保留 Python 作行為基準，先以相同授權、遮罩、預算及續查測試驗收 Go 再決定產品方案。入口只供合成資料使用。

重現時沿用上方隔離建置步驟至產生 overlay.json。另將 distribution 目錄及 readback.py 複製到實驗目錄。以下在實驗目錄內使用隔離的打包依賴。

```powershell
go build -trimpath -buildvcs=false -ldflags '-s -w' -o lean.exe ./distribution
go build -overlay overlay.json -tags ccprobe -trimpath -buildvcs=false -ldflags '-s -w' -o cc.exe ./distribution
python -m pip install --target pack pyinstaller==6.22.3
$env:PYTHONPATH="$PWD/pack"
$env:PYINSTALLER_CONFIG_DIR="$PWD/pycache"
python -B -m PyInstaller --onefile --noupx --paths . --distpath . distribution/pyprobe.py
```

回到本文件所在目錄，執行 `python -B -S bench_distribution.py $lab.FullName`。只傳入自己建置的實驗目錄，工具會執行其中三個程式。

## Go 受限回讀對照

`bounded/` 沿用同一 Go 模組的 SQLite 驅動，不匯入 tmc/cc，不需要 overlay。Go 核心按授權讀取指定會話，先遮罩再搜尋，按 Unicode 字元定位和局部裁切，按 UTF-8 JSON 大小扣款。測試驅動只接受工作目錄內的檔名，由可信父程序指定會話與撤權時點。其標準輸入可以建立新授權，不能直接暴露給模型或不可信呼叫者。程序退出後預算和票證都不保留。

Windows x64 在本目錄重跑，使用現有 Go 模組及 Python 標準庫。以下將執行檔放入上方建立的隔離目錄。

```powershell
$env:CGO_ENABLED='0'
go test -count=1 ./bounded
go vet ./bounded
go build -trimpath -buildvcs=false -ldflags '-s -w' -o "$lab/bounded.exe" ./bounded
python -B -S compare_bounded.py "$lab/bounded.exe"
```

審查時發現 Go 結構解碼會把 ID 視為 id，可能誤認會話。改為精確比對小寫欄位，TestExactSessionField 已由失敗轉為通過。修正後單檔 7,265,280 bytes。跨語言比較忽略隨機票值，核對有無下一頁、命中欄位、字元位置、裁切、文字與缺漏。另驗證票證誤用、撤權、預算邊界、六輪追加、等長改寫及切換。Go 單元測試涵蓋交付前撤權、讀取時改寫與憑證空白字元。這些結果只涵蓋合成樣本，兩種正規表示式的 Unicode 詞界、JSON 轉義與異常資料仍可能有差異。

| 來源 | 小型 | 活躍重查 | 大型純文字 | 大型含密碼欄位 |
| --- | ---: | ---: | ---: | ---: |
| JSONL | 52.88 / 13.57 | 58.91 / 15.25 | 186.52 / 29.62 | 1012.44 / 43.32 |
| SQLite | 55.08 / 14.80 | 75.07 / 18.49 | 183.25 / 41.98 | 948.46 / 49.71 |

每格是耗時中位數 ms／最大程序工作集峰值 MiB。活躍欄使用同一程序，六次追加和一次改寫後重查，含父程序建立對照讀取器及管線往返。其餘每格六個新程序，從啟動至全部頁面比對完畢，事先產生 Python 預期值。小型首輪各 45.47、56.43 ms，未清系統快取。大型用 370 萬字元三頁，另在尾端加入合成密碼，觸發完整遮罩。不可直接與 tracemalloc 或只回 PID 的入口比較。

Go 保留為單檔候選。大型純文字可跳過不可能命中的遮罩規則，含分隔符時仍可能逐頁重掃。下一步先在真實文字結構的合成樣本驗證遮罩和重讀成本，再決定是否獨立發行。沒有接觸私人會話、啟用視窗或新增必要服務。
