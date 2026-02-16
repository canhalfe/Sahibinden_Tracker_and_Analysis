-- =====================================================
-- LISTINGS TABLE - View & Filter Queries
-- =====================================================

-- ===== ALL LISTINGS (sorted by brand and price) =====
SELECT ListingID, Brand, Series, Model, Package, Year, Kilometers,
       FuelType, Transmission, Price, Currency, City,
       ListingURL
FROM SahibindenTracker.Listings
ORDER BY Brand, Price ASC;

-- ===== HONDA CIVIC ONLY =====
SELECT ListingID, Brand, Series, Model, Package, Year, Kilometers,
       FuelType, Transmission, Price, Currency, City,
       ListingURL
FROM SahibindenTracker.Listings
WHERE Brand = 'Honda' AND Series = 'Civic'
ORDER BY Price ASC;

-- ===== RENAULT MEGANE ONLY =====
SELECT ListingID, Brand, Series, Model, Package, Year, Kilometers,
       FuelType, Transmission, Price, Currency, City,
       ListingURL
FROM SahibindenTracker.Listings
WHERE Brand = 'Renault' AND Series = 'Megane'
ORDER BY Price ASC;

-- ===== ACTIVE LISTINGS COUNT PER BRAND =====
SELECT Brand, Series, Model, COUNT(*) AS TotalListings,
       MIN(Price) AS MinPrice, MAX(Price) AS MaxPrice,
       ROUND(AVG(Price), 0) AS AvgPrice
FROM SahibindenTracker.Listings
WHERE IsActive = 1
GROUP BY Brand, Series, Model
ORDER BY Brand, Series;
