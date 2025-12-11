import os
import json
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # 啟用跨域，允許前端 http://localhost:8080 呼叫

#@app.route('/api/crawl', methods=['POST'])
def crawl_jobs():
    try:
        
        cond = request.json

        # 薪資類型對應表 (職缺確認.py 的 sltps -> 104 的 sctp)
        salary_type_mapping = {
            "1": "M",  # 月薪
            "2": "Y",  # 年薪
            "3": "D",  # 日薪
            "4": "H"   # 時薪
        }

        # 將職缺確認.py的舊格式轉換為104新格式
        if cond.get("sltps") and (cond.get("salmin") or cond.get("salmax")):
            # 轉換薪資類型
            cond["sctp"] = salary_type_mapping.get(str(cond["sltps"]), "M")
            # 轉換薪資範圍
            if cond.get("salmin"):
                cond["scmin"] = str(cond["salmin"])
            if cond.get("salmax"):
                cond["scmax"] = str(cond["salmax"])
            # 設定預設值
            cond["scstrict"] = "1"  # 嚴格模式
            cond["scneg"] = "1"     # 包含面議
            print(f"[轉換] 薪資參數: sltps={cond.get('sltps')} -> sctp={cond['sctp']}, salmin={cond.get('salmin')} -> scmin={cond.get('scmin')}, salmax={cond.get('salmax')} -> scmax={cond.get('scmax')}", flush=True)

        # 組合 104 人力銀行搜尋網址
        base_url = "https://www.104.com.tw/jobs/search/?"
        params = []
        # 根據搜尋條件加入對應的參數
        if cond.get("keyword"): params.append(f"keyword={cond['keyword']}")
        if cond.get("area"): params.append(f"area={cond['area']}")
        if cond.get("cat"): params.append(f"jobcat={cond['cat']}")
        
        # 薪資參數 (新格式: sctp, scmin, scmax, scstrict, scneg)
        if cond.get("sctp"): params.append(f"sctp={cond['sctp']}")  # M=月薪, Y=年薪, D=日薪, H=時薪
        if cond.get("scmin"): params.append(f"scmin={cond['scmin']}")
        if cond.get("scmax"): params.append(f"scmax={cond['scmax']}")
        if cond.get("scstrict"): params.append(f"scstrict={cond['scstrict']}")  # 1=嚴格模式
        if cond.get("scneg"): params.append(f"scneg={cond['scneg']}")  # 1=包含面議
        
        if cond.get("isnew"): params.append(f"isnew={cond['isnew']}")
        if cond.get("jobexp"): params.append(f"jobexp={cond['jobexp']}")
        if cond.get("jobtype"): params.append(f"jobtype={cond['jobtype']}")
        if cond.get("indcat"): params.append(f"indcat={cond['indcat']}")
        if cond.get("mode"): params.append(f"mode={cond['mode']}")
        search_url = base_url + "&".join(params)

        # 設定 Edge 瀏覽器選項
        options = Options()
        options.use_chromium = True
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")

        # 初始化 WebDriver
        driver = webdriver.Edge(options=options)

        # 開啟搜尋頁面
        driver.get(search_url)
        time.sleep(3)

        # 等待第一筆職缺資訊出現
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "h2 > a.info-job"))
        )

        # 初始化資料儲存容器
        job_data = []
        no_email_reserve = []  # 暫存無 email 的職缺（超過 max_empty_email 後使用）
        seen_links = set()
        empty_email_count = 0
        target_jobs = 10
        max_empty_email = 5

        start_page = 1
        max_pages = 5
        no_new_page_count = 0

        print(f"[START] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} 觸發 /api/crawl，搜尋條件: {json.dumps(cond, ensure_ascii=False)}", flush=True)
        print(f"[INFO] 搜尋網址: {search_url}", flush=True)

        for p in range(start_page, start_page + max_pages):
            print(f"\n[PAGE] 處理第 {p} 頁", flush=True)
            driver.get(search_url + f"&page={p}")
            time.sleep(2)

            driver.execute_script("window.scrollTo(0, document.documentElement.scrollHeight/2);")
            time.sleep(1)
            driver.execute_script("window.scrollTo(0, document.documentElement.scrollHeight);")
            time.sleep(2)

            try:
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div.vue-recycle-scroller__item-view"))
                )
            except Exception:
                no_new_page_count += 1
                if no_new_page_count >= 3:
                    break
                else:
                    continue

            cards = driver.find_elements(By.CSS_SELECTOR, "div.vue-recycle-scroller__item-view")
            new_found = 0
            
            # 先收集所有基本資訊
            page_jobs = []

            for card in cards:
                try:
                    title_el = card.find_element(By.CSS_SELECTOR, "h2 > a.info-job")
                    title = title_el.text.strip()
                    link = title_el.get_attribute("href")
                    if not link or link in seen_links:
                        continue
                    seen_links.add(link)
                    new_found += 1

                    def safe_find(el, selector):
                        try:
                            return el.find_element(By.CSS_SELECTOR, selector).text.strip()
                        except Exception:
                            return ""

                    salary = safe_find(card, "a[data-gtm-joblist*='薪資']")
                    region = safe_find(card, "a[data-gtm-joblist*='地區']")
                    experience = safe_find(card, "a[data-gtm-joblist*='經歷']")
                    education = safe_find(card, "a[data-gtm-joblist*='學歷']")
                    company = safe_find(card, "a[data-gtm-joblist*='公司名稱']")
                    description = safe_find(card, "p.job-list-item__info")

                    page_jobs.append({
                        "title": title,
                        "company": company,
                        "location": region,
                        "salary": salary,
                        "experience": experience,
                        "education": education,
                        "description": description,
                        "url": link
                    })
                except Exception:
                    continue

            # 批次處理詳細頁（每次5個）
            batch_size = 5
            for i in range(0, len(page_jobs), batch_size):
                batch = page_jobs[i:i+batch_size]
                batch_no = (i // batch_size) + 1
                titles = [job.get("title", "") for job in batch]
                print(f"[BATCH] 第 {batch_no} 批，將開啟 {len(batch)} 個職缺卡片", flush=True)
                print(f"        方法: open_tabs=True, batch_size={batch_size}, email=XPath contains('@' and '.')", flush=True)
                print(f"        清單: {json.dumps(titles, ensure_ascii=False)}", flush=True)

                # 開啟所有分頁
                for job in batch:
                    driver.execute_script("window.open(arguments[0]);", job["url"])
                    time.sleep(0.3)
                
                # 讀取每個分頁的 email
                detail_windows = driver.window_handles[1:]
                for idx, job in enumerate(batch):
                    if idx < len(detail_windows):
                        driver.switch_to.window(detail_windows[idx])
                        time.sleep(0.5)
                        
                        email = ""
                        try:
                            email_els = driver.find_elements(By.XPATH, "//*[contains(text(),'@') and contains(text(),'.')]")
                            for el in email_els:
                                txt = el.text.strip()
                                if "@" in txt and "." in txt and len(txt) < 50:
                                    # 資料篩查：移除中文字元，只保留@前後沒有空格隔開的部分
                                    import re
                                    # 先移除所有中文字元
                                    txt_no_chinese = re.sub(r'[\u4e00-\u9fff]+', '', txt)
                                    # 找出所有符合 email 格式的部分（@前後沒有空格）
                                    email_pattern = r'\S+@\S+\.\S+'
                                    matches = re.findall(email_pattern, txt_no_chinese)
                                    if matches:
                                        email = matches[0]  # 取第一個符合的 email
                                        break
                        except Exception:
                            pass
                        
                        job["recruiter"] = email
                        print(f"[DETAIL] {job.get('title','(無標題)')} → recruiter: {email if email else '無'}", flush=True)
                
                # 關閉所有詳細頁分頁
                for window in detail_windows:
                    driver.switch_to.window(window)
                    driver.close()
                
                # 切回主視窗
                driver.switch_to.window(driver.window_handles[0])
                
                # 將批次結果加入最終資料
                batch_with_email = sum(1 for j in batch if j.get("recruiter"))
                batch_without_email = len(batch) - batch_with_email
                print(f"[BATCH] 第 {batch_no} 批完成：含 email {batch_with_email} 筆；無 email {batch_without_email} 筆", flush=True)
                for job in batch:
                    # 新的儲存邏輯（逐筆判斷）
                    if empty_email_count >= max_empty_email and not job["recruiter"]:
                        # 已達上限且無 email，暫存到備用清單
                        no_email_reserve.append(job)
                        print(f"[RESERVE] 暫存無 email 職缺：{job['title']}", flush=True)
                        continue

                    job_data.append(job)
                    
                    if not job["recruiter"]:
                        empty_email_count += 1

                    # 每加入一筆就檢查是否已滿足輸出條件
                    if len(job_data) >= target_jobs and empty_email_count <= max_empty_email:
                        print(f"[INFO] 已達成輸出條件：共 {len(job_data)} 筆，無 email {empty_email_count} 筆")
                        break
                
                # 如果已達成目標，跳出批次循環
                if len(job_data) >= target_jobs and empty_email_count <= max_empty_email:
                    break

            if new_found == 0:
                no_new_page_count += 1
            else:
                no_new_page_count = 0

            # 如果已達成輸出條件，結束整體循環
            if len(job_data) >= target_jobs and empty_email_count <= max_empty_email:
                break
            # 若連續數頁均無新資料，結束
            if no_new_page_count >= 3:
                print("[INFO] 連續多頁沒有新職缺，停止爬取")
                break

        # 如果不滿 10 筆，從備用清單補充
        if len(job_data) < target_jobs and no_email_reserve:
            needed = target_jobs - len(job_data)
            补充 = no_email_reserve[:needed]
            print(f"\n[补充] 不足 {target_jobs} 筆，從備用清單補充 {len(补充)} 筆無 email 職缺", flush=True)
            for job in 补充:
                print(f"[补充] + {job['title']}", flush=True)
                job_data.append(job)

        print(f"\n[END] 爬取完成，共回傳 {len(job_data)} 筆，無 email {empty_email_count} 筆", flush=True)
        driver.quit()
        
        return jsonify(job_data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5003, debug=True)