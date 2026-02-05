import sys
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add parent dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mobilmarkedet_engine.database import Base, engine, Provider, seed_providers, config
from mobilmarkedet_engine.scraper import OisterScraper

def verify_playwright():
    print("Resetting database to apply schema changes...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    seed_providers()
    
    print("Running Playwright Scraper...")
    scraper = OisterScraper()
    scraper.scrape()
    
    print("\n--- Verifying Database Content ---")
    Session = sessionmaker(bind=engine)
    session = Session()
    
    provider = session.query(Provider).filter(Provider.name == "Oister").first()
    if not provider:
        print("Provider Oister not found!")
        return

    if provider.last_screenshot:
        size = len(provider.last_screenshot)
        print(f"SUCCESS: Screenshot found for Oister. Size: {size} bytes.")
    else:
        print("FAILURE: No screenshot found for Oister.")
        
    session.close()

if __name__ == "__main__":
    verify_playwright()
