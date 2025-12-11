# 檔案名稱: app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
import json
import csv
import os
from datetime import datetime

# 匯入您本地端的預測函式
from predict_risk import predict_turnover_risk 

app = Flask(__name__)
CORS(app)

# ⚠️ 【重要】請在此處填入您真實的 OpenAI API 金鑰
# 建議使用環境變數來管理金鑰，而不是寫死在程式碼中
# client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
# 為了演示，我們暫時使用您提供的範例金鑰 (但請注意安全風險)
#client = OpenAI(api_key=os.getenv("OPENAI_API_KEY")) # <--- 再次提醒，請妥善保管您的金鑰



CSV_FILE = "career_feedback_data.csv"
CSV_FIELDNAMES = [
    "timestamp", "raw_input",
    "fulfillment_severity", "fulfillment_effect", "organization_severity", "organization_effect",
    "relationship_severity", "relationship_effect", "environment_severity", "environment_effect",
    "salary_severity", "salary_effect", "workload_severity", "workload_effect",
    "support_severity", "support_effect", "development_severity", "development_effect",
    "WLB_severity", "WLB_effect", "economic_severity", "economic_effect",
    "predicted_turnover_score", "predicted_risk_group"
]

if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, mode='w', newline='', encoding='utf-8-sig') as file:
        writer = csv.writer(file)
        writer.writerow(CSV_FIELDNAMES)

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        "status": "online",
        "message": "AI Risk Analysis API (Port 5001) is running."
    }), 200

@app.route('/health', methods=['GET'])
def health_check():
    """快速健康檢查：嘗試呼叫預測函式（不提供資料，僅測試載入）。"""
    try:
        probe = predict_turnover_risk({})
        if 'error' in probe:
            return jsonify({"status": "degraded", "detail": probe['error']}), 200
        return jsonify({"status": "ok"}), 200
    except Exception as e:
        return jsonify({"status": "error", "detail": str(e)}), 500

