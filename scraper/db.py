import mysql.connector
from mysql.connector import Error
from datetime import datetime
from scraper.config import DB_CONFIG


class Database:
    """Handles all MySQL database operations for the price tracker."""

    def __init__(self):
        self.connection = None

    def connect(self):
        """Establish connection to MySQL database."""
        try:
            self.connection = mysql.connector.connect(**DB_CONFIG)
            if self.connection.is_connected():
                print(f"[DB] Connected to MySQL - {DB_CONFIG['database']}")
                return True
        except Error as e:
            print(f"[DB] Connection failed: {e}")
            return False

    def disconnect(self):
        """Close the database connection."""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("[DB] Connection closed.")

    def insert_listing(self, listing: dict):
        """
        Insert a new listing or update if it already exists.
        Also records the price in PriceHistory.
        """
        if not self.connection or not self.connection.is_connected():
            self.connect()

        cursor = self.connection.cursor()

        try:
            # Insert or update listing
            sql = """
                INSERT INTO Listings 
                    (ListingID, Brand, Series, Model, Package, Year, Kilometers,
                     FuelType, Transmission, Price, Currency, City, 
                     ListingDate, ListingURL, IsActive, ScrapedAt)
                VALUES 
                    (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    Price = VALUES(Price),
                    IsActive = 1,
                    ScrapedAt = VALUES(ScrapedAt)
            """
            values = (
                listing.get("ListingID"),
                listing.get("Brand"),
                listing.get("Series"),
                listing.get("Model"),
                listing.get("Package"),
                listing.get("Year"),
                listing.get("Kilometers"),
                listing.get("FuelType"),
                listing.get("Transmission"),
                listing.get("Price"),
                listing.get("Currency", "TRY"),
                listing.get("City"),
                listing.get("ListingDate"),
                listing.get("ListingURL"),
                listing.get("IsActive", 1),
                datetime.now(),
            )
            cursor.execute(sql, values)

            # Record price in history
            sql_history = """
                INSERT INTO PriceHistory (ListingID, Price)
                VALUES (%s, %s)
            """
            cursor.execute(sql_history, (listing["ListingID"], listing["Price"]))

            self.connection.commit()
            return True

        except Error as e:
            print(f"[DB] Insert error: {e}")
            self.connection.rollback()
            return False
        finally:
            cursor.close()

    def insert_listings_batch(self, listings: list):
        """Insert multiple listings at once."""
        success_count = 0
        for listing in listings:
            if self.insert_listing(listing):
                success_count += 1
        print(f"[DB] Inserted {success_count}/{len(listings)} listings.")
        return success_count

    def update_daily_summary(self):
        """
        Calculate and insert/update daily summary statistics
        for each brand/series/model combination.
        """
        if not self.connection or not self.connection.is_connected():
            self.connect()

        cursor = self.connection.cursor()

        try:
            sql = """
                INSERT INTO DailySummary 
                    (Brand, Series, Model, SummaryDate, AvgPrice, MinPrice, MaxPrice, TotalListings)
                SELECT 
                    Brand, Series, Model, CURDATE(),
                    AVG(Price), MIN(Price), MAX(Price), COUNT(*)
                FROM Listings
                WHERE IsActive = 1
                GROUP BY Brand, Series, Model
                ON DUPLICATE KEY UPDATE
                    AvgPrice = VALUES(AvgPrice),
                    MinPrice = VALUES(MinPrice),
                    MaxPrice = VALUES(MaxPrice),
                    TotalListings = VALUES(TotalListings)
            """
            cursor.execute(sql)
            self.connection.commit()
            print(f"[DB] Daily summary updated for {cursor.rowcount} brand/model combinations.")

        except Error as e:
            print(f"[DB] Summary update error: {e}")
            self.connection.rollback()
        finally:
            cursor.close()

    def mark_inactive_listings(self, active_ids: list):
        """Mark listings that were not found in the latest scrape as inactive."""
        if not active_ids:
            return

        if not self.connection or not self.connection.is_connected():
            self.connect()

        cursor = self.connection.cursor()

        try:
            placeholders = ",".join(["%s"] * len(active_ids))
            sql = f"""
                UPDATE Listings 
                SET IsActive = 0 
                WHERE ListingID NOT IN ({placeholders})
                AND IsActive = 1
            """
            cursor.execute(sql, active_ids)
            self.connection.commit()
            print(f"[DB] Marked {cursor.rowcount} listings as inactive.")

        except Error as e:
            print(f"[DB] Mark inactive error: {e}")
            self.connection.rollback()
        finally:
            cursor.close()
