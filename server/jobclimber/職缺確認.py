from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
import json
import csv
import os
from datetime import datetime

# --- 🚀 【路徑設定】: 取得腳本所在的「絕對路徑」---
script_dir = os.path.dirname(os.path.abspath(__file__))
AREA_JSON_PATH = os.path.join(script_dir, '地區代碼.json')
INDUSTRY_JSON_PATH = os.path.join(script_dir, '產業代碼.json')
JOB_CAT_JSON_PATH = os.path.join(script_dir, '職務代碼.json')
CSV_FILE_PATH = os.path.join(script_dir, 'job_query_log.csv')

app = Flask(__name__)
CORS(app)

# --- 1. OpenAI 客戶端設定 ---

YOUR_API_KEY = os.environ.get("OPENAI_API_KEY", "")  # 從環境變數讀取

#if not client.api_key or client.api_key == "sk-...":



# --- 2. 代碼轉換核心邏輯 (Smart Mapping - 保留最新版邏輯) ---

def flatten_industry_categories(data):
    """[智慧轉換] 將 產業代碼.json 扁平化"""
    industry_data = json.loads(data) if isinstance(data, str) else data
    lookup = {}
    if 'industry_categories' not in industry_data:
        if isinstance(industry_data, dict):
            return industry_data
        return lookup

    categories = industry_data['industry_categories']
    for cat in categories:
        if 'name' in cat and 'code' in cat:
            lookup[cat['name']] = cat['code']
        if 'sub_categories' in cat:
            for sub_cat in cat['sub_categories']:
                if 'name' in sub_cat and 'code' in sub_cat:
                    lookup[sub_cat['name']] = sub_cat['code']
    return lookup


def flatten_job_categories(data):
    """[智慧轉換] 將 職務代碼.json 扁平化 (L1->L2->L3)"""
    job_data = json.loads(data) if isinstance(data, str) else data
    lookup = {}

    if 'job_categories' not in job_data:
        print("⚠️ 警告: 'job_categories' 鍵不在 職務代碼.json 檔案中。")
        return lookup

    for l1_cat in job_data['job_categories']:
        if 'sub_categories' in l1_cat:
            for l2_sub_cat in l1_cat['sub_categories']:
                l2_name = l2_sub_cat.get('name')
                l2_code = l2_sub_cat.get('code')

                if l2_name and l2_code:
                    lookup[l2_name] = l2_code

                if 'details' in l2_sub_cat:
                    for l3_detail in l2_sub_cat['details']:
                        l3_name = l3_detail.get('name')
                        l3_code = l3_detail.get('code')

                        if l3_name and l3_code:
                            lookup[l3_name] = l3_code
                        elif l3_name and l2_code:
                            lookup[l3_name] = l2_code
    return lookup


