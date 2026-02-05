import sys
import os

# Ensure we can import from the module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mobilmarkedet_engine.scraper import OisterScraper
from mobilmarkedet_engine.database import init_db

def test_scraper():
    print("Initializing DB...")
    init_db()
    
    print("Running Oister Scraper...")
    scraper = OisterScraper()
    scraper.scrape()
    print("Scraping finished.")

if __name__ == "__main__":
    test_scraper()
