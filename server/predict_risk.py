# 檔案名稱: predict_risk.py
import pandas as pd
import xgboost as xgb
import json
import os
from xgboost.core import XGBoostError

def predict_turnover_risk(partial_employee_json):
    """
    載入模型、風險邊界、以及特徵平均值，進行更穩健的預測。
    *** 此版本已升級：1. 校正分數至 1-10 範圍 2. 優化風險等級判斷邏輯 ***
    """
    # --- 智慧路徑設定 ---
    try:
        script_directory = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        script_directory = os.getcwd()
        
    model_filepath = os.path.join(script_directory, 'turnover_xgboost_model.json')
    boundaries_filepath = os.path.join(script_directory, 'risk_group_boundaries.json')
    means_filepath = os.path.join(script_directory, 'feature_means.json')

    # --- 1. 載入所有必要設定檔（並檢查模型檔案是否空或損毀） ---
    try:
        if not os.path.exists(model_filepath):
            return {"error": f"模型檔案不存在: {model_filepath}，請先執行 train_model.py 產生模型。"}
        model_size = os.path.getsize(model_filepath)
        if model_size < 100:  # 空或明顯不完整的大小門檻（XGBoost JSON 通常遠大於此）
            return {"error": f"模型檔案大小異常 ({model_size} bytes)，可能尚未成功訓練。請重新執行 train_model.py。"}

        model = xgb.XGBRegressor()
        try:
            model.load_model(model_filepath)
        except XGBoostError as xe:
            return {"error": f"載入 XGBoost 模型失敗: {xe}. 請重新訓練 (train_model.py)。"}

        with open(boundaries_filepath, 'r', encoding='utf-8') as f:
            risk_boundaries = json.load(f)
        with open(means_filepath, 'r', encoding='utf-8') as f:
            feature_means = json.load(f)
    except FileNotFoundError as e:
        return {"error": f"找不到必要的設定檔: {e.filename}。請先完整執行 'train_model.py'。"}
    except json.JSONDecodeError as je:
        return {"error": f"JSON 設定檔解析失敗: {je}. 請檢查檔案內容或重新訓練。"}
    except Exception as e:
        return {"error": f"載入設定檔時發生未知錯誤: {e}"}

    # --- 2. 使用「平均值」建立範本並填入資料 ---
    full_input_template = feature_means.copy()
    full_input_template.update(partial_employee_json)
    
    # --- 3. 準備輸入資料並進行特徵工程 ---
    df_new = pd.DataFrame([full_input_template])
    features = list(feature_means.keys())
    
    if len(features) % 2 != 0:
        return {"error": "feature_means.json 格式錯誤：特徵必須成對 (severity/effect)。"}
        
    try:
        for i in range(0, len(features), 2):
            severity_col, effect_col = features[i], features[i+1]
            interaction_col_name = severity_col.replace('_severity', '_interaction')
            df_new[interaction_col_name] = df_new[severity_col] * df_new[effect_col]
    except KeyError as e:
        return {"error": f"輸入資料缺少必要欄位: {e}"}
            
    # --- 4. 進行預測 ---
    try:
        predicted_score = model.predict(df_new)[0]
    except XGBoostError as xe:
        return {"error": f"模型預測時發生錯誤: {xe}. 請確認模型與特徵欄位是否一致後重新訓練。"}
    except Exception as e:
        return {"error": f"預測階段發生未知錯誤: {e}"}
    
    # --- 5. 校正分數 (Clamping) ---
    if predicted_score > 10:
        final_score = 10.0
    elif predicted_score < 1:
        final_score = 1.0
    else:
        final_score = round(float(predicted_score), 2)
            
    # --- 6. 優化風險等級判斷邏輯 ---
    risk_level = 'Unknown'
    
    try:
        if final_score >= risk_boundaries['High_Risk']['min']:
            risk_level = 'High_Risk'
        elif final_score >= risk_boundaries['Medium_Risk']['min']:
            risk_level = 'Medium_Risk'
        else:
            risk_level = 'Low_Risk'
    except KeyError as e:
        return {"error": f"risk_group_boundaries.json 檔案格式錯誤，缺少 {e} 鍵。"}
    except Exception as e:
        return {"error": f"判斷風險等級時發生錯誤: {e}"}
            
    # --- 7. 回傳結果 ---
    return {
        'predicted_turnover_score': final_score,
        'predicted_risk_group': risk_level
    }
