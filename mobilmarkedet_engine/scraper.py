from abc import ABC, abstractmethod
import datetime
from .database import SessionLocal, Plan, Provider, PriceHistory

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import re

class BaseScraper(ABC):
    def __init__(self):
        self.db = SessionLocal()

    @abstractmethod
    def scrape(self):
        pass
    
    def save_plan(self, plan_data, provider_name):
        # Find provider
        provider = self.db.query(Provider).filter(Provider.name == provider_name).first()
        if not provider:
            print(f"Provider {provider_name} not found. Skipping.")
            return

        # Check if plan exists (by name and provider)
        plan = self.db.query(Plan).filter(Plan.name == plan_data['name'], Plan.provider_id == provider.id).first()
        
        if not plan:
            plan = Plan(provider_id=provider.id, **plan_data)
            self.db.add(plan)
            print(f"Created new plan: {plan_data['name']}")
        else:
            # Update fields
            for key, value in plan_data.items():
                setattr(plan, key, value)
            plan.last_scraped = datetime.datetime.now()
            print(f"Updated plan: {plan_data['name']}")
        
        # Save Price History
        history = PriceHistory(plan_id=plan.id, price_point=plan.price_standard)
        self.db.add(history)
        
        self.db.commit()

    def save_screenshot(self, provider_name, screenshot_data):
        provider = self.db.query(Provider).filter(Provider.name == provider_name).first()
        if provider:
            provider.last_screenshot = screenshot_data
            self.db.commit()
            print(f"Saved screenshot for {provider_name} ({len(screenshot_data)} bytes)")

class TDCScraper(BaseScraper):
    def scrape(self):
        print("Scraping TDC Network...")
        pass

class TTScraper(BaseScraper):
    def scrape(self):
        print("Scraping TT Network...")
        pass

class OisterScraper(BaseScraper):
    def scrape(self):
        print("Scraping Oister with Playwright...")
        url = "https://www.oister.dk/mobilabonnement/"
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(url)
                
                # Handle cookie banner if present
                try:
                    # Select "Accepter alle" or similar if known. Oister typically has a "Tillad alle" button.
                    # Based on common patterns: "button[id*='cookie']", "button:has-text('Accepter')", etc.
                    # We'll try a generic "accept all" text mainly seen on DK sites
                    page.click("button:has-text('Tillad alle')", timeout=5000)
                    print("Clicked cookie banner")
                except:
                    print("No cookie banner found or accepted")
                
                # Wait for products to load
                page.wait_for_selector('div.card--product')
                
                # Take screenshot
                screenshot = page.screenshot(full_page=True)
                self.save_screenshot("Oister", screenshot)
                
                # Extract content for existing logic
                content = page.content()
                soup = BeautifulSoup(content, 'html.parser')
                
                # Existing parsing logic reused
                cards = soup.select('div.card--product')
                print(f"Found {len(cards)} cards")
                
                for card in cards:
                    try:
                        self._parse_card(card)
                    except Exception as e:
                        print(f"Error parsing card: {e}")
                        
                browser.close()
                    
        except Exception as e:
            print(f"Oister scrape error: {e}")

    def _parse_card(self, card):
        # Voice
        voice_elem = card.select_one('.card__options .card__option:nth-of-type(1) h3.card__text-data')
        voice_val = voice_elem.get_text(strip=True) if voice_elem else "Unknown"
        
        # Data
        data_elem = card.select_one('.card__options .card__option:nth-of-type(2) h3.card__text-data')
        data_str = data_elem.get_text(strip=True) if data_elem else "0"
        
        data_gb = 0
        if "Fri" in data_str:
            data_gb = 9999
        else:
            match = re.search(r'(\d+)', data_str)
            if match:
                data_gb = int(match.group(1))

        # Prices
        card_price_div = card.select_one('.card__price')
        price_standard = 0.0
        price_intro = None
        intro_months = 0
        
        if card_price_div:
            normal_elem = card_price_div.select_one('.strikethrough__item')
            offer_val_elem = card_price_div.select_one('.strikethrough__text--price-value')
            
            if normal_elem:
                    raw_normal = normal_elem.get_text(strip=True)
                    price_standard = self._clean_price(raw_normal)
                    
                    if offer_val_elem:
                        raw_offer = offer_val_elem.get_text(strip=True)
                        price_intro = self._clean_price(raw_offer)
                    
                    strikethrough_container = card_price_div.select_one('span.strikethrough__text')
                    if strikethrough_container:
                        container_text = strikethrough_container.get_text(strip=True)
                        months_match = re.search(r'/(\d+)\s*mdr', container_text)
                        if months_match:
                            intro_months = int(months_match.group(1))
            else:
                price_h3 = card_price_div.select_one('h3.card__text-data')
                if price_h3:
                    raw_price = price_h3.get_text(strip=True)
                    price_standard = self._clean_price(raw_price)

        if price_standard == 0.0 and price_intro:
            price_standard = price_intro

        if price_standard == 0.0 and price_intro:
            price_standard = price_intro

        # Check for punchline/extra info to distinguish plans (e.g. "inkl. Samsung...")
        # Punchline is often a sibling in the parent container (.pos--rel)
        parent = card.find_parent(class_='pos--rel')
        punchline_text = ""
        
        if parent:
            # Check for various punchline classes
            punchline_elem = parent.select_one('.card__punchline, .card__punchline--abs')
            if punchline_elem:
                # Get clean text, e.g. "inkl. Samsung Galaxy A36 (Værdi 3.320,-)"
                punchline_text = punchline_elem.get_text(" ", strip=True)

        name = f"Oister {voice_val} Tale {data_str} Data"
        if punchline_text:
             name += f" ({punchline_text})"
        
        plan_data = {
            "name": name,
            "data_gb": data_gb,
            "price_standard": price_standard,
            "price_intro": price_intro,
            "intro_months": intro_months,
            "setup_cost": 0.0,
            "shipping_cost": 0.0,
            "talk_hours": voice_val
        }
        
        self.save_plan(plan_data, "Oister")

    def _clean_price(self, text):
        if not text:
            return 0.0
        cleaned = re.sub(r'[^\d,]', '', text)
        cleaned = cleaned.replace(',', '.')
        try:
            return float(cleaned)
        except ValueError:
            return 0.0

        self.save_plan(plan_data, "Oister")

    def _clean_price(self, text):
        if not text:
            return 0.0
        cleaned = re.sub(r'[^\d,]', '', text)
        cleaned = cleaned.replace(',', '.')
        try:
            return float(cleaned)
        except ValueError:
            return 0.0

