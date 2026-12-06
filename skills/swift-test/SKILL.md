---
name: swift-test
description: >-
  只在任務是 Swift 編譯、swift test、xcodebuild 測試，或出現 Swift 編譯器／工具鏈錯誤時使用。
  不要因為檔案副檔名是 .swift 就觸發；讀取、修改或 review Swift 原始碼不需要本技能。
  非 macOS 且專案依賴 Apple 專屬 framework 時，只做靜態檢查並明確標記無法執行。
---

# Swift 測試技能

## 何時使用

- 使用者要求 build、test、compile Swift 專案。
- 出現 Swift 編譯錯誤、link error、測試失敗或 toolchain 問題。
- 需要判斷某個 Swift 專案在目前機器上能不能編譯／測試。

## 不適用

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
   - `swift --version`
   - macOS 才檢查 `xcodebuild -version`
   - 找不到工具鏈時回報缺少什麼，不要假裝已測試。
3. 選最小可驗證指令：
   - SwiftPM：`swift build`，成功後再 `swift test`；可用 `--filter` 只跑相關測試。
   - Xcode：`xcodebuild -list` 找 scheme，再 `xcodebuild test -scheme <name> -destination <dest>`。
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
