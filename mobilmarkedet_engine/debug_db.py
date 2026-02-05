import os
import sys
# Ensure we can import config
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from config import config
from sqlalchemy import create_engine, text

print(f"Connecting to: {config.TIMESCALE_SERVICE_URL.split('@')[-1]}") # hide password

try:
    engine = create_engine(config.TIMESCALE_SERVICE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("Success! Result:", result.fetchone())
except Exception as e:
    print("Connection failed!")
    print(f"Error Type: {type(e)}")
    print(f"Error Repr: {repr(e)}")
    if hasattr(e, 'orig'):
        print(f"Original Error: {e.orig}")
