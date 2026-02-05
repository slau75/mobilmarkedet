import os
from dotenv import load_dotenv

# Load environment variables
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
load_dotenv(env_path)

class Config:
    # Database Configuration
    _url = os.getenv(
        "TIMESCALE_SERVICE_URL", 
        "postgres://tsdbadmin:h4tx8twxc1u0gcb2@kwru55ao95.lqcsno98it.tsdb.cloud.timescale.com:35799/tsdb?sslmode=require"
    )
    if _url and _url.startswith("postgres://"):
        _url = _url.replace("postgres://", "postgresql://", 1)
        
    TIMESCALE_SERVICE_URL = _url
    
    # Scraper Settings
    SCRAPE_START_HOUR = int(os.getenv("SCRAPE_START_HOUR", 2))
    SCRAPE_END_HOUR = int(os.getenv("SCRAPE_END_HOUR", 5))
    USER_AGENT_LIST = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    ]

    # Alerting (Placeholder config)
    DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")
    SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")

config = Config()
