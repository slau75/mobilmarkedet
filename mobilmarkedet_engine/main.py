import sys
import os

# Add the parent directory to sys.path to allow imports if run directly
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from mobilmarkedet_engine import database, scraper, alerts, reporting

def main():
    print("Starting Mobilmarkedet Engine...")
    
    # 1. Initialize Database
    print("Initializing database...")
    database.init_db()
    
    # 2. Run Scrapers
    print("Running scrapers...")
    scraper.run_all_scrapers()
    
    # 3. Generate Reports (optional, maybe on schedule)
    # reporting.generate_monthly_report()
    
    print("Engine run complete.")

if __name__ == "__main__":
    main()
