import os
import fitz  # PyMuPDF
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from email.utils import formataddr # 用於客製化寄件者名稱
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS  # 啟用 CORS
# 移除了 from dotenv import load_dotenv

# 🔴 新增 import (Pillow 和 Pytesseract)
try:
    from PIL import Image
except ImportError:
    print("❌ 錯誤：找不到 Pillow (PIL) 套件。請執行 'pip install Pillow'")
try:
    import pytesseract
except ImportError:
    print("❌ 錯誤：找不到 pytesseract 套件。請執行 'pip install pytesseract'")
    print("⚠️ 提醒：您也必須在系統上安裝 Tesseract-OCR 引擎。")


# 🔴 從我們的 AI 模組匯入函式
try:
    from Resume_analysis_AGENT import generate_cover_letter_content
except ImportError:
    print("❌ 錯誤：找不到 'Resume_analysis_AGENT.py' 檔案。")
    exit()

# --- 1. 初始設定 ---
# 移除了 load_dotenv()
app = Flask(__name__)
CORS(app)

# 🔴 設定 25MB 檔案上傳限制
MB_25 = 25 * 1024 * 1024
app.config['MAX_CONTENT_LENGTH'] = MB_25

# 設定上傳資料夾
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- 2. SMTP (Email) 設定 ---
# 🔴 警告：請勿將含有密碼的程式碼上傳到任何地方！
# 建議您只在本地測試，或使用環境變數。
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_USER = "your-email@gmail.com"  # 請設定環境變數或更改此處
EMAIL_PASSWORD = ""  # 請設定環境變數 EMAIL_PASSWORD


# --- 3. 核心輔助函式 (PDF & Email) ---

# 🔴 --- 重大更新：extract_text_from_pdf (加入 OCR 功能) ---
def extract_text_from_pdf(pdf_path):
    """
    從 PDF 檔案中讀取文字。
    如果頁面是純文字，則直接提取。
    如果頁面是掃描圖檔，則使用 Tesseract-OCR 進行辨識。
    """
    try:
        doc = fitz.open(pdf_path)
        full_text = ""
        
        for page_num, page in enumerate(doc):
            # 1. 嘗試直接提取文字
            text = page.get_text()
            
            # 2. 檢查是否為掃描頁面 ( heuristic: 文字量少於 50 字元)
            if len(text.strip()) < 50:
                print(f"ℹ️ 頁面 {page_num+1} 文字量過少，嘗試 OCR...")
                
                # 3. 將 PDF 頁面轉換為高解析度圖檔 (用於 OCR)
                # 使用 300 DPI 獲取最佳 OCR 結果
                pix = page.get_pixmap(dpi=300)
                
                # 4. 將 fitz Pixmap 轉換為 PIL Image
                # 'pix.samples' 包含原始 RGB 數據
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                
                # 5. 使用 Tesseract-OCR 辨識 (英文 + 繁體中文)
                # ⚠️ 確保 Tesseract 已安裝 'chi_tra' 語言包
                try:
                    ocr_text = pytesseract.image_to_string(img, lang='eng+chi_tra')
                    
                    if len(ocr_text.strip()) > len(text.strip()):
                        print(f"✅ OCR 成功：頁面 {page_num+1} 辨識出 {len(ocr_text)} 字元。")
                        full_text += ocr_text + "\n\n"
                    else:
                        print(f"ℹ️ OCR 未找到額外文字，使用原始文字。")
                        full_text += text + "\n\n"
                        
                except Exception as ocr_error:
                    print(f"❌ 頁面 {page_num+1} OCR 失敗: {ocr_error}")
                    # 即使 OCR 失敗，我們仍然加入原始提取的少量文字
                    full_text += text + "\n\n"
            else:
                # 這是正常的文字頁面
                full_text += text + "\n\n"
                
        doc.close()
        return full_text
        
    except Exception as e:
        print(f"❌ 讀取 PDF 失敗: {e}")
        return None

# (請複製貼上這整個函式，取代舊的函式)

def send_email_with_attachment(to_email, subject, body, file_path, file_name, user_name):
    """
    負責寄送 Email 並附上履歷
    (V3: 修正 NONAME 檔案名稱問題)
    """
    if not all([SMTP_SERVER, EMAIL_USER, EMAIL_PASSWORD]):
        raise ValueError("SMTP 伺服器設定不完整 (請檢查程式碼中的變數)。")

    try:
        # 建立郵件
        msg = MIMEMultipart()
        msg['From'] = formataddr((user_name, EMAIL_USER)) 
        msg['To'] = to_email
        msg['Subject'] = subject

        # 郵件內文
        msg.attach(MIMEText(body, 'plain', 'utf-8'))

        # 附件 (履歷)
        with open(file_path, "rb") as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
        
        encoders.encode_base64(part)
        
        # 🔴 --- 核心修正 --- 🔴
        # 移除舊的手動 f-string 標頭
        
        # 使用 email 函式庫的標準方法，
        # 它會自動處理中英文 (RFC 2231) 編碼
        part.add_header(
            'Content-Disposition',
            'attachment',
            filename=file_name  # 只需要傳入檔名，函式庫會搞定編碼
        )
        # 🔴 --- 修正結束 --- 🔴
        
        msg.attach(part)

        # 連線並寄送
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASSWORD)
        text = msg.as_string()
        server.sendmail(EMAIL_USER, to_email, text)
        server.quit()
        print(f"✅ Email (From: {user_name}) F) 成功寄送至 {to_email}")

    except Exception as e:
        print(f"❌ Email 寄送失敗: {e}")
        raise

# --- 4. Flask API 路由 (Endpoints) ---

