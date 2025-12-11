# 檔案名稱: train_model.py
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.cluster import KMeans
import joblib
import json
import os

def train_and_define_risk_model():
    """
    執行模型訓練、風險定義，並額外計算和儲存特徵的平均值。
    """
    print("--- 開始執行模型訓練與風險定義 (v2.0) ---")
    
    # --- 智慧路徑設定 ---
    try:
        script_directory = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        script_directory = os.getcwd()
        
    input_filepath = os.path.join(script_directory, 'cleaned_data.csv')
    model_filepath = os.path.join(script_directory, 'turnover_xgboost_model.json')
    boundaries_filepath = os.path.join(script_directory, 'risk_group_boundaries.json')
    means_filepath = os.path.join(script_directory, 'feature_means.json')

    print(f"程式將在以下目錄尋找檔案：'{script_directory}'")
    
    try:
        df = pd.read_csv(input_filepath)
    except FileNotFoundError:
        print(f"錯誤：在指定目錄中找不到 'cleaned_data.csv'。")
        print("請確保 'cleaned_data.csv' 檔案與此腳本在同一目錄中。")
        return

    # --- 1. 特徵工程 ---
    features = [col for col in df.columns if col not in ['ID', 'Turnover_Intention']]
    df_model = df.copy()
    for i in range(0, len(features), 2):
        severity_col, effect_col = features[i], features[i+1]
        interaction_col_name = severity_col.replace('_severity', '_interaction')
        df_model[interaction_col_name] = df_model[severity_col] * df_model[effect_col]
    print("步驟 1/4: 特徵工程完成。")

    # --- 2. 訓練 XGBoost 模型 ---
    X = df_model.drop(['ID', 'Turnover_Intention'], axis=1)
    y = df_model['Turnover_Intention']
    model = xgb.XGBRegressor(objective='reg:squarederror', n_estimators=150, max_depth=5, random_state=42)
    model.fit(X, y)
    model.save_model(model_filepath)
    print(f"步驟 2/4: XGBoost 模型訓練完成，並已儲存。")

    # --- 3. K-Means 定義風險邊界 ---
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    df['risk_group'] = kmeans.fit_predict(df[['Turnover_Intention']])
    boundaries = {}
    for i in range(3):
        group_scores = df[df['risk_group'] == i]['Turnover_Intention']
        boundaries[i] = {'min': int(group_scores.min()), 'max': int(group_scores.max())}
    avg_scores = df.groupby('risk_group')['Turnover_Intention'].mean().sort_values()
    risk_levels = ['Low_Risk', 'Medium_Risk', 'High_Risk']
    risk_map = {risk_levels[i]: boundaries[group_id] for i, group_id in enumerate(avg_scores.index)}
    with open(boundaries_filepath, 'w', encoding='utf-8') as f:
        json.dump(risk_map, f, indent=4)
    print(f"步驟 3/4: K-Means 風險群體定義完成。")

    # --- 4. 計算並儲存特徵平均值 ---
    feature_means = df[features].mean().to_dict()
    with open(means_filepath, 'w', encoding='utf-8') as f:
        json.dump(feature_means, f, indent=4)
    print(f"步驟 4/4: 特徵平均值計算完成，並已儲存至 '{means_filepath}'。")
    print("\n--- 所有前置作業已完成！---")

if __name__ == "__main__":
    train_and_define_risk_model()
