import sys
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add parent dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mobilmarkedet_engine.database import Plan, Provider, config
from mobilmarkedet_engine.scraper import OisterScraper

def verify_db():
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verification_result.txt")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("Running verification...\n")
        
        # Run scraper
        scraper = OisterScraper()
        scraper.scrape()
        
        engine = create_engine(config.TIMESCALE_SERVICE_URL)
        Session = sessionmaker(bind=engine)
        session = Session()
        
        provider = session.query(Provider).filter(Provider.name == "Oister").first()
        if not provider:
            f.write("Provider Oister not found!\n")
            return

        plans = session.query(Plan).filter(Plan.provider_id == provider.id).all()
        f.write(f"Found {len(plans)} plans:\n")
        
        found_hero = False
        for p in plans:
            f.write(f"- {p.name} | {p.data_gb} GB\n")
            if "40" in p.name and ("Fri" in p.name or "Free" in p.name):
                found_hero = True
                
        if found_hero:
            f.write("\nRESULT: FOUND")
        else:
            f.write("\nRESULT: MISSING")
        
        session.close()

if __name__ == "__main__":
    verify_db()
