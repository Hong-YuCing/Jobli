# 部署須知（Deployment Guide）

本文件說明如何在本地開發環境啟動與維護整套系統服務。專案目前包含幾個不同角色的 Python 服務與前端應用：

| 服務 | 端口 | 檔案位置 | 功能概述 |
|------|------|----------|----------|
| 前端 Vue 應用 | 8080 | `前端/vue-demo/` | 使用者互動與對話介面 |
| 聊天暫存伺服器 | 5000 | `前端/vue-demo/server/chat_server.py` | 累積使用者輸入並整合分析觸發 |
| 職涯壓力分析 AI 伺服器 | 5001 | `前端/vue-demo/server/app.py` | 透過 OpenAI 分析工作不滿意維度並輸出結構化 JSON + 風險預測 |
| 104 原始爬蟲腳本 | (無伺服器) | `104爬蟲/104_scroll.py` | 舊版：離線執行、輸出檔案 |
| Vue 專案內 104 爬蟲腳本 | (目前為腳本) | `前端/vue-demo/104_scroll.py` | 新版：爬取職缺並輸出 CSV / JSON 檔案 |

> 注意：`前端/vue-demo/104_scroll.py` 目前是「直接執行腳本」形式（非 Flask API），若要改成 API 服務可再擴充。

---
## 一、環境需求

### Node.js
- 建議版本：16+ 或 18 LTS
- 用途：啟動與建置前端 Vue 專案

### Python
- 建議版本：3.9~3.11
- 用途：執行 `server/app.py`、`server/chat_server.py`、爬蟲腳本

### 瀏覽器與 WebDriver
- 使用 Microsoft Edge 與對應 `msedgedriver`
- 安裝後需將 `msedgedriver.exe` 加入 PATH（或放於同目錄啟動）

### 其他套件
前端：`npm install`
後端 Python：
```bash
pip install Flask Flask-CORS openai requests selenium xgboost scikit-learn pandas
```

如果使用虛擬環境：
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# 或
source venv/bin/activate # macOS/Linux
```

---
## 二、檔案角色與資料流

1. 使用者在前端輸入多段描述 → 送至 `chat_server.py` (5000) 暫存。
2. 使用者點擊「分析」或完成輸入 → `chat_server.py` 將彙整後文字呼叫 `app.py` (5001) `/analyze`。
3. `app.py` 會呼叫 OpenAI API → 回傳各構面分數 → 呼叫 `predict_risk.py` 進行離職風險群組預測 → 記錄至 `career_feedback_data.csv`。
4. 前端顯示分析結果（壓力構面 + 風險分類）。
5. 若要找工作，可執行 `104_scroll.py` 進行職缺爬取（目前為離線腳本模式）。

---
## 三、啟動順序建議

```text
1. 啟動前端 (npm run serve)
2. 啟動壓力分析伺服器 server/app.py (port 5001)
3. 啟動聊天暫存伺服器 server/chat_server.py (port 5000)
4. 視需要執行爬蟲脚本 104_scroll.py 產生職缺資料
```

### 前端啟動
```bash
cd 前端/vue-demo
npm install
npm run serve
# 瀏覽器開啟 http://localhost:8080
```

### 啟動壓力分析伺服器 (5001)
```bash
cd 前端/vue-demo/server
python app.py
# 看到訊息: AI Risk Analysis API (Port 5001) is running.
```

### 啟動聊天暫存伺服器 (5000)
```bash
cd 前端/vue-demo/server
python chat_server.py
# 看到訊息: Chat Server 啟動於 http://127.0.0.1:5000
```

### 執行職缺爬蟲（非伺服器）
```bash
cd 前端/vue-demo
python 104_scroll.py
# 結束後輸出檔案於 output/ 目錄
```

---
## 四、環境變數設定（OpenAI 金鑰）

建議在系統環境或使用 `.env`（若有整合 dotenv）設定：
```
OPENAI_API_KEY=你的金鑰
```
目前 `server/app.py` 內含硬編碼 API Key，請務必改為：
```python
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
```
並移除原本的硬編碼，以免外洩。

---
## 五、測試 API 流程

### 1. 聊天輸入暫存
```bash
curl -X POST http://127.0.0.1:5000/chat -H "Content-Type: application/json" -d "{\"message\":\"我目前覺得加班很多\"}" 
```
回應：
```json
{"status":"success","history":["我目前覺得加班很多"]}
```

連續多次呼叫以累積：
```bash
curl -X POST http://127.0.0.1:5000/chat -H "Content-Type: application/json" -d "{\"message\":\"主管支持度不高\"}" 
```

### 2. 觸發分析
```bash
curl -X POST http://127.0.0.1:5000/analyze -H "Content-Type: application/json" -d "{}"
```
成功回應（示例）：
```json
{
  "fulfillment_severity":6,
  "fulfillment_effect":4,
  "salary_severity":8,
  "salary_effect":9,
  "predicted_turnover_score":0.73,
  "predicted_risk_group":"High"
}
```

### 3. 檢查 CSV 輸出
`前端/vue-demo/server/career_feedback_data.csv` 新增一行記錄。

### 4. 執行職缺爬蟲輸出檔案
```bash
python 104_scroll.py
# 檢視 output/ 目錄產出 JSON / CSV
```

---
## 六、常見問題 & 排除

### 問題：5000 呼叫 5001 失敗
- 檢查 `app.py` 是否啟動
- 檢查是否使用 127.0.0.1 而非 localhost（部分代理設定）
- 使用 `curl http://127.0.0.1:5001/` 測試

