import json
import random
import time

import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


# 🚀 Hàm mở rộng tất cả các nút "Show all positions"
def expand_all_experience_positions(driver):
    xpaths = [
        '//*[@id="navigation-index-see-all-positions-aggregated"]/span',
        '//*[@id="profile-content"]/div/div[2]/div/div/main/section[3]//button[contains(., "Show all positions")]',
        '//button[contains(text(), "Show all positions")]',
        '//button[contains(text(), "See all positions")]',
    ]
    
    # Lưu tab hiện tại
    original_window = driver.current_window_handle
    
    for xpath in xpaths:
        try:
            buttons = driver.find_elements(By.XPATH, xpath)
            for btn in buttons:
                if btn.is_displayed():
                    print("🔄 Click vào 'Show all positions'...")
                    driver.execute_script("arguments[0].click();", btn)
                    time.sleep(3)
                    
                    # Kiểm tra xem có tab mới mở không
                    if len(driver.window_handles) > 1:
                        print("📑 Phát hiện tab mới mở, chuyển sang tab đó...")
                        # Chuyển sang tab mới
                        new_window = [handle for handle in driver.window_handles if handle != original_window][0]
                        driver.switch_to.window(new_window)
                        
                        # Đợi trang load
                        time.sleep(5)
                        
                        # Cuộn trang để load tất cả nội dung
                        for scroll in range(3):
                            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                            time.sleep(2)
                        
                        # Đóng tab mới và quay lại tab gốc
                        driver.close()
                        driver.switch_to.window(original_window)
                        print("✅ Đã quay lại tab gốc")
                        return  # Thoát sau khi xử lý tab mới
                    else:
                        print("✅ Mở rộng thành công trong cùng tab")
                        time.sleep(2)
        except Exception as e:
            print(f"⚠️ Lỗi khi xử lý button: {e}")
            continue


# 🎯 Hàm trích xuất phần Experience
def extract_experience(driver):
    wait = WebDriverWait(driver, 10)
    try:
        # Thử nhiều selector khác nhau cho cả trang chính và trang details
        selectors = [
            # Selectors cho trang profile chính
            'section[id="experience"] ul li',
            'section[data-section="experience"] ul li',
            'div[data-section="experience"] ul li',
            'ul[class*="experience"] li',
            'div[class*="experience"] ul li',
            # Selectors cho trang details/experience
            'div[class*="experience__list"] li',
            'ul[class*="experience__list"] li',
            'div[data-section="experience"] div[class*="experience-item"]',
            'div[class*="experience-item"]',
            'li[class*="experience-item"]'
        ]
        
        exp_blocks = []
        for selector in selectors:
            try:
                exp_blocks = driver.find_elements(By.CSS_SELECTOR, selector)
                if exp_blocks:
                    print(f"✅ Tìm thấy {len(exp_blocks)} experience blocks với selector: {selector}")
                    break
            except:
                continue
                
        if not exp_blocks:
            print("⚠️ Không tìm thấy phần experience")
            return []
    except:
        return []

    experiences = []
    for i, block in enumerate(exp_blocks):
        try:
            print(f"📝 Đang xử lý experience {i+1}/{len(exp_blocks)}")
            
            # Thử nhiều cách để lấy title
            title = ""
            title_selectors = [
                'span[aria-hidden="true"]',
                'h3',
                'div[class*="title"]',
                'span[class*="title"]',
                'div[class*="experience__title"]',
                'h3[class*="experience__title"]',
                'div[class*="pv-entity__summary-info"] h3',
                'div[class*="pv-entity__role-details"] h3'
            ]
            for selector in title_selectors:
                try:
                    title_elem = block.find_element(By.CSS_SELECTOR, selector)
                    title = title_elem.text.strip()
                    if title:
                        break
                except:
                    continue
            
            # Thử nhiều cách để lấy company
            company = ""
            company_selectors = [
                "span.t-14.t-normal",
                "div[class*='company']",
                "span[class*='company']",
                "a[class*='company']",
                "div[class*='experience__company']",
                "span[class*='experience__company']",
                "div[class*='pv-entity__company-name']",
                "a[class*='pv-entity__company-name']"
            ]
            for selector in company_selectors:
                try:
                    company_elem = block.find_element(By.CSS_SELECTOR, selector)
                    company = company_elem.text.strip()
                    if company:
                        break
                except:
                    continue
            
            # Thử nhiều cách để lấy date range
            date_range = ""
            date_selectors = [
                "span.t-14.t-normal.t-black--light",
                "span[class*='date']",
                "div[class*='date']",
                "time",
                "span[class*='experience__date']",
                "div[class*='experience__date']",
                "span[class*='pv-entity__date-range']",
                "time[class*='pv-entity__date-range']"
            ]
            for selector in date_selectors:
                try:
                    date_elem = block.find_element(By.CSS_SELECTOR, selector)
                    date_range = date_elem.text.strip()
                    if date_range:
                        break
                except:
                    continue
            
            if title or company:  # Chỉ thêm nếu có ít nhất title hoặc company
                experiences.append({
                    "Chức danh": title,
                    "Công ty": company, 
                    "Thời gian": date_range
                })
                print(f"  ✅ Đã thêm: {title} tại {company}")
        except Exception as e:
            print(f"⚠️ Lỗi khi xử lý block experience {i+1}: {e}")
            continue
            
    return experiences


