from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import sys
import os

# Ensure clean output
sys.stdout.reconfigure(encoding='utf-8')

def debug_internet():
    url = "https://www.oister.dk/internet/"
    print(f"Fetching {url}...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        
        try:
            page.click("button:has-text('Tillad alle')", timeout=3000)
        except:
            pass
            
        # Wait for potential products
        page.wait_for_timeout(3000)
        
        content = page.content()
        browser.close()
        
        soup = BeautifulSoup(content, 'html.parser')
        
        # Oister often uses similar card structures, but let's dump whatever looks like a product
        # Inspecting blindly first - looking for card classes or pricing
        
        cards = soup.select('div.card')
        print(f"Found {len(cards)} 'div.card' elements.")
        
        output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "internet_debug.txt")
        with open(output_path, "w", encoding="utf-8") as f:
            for i, card in enumerate(cards):
                text = card.get_text(" ", strip=True)
                f.write(f"--- Card {i} ---\n")
                f.write(text + "\n\n")
                
            # Also dump a snippet of HTML if no cards found
            if len(cards) == 0:
                 f.write(soup.prettify()[:10000])
                 
        print(f"Dumped debug info to {output_path}")

if __name__ == "__main__":
    debug_internet()