@app.route('/analyze', methods=['POST'])
def analyze_feedback():
    try:
        user_text = request.json.get('feedback', '')
        if not user_text:
            return jsonify({"error": "No feedback text provided"}), 400

        system_prompt = """
        I want you to act as a career dissatisfaction analyst. The user will provide answers to a series of questions about their job in Traditional Chinese.. Your task is to convert their answers into a structured JSON object.
You must:
Respond only with a JSON object.
Do not add any explanations or extra text outside the JSON structure.
Assign a numeric score from 1 to 10 for each field based on the user's input.
If information for a specific dimension is missing or unclear, assign 0.
For each dimension, you will evaluate two things:
The current severity of the issue (_severity).
How strongly it affects the user’s intention to change jobs (_effect).
Here are the dimensions to rate, derived from the survey questions:
fulfillment: Inability to use talents and lack of achievement.
organization: Imperfect organizational systems and unclear processes.
relationship: Tense interpersonal dynamics at the workplace.
environment: Non-ideal physical work environment.
salary: Dissatisfaction with salary and benefits.
workload: Excessive workload and work-related stress.
support: Lack of supervisor support and training.
development: Lack of promotion or career development opportunities.
WLB: Poor work-life balance.
economic: External financial pressure.
Output your analysis in the following JSON format only:
JSON
{ "fulfillment_severity": 0, "fulfillment_effect": 0, "organization_severity": 0, "organization_effect": 0, "relationship_severity": 0, "relationship_effect": 0, "environment_severity": 0, "environment_effect": 0, "salary_severity": 0, "salary_effect": 0, "workload_severity": 0, "workload_effect": 0, "support_severity": 0, "support_effect": 0, "development_severity": 0, "development_effect": 0, "WLB_severity": 0, "WLB_effect": 0, "economic_severity": 0, "economic_effect": 0 }
        """

        #print(f"[Port 5001] 正在將使用者輸入傳送至 OpenAI API: '{user_text[:50]}...'")

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt.strip()},
                # 範例 1
                {"role": "user", "content": "我是一名雲端工程師，任職於傳統產業...（範例內容省略）...每次想到都覺得還是繼續養老好了。"},
                {"role": "assistant", "content": """{ "fulfillment_severity": 6, "fulfillment_effect": 4, "organization_severity": 7, "organization_effect": 3, "relationship_severity": 7, "relationship_effect": 8, "environment_severity": 5, "environment_effect": 3, "salary_severity": 8, "salary_effect": 9, "workload_severity": 4, "workload_effect": 6, "support_severity": 3, "support_effect": 3, "development_severity": 6, "development_effect": 5, "WLB_severity": 4, "WLB_effect": 8, "economic_severity": 3, "economic_effect": 2 }"""},
                # 範例 2
                {"role": "user", "content": "目前的工作是行政職，其實可以找個設計職做...（範例內容省略）...總覺得明年就要三十的自己低不成高不就。"},
                {"role": "assistant", "content": """{ "fulfillment_severity": 8, "fulfillment_effect": 9, "organization_severity": 9, "organization_effect": 10, "relationship_severity": 7, "relationship_effect": 8, "environment_severity": 6, "environment_effect": 6, "salary_severity": 9, "salary_effect": 10, "workload_severity": 10, "workload_effect": 10, "support_severity": 9, "support_effect": 9, "development_severity": 8, "development_effect": 9, "WLB_severity": 10, "WLB_effect": 10, "economic_severity": 7, "economic_effect": 8 }"""},
                # 範例 3
                {"role": "user", "content": "目前我在南港 LaLaport 的營運中心擔任行政服務...（範例內容省略）...要不要之後找一份能學習更多、發揮更大的地方。"},
                {"role": "assistant", "content": """{ "fulfillment_severity": 7, "fulfillment_effect": 8, "organization_severity": 9, "organization_effect": 9, "relationship_severity": 8, "relationship_effect": 8, "environment_severity": 9, "environment_effect": 9, "salary_severity": 8, "salary_effect": 7, "workload_severity": 5, "workload_effect": 6, "support_severity": 8, "support_effect": 8, "development_severity": 6, "development_effect": 7, "WLB_severity": 6, "WLB_effect": 5, "economic_severity": 7, "economic_effect": 7 }"""},
                # 真正要分析的問題
                {"role": "user", "content": user_text}
            ],
            temperature=0.2,
            response_format={"type": "json_object"} 
        )

        content = response.choices[0].message.content.strip()
        
        try:
            numerical_json = json.loads(content)
        except json.JSONDecodeError as e:
            print(f"[Port 5001] ❌ GPT回傳的JSON格式錯誤: {e}\n原始內容: {content}")
            return jsonify({"error": "GPT returned invalid JSON", "raw_content": content}), 500

        # 呼叫 XGBoost 預測
        prediction_result = predict_turnover_risk(numerical_json)

        if "error" in prediction_result:
            # 根據錯誤內容給出更語意化的 HTTP 狀態碼
            error_msg = prediction_result["error"]
            if any(key in error_msg for key in ["模型", "載入", "設定檔", "檔案", "訓練"]):
                return jsonify({"error": error_msg, "category": "model_config"}), 422
            return jsonify({"error": error_msg, "category": "prediction"}), 500
            
        final_result = {**numerical_json, **prediction_result}
        
        csv_row_data = {
            "timestamp": datetime.now().isoformat(),
            "raw_input": user_text,
            **final_result
        }

        with open(CSV_FILE, mode='a', newline='', encoding='utf-8-sig') as file:
            writer = csv.DictWriter(file, fieldnames=CSV_FIELDNAMES)
            writer.writerow({k: v for k, v in csv_row_data.items() if k in CSV_FIELDNAMES})
        
        print("[Port 5001] ✅ 完整分析結果已記錄至 CSV。")
        return jsonify(final_result)

    except Exception as e:
        print(f"[Port 5001] ❌ 伺服器發生未知錯誤: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": "An unexpected server error occurred", "details": str(e)}), 500

if __name__ == '__main__':
    # 確保在 5001 端口上運行
    app.run(debug=True, port=5001)
