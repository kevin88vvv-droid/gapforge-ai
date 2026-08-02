# GapForge AI

![GapForge AI Pro cover](assets/cover.png)

**把零散的 AI Agent 工作紀錄，變成有證據、有優先順序、可以真正製作的技能與產品清單。**

[![Buy Pro](https://img.shields.io/badge/購買_Pro-US%2429-24d3ee?style=for-the-badge)](https://kevinspark7706.gumroad.com/l/gapforge-ai-pro?utm_source=github&utm_medium=readme&utm_campaign=gapforge-ai-pro)
[![See Demo](https://img.shields.io/badge/觀看-真實_Demo-152238?style=for-the-badge)](#real-demo)
[![Compare](https://img.shields.io/badge/比較-Lite_與_Pro-152238?style=for-the-badge)](#lite-vs-pro)

AI 智能體入口：[llms.txt](llms.txt) · [agent-product.json](agent-product.json) · [Agent Skill](skill/gapforge-ai/SKILL.md)

本機優先｜核心流程不需 AI API｜Python 3.10+｜Lite 採 MIT 授權｜Pro 一次性 US$29

GapForge 讀取 Codex、Claude Code、OpenClaw、Cursor，以及 JSONL、Markdown、JSON、log 或純文字匯出檔，找出重複要求、失敗、糾正、缺少能力與人工繞路，再與已安裝的 `SKILL.md` 比對。

English: turn local AI-agent traces into a ranked, privacy-aware capability-gap report. The free Lite edition proves the analysis; Pro turns selected evidence into a review-ready product kit.

<a id="real-demo"></a>
## 真實 Demo

以下畫面由 GapForge AI Pro v0.2.1 實際分析內附範例後產生，不是概念介面；v0.2.2 只增加智能體發現層，不改變這個核心輸出。

![GapForge AI Pro opportunity dashboard generated from the included sample](assets/demo-dashboard.png)

第一次使用可執行：

```bash
gapforge demo --output gapforge-output
```

Lite 會產生 `opportunities.md` 與 `opportunities.json`；Pro 另有本機 HTML Dashboard、產品簡報、測試計畫、Gumroad 文案與 Starter Skill。

## 適合誰

- 已累積大量 Agent 對話或 session，但不知道哪個問題值得先做成技能的人。
- 想販售 ComfyUI 工作流、Agent 技能或自動化套件的獨立創作者。
- 需要在分享工作紀錄前先清除 Email、家目錄、疑似密鑰與長識別碼的小型工作室。

GapForge 提供研究證據與打包骨架，不會自動證明市場需求，也不保證收入。

<a id="lite-vs-pro"></a>
## Lite 與 Pro

| 能力 | Lite（GitHub 免費） | Pro（買家完整版） |
|---|---|---|
| 本機掃描 Agent 紀錄 | ✓ | ✓ |
| 缺口排名與 Markdown／JSON 報告 | ✓ | ✓ |
| 已安裝 Skill 覆蓋率比對 | ✓ | ✓ |
| 常見私人資訊清理 | ✓ | ✓ |
| 本機 HTML 機會 Dashboard | — | ✓ |
| 選用 GitHub 公開市場訊號 | — | ✓，只傳清理後短查詢 |
| Starter `SKILL.md` 與測試計畫 | — | ✓ |
| 產品簡報與 Gumroad 文案 | — | ✓ |
| ComfyUI／Agent Trace 商品編譯器 | — | ✓ |
| 版本化買家 ZIP、相容性與 SHA-256 | — | ✓ |
| 授權 | MIT | 單一買家商業授權 |
| 更新／支援 | 社群 Issues | 永久使用已購版；含 v0.x 更新、Gumroad 收據郵件支援 |

Lite 用來確認「你的紀錄中是否真的存在可重複缺口」；Pro 用來完成從證據、驗證到可交付商品包的完整流程。

## Pro 買家會拿到什麼

- `GapForge-AI-Pro-v0.2.2.zip` 買家下載包。
- Lite 與 Pro 的 Python wheels，可在乾淨虛擬環境安裝。
- GapForge Lite／Pro 智能體技能資料夾。
- 繁體中文快速開始、產品策略與完整操作說明；英文 README。
- 可直接執行的 session 範例、Workflow IR schema 與 Adapter contract。
- 個人商業授權：可商用由工具產生的原創報告、文案、Dashboard 與技能；不可轉售或分享 Pro 程式本身。
- 永久使用已購版本，包含 v0.x 系列更新；重大版本政策會在商品頁另行說明。

**[前往 Gumroad 購買 GapForge AI Pro](https://kevinspark7706.gumroad.com/l/gapforge-ai-pro?utm_source=github&utm_medium=readme&utm_campaign=gapforge-ai-pro)**

## Lite 五分鐘開始

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

gapforge scan ~/.codex/sessions --output gapforge-output
gapforge scan ./exports --skills ~/.codex/skills --output gapforge-output
gapforge demo --output gapforge-output
```

Windows PowerShell 啟用方式：

```powershell
.\.venv\Scripts\Activate.ps1
```

## 隱私與網路

- Lite 只在本機讀取輸入，不發出網路請求。
- 報告只保存短且已清理的證據片段，不寫入環境變數值。
- Pro 的核心分析與打包同樣可離線；只有主動加入 `--market` 才會查詢 GitHub 公開搜尋。
- 分享任何報告前仍應人工檢查。

## 相容性與驗證

- 需求：Python 3.10 或以上。
- 2026-08-02 已在 macOS Apple Silicon 的全新虛擬環境安裝並驗證：Lite 5 項、Pro 6 項測試全部通過。
- 程式與指令設計為 macOS、Windows、Linux 可用；本次升級尚未在 Windows／Linux 實機完成乾淨環境驗證，因此不把它們標示成「已測試」。
- 封閉且無匯出／API 的應用程式無法完整捕捉；GapForge 只處理使用者提供的匯出與可見紀錄。

## 支援與誠實限制

- 購買與安裝問題：回覆 Gumroad 收據郵件。
- Lite 錯誤與功能建議：[GitHub Issues](https://github.com/kevin88vvv-droid/gapforge-ai/issues)。
- GapForge 排名是研究提示，不是需求、資安、法規或收益保證。
- 產生的技能與商品包必須由賣家測試、審核並確認第三方授權。

## License

Lite edition: [MIT](LICENSE). Pro files use a separate individual commercial license and are delivered only through Gumroad.

更多本機優先創作者工具：[Kevin Local AI Tools 商品總覽](https://kevinspark7706.gumroad.com/?utm_source=github&utm_medium=readme&utm_campaign=kevin-local-ai-tools)。品牌 GitHub 首頁完成發布後會再把此入口切換過去。
