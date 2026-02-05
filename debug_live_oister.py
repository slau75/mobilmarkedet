import requests
from bs4 import BeautifulSoup
import re
import sys
import os

# Ensure clean output
sys.stdout.reconfigure(encoding='utf-8')

def debug_live():
    url = "https://www.oister.dk/mobilabonnement/"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
    
    print(f"Fetching {url}...")
    try:
        response = requests.get(url, headers=headers)
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        cards = soup.select('div.card--product')
        
        output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug_cards.txt")
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(f"Found {len(cards)} elements with 'div.card--product'\n")
            
            for i, card in enumerate(cards):
                # Voice
                voice_elem = card.select_one('.card__options .card__option:nth-of-type(1) h3.card__text-data')
                voice = voice_elem.get_text(strip=True) if voice_elem else "Unknown"
                
                # Data
                data_elem = card.select_one('.card__options .card__option:nth-of-type(2) h3.card__text-data')
                data = data_elem.get_text(strip=True) if data_elem else "Unknown"
                
                f.write(f"Card {i}: Voice='{voice}' Data='{data}'\n")
                
        print(f"Wrote to {output_path}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_live()
