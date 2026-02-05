import sys
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add parent dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mobilmarkedet_engine.database import Base, engine, Provider, seed_providers, Plan, config
from mobilmarkedet_engine.scraper import Hi3GScraper

def verify_all():
    print("Resetting database...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    seed_providers()
    
    print("Running Full Scraper Suite (Hi3G)...")
    scraper = Hi3GScraper()
    scraper.scrape()
    
    print("\n--- Verifying Database Content ---")
    Session = sessionmaker(bind=engine)
    session = Session()
    
    # Check counts by type
    mobile_plans = session.query(Plan).filter(Plan.product_type == 'mobile').count()
    internet_plans = session.query(Plan).filter(Plan.product_type == 'internet').count()
    mbb_plans = session.query(Plan).filter(Plan.product_type == 'mobile_broadband').count()
    entertainment_plans = session.query(Plan).filter(Plan.product_type == 'mobile_entertainment').count()
    
    # Check Price History
    from mobilmarkedet_engine.database import PriceHistory
    history_count = session.query(PriceHistory).count()
    
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "full_verification.txt")
    
    with open(output_path, "w", encoding="utf-8") as f:
        msg = f"Counts:\nMobile: {mobile_plans}\nInternet: {internet_plans}\nMBB: {mbb_plans}\nEntertainment: {entertainment_plans}\nPrice History Records: {history_count}\n"
        print(msg)
        f.write(msg + "\n")
        
        all_plans = session.query(Plan).all()
        f.write("--- All Plans ---\n")
        for p in all_plans:
            f.write(f"[{p.product_type}] {p.name} | {p.data_gb} GB | {p.price_standard} kr.\n")
            
    if mobile_plans > 0 and internet_plans > 0 and mbb_plans > 0:
        print("SUCCESS: All 3 types found.")
    else:
        print("FAILURE: Missing some types.")
        
    session.close()

if __name__ == "__main__":
    verify_all()
