# 匯出 changelogkit 唯讀靜態站並部署到 GitHub Pages。
# 前置：repo Settings → Pages → Source 選「GitHub Actions」。
name: "Pages"

on:
  push:
    branches: [<BRANCH>]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write
  actions: read # deploy-pages 需要查詢本次 run 的 artifact

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v7
        with:
          fetch-depth: 0 # 需要完整歷史才能列 commits 與 diff

      - name: Set up Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.12"

      # changelogkit 已發布到 PyPI；預設裝最新版。
      # 需要可重現的建置時，在 repo 變數設定 CHANGELOGKIT_REF=<version>（可帶 v）。
      - name: Install changelogkit
        env:
          CHANGELOGKIT_REF: ${{ vars.CHANGELOGKIT_REF }}
        run: |
          ref="${CHANGELOGKIT_REF:-}"
          if [ -n "$ref" ]; then
            version="${ref#v}"
            python -m pip install "changelogkit==$version"
          else
            python -m pip install --upgrade changelogkit
          fi
          changelogkit --version

      - name: Export static site
        env:
          # GITHUB_TOKEN 不是 Actions 預設環境變數；Workflow 健康檢查需要它。
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: changelogkit --locale zh-TW export _site --branch <BRANCH>

      - name: Configure Pages
        uses: actions/configure-pages@v6

      - name: Upload Pages artifact
        uses: actions/upload-pages-artifact@v5
        with:
          path: _site

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      # GitHub artifact API 可能短暫延遲；上傳成功後 deploy-pages 仍可能查到 0 筆。
      # 先確認 github-pages artifact 可見，再部署。
      - name: Wait for Pages artifact
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          for attempt in $(seq 1 20); do
            count=$(gh api "repos/${GITHUB_REPOSITORY}/actions/runs/${GITHUB_RUN_ID}/artifacts?name=github-pages" --jq '.total_count' 2>/dev/null || true)
            if [ "${count:-0}" -gt 0 ]; then
              echo "github-pages artifact visible"
              exit 0
            fi
            sleep 3
          done
          echo "github-pages artifact not visible after retries" >&2
          exit 1

      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v5
