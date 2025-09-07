#!/usr/bin/env python3
import time
import json
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager

class LinkedInOpener:
    def __init__(self, headless=False):
        """
        Initialize LinkedIn opener with Chrome driver
        """
        self.driver = None
        self.headless = headless
        self.config_file = "linkedin_config.json"
        self.urls_file = "queries2.txt"
        
    def setup_driver(self):
        """
        Setup Chrome driver with options
        """
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument("--headless")
        
        # Add other useful options
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Set user agent to avoid detection
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return self.driver
    
    def load_config(self):
        """
        Load LinkedIn credentials from config file
        """
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                return json.load(f)
        else:
            return None
    
    def save_config(self, email, password):
        """
        Save LinkedIn credentials to config file
        """
        config = {
            "email": email,
            "password": password
        }
        with open(self.config_file, 'w') as f:
            json.dump(config, f)
    
    def open_linkedin_for_login(self):
        """
        Open LinkedIn for manual login
        """
        try:
            print("🌐 Opening LinkedIn for manual login...")
            self.driver.get("https://www.linkedin.com/login")
            
            print("📝 Please login to LinkedIn manually in the browser window.")
            print("⏳ Waiting for you to complete login...")
            
            # Wait for user to login manually
            input("Press Enter after you have successfully logged in to LinkedIn...")
            
            # Check if login was successful
            if "feed" in self.driver.current_url or "mynetwork" in self.driver.current_url or "linkedin.com" in self.driver.current_url:
                print("✅ Login detected! Ready to proceed.")
                return True
            else:
                print("⚠️  Please make sure you are logged in to LinkedIn.")
                return False
                
        except Exception as e:
            print(f"❌ Error opening LinkedIn: {e}")
            return False
    
    def download_profile_pdf(self):
        """
        Click on More button and download PDF using robust XPath (button only)
        """
        try:
            # Wait for page to load completely
            print("⏳ Waiting for page to load completely...")
            time.sleep(5)
            WebDriverWait(self.driver, 15).until(
                lambda driver: driver.execute_script("return document.readyState") == "complete"
            )
            print("✅ Page loaded completely")

            # Use robust XPath for More button (button only)
            more_button_xpath = "//button[contains(@id, '-profile-overflow-action')]"
            print(f"🔍 Looking for More button with XPath: {more_button_xpath}")
            try:
                more_button = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, more_button_xpath))
                )
                print("✅ Found More button!")
            except Exception as e:
                print(f"❌ Could not find More button: {e}")
                return False

            # Click on More button
            print("🖱️  Clicking More button...")
            try:
                more_button.click()
                print("✅ More button clicked successfully")
            except Exception as e:
                print(f"⚠️  .click() failed, fallback to JS click: {e}")
                self.driver.execute_script("arguments[0].click();", more_button)
            time.sleep(2.5)

            # Look for Save to PDF button (giữ nguyên logic cũ)
            pdf_button_xpath = '//*[@id="ember73"]/span'
            print("🔍 Looking for Save to PDF button...")
            try:
                pdf_button = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, pdf_button_xpath))
                )
                print("✅ Found Save to PDF button with XPath")
            except Exception as e:
                print(f"❌ Could not find Save to PDF button: {e}")
                return False

            print("📥 Clicking Save to PDF...")
            try:
                pdf_button.click()
                print("✅ Save to PDF clicked successfully")
            except Exception as e:
                print(f"⚠️  .click() failed, fallback to JS click: {e}")
                self.driver.execute_script("arguments[0].click();", pdf_button)
            time.sleep(3)
            print("✅ PDF download initiated")
            return True
        except Exception as e:
            print(f"❌ Error downloading PDF: {e}")
            return False

    def open_urls_sequentially(self, delay=3, max_urls=None):
        """
        Open LinkedIn URLs sequentially and download PDFs
        """
        if not os.path.exists(self.urls_file):
            print(f"❌ File {self.urls_file} not found!")
            return
        
        # Read URLs from file
        with open(self.urls_file, 'r') as f:
            urls = [line.strip() for line in f if line.strip()]
        
        if max_urls:
            urls = urls[:max_urls]
        
        print(f"📋 Total URLs to process: {len(urls)}")
        print(f"⏱️  Delay between URLs: {delay} seconds")
        
        # Open LinkedIn for manual login first
        print("🔐 Opening LinkedIn for manual login...")
        if not self.open_linkedin_for_login():
            print("❌ Cannot proceed without login")
            return
        
        # Process URLs
        for i, url in enumerate(urls, 1):
            try:
                print(f"\n📄 [{i}/{len(urls)}] Opening: {url}")
                
                # Open URL
                self.driver.get(url)
                time.sleep(delay)
                
                # Check if page loaded successfully
                if "linkedin.com" in self.driver.current_url:
                    print(f"✅ Successfully opened profile")
                    
                    # Try to download PDF
                    print("📥 Attempting to download PDF...")
                    if self.download_profile_pdf():
                        print("✅ PDF download completed for this profile")
                    else:
                        print("⚠️  PDF download failed for this profile")
                else:
                    print(f"⚠️  Page might not have loaded correctly")
                
            except Exception as e:
                print(f"❌ Error opening {url}: {e}")
                continue
            
            # Ask user if they want to continue
            if i < len(urls):
                user_input = input(f"\nPress Enter to continue to next URL ({i+1}/{len(urls)}) or 'q' to quit: ")
                if user_input.lower() == 'q':
                    print("🛑 Stopped by user")
                    break
    
    def close(self):
        """
        Close the browser
        """
        if self.driver:
            self.driver.quit()

def main():
    print("🚀 LinkedIn URL Opener")
    print("=" * 50)
    
    # Get user preferences
    headless = input("Run in headless mode? (y/n): ").lower() == 'y'
    delay = int(input("Delay between URLs (seconds, default 3): ") or "3")
    max_urls = input("Maximum number of URLs to process (press Enter for all): ")
    max_urls = int(max_urls) if max_urls.isdigit() else None
    
    # Create opener instance
    opener = LinkedInOpener(headless=headless)
    
    try:
        # Setup driver
        print("🔧 Setting up browser...")
        opener.setup_driver()
        
        # Open URLs
        opener.open_urls_sequentially(delay=delay, max_urls=max_urls)
        
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        # Clean up
        opener.close()
        print("👋 Browser closed")

if __name__ == "__main__":
    main() 