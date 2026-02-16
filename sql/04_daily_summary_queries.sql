-- =====================================================
-- DAILY SUMMARY TABLE - Daily statistics per brand/model
-- =====================================================

-- ===== ALL DAILY SUMMARIES =====
SELECT Brand, Series, Model, SummaryDate,
       AvgPrice, MinPrice, MaxPrice, TotalListings
FROM SahibindenTracker.DailySummary
ORDER BY SummaryDate DESC, Brand, Series;

-- ===== HONDA CIVIC - DAILY TREND =====
SELECT SummaryDate, AvgPrice, MinPrice, MaxPrice, TotalListings
FROM SahibindenTracker.DailySummary
WHERE Brand = 'Honda' AND Series = 'Civic'
ORDER BY SummaryDate ASC;

-- ===== RENAULT MEGANE - DAILY TREND =====
SELECT SummaryDate, AvgPrice, MinPrice, MaxPrice, TotalListings
FROM SahibindenTracker.DailySummary
WHERE Brand = 'Renault' AND Series = 'Megane'
ORDER BY SummaryDate ASC;

-- ===== ALL BRANDS - LATEST DAY COMPARISON =====
SELECT Brand, Series, Model, AvgPrice, MinPrice, MaxPrice, TotalListings
FROM SahibindenTracker.DailySummary
WHERE SummaryDate = (SELECT MAX(SummaryDate) FROM SahibindenTracker.DailySummary)
ORDER BY Brand, Series;
