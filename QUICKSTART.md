# 快速啟動指引 (極簡版)

只要啟動下列 3 個核心服務 + (選用) 職缺爬蟲腳本。
請依序執行指令，確保前端與後端都正常運作。

## 需要啟動的檔案與埠號
| 角色 | 檔案 | 埠號 | 必要性 |
|------|------|------|--------|
| 前端 Vue | `npm run serve` (專案根目錄下) | 8080 | 必要 |
| 壓力分析後端 | `server/app.py` | 5001 | 必要 (離職風險/構面分析) |
| 聊天暫存後端 | `server/chat_server.py` | 5000 | 必要 (彙整文字後呼叫分析) |
| 104 職缺爬蟲 API | `104爬蟲/104_scroll_api.py` | 5003 | **必要** (職缺搜尋功能) |

---
## 啟動步驟 (Windows PowerShell)
```powershell
# 1. 前端
cd 前端\vue-demo
npm install   # 只需第一次
npm run serve

# 2. 壓力分析服務 (新開一個視窗)
cd 前端\vue-demo\server
python app.py

# 3. 聊天暫存服務 (再開一個視窗)
cd 前端\vue-demo\server
python chat_server.py

# 4. 職缺爬蟲 API 服務 (再開一個視窗) ⚠️ 必要！
cd 104爬蟲
python 104_scroll_api.py
```

---
## 最基本檢查
```powershell
# 前端是否啟動
# 瀏覽器開 http://localhost:8080

# 後端是否啟動
curl http://127.0.0.1:5001/      # 應回傳 online JSON
curl -X POST http://127.0.0.1:5000/chat -H "Content-Type: application/json" -d '{"message":"測試"}'
```

---
## 環境變數 (OpenAI)
請在啟動前設定：
```powershell
$env:OPENAI_API_KEY="你的金鑰"
```
並於 `app.py` 確認使用：
```python
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
```

---
## 如果要一次啟動三個服務
可建立 `start_all.bat`：
```batch
@echo off
start "frontend" cmd /k "cd 前端\vue-demo && npm run serve"
start "ai-server" cmd /k "cd 前端\vue-demo\server && python app.py"
start "chat-server" cmd /k "cd 前端\vue-demo\server && python chat_server.py"
```
雙擊執行即可。

---
## 常見錯誤速覽
| 情況 | 快速處理 |
|------|----------|
| 5001 連不到 | 確認 `app.py` 視窗未關閉、API Key 已設定 |
| 5000 分析失敗 | 是否已先送 `/chat` 累積訊息？再呼叫 `/analyze` |
| OpenAI JSON 解析錯誤 | 暫時重啟 `app.py`，檢查輸出內容 |
| 爬蟲無職缺 | 網站結構變更，需調整選擇器或減少目標數 |

---
## 完成判斷
- 前端頁面可顯示並操作
- 送訊息至 `/chat` 回傳 history 陣列
- 呼叫 `/analyze` 有 JSON 結果 & CSV 增行
- 執行爬蟲後 output/ 產生最新 CSV/JSON

---
(本檔案為簡短版，詳細說明參考 `DEPLOYMENT.md`)