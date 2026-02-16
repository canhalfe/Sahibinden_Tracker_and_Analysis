-- =====================================================
-- SAHIBINDEN.COM VEHICLE PRICE TRACKING SYSTEM
-- Database and Table Creation Script
-- =====================================================

-- 1. Create database
CREATE DATABASE IF NOT EXISTS SahibindenTracker
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

-- 2. Select database
USE SahibindenTracker;

-- 3. Main listings table
-- One row per vehicle listing
CREATE TABLE IF NOT EXISTS Listings (
    ListingID BIGINT PRIMARY KEY COMMENT 'Sahibinden listing ID',
    Brand VARCHAR(50) NOT NULL COMMENT 'Brand (BMW, Mercedes, etc.)',
    Series VARCHAR(100) COMMENT 'Series (3 Series, C Class, etc.)',
    Model VARCHAR(100) NOT NULL COMMENT 'Model (320i, C180, etc.)',
    Package VARCHAR(100) COMMENT 'Trim/Package (M Sport, AMG, etc.)',
    Year INT COMMENT 'Vehicle year',
    Kilometers INT COMMENT 'Mileage',
    FuelType VARCHAR(20) COMMENT 'Fuel type (Gasoline, Diesel, etc.)',
    Transmission VARCHAR(20) COMMENT 'Transmission (Automatic, Manual)',
    Price DECIMAL(15,2) NOT NULL COMMENT 'Price',
    Currency VARCHAR(10) DEFAULT 'TRY' COMMENT 'Currency',
    City VARCHAR(50) COMMENT 'City',
    ListingDate DATE COMMENT 'Listing date',
    ScrapedAt DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT 'Data scrape timestamp',
    ListingURL VARCHAR(500) COMMENT 'Listing URL',
    IsActive TINYINT(1) DEFAULT 1 COMMENT 'Is listing still active'
);

-- 4. Price history table
-- Tracks price changes for the same listing
CREATE TABLE IF NOT EXISTS PriceHistory (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    ListingID BIGINT NOT NULL,
    Price DECIMAL(15,2) NOT NULL COMMENT 'Price at that time',
    RecordedAt DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT 'Record timestamp',
    FOREIGN KEY (ListingID) REFERENCES Listings(ListingID) ON DELETE CASCADE
);

-- 5. Daily summary table
-- Statistics per brand/model for each day
CREATE TABLE IF NOT EXISTS DailySummary (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    Brand VARCHAR(50),
    Series VARCHAR(100),
    Model VARCHAR(100),
    SummaryDate DATE,
    AvgPrice DECIMAL(15,2) COMMENT 'Average price',
    MinPrice DECIMAL(15,2) COMMENT 'Minimum price',
    MaxPrice DECIMAL(15,2) COMMENT 'Maximum price',
    TotalListings INT COMMENT 'Total listing count',
    UNIQUE KEY unique_daily (Brand, Series, Model, SummaryDate)
);

-- 6. Indexes (for performance)
CREATE INDEX idx_listings_brand_model ON Listings(Brand, Series, Model);
CREATE INDEX idx_listings_scraped ON Listings(ScrapedAt);
CREATE INDEX idx_price_history_listing ON PriceHistory(ListingID);

-- 7. Verification query
SELECT 'Database and tables created successfully!' AS Result;
SHOW TABLES;