class OisterInternetScraper(BaseScraper):
    def scrape(self):
        print("Scraping Oister Internet...")
        url = "https://www.oister.dk/internet/"
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(url)
                
                try:
                    page.click("button:has-text('Tillad alle')", timeout=3000)
                except:
                    pass
                
                page.wait_for_selector('div.card, div.products__list') # Generic wait
                
                # Take screenshot
                # We overwrite the screenshot (it's per provider), effectively storing the latest scraped page
                # If we want both mobile and internet screenshots, we'd need separate columns or providers
                # For now, let's keep it simple or skip screenshot if we want to preserve mobile
                # The user asked for "scraper also on oister", implies adding data.
                # Let's Skip screenshot for internet to keep mobile screenshot, or update if we view it as "Oister Provider"
                # Let's update it for now as proof of life for this scraper run
                screenshot = page.screenshot(full_page=True)
                self.save_screenshot("Oister", screenshot)
                
                content = page.content()
                soup = BeautifulSoup(content, 'html.parser')
                
                # Oister Internet cards might be div.card or similar
                cards = soup.select('div.card') # Based on debug output
                print(f"Found {len(cards)} internet cards")
                
                for card in cards:
                    try:
                        self._parse_card(card)
                    except Exception as e:
                        print(f"Error parsing internet card: {e}")
                        
                browser.close()
        except Exception as e:
            print(f"Oister Internet scrape error: {e}")

    def _parse_card(self, card):
        text = card.get_text(" ", strip=True)
        # simplistic parsing based on "4G Internet ... 179 ,- ..."
        
        name = "Oister Internet"
        if "5G" in text:
            name = "Oister 5G Internet"
        elif "4G" in text:
            name = "Oister 4G Internet"
            
        # Data
        data_gb = 0
        if "fri data" in text.lower():
            data_gb = 9999
        elif "2 tb" in text.lower():
            data_gb = 2000
            
        # Price extraction (Standard and Intro)
        # Text example: "179 ,- /12 mdr. 239 pr. måned"
        # We can try regex on the full text since structure varies
        # Intro price usually appears before "pr. måned" if there is a split
        
        price_standard = 0.0
        price_intro = None
        intro_months = 0
        
        # Look for pattern:  "X ,- ..." then later "Y pr. måned"
        # Or "X kr./md."
        
        # Debug showed: "179 ,- /12 mdr. 239 pr. måned"
        # Let's find all prices
        prices = re.findall(r'(\d+)\s*,-', text)
        if not prices:
             prices = re.findall(r'(\d+)\s*kr', text)
             
        if len(prices) >= 2:
            # Assume first is intro, second is normal if context suggests
            # "179 ... /12 mdr. 239 ..." matches logic
            price_intro = float(prices[0])
            price_standard = float(prices[1])
            
            # Intro months
            months_match = re.search(r'(\d+)\s*mdr', text)
            if months_match:
                intro_months = int(months_match.group(1))
        elif len(prices) == 1:
            price_standard = float(prices[0])
            
        plan_data = {
            "name": name,
            "product_type": "internet",
            "data_gb": data_gb,
            "price_standard": price_standard,
            "price_intro": price_intro,
            "intro_months": intro_months,
            "download_speed": None, # Not clearly visible in debug text
            "upload_speed": None,
            "setup_cost": 0.0,
            "shipping_cost": 0.0,
            "talk_hours": "0" 
        }
        
        self.save_plan(plan_data, "Oister")


        self.save_plan(plan_data, "Oister")


