"""
Sahibinden.com Vehicle Price Tracker - Flask API

This module provides HTTP endpoints for triggering the scraper.
Used by n8n to schedule daily scraping via HTTP requests.

Endpoints:
    GET  /health  → Health check (is the scraper alive?)
    POST /setup   → Open browser for manual login (one-time setup)
    POST /scrape  → Start scraping all profiles, save to database
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from flask import Flask, jsonify, request

from scraper.scraper import SahibindenScraper
from scraper.db import Database
from scraper.config import BASE_URL

# Fix Windows console encoding (no-op on Linux/Docker)
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

app = Flask(__name__)

# ----- Logging Setup -----
log_dir = Path(__file__).parent.parent / "logs"
log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.FileHandler(
            log_dir / f"{datetime.now().strftime('%Y-%m-%d')}.log",
            encoding="utf-8",
        ),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("scraper")


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint. Returns OK if the API is running."""
    return jsonify({"status": "ok", "service": "sahibinden-scraper"})


@app.route("/setup", methods=["POST"])
def setup():
    """
    One-time setup: opens Chrome and navigates to sahibinden.com login page.
    User logs in manually via noVNC (localhost:7900).
    Cookies are saved to the persistent Chrome profile for future scrapes.

    After login, call POST /setup?action=done to close the browser.
    """
    action = request.args.get("action", "start")

    if action == "start":
        log.info("=== Setup mode: opening login page ===")
        log.info("Open noVNC at http://localhost:7900 to log in manually.")

        global _setup_scraper
        _setup_scraper = SahibindenScraper()

        try:
            _setup_scraper.start_browser()
            login_url = f"{BASE_URL}/giris"
            _setup_scraper.driver.get(login_url)
            log.info(f"Browser opened to {login_url}")
            log.info("Log in via noVNC, then call POST /setup?action=done")

            return jsonify({
                "status": "waiting",
                "message": "Browser is open. Log in via noVNC (http://localhost:7900), "
                           "then call POST /setup?action=done to save cookies and close.",
                "login_url": login_url,
            }), 200

        except Exception as e:
            log.error(f"Setup error: {e}")
            _setup_scraper.stop_browser()
            _setup_scraper = None
            return jsonify({"status": "error", "message": str(e)}), 500

    elif action == "done":
        log.info("=== Setup complete: saving cookies and closing browser ===")

        if "_setup_scraper" not in globals() or _setup_scraper is None:
            return jsonify({
                "status": "error",
                "message": "No setup session active. Call POST /setup first.",
            }), 400

        try:
            # Check if we're logged in by looking for login indicators
            page_source = _setup_scraper.driver.page_source
            logged_in = "cikis" in page_source.lower() or "hesabim" in page_source.lower()

            _setup_scraper.stop_browser()
            _setup_scraper = None

            if logged_in:
                log.info("Login detected! Cookies saved to persistent profile.")
                return jsonify({
                    "status": "success",
                    "message": "Logged in! Cookies saved. Future scrapes will use this session.",
                }), 200
            else:
                log.info("Cookies saved (login status unclear).")
                return jsonify({
                    "status": "ok",
                    "message": "Browser closed. Cookies saved, but login was not confirmed.",
                }), 200

        except Exception as e:
            log.error(f"Setup done error: {e}")
            return jsonify({"status": "error", "message": str(e)}), 500

    else:
        return jsonify({
            "status": "error",
            "message": "Unknown action. Use POST /setup or POST /setup?action=done",
        }), 400


# Global reference for setup browser session
_setup_scraper = None


@app.route("/scrape", methods=["POST"])
def scrape():
    """
    Trigger a full scraping run.
    Scrapes all configured search profiles and saves results to MySQL.
    Called by n8n on a daily schedule.
    """
    log.info("=== Scraping triggered via API ===")
    start_time = datetime.now()

    scraper = SahibindenScraper()
    db = Database()

    try:
        # Step 1: Start browser (connects to Selenium Grid)
        scraper.start_browser()

        # Step 2: Scrape all search profiles
        listings = scraper.scrape_all()

        if not listings:
            log.info("No listings found.")
            return jsonify({
                "status": "warning",
                "message": "No listings found",
                "listings_count": 0,
            }), 200

        log.info(f"Successfully scraped {len(listings)} listings total.")

        # Step 3: Save to database
        saved_count = 0
        if db.connect():
            saved_count = db.insert_listings_batch(listings)
            db.update_daily_summary()
        else:
            log.error("Could not connect to database.")
            return jsonify({
                "status": "error",
                "message": "Database connection failed",
            }), 500

        # Calculate duration
        duration = (datetime.now() - start_time).total_seconds()
        log.info(f"=== Scraping completed in {duration:.1f}s ===")

        return jsonify({
            "status": "success",
            "listings_scraped": len(listings),
            "listings_saved": saved_count,
            "duration_seconds": round(duration, 1),
            "timestamp": start_time.isoformat(),
        }), 200

    except Exception as e:
        log.error(f"Scraping error: {e}")
        return jsonify({
            "status": "error",
            "message": str(e),
        }), 500

    finally:
        scraper.stop_browser()
        db.disconnect()


# ----- Run the Flask server -----
if __name__ == "__main__":
    log.info("=== Sahibinden Scraper API starting ===")
    log.info("Endpoints: GET /health | POST /setup | POST /scrape")
    app.run(host="0.0.0.0", port=5000)