# 🔄 Hàm crawl experience từ trang details
def crawl_experience_from_details_page(driver, profile_url):
    """Crawl experience từ trang details nếu cần"""
    try:
        # Tạo URL trang details
        if "/in/" in profile_url:
            base_url = profile_url.split("/in/")[0] + "/in/"
            profile_id = profile_url.split("/in/")[1].split("/")[0]
            details_url = f"{base_url}{profile_id}/details/experience/"
            
            print(f"🔗 Truy cập trang details: {details_url}")
            driver.get(details_url)
            time.sleep(5)
            
            # Cuộn trang để load tất cả nội dung
            for scroll in range(3):
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
            
            # Trích xuất experience từ trang details
            experiences = extract_experience(driver)
            print(f"📊 Tìm thấy {len(experiences)} experiences từ trang details")
            return experiences
            
    except Exception as e:
        print(f"❌ Lỗi khi crawl từ trang details: {e}")
        return []


# 🔐 Hàm đăng nhập thủ công
def manual_login(driver):
    print("🔐 Bắt đầu đăng nhập thủ công...")
    print("📝 Vui lòng đăng nhập vào LinkedIn trong trình duyệt")
    print("⏳ Chờ 30 giây để bạn đăng nhập...")
    
    # Mở trang đăng nhập LinkedIn
    driver.get("https://www.linkedin.com/login")
    time.sleep(30)  # Chờ 30 giây để user đăng nhập
    
    # Kiểm tra xem đã đăng nhập thành công chưa
    try:
        # Thử truy cập trang chủ để kiểm tra
        driver.get("https://www.linkedin.com/feed/")
        time.sleep(5)
        
        # Kiểm tra xem có phải đang ở trang feed không
        current_url = driver.current_url
        if "feed" in current_url or "linkedin.com" in current_url:
            print("✅ Đăng nhập thành công!")
            return True
        else:
            print("❌ Có vẻ chưa đăng nhập thành công")
            return False
    except Exception as e:
        print(f"❌ Lỗi khi kiểm tra đăng nhập: {e}")
        return False


# ⚙️ Khởi tạo trình duyệt
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option('useAutomationExtension', False)

driver = webdriver.Chrome(options=options)
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

# 🔐 Đăng nhập thủ công
if not manual_login(driver):
    print("❌ Không thể đăng nhập. Dừng chương trình.")
    driver.quit()
    exit()

# Đọc file CSV
try:
    df = pd.read_csv("linkedin_urls.csv")
    urls = df["LinkedIn URL"].dropna().tolist()[:5]  # crawl 5 dòng đầu
    print(f"📊 Tìm thấy {len(urls)} URL để crawl")
except Exception as e:
    print(f"❌ Lỗi khi đọc file CSV: {e}")
    driver.quit()
    exit()

