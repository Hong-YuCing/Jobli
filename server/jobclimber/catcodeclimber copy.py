"""
104 職務代碼爬蟲 (僅針對 200 開頭類別)
目標：自動探測 200 開頭的職務類別階層 (大類 -> 次類 -> 細項)
來源：https://www.104.com.tw/jobs/search/?jobcat=代碼
輸出：新職務代碼_200.json (格式比照附件職務代碼.json)

階層規則：
第一層 (大類)：10 碼，20 + 2 碼大類 (01~18) + 000 + 000，例如 2001000000。
第二層 (中類)：10 碼，20 + 2 碼大類 + 3 碼中類 (001~999) + 000，例如 2001001000。
第三層 (小類)：10 碼，20 + 2 碼大類 + 3 碼中類 + 3 碼小類 (001~999)，例如 2001001001。

停止條件：
中類連續 3 個代碼無有效標題 ⇒ 結束該大類。
小類連續 3 個代碼無有效標題 ⇒ 結束該中類小類嘗試。

標題解析：抓取 <title>，取「最新找工作職缺」之前的內容並移除『「』、『」』與多餘空白。
"""

import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def clean_title_prefix(raw: str) -> str:
    """清理標題前綴：去除全形引號與前後空白。"""
    if not raw:
        return ""
    return raw.replace("「", "").replace("」", "").strip()

def parse_title_for_name(title: str) -> str | None:
    """從標題中抽取職務類別名稱，規則：取『最新找工作職缺』之前的內容。"""
    if not title:
        return None
    if "最新找工作職缺" not in title:
        return None
    prefix = title.split("最新找工作職缺")[0].strip()
    prefix = clean_title_prefix(prefix)
    # 排除無效字樣
    if not prefix or prefix in ("地區", "請稍候..."):
        return None
    return prefix

def fetch_jobcat_name(driver, code: str, initial_wait: float = 3.0) -> str | None:
    """以 jobcat=code 方式請求並回傳解析出的職務類別名稱。"""
    url = f"https://www.104.com.tw/jobs/search/?jobcat={code}"
    try:
        driver.get(url)
        time.sleep(initial_wait)
        # 允許最多再等待 3 秒以等待標題載入
        for _ in range(30):
            title = driver.title.strip()
            if title and title != "請稍候...":
                break
            time.sleep(0.1)
        
        # 若 title 仍是「請稍候...」，則延長等待，最多 10 次
        extended_wait_count = 0
        while driver.title.strip() == "請稍候..." and extended_wait_count < 10:
            time.sleep(1.0)
            extended_wait_count += 1
            print(f"      ⏳ {code} 延長等待 ({extended_wait_count}/10)...")
        
        full_title = driver.title.strip()
        name = parse_title_for_name(full_title)
        if name:
            print(f"✅ {code} -> {name} | 完整標題: {full_title}")
        else:
            print(f"⚠️  {code} -> 無效/無標題 | 完整標題: {full_title}")
        return name
    except Exception as e:
        print(f"❌ {code} -> 請求錯誤: {e}")
        return None

def main():
    """主程式：爬取 200 開頭職務類別階層並輸出 JSON。
    """
    print("=" * 60)
    print("104 職務代碼爬蟲 (200 開頭) - 開始執行")
    print("=" * 60)
    
    # 設定 Edge 瀏覽器選項
    options = Options()
    options.use_chromium = True
    options.add_argument("--headless")  # 無頭模式
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-software-rasterizer")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-logging")
    options.add_argument("--log-level=3")  # 只顯示嚴重錯誤
    options.add_experimental_option('excludeSwitches', ['enable-logging'])  # 抑制 DevTools 訊息
    
    # 初始化 WebDriver
    print("\n[1/3] 初始化瀏覽器...")
    driver = webdriver.Edge(options=options)
    
    try:
        print("\n[2/3] 開始爬取職務代碼...")
        # 大類：2001~2018，10 碼格式：20 + 2碼大類 + 000 + 000
        root_codes = [f"20{n:02d}000000" for n in range(10, 19)]
        job_categories = []
        total_roots = len(root_codes)
        root_success_count = 0

        for idx, root_code in enumerate(root_codes, 1):
            print(f"\n🔍 Root {idx}/{total_roots}: {root_code}")
            root_name = fetch_jobcat_name(driver, root_code)
            if not root_name:
                print(f"⏭️  忽略 root {root_code} (無有效名稱)")
                continue
            root_entry = {"code": root_code, "name": root_name, "sub_categories": []}

            # 中類嘗試：001-999
            consecutive_sub_miss = 0
            for mid in range(1, 1000):
                sub_code = root_code[:4] + f"{mid:03d}" + "000"  # 2001 + 001 + 000 => 2001001000
                sub_name = fetch_jobcat_name(driver, sub_code)
                if not sub_name:
                    consecutive_sub_miss += 1
                    print(f"   ⚠️ 中類 miss: {sub_code} (連續 {consecutive_sub_miss})")
                    if consecutive_sub_miss >= 3:
                        print("   ⏭️  中類連續 3 次 miss，結束中類搜尋")
                        break
                    continue
                consecutive_sub_miss = 0
                sub_entry = {"code": sub_code, "name": sub_name, "details": []}

                # 小類嘗試：001-999，遇連續 3 miss 停止
                consecutive_detail_miss = 0
                for minor in range(1, 1000):
                    detail_code = sub_code[:7] + f"{minor:03d}"  # 2001001 + 001 => 2001001001
                    detail_name = fetch_jobcat_name(driver, detail_code)
                    if not detail_name:
                        consecutive_detail_miss += 1
                        if consecutive_detail_miss >= 3:
                            print(f"      ⏭️  小類連續 3 次 miss，結束 {sub_code} 小類搜尋")
                            break
                        continue
                    consecutive_detail_miss = 0
                    sub_entry["details"].append({"code": detail_code, "name": detail_name})

                root_entry["sub_categories"].append(sub_entry)

            job_categories.append(root_entry)
            root_success_count += 1

        # 輸出結果
        print("\n[3/3] 輸出結果...")
        output = {
            "title": "104 職務類別 (Job Categories) 完整代碼清單",
            "job_categories": job_categories,
        }
        out_file = "新職務代碼_200(下半).json"
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f"✅ 完成，輸出檔案: {out_file}")
        
    except Exception as e:
        print(f"\n❌ 執行過程中發生錯誤: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        driver.quit()
        print("\n瀏覽器已關閉")

if __name__ == "__main__":
    main()