### 問題：OpenAI JSON 格式錯誤
- 檢查 `response_format={"type": "json_object"}` 是否保留
- 印出 `response.choices[0].message.content` 內容除錯

### 問題：Edge WebDriver 失敗
- 安裝對應版本 WebDriver
- 將 `msedgedriver.exe` 放入 PATH 或與腳本同目錄

### 問題：CSV 沒新增資料
- 確認程式有寫入 (`writer.writerow`)
- 檢查檔案是否被其他程式鎖定 (Excel 開啟中)

### 問題：爬蟲速度太慢 / 被封鎖
- 降低 `target_jobs` 或減少頁數
- 增加 `time.sleep()` 與隨機延遲

---
## 七、建議改進（待辦方向）

| 項目 | 建議 | 目的 |
|------|------|------|
| 移除硬編碼 API Key | 改用環境變數 | 安全性 |
| 將 104 爬蟲改成 Flask API | 增加 `/crawl` 端點 | 與前端即時互動 |
| 增加 Redis 或資料庫 | 儲存分析對話 | 擴充性 |
| 加入登入 / 使用者區分 | 使用 JWT / Session | 個人化紀錄 |
| 加入職缺快取 | 避免重複爬取 | 效能 |
| 增加單元測試 | pytest | 穩定性 |

---
## 八、快速啟動腳本（Windows 範例）

建立 `start_all.bat`：
```batch
@echo off
SET FRONTEND_DIR=前端\vue-demo
SET SERVER_DIR=%FRONTEND_DIR%\server

echo 啟動 Vue 前端...
start "frontend" cmd /k "cd %FRONTEND_DIR% && npm run serve"
TIMEOUT /T 3 >nul

echo 啟動分析伺服器 (5001)...
start "ai-server" cmd /k "cd %SERVER_DIR% && python app.py"
TIMEOUT /T 2 >nul

echo 啟動聊天伺服器 (5000)...
start "chat-server" cmd /k "cd %SERVER_DIR% && python chat_server.py"

echo 所有服務啟動完成！
```

---
## 九、版本與授權
- 本文件更新日期：2025-11-10
- 用途：課程 / 畢業專題研究
- 授權：僅供學術使用，未經許可勿商用

---
## 十、聯絡方式
若需協助或回報問題，請於團隊協作平台提出 issue 或直接聯繫維護者。

---
## 附錄：常用檢查指令
```bash
# 檢查 5000 是否啟動 (Windows Powershell)
netstat -ano | findstr :5000

# 顯示目前目錄所有 Python 程序 (Windows)
tasklist | findstr python

# 檢查前端埠是否開放 (Linux/macOS)
lsof -i :8080
```