# 🔴 新增 413 錯誤處理 (檔案過大)
@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({"error": "檔案過大，上傳限制為 25MB。"}), 413

@app.route('/api/generate_preview', methods=['POST'])
def handle_generate_preview():
    """
    API: 產生求職信預覽
    接收表單資料 (包含 PDF)，回傳 AI 產生的 JSON
    """
    if 'resume_pdf' not in request.files:
        return jsonify({"error": "未找到履歷 (resume_pdf) 檔案"}), 400

    file = request.files['resume_pdf']
    if file.filename == '':
        return jsonify({"error": "未選擇檔案"}), 400

    # 🔴 --- 更新邏輯：只接受 PDF ---
    filename = file.filename 
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    file_ext = os.path.splitext(filename)[1].lower()

    # 🔴 只允許 .pdf
    if file_ext == '.pdf':
        try:
            # 1. 儲存檔案
            file.save(file_path)

            # 2. 提取 PDF 文字 (使用我們更新過的 OCR 函式)
            print(f"ℹ️ 正在處理 PDF 檔案: {filename}")
            resume_text = extract_text_from_pdf(file_path)

            if resume_text is None or not resume_text.strip():
                # 檔案可能已損壞或 Tesseract 失敗
                return jsonify({"error": "讀取 PDF 內容失敗。檔案可能已損壞、空白，或 Tesseract OCR 辨識失敗。"}), 500

            # 3. 獲取其他表單資料
            data = request.form
            job_title = data.get('job_title', 'N/A')
            company_name = data.get('company_name', 'N/A')
            contact_name = data.get('contact_name', 'N/A')
            contact_title = data.get('contact_title', 'N/A')
            
            # 4. 🔴 呼叫 AI Agent (從匯入的模組)
            generated_content = generate_cover_letter_content(
                resume_text, job_title, company_name, contact_name, contact_title
            )

            # 5. 回傳結果
            return jsonify({
                "status": "success",
                "generated": generated_content,
                "resume_filename": filename 
            })

        except Exception as e:
            # 捕獲其他錯誤，例如 AI 呼叫失敗
            # 刪除暫存檔，避免留存
            if os.path.exists(file_path):
                os.remove(file_path)
            return jsonify({"error": f"處理失敗: {str(e)}"}), 500
    else:
        # 🔴 拒絕非 PDF 檔案
        return jsonify({"error": "不支援的檔案格式。請上傳 PDF 檔案。"}), 400


@app.route('/api/send_application', methods=['POST'])
def handle_send_application():
    """
    API: 寄送求職信 (包含附件)
    """
    data = request.json
    try:
        to_email = data['to_email']
        subject = data['subject']
        body = data['body']
        resume_filename = data['resume_filename']
        user_name = data.get('user_name', '求職者')
        
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], resume_filename)
        
        if not os.path.exists(file_path):
            return jsonify({"error": f"找不到履歷檔案: {resume_filename}，請重新產生預覽。"}), 404

        # 呼叫寄送功能
        send_email_with_attachment(to_email, subject, body, file_path, resume_filename, user_name)
        
        # 寄送成功後，刪除暫存檔案
        os.remove(file_path)
        
        return jsonify({"status": "success", "message": f"求職信已成功寄送至 {to_email}"})

    except Exception as e:
        print(f"❌ /api/send_application 錯誤: {e}")
        return jsonify({"error": f"寄送失敗: {str(e)}"}), 500

# --- 5. 網頁服務 ---

@app.route('/')
def index():
    """提供測試介面"""
    # 🔴 注意：這裡我們是去讀取 'emailpage.html' 檔案
    return render_template('emailpage.html')


# --- 6. 啟動伺服器 ---
@app.route('/api/generate_preview_simple', methods=['POST'])
def handle_generate_preview_simple():
    """
    API: 產生求職信預覽（無履歷檔案）
    僅根據公司、職缺、聯絡人與使用者姓名產生通用求職信。
    """
    try:
        data = request.get_json(silent=True) or request.form
        job_title = (data.get('job_title') or 'N/A').strip()
        company_name = (data.get('company_name') or 'N/A').strip()
        contact_name = (data.get('contact_name') or 'N/A').strip()
        contact_title = (data.get('contact_title') or 'HR').strip()
        user_name = (data.get('user_name') or '').strip()

        resume_text = ""
        generated = generate_cover_letter_content(
            resume_text, job_title, company_name, contact_name, contact_title
        )

        subject = generated.get('subject') or f"應徵 {company_name} {job_title}"
        body = generated.get('body') or ''
        if user_name:
            norm = body.replace('\r\n', '\n')
            if user_name not in norm:
                body = body.rstrip() + f"\n\n{user_name}"

        return jsonify({
            "status": "success",
            "generated": {"subject": subject, "body": body},
            "resume_filename": ""
        })
    except Exception as e:
        return jsonify({"error": f"處理失敗: {str(e)}"}), 500


if __name__ == '__main__':
    if not all([SMTP_SERVER, EMAIL_USER, EMAIL_PASSWORD]) or EMAIL_USER == "your-email@gmail.com":
        print("\n" + "="*50)
        print("⚠️ 警告：SMTP (Email) 設定不完整。")
        print("    請在 email_agent.py 中填寫您的 Email 和 Google 應用程式密碼。")
        print("    (寄信功能將會失敗)")
        print("="*50 + "\n")
        
    print(f"啟動 Flask 伺服器在 http://127.0.0.1:5004")
    print("請手動建立 'uploads' 和 'templates' 資料夾 (如果尚未建立)")
    print("CORS 已啟用，支援前後端整合")
    app.run(debug=True, port=5004)