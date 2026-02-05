from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import sys
import os

# Ensure clean output
sys.stdout.reconfigure(encoding='utf-8')

def dump_card4():
    url = "https://www.oister.dk/mobilabonnement/"
    print(f"Fetching {url}...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        
        try:
            page.click("button:has-text('Tillad alle')", timeout=3000)
        except:
            pass
            
        page.wait_for_selector('div.card--product')
        content = page.content()
        browser.close()
        
        soup = BeautifulSoup(content, 'html.parser')
        cards = soup.select('div.card--product')
        
        if len(cards) >= 5:
            card4 = cards[4] # 0-indexed, so 5th card
            output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "card4_dump.html")
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(str(card4))
            print(f"Dumped Card 4 to {output_path}")
        else:
            print(f"Only found {len(cards)} cards.")

if __name__ == "__main__":
    dump_card4()
