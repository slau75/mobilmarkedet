import sys
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add parent dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mobilmarkedet_engine.database import Base, engine, Provider, seed_providers, Plan, config
from mobilmarkedet_engine.scraper import OisterScraper

def verify_fix():
    print("Resetting database...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    seed_providers()
    
    print("Running Scraper...")
    scraper = OisterScraper()
    scraper.scrape()
    
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix_verification.txt")
    print(f"Verifying to {output_path}...")
    
    Session = sessionmaker(bind=engine)
    session = Session()
    
    plans = session.query(Plan).all()
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"Found {len(plans)} plans.\n")
        
        found_bundle = False
        found_offer = False
        
        for p in plans:
            f.write(f"- {p.name} | {p.price_standard}\n")
            
            if "Fri Tale" in p.name and "Fri Data" in p.name:
                if "Samsung" in p.name:
                    found_bundle = True
                else:
                    found_offer = True

        if found_bundle and found_offer:
            f.write("\nSUCCESS: Both Fri/Fri variants found.\n")
            print("SUCCESS: Both variants found.")
        else:
            f.write(f"\nFAILURE: Bundle={found_bundle}, Offer={found_offer}\n")
            print("FAILURE: Missing one or both variants.")
            
    session.close()

if __name__ == "__main__":
    verify_fix()
