import time
import random
import sys
import subprocess

import undetected_chromedriver as uc

# Workaround: uc.Chrome.__del__ can raise OSError (WinError 6 "invalid handle") on Windows
# when Chrome is already closed. Patch __del__ to suppress that so script exits cleanly.
if sys.platform == "win32":
    _original_del = getattr(uc.Chrome, "__del__", None)
    if _original_del is not None:
        def _safe_del(self):
            try:
                _original_del(self)
            except Exception:
                pass
        uc.Chrome.__del__ = _safe_del

from selenium.webdriver import Chrome
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager

from scraper.config import (
    SEARCH_PROFILES,
    LISTINGS_PER_PROFILE,
    PAGE_SIZE,
    REQUEST_DELAY_MIN,
    REQUEST_DELAY_MAX,
    HEADLESS,
    BASE_URL,
    CHROME_PROFILE_DIR,
    USE_STANDARD_CHROME,
)

# Fix Windows console encoding (no-op on Linux/Docker)
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")


class SahibindenScraper:
    """Scrapes vehicle listings from sahibinden.com using Selenium."""

    def __init__(self):
        self.driver = None
        self.listings = []

    def _get_chrome_major_version(self):
        """Detect installed Chrome major version (e.g. 144). Works on Windows and Linux/Docker."""
        try:
            if sys.platform == "win32":
                # Windows: read from registry (Chrome does not output --version to console)
                result = subprocess.run(
                    ['reg', 'query', r'HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon', '/v', 'version'],
                    capture_output=True, text=True, timeout=5,
                )
                if result.returncode != 0:
                    return None
                # Output: "version    REG_SZ    131.0.6778.85" -> 131
                for line in result.stdout.splitlines():
                    if "REG_SZ" in line:
                        version_str = line.strip().split()[-1]
                        return int(version_str.split(".")[0])
                return None
            else:
                # Linux/Docker
                result = subprocess.run(
                    ["google-chrome", "--version"],
                    capture_output=True, text=True, timeout=5,
                )
                version_str = result.stdout.strip().split()[-1]
                return int(version_str.split(".")[0])
        except Exception:
            return None

    def start_browser(self):
        """
        Initialize Chrome browser.
        - If USE_STANDARD_CHROME=1: standard Selenium + webdriver-manager (stable on Windows locally).
        - Else: undetected-chromedriver (Docker / CAPTCHA bypass).
        """
        if USE_STANDARD_CHROME:
            # Standard Selenium Chrome - works reliably on Windows when undetected_chromedriver fails
            print("[Scraper] Using standard Chrome (USE_STANDARD_CHROME=1).")
            options = ChromeOptions()
            if HEADLESS:
                options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--window-size=1920,1080")
            options.add_argument("--lang=tr-TR")
            options.add_argument("--no-first-run")
            options.add_argument("--no-default-browser-check")
            options.add_argument("--disable-features=ChromeWhatsNewUI")
            service = ChromeService(ChromeDriverManager().install())
            self.driver = Chrome(service=service, options=options)
            self.driver.implicitly_wait(10)
            print("[Scraper] Browser started (standard Selenium Chrome).")
            return

        # undetected_chromedriver (Docker / default)
        options = uc.ChromeOptions()
        if HEADLESS:
            options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--lang=tr-TR")
        options.add_argument("--no-first-run")
        options.add_argument("--no-default-browser-check")
        options.add_argument("--disable-features=ChromeWhatsNewUI")

        chrome_version = self._get_chrome_major_version()
        if chrome_version == 145:
            chrome_version = 144
            print("[Scraper] Chrome 145 detected; using driver for 144 (better compatibility).")
        elif chrome_version:
            print(f"[Scraper] Detected Chrome version: {chrome_version}")

        kwargs = {"options": options}
        if chrome_version:
            kwargs["version_main"] = chrome_version
        if CHROME_PROFILE_DIR:
            kwargs["user_data_dir"] = CHROME_PROFILE_DIR
            print(f"[Scraper] Using persistent Chrome profile: {CHROME_PROFILE_DIR}")
        else:
            print("[Scraper] No persistent profile configured (fresh session).")

        self.driver = uc.Chrome(**kwargs)
        self.driver.implicitly_wait(10)
        print("[Scraper] Browser started (undetected-chromedriver).")

    def _warm_up(self):
        """
        Visit sahibinden.com homepage before scraping.
        This establishes cookies and makes subsequent requests look
        like natural browsing (homepage → search → listings).
        A real user would never jump directly to a filtered search page.
        """
        print("[Scraper] Warm-up: visiting sahibinden.com homepage...")
        try:
            self.driver.get(BASE_URL)
            time.sleep(random.uniform(3, 5))

            # Check if CAPTCHA appears on homepage
            page_source = self.driver.page_source
            if "captcha" in page_source.lower() or "olagan" in page_source.lower():
                print("[Scraper] CAPTCHA on homepage. Waiting for manual solve...")
                # Wait up to 120s for CAPTCHA to be solved
                start = time.time()
                while time.time() - start < 120:
                    page_source = self.driver.page_source
                    if "captcha" not in page_source.lower() and "olagan" not in page_source.lower():
                        break
                    time.sleep(3)

            print("[Scraper] Warm-up complete. Cookies established.")
        except Exception as e:
            print(f"[Scraper] Warm-up failed (non-critical): {e}")

    def stop_browser(self):
        """Close the browser. Ignores errors (e.g. WinError 6 invalid handle if Chrome already closed)."""
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
            self.driver = None
            print("[Scraper] Browser closed.")

    def _random_delay(self):
        """Wait a random amount of time between requests."""
        delay = random.uniform(REQUEST_DELAY_MIN, REQUEST_DELAY_MAX)
        print(f"[Scraper] Waiting {delay:.1f}s...")
        time.sleep(delay)

    def wait_for_captcha(self, timeout=120):
        """
        Wait for user to solve CAPTCHA if present.
        Returns True if page loaded successfully.
        """
        start_time = time.time()

        while time.time() - start_time < timeout:
            page_source = self.driver.page_source

            if "searchResultsTable" in page_source or "searchResults" in page_source:
                return True

            if "captcha" in page_source.lower() or "olagan" in page_source.lower():
                elapsed = int(time.time() - start_time)
                print(f"[Scraper] CAPTCHA detected. Please solve it in the browser... ({elapsed}s / {timeout}s)")
                time.sleep(3)
            else:
                time.sleep(2)

        print("[Scraper] Timeout waiting for CAPTCHA.")
        return False

    def _parse_price(self, price_text):
        """Parse price text like '1.475.000 TL' into a float."""
        try:
            cleaned = price_text.replace("TL", "").replace(".", "").replace(",", ".").strip()
            return float(cleaned)
        except (ValueError, AttributeError):
            return 0

    def _parse_kilometers(self, km_text):
        """Parse kilometer text like '42.500' into an integer."""
        try:
            cleaned = km_text.replace(".", "").replace(" km", "").strip()
            return int(cleaned)
        except (ValueError, AttributeError):
            return None

    def _parse_date(self, date_text):
        """Parse date text like '26 Ocak | 2026' into 'YYYY-MM-DD' format."""
        months = {
            "Ocak": "01", "Şubat": "02", "Mart": "03", "Nisan": "04",
            "Mayıs": "05", "Haziran": "06", "Temmuz": "07", "Ağustos": "08",
            "Eylül": "09", "Ekim": "10", "Kasım": "11", "Aralık": "12",
        }
        try:
            cleaned = date_text.replace("|", "").strip()
            parts = cleaned.split()
            if len(parts) >= 3:
                day = parts[0].zfill(2)
                month = months.get(parts[1], "01")
                year = parts[2]
                return f"{year}-{month}-{day}"
        except Exception:
            pass
        return None

    def _parse_listing_row(self, row, profile):
        """
        Parse a single listing row from a FILTERED search results page.

        Filtered page table structure (10 cells per row):
        Cell 0: Photo/link (contains listing URL)
        Cell 1: Package (e.g. "Executive Plus", "Joy", "Touch")
        Cell 2: Ad title
        Cell 3: Year
        Cell 4: Kilometers
        Cell 5: Color
        Cell 6: Price
        Cell 7: Date
        Cell 8: City
        Cell 9: Action buttons
        """
        try:
            listing_id = row.get_attribute("data-id")
            if not listing_id:
                return None

            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) < 9:
                return None

            # Get listing URL from Cell 0
            listing_url = ""
            try:
                link = cells[0].find_element(By.TAG_NAME, "a")
                listing_url = link.get_attribute("href") or ""
            except NoSuchElementException:
                pass

            # Parse cells based on filtered page structure
            package = cells[1].text.strip() if len(cells) > 1 else ""
            # Cell 2 = ad title (we don't store this)
            year_text = cells[3].text.strip() if len(cells) > 3 else ""
            km_text = cells[4].text.strip() if len(cells) > 4 else ""
            # Cell 5 = color (we don't store this)
            price_text = cells[6].text.strip() if len(cells) > 6 else ""
            date_text = cells[7].text.strip() if len(cells) > 7 else ""
            city_text = cells[8].text.strip() if len(cells) > 8 else ""

            # Parse values
            year = int(year_text) if year_text.isdigit() else None
            kilometers = self._parse_kilometers(km_text)
            price = self._parse_price(price_text)
            listing_date = self._parse_date(date_text)
            city = city_text.split("|")[0].strip() if city_text else ""

            # Brand, Series, Model, FuelType, Transmission come from the profile
            return {
                "ListingID": int(listing_id),
                "Brand": profile["brand"],
                "Series": profile["series"],
                "Model": profile["model"],
                "Package": package,
                "Year": year,
                "Kilometers": kilometers,
                "FuelType": profile["fuel_type"],
                "Transmission": profile["transmission"],
                "Price": price,
                "Currency": "TRY",
                "City": city,
                "ListingDate": listing_date,
                "ListingURL": listing_url,
                "IsActive": 1,
            }

        except Exception as e:
            print(f"[Scraper] Parse error: {e}")
            return None

    def scrape_profile(self, profile):
        """
        Scrape listings for a single search profile.
        Requests PAGE_SIZE rows from the page, collects the first
        LISTINGS_PER_PROFILE valid listings (skips ads/showcase rows).
        """
        name = profile["name"]
        url = profile["url"] + f"&viewType=Classic&pagingSize={PAGE_SIZE}"
        profile_listings = []

        print(f"\n[Scraper] === {name} ===")
        print(f"[Scraper] URL: {url}")

        try:
            self.driver.get(url)
            time.sleep(3)

            # Wait for CAPTCHA if needed; None = abort entire scrape
            if not self.wait_for_captcha(timeout=120):
                print("[Scraper] CAPTCHA timeout - stopping scrape (no further profiles).")
                return None

            # Wait for listings
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "tr.searchResultsItem"))
            )

            # Find all listing rows on the page
            rows = self.driver.find_elements(By.CSS_SELECTOR, "tr.searchResultsItem")
            skipped = 0

            # Iterate through all rows, collect first LISTINGS_PER_PROFILE valid ones
            for row in rows:
                if len(profile_listings) >= LISTINGS_PER_PROFILE:
                    break

                try:
                    listing = self._parse_listing_row(row, profile)
                    if listing and listing["Price"] > 0:
                        profile_listings.append(listing)
                    else:
                        skipped += 1
                except Exception as e:
                    print(f"[Scraper] Error parsing row: {e}")
                    skipped += 1
                    continue

            print(f"[Scraper] Found {len(profile_listings)} listings for {name} (skipped {skipped} invalid rows)")

        except TimeoutException:
            print(f"[Scraper] Timeout loading: {name}")
        except Exception as e:
            print(f"[Scraper] Error scraping {name}: {e}")

        return profile_listings

    def scrape_all(self):
        """Scrape all configured search profiles."""
        self.listings = []

        # Warm-up: visit homepage first to establish cookies
        # This mimics natural browsing and reduces CAPTCHA risk
        self._warm_up()
        self._random_delay()

        for i, profile in enumerate(SEARCH_PROFILES):
            profile_listings = self.scrape_profile(profile)
            if profile_listings is None:
                # CAPTCHA timeout: stop scrape, do not continue to other profiles
                break
            self.listings.extend(profile_listings)

            # Delay between profiles (not after the last one)
            if i < len(SEARCH_PROFILES) - 1:
                self._random_delay()

        print(f"\n[Scraper] === Grand total: {len(self.listings)} listings ===")
        return self.listings