def create_lookup_maps():
    """[核心初始化] 建立高效能的記憶體內查詢表 (保留 v5.1 Keyword Fix 版本邏輯)"""
    lookups = {}
    print("[伺服器啟動] 正在讀取代碼對照表 (v5.1 Adapter with Few-Shot Fix)...")

    # --- A. 地區 (Area) ---
    try:
        with open(AREA_JSON_PATH, 'r', encoding='utf-8') as f:
            area_data = json.load(f)

        area_lookup = {}
        ambiguous_areas_map = {}
        name_to_entries = {}

        def add_lookup(name, code, city_name=None):
            area_lookup[name] = code
            if "台" in name:
                alt_name = name.replace("台", "臺")
                area_lookup[alt_name] = code

            base_name = name.replace("臺", "台")
            if base_name not in name_to_entries:
                name_to_entries[base_name] = []

            exists = any(entry['code'] == code for entry in name_to_entries[base_name])
            if not exists:
                name_to_entries[base_name].append({'code': code, 'city': city_name})

        for region_code, region_data in area_data.items():
            region_name = region_data.get('name')
            if region_name:
                add_lookup(region_name, region_code)

            if 'children' in region_data:
                for city_code, city_data in region_data['children'].items():
                    city_name = city_data.get('name')
                    if city_name:
                        add_lookup(city_name, city_code, city_name)

                    if 'children' in city_data:
                        for dist_code, dist_data in city_data['children'].items():
                            dist_name = dist_data.get('name')
                            if dist_name and city_name:
                                add_lookup(dist_name, dist_code, city_name)
                                full_name = f"{city_name}{dist_name}"
                                add_lookup(full_name, dist_code, city_name)

        for name, entries in name_to_entries.items():
            if len(entries) > 1:
                cities = [e['city'] for e in entries if e['city']]
                display_cities = [c.replace("台", "臺") for c in cities]
                ambiguous_areas_map[name] = list(set(display_cities))
                if "台" in name:
                    ambiguous_areas_map[name.replace("台", "臺")] = list(set(display_cities))

        manual_aliases = {
            '台北': area_lookup.get('台北市'),
            '新北': area_lookup.get('新北市'),
            '桃園': area_lookup.get('桃園市'),
            '台中': area_lookup.get('台中市'),
            '台南': area_lookup.get('台南市'),
            '高雄': area_lookup.get('高雄市'),
            '新竹': area_lookup.get('新竹市'),
            '嘉義': area_lookup.get('嘉義市'),
            '竹北': area_lookup.get('竹北市'),
            '北車': area_lookup.get('中正區'),
        }
        for alias, code in manual_aliases.items():
            if code and alias not in area_lookup:
                area_lookup[alias] = code

        lookups['area'] = area_lookup
        lookups['ambiguous_areas_map'] = ambiguous_areas_map

    except Exception as e:
        print(f"❌ 讀取 地區代碼.json 錯誤: {e}")
        lookups['area'] = {}
        lookups['ambiguous_areas_map'] = {}

    # --- B. LLM 別名 ---
    lookups['area_aliases_for_llm'] = {
        '台北': '臺北市', '新北': '新北市', '桃園': '桃園市', '台中': '臺中市', '台南': '臺南市', '高雄': '高雄市',
        '竹市': '新竹市', '新竹': '新竹市', '竹縣': '新竹縣', '嘉市': '嘉義市', '嘉義': '嘉義市', '嘉縣': '嘉義縣',
        '板橋': '板橋區', '新莊': '新莊區', '中和': '中和區', '永和': '永和區'
    }

    # --- C. 職務 ---
    try:
        with open(JOB_CAT_JSON_PATH, 'r', encoding='utf-8') as f:
            job_data = json.load(f)
            job_cat_map_for_llm = flatten_job_categories(job_data)
            lookups['job_cat_map_for_llm'] = job_cat_map_for_llm
    except Exception as e:
        print(f"❌ 讀取 職務代碼.json 錯誤: {e}")
        lookups['job_cat_map_for_llm'] = {}

    # --- D. 產業 ---
    try:
        with open(INDUSTRY_JSON_PATH, 'r', encoding='utf-8') as f:
            industry_data = json.load(f)
            industry_lookup = flatten_industry_categories(industry_data)
            industry_lookup['軟體業'] = '1001001000'
            industry_lookup['資訊業'] = '1001001000'
            lookups['industry_cat'] = industry_lookup
    except Exception as e:
        print(f"❌ 讀取 產業代碼.json 錯誤: {e}")
        lookups['industry_cat'] = {}

    # --- E. 其他代碼 ---
    lookups['salary_type'] = {'月薪': 1, '時薪': 2, '年薪': 3, '日薪': 4}
    lookups['job_type'] = {'全職': 1, '兼職': 2, '高階獵才': 3, 'SOHO/接案': 4, '派遣': 6}
    lookups['isnew'] = {'一週內': 1, '兩週內': 2, '三天內': 3, '今日': 4}

    return lookups


