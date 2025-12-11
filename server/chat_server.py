# 檔案名稱: chat_server.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from datetime import datetime

# --- 設定 ---
# 這是「對話伺服器」，我們在 5000 端口上運行
CHAT_SERVER_PORT = 5000 

# 這是「AI 分析伺服器」的 API 端點
ANALYSIS_API_URL = "http://127.0.0.1:5001/analyze" 

# 使用簡單的記憶體暫存取代 Session（避免跨域問題）
conversation_history = []
# ----------------

app = Flask(__name__)

CORS(app, 
     supports_credentials=True,
     origins=["http://localhost:8080", "http://127.0.0.1:8080"],
     allow_headers=["Content-Type"],
     methods=["GET", "POST", "OPTIONS"])

@app.route('/chat', methods=['POST'])
def chat():
    """
    接收單句對話並將其暫存到記憶體中
    """
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({"error": "Missing message"}), 400

    message = data['message']
    conversation_history.append({
        'message': message,
        'timestamp': datetime.now().isoformat()
    })

    print(f"[Port 5000] 訊息已暫存: '{message[:30]}...' (目前共 {len(conversation_history)} 則)")
    return jsonify({
        "status": "success", 
        "history_length": len(conversation_history)
    })

@app.route('/analyze', methods=['POST'])
def analyze():
    """
    觸發分析。
    收集所有對話，呼叫 5001 端口的 AI 分析服務。
    """
    
    print(f"[Port 5000] 收到分析請求")
    print(f"[Port 5000] 對話記錄數量: {len(conversation_history)}")
    
    if not conversation_history:
        error_msg = "尚無對話記錄。請先輸入幾句工作描述，再點擊「開始分析」按鈕。"
        print(f"[Port 5000] ❌ {error_msg}")
        return jsonify({
            "error": error_msg,
            "history_length": 0
        }), 400

    # 將所有訊息合併
    full_feedback = "\n".join([item['message'] for item in conversation_history])
    print(f"[Port 5000] 準備送出分析，完整內容 ({len(conversation_history)} 則): \n{full_feedback}\n-------------------")

    try:
        # ✅ 核心：從後端呼叫 app.py (在 5001 端口)
        response = requests.post(ANALYSIS_API_URL, json={"feedback": full_feedback})
        
        response.raise_for_status() 
        
        analysis_data = response.json()

        # 分析完成後，清除對話記錄
        conversation_history.clear()
        print("[Port 5000] 分析完成，已清除對話記錄。")

        return jsonify(analysis_data)
        
    except requests.exceptions.HTTPError as http_err:
        # 如果 5001 端口回傳錯誤 (例如 OpenAI 金鑰錯誤)
        print(f"[Port 5000] ❌ AI 伺服器 (5001) 回傳錯誤: {http_err}")
        try:
            return jsonify(response.json()), response.status_code
        except:
            return jsonify({"error": str(http_err)}), response.status_code
            
    except requests.exceptions.RequestException as e:
        # 如果 5001 端口連不上 (例如 app.py 沒開)
        error_message = f"無法連接到 AI 分析服務 (app.py): {e}"
        print(f"[Port 5000] ❌ {error_message}")
        return jsonify({"error": error_message}), 503

if __name__ == '__main__':
    print(f"*** 聊天暫存伺服器 (Chat Server) 正在啟動 ***")
    print(f"*** http://127.0.0.1:{CHAT_SERVER_PORT} ***")
    print(f"*** 確保您的 AI 分析伺服器 (app.py) 也在 5001 端口上運行 ***")
    app.run(port=CHAT_SERVER_PORT, debug=True)