results = []

for i, url in enumerate(urls):
    print(f"\n🔗 [{i+1}/{len(urls)}] Truy cập: {url}")
    
    try:
        driver.get(url)
        time.sleep(random.uniform(8, 12))

        # Cuộn trang để load tất cả nội dung
        for scroll in range(3):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)

        # Tự click "See more" nếu có
        try:
            see_more_buttons = driver.find_elements(
                By.XPATH, "//button[contains(@class, 'inline-show-more-text__button')]"
            )
            for btn in see_more_buttons:
                if btn.is_displayed():
                    driver.execute_script("arguments[0].click();", btn)
                    time.sleep(1)
        except:
            pass

        # 🔄 Mở tất cả các vị trí công việc
        expand_all_experience_positions(driver)

        # 🧠 Trích xuất tên - thử nhiều selector
        name = "Không tìm thấy"
        name_selectors = [
            '//*[@id="ember38"]/h1',
            '//h1[contains(@class, "text-heading-xlarge")]',
            '//h1',
            '//div[contains(@class, "text-heading-xlarge")]',
            '//span[contains(@class, "text-heading-xlarge")]'
        ]
        
        for selector in name_selectors:
            try:
                name_elem = driver.find_element(By.XPATH, selector)
                name = name_elem.text.strip()
                if name:
                    break
            except:
                continue

        # 🧠 Trích xuất chức vụ hiện tại - thử nhiều selector
        title = "Không tìm thấy"
        title_selectors = [
            '//*[@id="profile-content"]/div/div[2]/div/div/main/section[1]/div[2]/div[2]/div[1]/div[2]',
            '//div[contains(@class, "text-body-medium")]',
            '//div[contains(@class, "pv-text-details__left-panel")]//div[contains(@class, "text-body-medium")]',
            '//section[contains(@class, "summary")]//div[contains(@class, "text-body-medium")]'
        ]
        
        for selector in title_selectors:
            try:
                title_elem = driver.find_element(By.XPATH, selector)
                title = title_elem.text.strip()
                if title:
                    break
            except:
                continue

        # 📦 Trích xuất phần kinh nghiệm từ trang chính
        exp_data = extract_experience(driver)
        
        # Nếu không tìm thấy experience hoặc quá ít, thử crawl từ trang details
        if len(exp_data) < 2:
            print("🔄 Thử crawl từ trang details...")
            driver.get(url)  # Quay lại trang profile gốc
            time.sleep(3)
            exp_data_details = crawl_experience_from_details_page(driver, url)
            if len(exp_data_details) > len(exp_data):
                exp_data = exp_data_details
                print(f"✅ Sử dụng {len(exp_data)} experiences từ trang details")
            else:
                print(f"✅ Giữ nguyên {len(exp_data)} experiences từ trang chính")
        
        exp_json = json.dumps(exp_data, ensure_ascii=False)

        print(f"👤 Tên: {name}")
        print(f"💼 Chức vụ: {title}")
        print(f"📜 Số kinh nghiệm: {len(exp_data)}")

        results.append({
            "URL": url,
            "Tên": name,
            "Chức vụ hiện tại": title,
            "Kinh nghiệm": exp_json
        })
        
    except Exception as e:
        print(f"❌ Lỗi khi crawl profile {url}: {e}")
        results.append({
            "URL": url,
            "Tên": "Lỗi",
            "Chức vụ hiện tại": "Lỗi",
            "Kinh nghiệm": json.dumps([], ensure_ascii=False)
        })

# Lưu kết quả ra file CSV
try:
    output_df = pd.DataFrame(results)
    output_df.to_csv("linkedin_profile_results.csv", index=False, encoding="utf-8-sig")
    print(f"\n✅ Đã lưu {len(results)} kết quả vào linkedin_profile_results.csv")
except Exception as e:
    print(f"❌ Lỗi khi lưu file: {e}")

# Đóng trình duyệt
print("🔚 Hoàn thành! Nhấn Enter để đóng trình duyệt...")
input()
driver.quit()
