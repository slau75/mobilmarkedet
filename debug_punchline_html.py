from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import sys

# Ensure clean output
sys.stdout.reconfigure(encoding='utf-8')

def debug_punchline():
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
        
        print(f"Found {len(cards)} cards.")
        
        for i, card in enumerate(cards):
            punchline_div = card.select_one('.card__punchline')
            if punchline_div:
                print(f"--- Card {i} Punchline HTML ---")
                print(str(punchline_div))
                print(f"Text content: '{punchline_div.get_text(strip=True)}'")
            else:
                print(f"Card {i}: No punchline div found.")

if __name__ == "__main__":
    debug_punchline()
