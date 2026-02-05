import sys
import os
# Add the PARENT directory of mobilmarkedet_engine to sys.path
sys.path.append(r"c:\Users\steff\.antigravity\mobilmarkedet")
from mobilmarkedet_engine.database import SessionLocal, Plan, Provider

def verify():
    session = SessionLocal()
    print("--- PROVIDERS ---")
    providers = session.query(Provider).all()
    for p in providers:
        print(f"ID: {p.id}, Name: {p.name}, Network: {p.network_type}")
    
    print("\n--- PLANS ---")
    plans = session.query(Plan).all()
    for p in plans:
        print(f"ID: {p.id}, Provider: {p.provider.name}, Plan: {p.name}, Price: {p.price_standard}, Data: {p.data_gb}GB")
    
    session.close()

if __name__ == "__main__":
    verify()
