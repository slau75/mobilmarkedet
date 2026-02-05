import sys
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add parent dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mobilmarkedet_engine.database import Base, engine, Provider, seed_providers, Plan, config
from mobilmarkedet_engine.scraper import OisterInternetScraper

def verify_internet():
    print("Resetting database to apply schema changes (product_type)...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    seed_providers()
    
    print("Running Oister Internet Scraper...")
    scraper = OisterInternetScraper()
    scraper.scrape()
    
    print("\n--- Verifying Database Content ---")
    Session = sessionmaker(bind=engine)
    session = Session()
    
    plans = session.query(Plan).filter(Plan.product_type == "internet").all()
    
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "internet_verification.txt")
    
    with open(output_path, "w", encoding="utf-8") as f:
        msg = f"Found {len(plans)} internet plans."
        print(msg)
        f.write(msg + "\n")
        
        for p in plans:
            details = f"- {p.name} | Type: {p.product_type} | Data: {p.data_gb} GB | Price: {p.price_standard}"
            if p.price_intro:
                details += f" (Intro: {p.price_intro} for {p.intro_months} mdr)"
            
            print(details)
            f.write(details + "\n")
            
    session.close()

if __name__ == "__main__":
    verify_internet()
