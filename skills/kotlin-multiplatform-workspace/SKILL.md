---
name: kotlin-multiplatform-workspace
description: >-
  辨識 Kotlin Multiplatform（KMP）建置邊界、模組、target 與 source set，或縮小其搜尋範圍時使用。
  僅出現 Kotlin、Android 或 Gradle 不足以判定為多平台專案。
---

# Kotlin Multiplatform 工作區

1. 先看指定位置、工作目錄與倉庫邊界。從目標模組向上定位 Gradle settings 與建置入口，涵蓋 Kotlin DSL 和 Groovy DSL。多個建置、子專案或 included build 各自核對，Git 根目錄不一定是建置根目錄。
2. 從生效的外掛確認多平台能力。遇到 alias 時查對應 version catalog，遇到慣例外掛時追到建置邏輯。僅宣告而未套用的外掛或單一目錄名稱不能證明模組類型。
3. 核對實際啟用的 target、source set 相依關係、自訂來源目錄和測試。從本次目標與共享來源開始，依消費關係擴大。不能假定所有平台或預設目錄都存在。
4. 證據不足時標記未知，候選影響決策時問目標模組。避免掃描家目錄或整個磁碟。若是一般單平台專案，回到該建置的慣例。
