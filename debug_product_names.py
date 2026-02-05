from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import re
import sys
import os

# Ensure clean output
sys.stdout.reconfigure(encoding='utf-8')

def debug_names():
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
        
        output_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug_names_output.txt")
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(f"Found {len(cards)} cards.\n")
            
            for i, card in enumerate(cards):
                # Voice
                voice_elem = card.select_one('.card__options .card__option:nth-of-type(1) h3.card__text-data')
                voice_val = voice_elem.get_text(strip=True) if voice_elem else "Unknown"
                
                # Data
                data_elem = card.select_one('.card__options .card__option:nth-of-type(2) h3.card__text-data')
                data_str = data_elem.get_text(strip=True) if data_elem else "0"
                
                # Check for extra description
                punchline_elem = card.select_one('.card__punchline p strong')
                punchline = punchline_elem.get_text(strip=True) if punchline_elem else ""
                
                # Construct Name
                base_name = f"Oister {voice_val} Tale {data_str} Data"
                if punchline:
                    full_name = f"{base_name} ({punchline})"
                else:
                    full_name = base_name

                f.write(f"Card {i}: Generated Name: '{full_name}' | Punchline: '{punchline}'\n")
        
        print("Done writing to file.")

if __name__ == "__main__":
    debug_names()
