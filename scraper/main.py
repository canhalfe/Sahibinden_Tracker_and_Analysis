"""
Sahibinden.com Vehicle Price Tracker - Main Entry Point

Usage:
    python -m scraper.main           # Full scrape (all search profiles)
    python -m scraper.main --test    # Test mode (sample data, no browser)
"""

import sys
import logging
from datetime import datetime
from pathlib import Path
from scraper.db import Database
from scraper.scraper import SahibindenScraper

sys.stdout.reconfigure(encoding="utf-8")


def setup_logging():
    """
    Set up logging to both console (screen) and a daily log file.
    Log files are saved in the 'logs' folder with today's date as filename.
    """
    log_dir = Path(__file__).parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)

    today = datetime.now().strftime("%Y-%m-%d")
    log_file = log_dir / f"{today}.log"

    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] %(message)s",
        datefmt="%H:%M:%S",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )

    return logging.getLogger("scraper")


def run_test_mode(log):
    """Insert test data to verify the database pipeline works."""
    log.info("=== TEST MODE - Using sample data ===")

    test_listings = [
        {
            "ListingID": 2001,
            "Brand": "Honda",
            "Series": "Civic",
            "Model": "1.5 VTEC Executive Plus",
            "Package": "",
            "Year": 2023,
            "Kilometers": 45000,
            "FuelType": "Benzin",
            "Transmission": "Otomatik",
            "Price": 1850000,
            "Currency": "TRY",
            "City": "Istanbul",
            "ListingDate": "2025-01-15",
            "ListingURL": "https://www.sahibinden.com/ilan/2001",
            "IsActive": 1,
        },
        {
            "ListingID": 2002,
            "Brand": "Renault",
            "Series": "Megane",
            "Model": "1.3 TCe",
            "Package": "",
            "Year": 2021,
            "Kilometers": 80000,
            "FuelType": "Benzin",
            "Transmission": "Otomatik",
            "Price": 1100000,
            "Currency": "TRY",
            "City": "Ankara",
            "ListingDate": "2025-01-16",
            "ListingURL": "https://www.sahibinden.com/ilan/2002",
            "IsActive": 1,
        },
    ]

    db = Database()
    if db.connect():
        db.insert_listings_batch(test_listings)
        db.update_daily_summary()
        db.disconnect()
        log.info("=== Test completed successfully! ===")
    else:
        log.info("=== Test FAILED - Could not connect to database ===")


def run_scraper(log):
    """
    Run the full scraper pipeline.
    Scrapes all search profiles defined in config.py.
    """
    log.info("=== Sahibinden Price Tracker - Starting ===")
    log.info("If CAPTCHA appears, solve it in the browser window")

    scraper = SahibindenScraper()
    db = Database()

    try:
        # Step 1: Start browser (visible mode)
        scraper.start_browser()

        # Step 2: Scrape all search profiles
        listings = scraper.scrape_all()

        if not listings:
            log.info("No listings found. Exiting.")
            return

        log.info(f"Successfully scraped {len(listings)} listings total.")

        # Step 3: Save to database
        if db.connect():
            db.insert_listings_batch(listings)
            db.update_daily_summary()

            log.info("=== Scraping completed successfully! ===")
        else:
            log.info("ERROR: Could not connect to database.")

    except KeyboardInterrupt:
        log.info("Interrupted by user.")
    except Exception as e:
        log.error(f"Error: {e}")
    finally:
        scraper.stop_browser()
        db.disconnect()


if __name__ == "__main__":
    log = setup_logging()

    if "--test" in sys.argv:
        run_test_mode(log)
    else:
        run_scraper(log)
