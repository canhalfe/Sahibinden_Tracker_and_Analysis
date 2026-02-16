import os
from dotenv import load_dotenv

load_dotenv()

# ----- MySQL Connection Settings -----
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "database": os.getenv("DB_NAME", "SahibindenTracker"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
}

# ----- Scraper Settings -----
BASE_URL = "https://www.sahibinden.com"

# ----- Search Profiles -----
# Each profile has fixed brand/series/model info (since filtered pages don't show them)
# "url" is the full filtered sahibinden URL
SEARCH_PROFILES = [
    {
        "name": "Honda Civic 1.5 VTEC Executive Plus",
        "brand": "Honda",
        "series": "Civic",
        "model": "1.5 VTEC",
        "fuel_type": "Benzin",
        "transmission": "Otomatik",
        "url": (
            f"{BASE_URL}/honda-civic-1.5-vtec-executive-plus/sahibinden"
            f"?a116445=1263354"
            f"&a4_max=75000"
            f"&sorting=price_asc"
            f"&a5_min=2023"
            f"&unchangingTracks=true"
        ),
    },
    {
        "name": "Renault Megane 1.3 TCe Otomatik",
        "brand": "Renault",
        "series": "Megane",
        "model": "1.3 TCe",
        "fuel_type": "Benzin",
        "transmission": "Otomatik",
        "url": (
            f"{BASE_URL}/renault-megane-1.3-tce/otomatik/sahibinden"
            f"?a116445=1263354"
            f"&a4_max=120000"
            f"&sorting=price_asc"
            f"&a8=250"
            f"&a5_min=2020"
            f"&unchangingTracks=true"
        ),
    },
    # ----- Yeni profiller (2018–2021+, 120k km altı, hasarsız/değişensiz) -----
    {
        "name": "Fiat Egea Sedan 1.6 Multijet Dizel Otomatik",
        "brand": "Fiat",
        "series": "Egea",
        "model": "1.6 Multijet",
        "fuel_type": "Dizel",
        "transmission": "Otomatik",
        "url": (
            f"{BASE_URL}/fiat-egea-1.6-multijet/otomatik/sahibinden"
            f"?a116445=1263354"
            f"&a4_max=120000"
            f"&sorting=price_asc"
            f"&a5_min=2018"
            f"&unchangingTracks=true"
        ),
    },
    {
        "name": "VW Golf 1.5 TSI Benzin Otomatik",
        "brand": "Volkswagen",
        "series": "Golf",
        "model": "1.5 TSI",
        "fuel_type": "Benzin",
        "transmission": "Otomatik",
        "url": (
            f"{BASE_URL}/volkswagen-golf-1.5-tsi/otomatik/sahibinden"
            f"?a116445=1263354"
            f"&a4_max=120000"
            f"&sorting=price_asc"
            f"&a5_min=2019"
            f"&unchangingTracks=true"
        ),
    },
    {
        "name": "Renault Clio 1.3 TCe Benzin Otomatik",
        "brand": "Renault",
        "series": "Clio",
        "model": "1.3 TCe",
        "fuel_type": "Benzin",
        "transmission": "Otomatik",
        "url": (
            f"{BASE_URL}/renault-clio-1.3-tce/otomatik/sahibinden"
            f"?a116445=1263354"
            f"&a4_max=120000"
            f"&sorting=price_asc"
            f"&a5_min=2019"
            f"&unchangingTracks=true"
        ),
    },
    {
        "name": "Ford Focus Sedan 1.5 Ecoblue Dizel",
        "brand": "Ford",
        "series": "Focus",
        "model": "1.5 Ecoblue",
        "fuel_type": "Dizel",
        "transmission": "Otomatik",
        "url": (
            f"{BASE_URL}/ford-focus-1.5-ecoblue/sahibinden"
            f"?a116445=1263354"
            f"&a4_max=120000"
            f"&sorting=price_asc"
            f"&a5_min=2021"
            f"&unchangingTracks=true"
        ),
    },
]

# Number of valid listings to collect per search profile
LISTINGS_PER_PROFILE = 50

# Number of listings to request from the page (sahibinden supports 20 or 50)
PAGE_SIZE = 50

# Delay between requests (seconds) - be respectful to the server
REQUEST_DELAY_MIN = 3
REQUEST_DELAY_MAX = 7

# Chrome settings
HEADLESS = False  # Visible mode - needed for solving CAPTCHA manually

# Persistent Chrome profile directory
# Cookies, local storage, and session data are saved here between runs.
# In Docker, this is mounted as a volume so data survives container restarts.
CHROME_PROFILE_DIR = os.getenv("CHROME_PROFILE_DIR", None)

# Use standard Selenium Chrome (no undetected_chromedriver) - for local Windows when uc fails
# Set USE_STANDARD_CHROME=1 in .env for local runs; Docker keeps using undetected_chromedriver.
USE_STANDARD_CHROME = os.getenv("USE_STANDARD_CHROME", "").lower() in ("1", "true", "yes")