class OisterMBBScraper(BaseScraper):
    def scrape(self):
        print("Scraping Oister MBB...")
        url = "https://www.oister.dk/internet/mobilt-bredband/"
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(url)
                
                try:
                    page.click("button:has-text('Tillad alle')", timeout=3000)
                except:
                    pass
                
                page.wait_for_selector('div.card')
                
                content = page.content()
                soup = BeautifulSoup(content, 'html.parser')
                
                cards = soup.select('div.card')
                print(f"Found {len(cards)} MBB cards")
                
                for card in cards:
                    try:
                        self._parse_card(card)
                    except Exception as e:
                        print(f"Error parsing MBB card: {e}")
                        
                browser.close()
        except Exception as e:
            print(f"Oister MBB scrape error: {e}")

    def _parse_card(self, card):
        text = card.get_text(" ", strip=True)
        # simplistic parsing based on "50 GB data 99 pr. måned"
        # or "6 GB data 49 pr. måned" (from debug)
        
        # Name construction
        # Find data amount
        data_gb = 0
        match_data = re.search(r'(\d+)\s*GB', text, re.IGNORECASE)
        if match_data:
            data_gb = int(match_data.group(1))
        elif "1 tb" in text.lower():
            data_gb = 1000
        elif "fri data" in text.lower():
            data_gb = 9999
            
        name = f"Oister MBB {data_gb} GB"
        
        # Price extraction
        # Look for "X pr. måned"
        # There might be intro prices too, but debug output showed mostly standard simple prices
        # "49 pr. måned", "99 pr. måned"
        
        price_standard = 0.0
        price_intro = None
        intro_months = 0
        
        # Try to find prices
        prices = re.findall(r'(\d+)\s*kr', text)
        if not prices:
             prices = re.findall(r'(\d+)\s*pr\.', text) # "49 pr."
            
        if prices:
            # If multiple prices, logic might be needed. 
            # Usually highest is standard.
            # For now, take the one immediately preceding "pr. md" or just the last one found
            price_standard = float(prices[-1])

        plan_data = {
            "name": name,
            "product_type": "mobile_broadband",
            "data_gb": data_gb,
            "price_standard": price_standard,
            "price_intro": price_intro,
            "intro_months": intro_months,
            "download_speed": None,
            "upload_speed": None,
            "setup_cost": 0.0,
            "shipping_cost": 0.0,
            "talk_hours": "0" 
        }
        
        self.save_plan(plan_data, "Oister")

        self.save_plan(plan_data, "Oister")


class OisterEntertainmentScraper(OisterScraper):
    def scrape(self):
        print("Scraping Oister Entertainment...")
        url = "https://www.oister.dk/oistertainment/"
        
        try:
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
                soup = BeautifulSoup(content, 'html.parser')
                
                cards = soup.select('div.card--product')
                print(f"Found {len(cards)} Entertainment cards")
                
                for card in cards:
                    try:
                        self._parse_card(card)
                    except Exception as e:
                        print(f"Error parsing Entertainment card: {e}")
                        
                browser.close()
        except Exception as e:
            print(f"Oister Entertainment scrape error: {e}")

    def save_plan(self, plan_data, provider_name):
        # Override to set product_type
        plan_data['product_type'] = 'mobile_entertainment'
        # Modify name to distinguish if needed
        if "Oistertainment" not in plan_data['name']:
             # Use regex to insert Oistertainment
             # data usually "Oister 100 Tale 100 Data" -> "Oistertainment 100 Tale 100 Data"
             plan_data['name'] = plan_data['name'].replace("Oister", "Oistertainment")
             
        super().save_plan(plan_data, provider_name)

class Hi3GScraper(BaseScraper):
    def scrape(self):
        print("Scraping 3 Network (Oister Sub-brand)...")
        print("1. Scraping Mobile...")
        OisterScraper().scrape()
        print("2. Scraping Internet...")
        OisterInternetScraper().scrape()
        print("3. Scraping MBB...")
        OisterMBBScraper().scrape()
        print("4. Scraping Entertainment...")
        OisterEntertainmentScraper().scrape()

def run_all_scrapers():
    scrapers = [Hi3GScraper()] 
    for scraper in scrapers:
        try:
            scraper.scrape()
        except Exception as e:
            print(f"Error scraping: {e}")