def convert_llm_output_to_search_query(llm_output, lookups):
    """[轉譯器] 將 LLM 的 JSON 輸出轉換為 104 API 格式參數。"""
    search_query = {"mode": "srp", "page": 1}

    if not isinstance(llm_output, dict):
        return search_query

    # 1. 關鍵字
    if llm_output.get('keyword'):
        search_query['keyword'] = llm_output.get('keyword')

    # 2. 職務類別
    if llm_output.get('job_category_codes'):
        codes = llm_output['job_category_codes']
        if codes:
            search_query['cat'] = ",".join(codes)

    # 3. 地區代碼
    if llm_output.get('area_names'):
        area_codes = []
        for name in llm_output['area_names']:
            code = lookups['area'].get(name)
            if not code and "臺" in name:
                alt_name = name.replace("臺", "台")
                code = lookups['area'].get(alt_name)
            elif not code and "台" in name:
                alt_name = name.replace("台", "臺")
                code = lookups['area'].get(alt_name)

            if code:
                area_codes.append(code)

        if area_codes:
            search_query['area'] = ",".join(list(set(area_codes)))

    # 4. 產業
    if llm_output.get('industry_names'):
        ind_codes = []
        for name in llm_output['industry_names']:
            c = lookups['industry_cat'].get(name)
            if c: ind_codes.append(c)
        if ind_codes:
            search_query['indcat'] = ",".join(ind_codes)

    # 5. 薪資條件
    if llm_output.get('salary_type'):
        salary_type_code = lookups['salary_type'].get(llm_output['salary_type'])
        if salary_type_code:
            search_query['sltps'] = salary_type_code

    if llm_output.get('salary_min'):
        search_query['salmin'] = llm_output['salary_min']
    if llm_output.get('salary_max'):
        search_query['salmax'] = llm_output['salary_max']

    # 6. 工作性質
    if llm_output.get('job_type'):
        search_query['jobtype'] = lookups['job_type'].get(llm_output['job_type'])

    # 7. 經歷要求
    if llm_output.get('experience_years') is not None:
        exp = llm_output['experience_years']
        if exp <= 1:
            search_query['jobexp'] = 1
        elif exp <= 3:
            search_query['jobexp'] = 3
        elif exp <= 5:
            search_query['jobexp'] = 5
        else:
            search_query['jobexp'] = 10

    # 8. 更新日期
    if llm_output.get('isnew'):
        isnew_code = lookups['isnew'].get(llm_output['isnew'])
        if isnew_code:
            search_query['isnew'] = isnew_code

    return search_query


# --- 3. 初始化代碼表 ---
lookup_tables = create_lookup_maps()

# --- 4. CSV 日誌設定 ---
CSV_FIELDNAMES = [
    "timestamp", "raw_query", "llm_output_json", "final_api_params_json",
    "keyword", "area", "cat", "indcat", "sltps", "salmin", "salmax", "jobexp", "jobtype", "isnew"
]
if not os.path.exists(CSV_FILE_PATH):
    with open(CSV_FILE_PATH, mode='w', newline='', encoding='utf-8-sig') as file:
        writer = csv.writer(file)
        writer.writerow(CSV_FIELDNAMES)


# --- 5. Flask API 路由 ---

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        "status": "online",
        "message": "Conversational Job Query API (v5.1 with Few-Shot Fix) is running."
    }), 200


