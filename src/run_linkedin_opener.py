#!/usr/bin/env python3
"""
Simple runner for LinkedIn URL opener
"""
from linkedin_url_opener import LinkedInOpener

def main():
    print("🚀 LinkedIn URL Opener - Quick Start")
    print("=" * 50)
    
    # Default settings
    headless = False  # Set to True if you want to run without browser window
    delay = 3  # Delay between URLs in seconds
    max_urls = 5  # Number of URLs to process (set to None for all)
    
    print(f"Settings:")
    print(f"- Headless mode: {headless}")
    print(f"- Delay: {delay} seconds")
    print(f"- Max URLs: {max_urls if max_urls else 'All'}")
    print(f"- Auto PDF download: ✅ Enabled")
    
    # Create opener instance
    opener = LinkedInOpener(headless=headless)
    
    try:
        # Setup driver
        print("\n🔧 Setting up browser...")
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