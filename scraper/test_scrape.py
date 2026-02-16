"""
Test script to analyze table structure on filtered sahibinden pages.
"""

import time
import sys
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By

sys.stdout.reconfigure(encoding="utf-8")


def test_structure():
    print("[Test] Starting browser...")

    options = uc.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--lang=tr-TR")

    driver = uc.Chrome(options=options)

    try:
        # Test with Honda Civic filtered URL
        url = "https://www.sahibinden.com/honda-civic-1.5-vtec-executive-plus/sahibinden?a116445=1263354&a4_max=75000&sorting=price_asc&a5_min=2023&unchangingTracks=true&pagingSize=5"
        print(f"[Test] Navigating to: {url}")
        driver.get(url)
        time.sleep(5)

        # Wait for CAPTCHA if needed
        for i in range(40):
            if "searchResultsTable" in driver.page_source or "searchResults" in driver.page_source:
                print("[Test] Page loaded!")
                break
            if "captcha" in driver.page_source.lower() or "olagan" in driver.page_source.lower():
                print(f"[Test] CAPTCHA - solve it... ({i*3}s)")
            time.sleep(3)

        # Find column headers first
        print("\n=== TABLE HEADERS ===")
        headers = driver.find_elements(By.CSS_SELECTOR, "table.searchResultsTable thead th")
        for i, th in enumerate(headers):
            print(f"  Header {i}: {th.text.strip()}")

        # Analyze first 3 rows
        rows = driver.find_elements(By.CSS_SELECTOR, "tr.searchResultsItem")
        print(f"\n=== FOUND {len(rows)} ROWS ===")

        for row_idx, row in enumerate(rows[:3]):
            print(f"\n--- Row {row_idx + 1} ---")
            listing_id = row.get_attribute("data-id")
            print(f"  data-id: {listing_id}")

            cells = row.find_elements(By.TAG_NAME, "td")
            print(f"  Total cells: {len(cells)}")

            for i, cell in enumerate(cells):
                text = cell.text.strip().replace("\n", " | ")
                # Also check for links
                links = cell.find_elements(By.TAG_NAME, "a")
                href = ""
                if links:
                    href = links[0].get_attribute("href") or ""
                    if href and len(href) > 80:
                        href = href[:80] + "..."

                if text or href:
                    print(f"  Cell {i}: '{text}'" + (f"  [link: {href}]" if href else ""))
                else:
                    print(f"  Cell {i}: (empty)")

        print("\n[Test] Browser closing in 10 seconds...")
        time.sleep(10)

    except Exception as e:
        print(f"[Test] Error: {e}")
    finally:
        try:
            driver.quit()
        except Exception:
            pass
        print("[Test] Done.")


if __name__ == "__main__":
    test_structure()
