---
name: swift-test
description: >-
  Swift 建置、測試及工具鏈排錯，或 Apple 平台專案涉及 target、依賴解析、SDK 可用性、共享行為與跨平台驗證時使用。
  單純出現 .swift 副檔名不觸發。
---

# Swift 與 Apple 開發及測試

## 依任務選擇範圍

- 單一建置或測試問題直接進入下方流程。純設計或審查可只做來源與影響分析。
- 涉及依賴或多個目標時，讀 [來源與平台判斷](references/apple-scope.md)。先辨識本次目標、有效設定與可維護來源。預設排除建置快取，來源仍有歧義且會影響修改時先問。
- 由變更點追到實際消費者，依共用契約與平台差異分段修改。逐項回報已驗證範圍與缺口。大量閱讀前先限定來源與輸出，獨立複核按需分工。重用相同目標與設定下仍有效的檢查結果。

## 何時進入建置流程

- 使用者要求 build、test、compile Swift 專案。
- 出現 Swift 編譯錯誤、link error、測試失敗或 toolchain 問題。
- 需要判斷某個 Swift 專案在目前機器上能不能編譯／測試。

## 不必啟動建置的情況

- 只是讀取、修改或 review `.swift` 檔案。
- 路徑不存在、shell 語法錯誤、工具 timeout、權限錯誤。
- 一般找檔案、架構說明或非 Swift 的測試。

這些情況先處理原始問題，不要把 `.swift` 副檔名當成觸發條件。

## 流程

1. 確認專案型態與根目錄：
   - `Package.swift`：SwiftPM
   - `.xcodeproj`／`.xcworkspace`：Xcode
   - `Podfile`：CocoaPods；先確認 workspace
2. 確認平台與工具鏈：
   - 涉及 Swift 時檢查 `swift --version`，其他語言依專案工具鏈判斷。
   - macOS 才檢查 `xcodebuild -version`
   - 找不到工具鏈時回報缺少什麼，不要假裝已測試。
3. 選最小可驗證指令：
   - 優先沿用專案既有驗證入口，區分只建置、測試與執行。先確認目的平台及可用的測試目標。
   - SwiftPM：依任務選 `swift build` 或 `swift test`，可用 `--filter` 限定測試。
   - Xcode：指定生效的 workspace 或 project，必要時用 `xcodebuild -list` 查 scheme。依 scheme 支援的 action 與 destination 選 build 或 test。
   - 不確定套件結構時先用 `swift package describe`。
4. 非 macOS 的判斷：
   - Swift server／CLI 專案可能可以編譯。
   - 依賴 `AVFoundation`、`CoreMedia`、`UIKit`、`AppKit`、`Metal`、`VideoToolbox` 等 Apple framework 的專案，非 macOS 只能做靜態檢查。
   - 靜態檢查要明確寫出「未執行編譯／測試」，不要回報 pass。
5. 失敗分類：
   - 路徑／工作目錄錯誤
   - 工具鏈或 SDK 缺少
   - 套件解析／依賴問題
   - 編譯錯誤
   - 測試 assertion 失敗
   - 環境或平台限制
6. 回報：
   - 實際執行的指令
   - exit code
   - 第一個可操作的錯誤
   - 哪些項目沒有執行，以及原因

## 邊界

- build 失敗時不要直接跑整套測試。
- 不主動清除 build cache、刪除 DerivedData 或修改專案設定。
- 不安裝 Swift／Xcode 工具鏈；先取得使用者同意。
- 不把非 macOS 的靜態檢查描述成完整的 Swift 測試。
