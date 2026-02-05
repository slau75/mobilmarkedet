from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import sys
import os

# Ensure clean output
sys.stdout.reconfigure(encoding='utf-8')

def debug_mbb():
    url = "https://www.oister.dk/internet/mobilt-bredband/"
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
        print(f"Found {len(cards)} cards on MBB page.")
        
        output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mbb_debug.txt")
        with open(output_path, "w", encoding="utf-8") as f:
            for i, card in enumerate(cards):
                # Dump text and key structures
                text = card.get_text(" ", strip=True)
                f.write(f"--- Card {i} ---\n")
                f.write(text + "\n")
                f.write(f"HTML Snippet: {str(card)[:200]}...\n\n")
                 
        print(f"Dumped debug info to {output_path}")

if __name__ == "__main__":
    debug_mbb()
