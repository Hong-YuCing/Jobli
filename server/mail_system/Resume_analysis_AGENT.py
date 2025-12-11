import os
import json
from openai import OpenAI
# 移除了 from dotenv import load_dotenv

# --- 1. 初始設定 ---
# 移除了 load_dotenv()

# 警告：請使用環境變數設定 OPENAI_API_KEY
# 例如: export OPENAI_API_KEY=your-key-here
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")  # 從環境變數讀取

# --- 2. OpenAI 客戶端設定 ---
#try:
#    client = OpenAI(api_key=OPENAI_API_KEY) # 🔴 使用上方變數
#    if not client.api_key:
#        print("❌ 錯誤：OPENAI_API_KEY 未在此檔案中設定。")
#except Exception as e:
#    print(f"❌ 建立 OpenAI 客戶端時發生錯誤: {e}")
#    client = None

# --- 3. AI Agent (核心功能) ---

def generate_cover_letter_content(resume_text, job_title, company_name, contact_name, contact_title):
    """
    AI Agent：負責產生求職信標題與內文
    
    Args:
        resume_text (str): 履歷的純文字內容
        job_title (str): 應徵的職缺名稱
        company_name (str): 公司名稱
        contact_name (str): 聯絡人姓氏
        contact_title (str): 聯絡人稱謂
        
    Returns:
        dict: 包含 "subject" 和 "body" 的字典
    """
    
    if not client:
        raise ValueError("OpenAI 客戶端未成功初始化。")

    # (v1) 專業的求職信生成 Prompt
    system_prompt = """
You are a "Professional Career Assistant" (專業職涯助理).
Your task is to draft a compelling and professional cover letter (in 繁體中文) and an email subject line.

You will be given:
1.  **[RESUME_TEXT]**: The candidate's full resume text.
2.  **[JOB_TITLE]**: The job title they are applying for.
3.  **[COMPANY_NAME]**: The target company's name.
4.  **[CONTACT_NAME]**: The contact person's last name (e.g., "王").
5.  **[CONTACT_TITLE]**: The contact person's title (e.g., "HR", "經理").

RULES:
1.  **Analyze the Resume**: Read the [RESUME_TEXT] to find 2-3 key skills, experiences, or projects that are MOST relevant to the [JOB_TITLE].
2.  **Professional Tone**: The tone must be professional, confident, and respectful (繁體中文).
3.  **Structure (Body)**:
    * **Greeting**: Address the contact person (e.g., "王經理 您好：" or "OOOO 公司 HR 您好：").
    * **Intro**: State the job you are applying for ([JOB_TITLE]) and where you saw it (if unknown, omit).
    * **Core Match**: Briefly highlight the 2-3 key relevant skills from the resume, linking them to the job's needs.
    * **Portfolio Hint (New Rule)**: If the resume text mentions a "portfolio", "design work", "GitHub", or "projects", you SHOULD add a line similar to: "我的作品集（或更詳細的專案）存放於：[請在此填入您的雲端連結]"
    * **Closing**: Express strong interest in the [COMPANY_NAME] and the role, and request an interview.
    * **Sign-off**: End with a professional closing (e.g., "敬祝 順安", "誠摯希望能有面試機會。").
4.  **Structure (Subject)**: The subject line must be clear and professional. Format: "應徵：[COMPANY_NAME] - [JOB_TITLE]"
    * (We removed the "candidate name" part, as the user will fill it in their "From" field)
5.  **Output Format**: You MUST respond ONLY with a valid JSON object:
    {
      "subject": "...",
      "body": "..."
    }
"""

    user_message = f"""
Here is the data:
[RESUME_TEXT]:
{resume_text[:4000]}

[JOB_TITLE]: {job_title}
[COMPANY_NAME]: {company_name}
[CONTACT_NAME]: {contact_name}
[CONTACT_TITLE]: {contact_title}

Please generate the cover letter JSON.
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt.strip()},
                {"role": "user", "content": user_message.strip()}
            ],
            temperature=0.5,
            response_format={"type": "json_object"}
        )
        content = response.choices[0].message.content
        return json.loads(content)

    except Exception as e:
        print(f"❌ 呼叫 OpenAI API 失敗: {e}")
        raise