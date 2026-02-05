from bs4 import BeautifulSoup
import re
import sys

# Set output encoding to utf-8 just in case
sys.stdout.reconfigure(encoding='utf-8')

def clean_price(text):
    if not text:
        return None
    # Remove non-numeric chars except comma (decimal) and dot (thousand separator if any)
    cleaned = re.sub(r'[^\d,]', '', text)
    cleaned = cleaned.replace(',', '.')
    try:
        return float(cleaned)
    except ValueError:
        return None

def parse_oister_html(file_path):
    print(f"Reading file: {file_path}")
    with open(file_path, 'r', encoding='utf-8') as f:
        html_content = f.read()

    soup = BeautifulSoup(html_content, 'html.parser')
    
    # More specific selector for the product grid if needed, but card--product seems unique enough
    cards = soup.select('div.card--product')
    
    print(f"Found {len(cards)} product cards.")

    for i, card in enumerate(cards):
        print(f"--- Card {i} ---")
        try:
            # Voice
            voice_elem = card.select_one('.card__options .card__option:nth-of-type(1) h3.card__text-data')
            voice_val = voice_elem.get_text(strip=True) if voice_elem else "Unknown"
            voice_type_elem = card.select_one('.card__options .card__option:nth-of-type(1) h4.card__text-type')
            voice_type = voice_type_elem.get_text(strip=True) if voice_type_elem else ""

            # Data
            data_elem = card.select_one('.card__options .card__option:nth-of-type(2) h3.card__text-data')
            data_val = data_elem.get_text(strip=True) if data_elem else "Unknown"
            
            # Price
            card_price_div = card.select_one('.card__price')
            
            normal_price = None
            offer_price = None
            
            if card_price_div:
                # Check for strikethrough item (Normal Price when on offer)
                normal_elem = card_price_div.select_one('.strikethrough__item')
                if normal_elem:
                    raw_normal = normal_elem.get_text(strip=True)
                    normal_price = clean_price(raw_normal)
                    
                    # If normal price exists, the main shown price is likely the offer price
                    offer_elem = card_price_div.select_one('.strikethrough__text--price-value')
                    if offer_elem:
                         raw_offer = offer_elem.get_text(strip=True)
                         offer_price = clean_price(raw_offer)
                else:
                    # No strikethrough, valid current price is the main text
                    # The text might be directly in h3.card__text-data or nested
                    # Logic: extraction from h3.card__text-data
                    price_h3 = card_price_div.select_one('h3.card__text-data')
                    if price_h3:
                        raw_price = price_h3.get_text(strip=True)
                        normal_price = clean_price(raw_price)
            
            # Link
            link_elem = card.select_one('a')
            if link_elem and link_elem.has_attr('href'):
                link = "https://www.oister.dk" + link_elem['href']
            else:
                link = ""

            print(f"Voice: {voice_val} {voice_type}")
            print(f"Data: {data_val}")
            print(f"Normal Price: {normal_price}")
            print(f"Offer Price: {offer_price}")
            print(f"Link: {link}")
            
        except Exception as e:
            print(f"Error parsing card {i}: {e}")

if __name__ == "__main__":
    parse_oister_html(r"c:\Users\steff\.gemini\antigravity\scratch\oister.html")
