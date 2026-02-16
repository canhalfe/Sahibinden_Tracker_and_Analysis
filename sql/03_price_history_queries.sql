-- =====================================================
-- PRICE HISTORY TABLE - Track price changes over time
-- =====================================================

-- ===== ALL PRICE HISTORY (with listing details) =====
SELECT ph.ID, ph.ListingID, l.Brand, l.Series, l.Model, l.Package,
       ph.Price, ph.RecordedAt
FROM SahibindenTracker.PriceHistory ph
JOIN SahibindenTracker.Listings l ON ph.ListingID = l.ListingID
ORDER BY ph.ListingID, ph.RecordedAt DESC;

-- ===== LISTINGS WITH PRICE CHANGES (price went up or down) =====
SELECT ph.ListingID, l.Brand, l.Series, l.Model,
       COUNT(DISTINCT ph.Price) AS DifferentPrices,
       MIN(ph.Price) AS LowestPrice,
       MAX(ph.Price) AS HighestPrice,
       MAX(ph.Price) - MIN(ph.Price) AS PriceDifference
FROM SahibindenTracker.PriceHistory ph
JOIN SahibindenTracker.Listings l ON ph.ListingID = l.ListingID
GROUP BY ph.ListingID, l.Brand, l.Series, l.Model
HAVING COUNT(DISTINCT ph.Price) > 1
ORDER BY PriceDifference DESC;

-- ===== PRICE HISTORY FOR A SPECIFIC LISTING =====
-- Change the ListingID value to inspect a specific listing
-- SELECT ph.Price, ph.RecordedAt
-- FROM SahibindenTracker.PriceHistory ph
-- WHERE ph.ListingID = 123456789
-- ORDER BY ph.RecordedAt ASC;