@app.route('/analyze_job_query', methods=['POST'])
def analyze_job_query():
    try:
        if not client.api_key or client.api_key == "sk-...":
            return jsonify({"error": "OpenAI API Key is not configured."}), 500

        user_text = request.json.get('query', '')
        context = request.json.get('context', {})

        if not user_text:
            return jsonify({"error": "No query text provided"}), 400

        # 準備 Maps
        ambiguous_areas_map = lookup_tables.get('ambiguous_areas_map', {})
        alias_map_for_llm = lookup_tables.get('area_aliases_for_llm', {})
        job_cat_map_for_llm = lookup_tables.get('job_cat_map_for_llm', {})

        ambiguous_map_str = json.dumps(ambiguous_areas_map, ensure_ascii=False)
        alias_map_str = json.dumps(alias_map_for_llm, ensure_ascii=False)
        job_cat_map_str = json.dumps(job_cat_map_for_llm, ensure_ascii=False)

        # --- 🚀 Prompt 工程 (Keyword Fix + Few-Shot Re-integration) ---
        # 我們將舊版的 5 個範例轉換為純文字形式，放入 system_prompt 中，
        # 因為 client.responses.create (GPT-5.1 style) 通常使用單一 prompt 輸入。

        few_shot_examples_text = """
### FEW-SHOT EXAMPLES (LEARN FROM THESE PATTERNS)

Example 1:
[USER]: {"context": {}, "new_query": "我要找攝影師或美編，月薪 4 萬，在台北，要這週的"}
[ASSISTANT]: {
  "status": "complete",
  "analysis": {
    "keyword": "攝影師美編",
    "job_category_codes": ["20100030003", "20100010003"],
    "area_names": ["臺北市"],
    "industry_names": [],
    "salary_type": "月薪",
    "salary_min": 40000,
    "salary_max": null,
    "job_type": null,
    "experience_years": null,
    "isnew": "一週內",
    "pending_ambiguous_areas": []
  },
  "clarification_question": null
}

Example 2:
[USER]: {"context": {}, "new_query": "我想當農夫"}
[ASSISTANT]: {
  "status": "incomplete",
  "analysis": {
    "keyword": "農夫",
    "job_category_codes": ["20110020001"],
    "area_names": [],
    "industry_names": [],
    "salary_type": null,
    "salary_min": null,
    "salary_max": null,
    "job_type": null,
    "experience_years": null,
    "isnew": null,
    "pending_ambiguous_areas": []
  },
  "clarification_question": "好的，已為您指定「農藝人員」職務。請問您希望在哪個地區工作，以及期望的薪資是多少呢？"
}

Example 3:
[USER]: {"context": {}, "new_query": "工程師，月薪 5 萬，在新竹"}
[ASSISTANT]: {
  "status": "incomplete",
  "analysis": {
    "keyword": "工程師",
    "job_category_codes": [],
    "area_names": ["新竹市"],
    "industry_names": [],
    "salary_type": "月薪",
    "salary_min": 50000,
    "salary_max": null,
    "job_type": null,
    "experience_years": null,
    "isnew": null,
    "pending_ambiguous_areas": []
  },
  "clarification_question": "好的，新竹地區月薪5萬。請問您想找哪一類型的工程師呢？（例如：軟體設計工程師、電機工程師...）"
}

Example 4 (Ambiguous Area):
[USER]: {"context": {}, "new_query": "中正區的 UI 設計師，時薪 250"}
[ASSISTANT]: {
  "status": "incomplete",
  "analysis": {
    "keyword": "UI設計師",
    "job_category_codes": ["20100020002"],
    "area_names": [],
    "industry_names": [],
    "salary_type": "時薪",
    "salary_min": 250,
    "salary_max": null,
    "job_type": null,
    "experience_years": null,
    "isnew": null,
    "pending_ambiguous_areas": ["中正區"]
  },
  "clarification_question": "好的，UI/UX 設計師，時薪 250 元。請問「中正區」是指「臺北市」還是「基隆市」的呢？"
}

Example 5 (Resolution):
[USER]: {"context": {"keyword": "UI設計師", "job_category_codes": ["20100020002"], "area_names": [], "salary_type": "時薪", "salary_min": 250, "isnew": null, "pending_ambiguous_areas": ["中正區"]}, "new_query": "基隆市"}
[ASSISTANT]: {
  "status": "complete",
  "analysis": {
    "keyword": "UI設計師",
    "job_category_codes": ["20100020002"],
    "area_names": ["基隆市中正區"],
    "industry_names": [],
    "salary_type": "時薪",
    "salary_min": 250,
    "salary_max": null,
    "job_type": null,
    "experience_years": null,
    "isnew": null,
    "pending_ambiguous_areas": []
  },
  "clarification_question": null
}
"""

        system_prompt = f"""
You are an advanced Job Query Parser (GPT-5.1 Architecture).
Your task is to convert a user's natural language query (繁體中文) into a precise JSON structure.

============================================================
OUTPUT RULES (STRICT)
============================================================
1. **NO SPACES IN JSON KEYS**: Use snake_case strictly (e.g., `job_category_codes`, `area_names`, `salary_min`).
2. **KEYWORD FORMAT**: The `keyword` field value MUST NOT contain spaces. Remove spaces if user inputs multiple terms (e.g., "攝影師 美編" -> "攝影師美編").
3. **JSON ONLY**: Output valid JSON directly.
4. **STATUS**: Set `status="complete"` ONLY if you have `area_names`, `job_category_codes`, and `salary_min`/`salary_type`. Otherwise `status="incomplete"`.

============================================================
JSON SCHEMA
============================================================
{{
  "status": "complete" | "incomplete",
  "analysis": {{
    "keyword": "string" | null,
    "job_category_codes": ["string"],
    "area_names": ["string"],
    "industry_names": ["string"],
    "salary_type": "月薪" | "時薪" | "年薪" | "日薪" | null,
    "salary_min": number | null,
    "salary_max": number | null,
    "job_type": "string" | null,
    "experience_years": number | null,
    "isnew": "一週內" | "兩週內" | "三天內" | "今日" | null,
    "pending_ambiguous_areas": ["string"]
  }},
  "clarification_question": "string" | null
}}

============================================================
KNOWLEDGE BASE & LOGIC
============================================================
[JOB CATEGORIES] (Map Terms to L3/L2 Codes)
{job_cat_map_str}

[AREA ALIASES] (Map Input to Official Name)
{alias_map_str}

[AMBIGUOUS AREAS] (If name is here, user MUST specify city)
{ambiguous_map_str}

{few_shot_examples_text}

[LOGIC FLOW]
0. **CONTEXT PRESERVATION (CRITICAL)**: 
   - LOAD existing values (keyword, job_category_codes, salary_min, etc.) from [CONTEXT MEMORY] FIRST.
   - **DO NOT DELETE** the `keyword` from Context unless the user explicitly says "改找工程師" (changes the job).
   - If the user only provides "臺北市" (Location), you MUST keep the `keyword` (e.g., "UI設計師") and `salary` from the context.
   - **LOOP PREVENTION**: If the context already has a valid `job_category_codes` (e.g., "中餐廚師" -> "20060010002"), DO NOT ask "What type of chef?" again. Assume the user is confirming or adding other details.

1. **Job Mapping**: Find the most specific code.
2. **Area Parsing**: 
   - Convert aliases.
   - Check ambiguity (e.g. "中山區").
   - Resolve ambiguity: If Context has "中山區" and User says "臺北", output "臺北市中山區".
3. **Salary**: Extract numerical values.
"""

        input_content = f"""
[CONTEXT MEMORY]
{json.dumps(context, ensure_ascii=False)}

[USER INPUT]
{user_text}
"""

        print(f"[GPT-5.1] Sending request... Input Length: {len(user_text)}")

        response = client.responses.create(
            model="gpt-5.1-2025-11-13",
            input=f"{system_prompt}\n\n{input_content}",
            reasoning={
                "effort": "low"
            },
            text={
                "verbosity": "low"
            }
        )

        content = response.output_text.strip()

        if content.startswith("```json"):
            content = content.replace("```json", "").replace("```", "")
        elif content.startswith("```"):
            content = content.replace("```", "")

        try:
            llm_response = json.loads(content)
            print(f"[GPT-5.1] Analysis Success. Status: {llm_response.get('status')}")
        except json.JSONDecodeError:
            print(f"❌ JSON Decode Error. Raw: {content}")
            return jsonify({"error": "LLM returned invalid JSON", "raw_content": content}), 500

        llm_json_output = llm_response.get("analysis") or {}

        if llm_response.get("status") == "incomplete":
            return jsonify({
                "status": "incomplete",
                "clarification_question": llm_response.get("clarification_question"),
                "current_analysis": llm_json_output
            })

        print("[系統] 資訊完整，執行 API 參數轉換...")
        final_api_params = convert_llm_output_to_search_query(llm_json_output, lookup_tables)

        try:
            csv_row_data = {
                "timestamp": datetime.now().isoformat(),
                "raw_query": user_text,
                "llm_output_json": json.dumps(llm_json_output, ensure_ascii=False),
                "final_api_params_json": json.dumps(final_api_params, ensure_ascii=False),
                **final_api_params
            }
            filtered_csv_data = {k: csv_row_data.get(k) for k in CSV_FIELDNAMES}

            with open(CSV_FILE_PATH, mode='a', newline='', encoding='utf-8-sig') as file:
                writer = csv.DictWriter(file, fieldnames=CSV_FIELDNAMES)
                writer.writerow(filtered_csv_data)
        except Exception as e:
            print(f"⚠️ Log Error: {e}")

        return jsonify({
            "status": "complete",
            "search_params": final_api_params,
            "current_analysis": llm_json_output
        })

    except Exception as e:
        print(f"❌ Server Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    print(f"🌍 啟動 Flask 伺服器在 [http://127.0.0.1:5002](http://127.0.0.1:5002)")
    app.run(debug=True, port=5002)