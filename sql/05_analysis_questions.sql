-- =====================================================
-- ANALİZ SORULARI VE SORGULAR
-- Veri: Listings, PriceHistory, DailySummary
-- =====================================================

-- ===== VERİ KAPSAMI (kaç günlük veri var?) =====
SELECT MIN(SummaryDate) AS ilk_gun,
       MAX(SummaryDate) AS son_gun,
       COUNT(DISTINCT SummaryDate) AS toplam_gun_sayisi
FROM DailySummary;


-- ===== SORU 1: Hangi modelin ortalama fiyatında yüzdesel olarak en çok artış olmuş? =====
-- (İlk gün vs son gün ortalama fiyat karşılaştırması)
WITH ilk_gun AS (
    SELECT Brand, Series, Model, AvgPrice
    FROM DailySummary
    WHERE SummaryDate = (SELECT MIN(SummaryDate) FROM DailySummary)
),
son_gun AS (
    SELECT Brand, Series, Model, AvgPrice
    FROM DailySummary
    WHERE SummaryDate = (SELECT MAX(SummaryDate) FROM DailySummary)
)
SELECT s.Brand, s.Series, s.Model,
       ROUND(i.AvgPrice, 0) AS ilk_gun_ortalama,
       ROUND(s.AvgPrice, 0) AS son_gun_ortalama,
       ROUND(s.AvgPrice - i.AvgPrice, 0) AS fark_tl,
       ROUND(100.0 * (s.AvgPrice - i.AvgPrice) / NULLIF(i.AvgPrice, 0), 2) AS yuzde_degisim
FROM son_gun s
JOIN ilk_gun i ON s.Brand = i.Brand AND s.Series = i.Series AND s.Model = i.Model
ORDER BY yuzde_degisim DESC;


-- ===== SORU 2: Hangi modelin ortalama fiyatında en çok düşüş olmuş? =====
-- (Aynı sorgu, yüzde_degisim ASC ile sıralanabilir)


-- ===== SORU 3: Marka/model bazında son gün ortalama fiyat sıralaması =====
SELECT Brand, Series, Model,
       ROUND(AvgPrice, 0) AS ortalama_fiyat,
       MinPrice AS min_fiyat,
       MaxPrice AS max_fiyat,
       TotalListings AS ilan_sayisi
FROM DailySummary
WHERE SummaryDate = (SELECT MAX(SummaryDate) FROM DailySummary)
ORDER BY AvgPrice ASC;


-- ===== SORU 4: Günlük ortalama fiyat trendi (tüm modeller) =====
SELECT SummaryDate, Brand, Series, Model,
       ROUND(AvgPrice, 0) AS ortalama_fiyat,
       TotalListings AS ilan_sayisi
FROM DailySummary
ORDER BY SummaryDate, Brand, Series;


-- ===== SORU 5: Hangi ilanlar fiyat değiştirdi? (PriceHistory kullanan) =====
SELECT l.ListingID, l.Brand, l.Series, l.Model, l.Package, l.Year, l.Price AS guncel_fiyat,
       (SELECT COUNT(*) FROM PriceHistory ph WHERE ph.ListingID = l.ListingID) AS kayit_sayisi,
       (SELECT MIN(ph.Price) FROM PriceHistory ph WHERE ph.ListingID = l.ListingID) AS ilk_fiyat,
       (SELECT MAX(ph.RecordedAt) FROM PriceHistory ph WHERE ph.ListingID = l.ListingID) AS son_kayit
FROM Listings l
WHERE EXISTS (SELECT 1 FROM PriceHistory ph WHERE ph.ListingID = l.ListingID)
  AND l.IsActive = 1
ORDER BY l.Brand, l.Series;


-- ===== SORU 6: Km–fiyat ilişkisi (son çekimdeki aktif ilanlar) =====
SELECT Brand, Series, Model, Year, Kilometers, Price, City, Package
FROM Listings
WHERE IsActive = 1
  AND Kilometers IS NOT NULL
  AND Kilometers > 0
ORDER BY Brand, Series, Price ASC;


-- ===== SORU 7: Paket (donanım) bazında ortalama fiyat =====
SELECT Brand, Series, Model,
       COALESCE(Package, '(belirtilmemiş)') AS paket,
       COUNT(*) AS ilan_sayisi,
       ROUND(AVG(Price), 0) AS ortalama_fiyat,
       MIN(Price) AS min_fiyat,
       MAX(Price) AS max_fiyat
FROM Listings
WHERE IsActive = 1
GROUP BY Brand, Series, Model, Package
ORDER BY Brand, Series, ortalama_fiyat;


-- ===== SORU 8: Şehir bazında ilan dağılımı ve ortalama fiyat =====
SELECT Brand, Series, City,
       COUNT(*) AS ilan_sayisi,
       ROUND(AVG(Price), 0) AS ortalama_fiyat
FROM Listings
WHERE IsActive = 1 AND City IS NOT NULL AND City != ''
GROUP BY Brand, Series, City
HAVING COUNT(*) >= 2
ORDER BY Brand, Series, ilan_sayisi DESC;
