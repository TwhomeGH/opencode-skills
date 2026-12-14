# LM Studio：唯讀探測與無工具派工

查核日期：2026-12-10。依據：LM Studio 官方 REST 文件；本文件尚未代表任何本機服務或模型實測通過。API 與能力須依實際安裝版本重查，不從新文件推論舊版支援。

## 1. 唯讀探測

- 先取得已授權的 endpoint：使用者指定、現有專案設定，或本機程序／監聽狀態的證據。README 範例位址不是現行設定；不要掃 LAN、猜其他埠或讀出整份含秘密的設定。
- 僅探測已核對的服務。loopback 必須相對執行位置判斷，容器、WSL、SSH 中的 localhost 不一定是使用者桌面。跨主機 endpoint 不得當成「本機資料未外流」。
- 設定有限連線／讀取逾時，禁止自動跟隨至未核對主機的 redirect。認證需要時使用已授權的憑證，不輸出 token、不猜測或關閉認證。
- v1 可用時使用 `GET /api/v1/models`。官方模型清單區分模型 type 與 loaded_instances；清單有模型不等於已載入，也不能把 embedding 模型當聊天模型。[模型清單](https://lmstudio.ai/docs/developer/rest/list)
- 官方自 0.4.0 提供原生 `/api/v1/*`；舊版依實際版本選官方對應 API。僅有相容 `/v1/models` 回應不保證可得完整載入與能力資訊，不足時標未知。[REST 版本入口](https://lmstudio.ai/docs/developer/rest)
- 區分：未找到安裝證據、程序存在但服務未啟動、連線失敗、401／403、路由不支援、清單為空、有模型未載入、已有載入實例。單一 HTTP 錯誤不能判定未安裝。
- 此階段不呼叫 chat、download、load、unload，不啟動／重啟服務或修改設定。回報能力清單與下一階段所需條件，不把探測成功當推論通過。

## 2. 最小推論

- 只有本次授權涵蓋推論與輸入資料時執行；已有明確授權不重問。第一輪使用短合成資料、單請求，不傳私人專案內容。
- 優先選已載入且適合任務的模型，記錄精確識別。官方指出 chat 可能自動載入模型；探測與推論之間也可能卸載。若沒有載入授權，須確認當前版本有可落實的禁止自動載入機制，否則停止而非假設 GET 清單能保證無載入副作用。[Quickstart](https://lmstudio.ai/docs/developer/rest/quickstart)
- 依選定端點的版本化 schema 準備請求，不把原生 chat 的 input／system_prompt 與相容 chat completions 的 messages 混用。核對輸出 token 上限、上下文與逾時參數，無法支援時如實限制。
- 原生 `POST /api/v1/chat` 可搭配 integrations；第一輪不提供任何工具或 MCP integration，也不沿用其他任務的 stateful chat ID。不下載模型、不卸載使用者模型來騰出空間。[Chat schema](https://lmstudio.ai/docs/developer/rest/chat)
- 回應只有候選文字／資料；即使模型提出 tool call，也不執行。由主代理比對預期答案，確認格式、缺失值與捏造情況。
- 逾時後不要自動重送；先確認伺服器是否仍在生成。沒有可用取消／狀態證據則回報未知，不能宣稱已停止 GPU 工作。

## 3. 受控派工實驗

最小推論通過後，按 [委派契約](../delegation-contract.md) 傳送必要且已授權的片段，按 [驗收](../evaluation.md) 記錄結果與整合成本。第一版仍只回傳建議，不授予寫檔、shell、網路或遞迴派工。

增加模型載入、工具能力、並行或遠端後端是新的範圍決策，先明確說明所需動作與驗收。未驗證效益前不自動將所有任務導向本機模型；不可用時繼續主代理可完成的工作。
