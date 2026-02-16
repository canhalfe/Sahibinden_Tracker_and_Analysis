## PROJE: Sahibinden.com Araç Fiyat Takip ve Analiz Sistemi

### PROJE AMACI:
sahibinden.com'dan belirli marka/model ikinci el araç fiyatlarını günlük olarak çekip MySQL'e kaydeden, Excel ve Power BI ile analiz edilen bir otomasyon sistemi. Tamamı Docker Compose ile tek komutla ayağa kalkıyor.

### PROJE KLASÖRÜ:
c:\Users\deedr\Desktop\Car-Info-Tracker_

### MEVCUT PROJE YAPISI:
```
Car-Info-Tracker_/
├── .dockerignore               # Docker build'den hariç tutulanlar
├── .env                        # Ortam değişkenleri (DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD)
├── docker-compose.yml          # 3 servis: mysql, scraper, n8n
├── requirements.txt            # selenium, undetected-chromedriver, mysql-connector-python, python-dotenv, setuptools, flask
├── run_scraper.bat             # (ESKİ - artık kullanılmıyor, silinecek)
├── test_page.html              # (ESKİ - test amaçlı, silinecek)
├── 6b6b4594-...txt             # (ESKİ - notlar, silinecek)
│
├── docker/
│   ├── Dockerfile              # selenium/standalone-chrome base + Python + undetected-chromedriver + Flask
│   └── start.sh                # Xvfb/VNC/noVNC başlat + Flask API başlat
│
├── scraper/
│   ├── __init__.py
│   ├── api.py                  # Flask API: GET /health, POST /scrape (n8n buraya istek atar)
│   ├── config.py               # DB ayarları, arama profilleri, scraper ayarları
│   ├── db.py                   # Database sınıfı: insert, update, daily summary, price history
│   ├── main.py                 # Lokal çalıştırma giriş noktası (python -m scraper.main)
│   ├── scraper.py              # SahibindenScraper sınıfı: tarayıcı yönetimi, sayfa parse, ilan çekme
│   └── test_scrape.py          # (ESKİ - tablo yapısı test scripti, silinecek)
│
├── sql/
│   ├── 01_create_database.sql  # Veritabanı + 3 tablo oluşturma (Docker ilk açılışta otomatik çalışır)
│   ├── 02_listings_queries.sql # Listings tablosu sorguları (tümü, Honda, Megane, özet)
│   ├── 03_price_history_queries.sql  # Fiyat geçmişi sorguları
│   ├── 04_daily_summary_queries.sql  # Günlük özet sorguları
│   └── list_control_query.sql  # Veri temizleme sorguları (cleanup)
│
└── logs/                       # Günlük log dosyaları (YYYY-MM-DD.log)
```

### DOCKER MİMARİSİ (3 container, 1 network):
```
docker compose up -d  →  3 container ayağa kalkar:

┌─────────────────────────────────────────────────────────┐
│  Docker Network: tracker-net                            │
│                                                         │
│  ┌────────────┐  ┌─────────────────────────┐            │
│  │ MySQL 8.0  │  │ n8n                     │            │
│  │ :3306      │  │ :5678                   │            │
│  │            │  │ Schedule 13:00 daily     │            │
│  └─────▲──────┘  └───────────┬─────────────┘            │
│        │                     │ HTTP POST /scrape        │
│        │                     ▼                          │
│  ┌─────┴─────────────────────────────────┐              │
│  │ Scraper (all-in-one container)        │              │
│  │ Base: selenium/standalone-chrome      │              │
│  │ + Python + undetected-chromedriver    │              │
│  │ + Flask API (:5000)                   │              │
│  │ + noVNC (:7900) - CAPTCHA çözmek için │              │
│  └───────────────────────────────────────┘              │
└─────────────────────────────────────────────────────────┘
     ↓ :3307       ↓ :5678      ↓ :7900       ↓ :5000
   Power BI      n8n UI       noVNC         Scraper API
```

| Container | Image | Portlar | Görevi |
|-----------|-------|---------|--------|
| tracker-mysql | mysql:8.0 | 3307:3306 | Veritabanı (3307 dışarı, çünkü lokal MySQL 3306'da) |
| tracker-scraper | tracker-scraper (custom) | 5000:5000, 7900:7900 | Python scraper + Chrome + noVNC |
| tracker-n8n | n8nio/n8n | 5678:5678 | Günlük zamanlayıcı (13:00 → POST /scrape) |

### MYSQL VERITABANI (SahibindenTracker):
3 tablo var:
- **Listings**: Ana ilan bilgileri (ListingID PK, Brand, Series, Model, Package, Year, Kilometers, FuelType, Transmission, Price, Currency, City, ListingDate, ScrapedAt, ListingURL, IsActive)
- **PriceHistory**: Fiyat değişim takibi (ID, ListingID FK, Price, RecordedAt)
- **DailySummary**: Günlük marka/model bazında istatistikler (Brand, Series, Model, SummaryDate, AvgPrice, MinPrice, MaxPrice, TotalListings)

MySQL localhost:3306 üzerinde çalışıyor (lokal), Docker'da 3307 portundan erişiliyor.

### SCRAPER NASIL ÇALIŞIYOR:
1. Flask API `/scrape` endpoint'ine POST gelir (n8n veya manuel)
2. undetected-chromedriver ile Chrome başlatılır (Cloudflare bypass)
3. Her profil için sahibinden filtrelenmiş sayfası açılır (pagingSize=50)
4. CAPTCHA çıkarsa bekler (noVNC localhost:7900'den çözülür, çoğu zaman çıkmıyor)
5. Sayfadaki tüm satırlar taranır, geçerli ilk 20 ilan alınır (reklam/vitrin satırları atlanır)
6. İlanlar parse edilir (fiyat, km, yıl, şehir, paket, URL)
7. MySQL'e INSERT/UPDATE yapılır (ON DUPLICATE KEY UPDATE)
8. PriceHistory'ye fiyat kaydedilir
9. DailySummary güncellenir
10. JSON sonuç döner: {status, listings_scraped, listings_saved, duration_seconds}

### FİLTRELENMİŞ SAYFA TABLO YAPISI:
Filtrelenmiş sahibinden sayfalarında tablo yapısı GENEL sayfadan farklıdır:
- Cell 0: Fotoğraf/link (ilan URL'si burada)
- Cell 1: Paket (Executive Plus, Joy, Touch vb.)
- Cell 2: İlan başlığı
- Cell 3: Yıl
- Cell 4: Kilometre
- Cell 5: Renk
- Cell 6: Fiyat
- Cell 7: Tarih
- Cell 8: Şehir
- Cell 9: Aksiyon butonları
Brand, Series, Model bilgileri sayfada YOK, config.py'deki profile'dan alınıyor.

### MEVCUT ARAMA PROFİLLERİ (config.py):
1. **Honda Civic 1.5 VTEC Executive Plus**: 2023+, 75.000km altı, hasarsız, değişensiz, benzin, otomatik
2. **Renault Megane 1.3 TCe Otomatik**: 2020+, 120.000km altı, hasarsız, değişensiz, benzin, otomatik, sedan

### n8n WORKFLOW (Docker - localhost:5678):
- Workflow adı: "Daily Scraper"
- Schedule Trigger: Her gün 13:00
- HTTP Request: POST http://scraper:5000/scrape
- Durum: Published (aktif)
- Hesap bilgileri: Docker'da yeni oluşturuldu (n8n_data volume'unda saklanıyor)

### TAMAMLANAN ADIMLAR:
✅ Adım 1: n8n kurulumu (npm ile lokal - artık Docker'da)
✅ Adım 2: MySQL veritabanı oluşturma (SahibindenTracker + 3 tablo)
✅ Adım 3: n8n workflow oluşturma (Schedule Trigger + HTTP Request)
✅ Adım 4: Python Selenium scraper (undetected-chromedriver ile çalışıyor)
✅ Adım 5: Excel + Power BI MySQL bağlantısı (ODBC DSN: SahibindenTracker, port 3307 için güncellenmeli)
✅ Adım 6: Günlük scheduler (Windows Task Scheduler KALDIRILDI, n8n Docker'da hallediyor)
✅ Adım 7: Filtreli scraping (Honda Civic + Renault Megane profilleri)
✅ Docker'a taşıma: 3 container (mysql + scraper + n8n), docker compose up ile tek komutla çalışıyor
✅ SQL sorgu dosyaları: Listings, PriceHistory, DailySummary için ayrı dosyalar

### YAPILMASI GEREKEN ADIMLAR:

⏳ **Cookie/Tarayıcı Profili Kalıcılığı (ÖNCELİK)**
- Şu an her scrape'de Chrome temiz açılıyor → sahibinden "yeni ziyaretçi" olarak görüyor → CAPTCHA riski
- Hedef: Chrome profil/cookie verilerini Docker volume ile kalıcı yapmak
- İlk seferde elle gezinip cookie oluşturmak, sonraki çekimlerde aynı profili kullanmak
- Bu sayede CAPTCHA çıkma sıklığı azalır
- Referans: lastmedia-bot-launcher'ın çerezlendirme yaklaşımı (profil kaydetme + yeniden kullanma)

⏳ **Adım 8: Power BI'da görselleştirme + analiz soruları oluştur**
- Power BI MySQL bağlantısını Docker MySQL'e (port 3307) güncellemek gerekebilir
- Analiz soruları belirlenmeli (fiyat trendi, marka karşılaştırma, km-fiyat ilişkisi vb.)

⏳ **Adım 9: Power BI raporu hazırla**
- Analiz sorularına göre görsel rapor

⏳ **Adım 10: Projeyi paketle, README yaz, GitHub'a yükle**

⏳ **Gereksiz dosyaları temizle (proje bitiminde)**:
- test_page.html (test amaçlı HTML dosyası)
- 6b6b4594-6cff-48fe-a4c4-1df397cf5a92.txt (eski notlar)
- run_scraper.bat (eski lokal çalıştırma scripti - Docker hallediyor)
- scraper/test_scrape.py (eski tablo yapısı test scripti)

### KULLANICININ ÇALIŞMA ORTAMI:
- Windows 10 (win32 10.0.26200)
- Python 3.14
- MySQL localhost:3306 (root kullanıcı - lokal kurulum hala mevcut)
- Docker Desktop v29.2.0, Docker Compose v5.0.2
- Chrome tarayıcı (güncel versiyon 145)
- Power BI Desktop kurulu
- Excel kurulu (ODBC ile MySQL'e bağlı)
- n8n artık Docker'da çalışıyor (eski npm kurulumu hala mevcut olabilir)

### TEKNİK DETAYLAR:
- Scraper container base image: selenium/standalone-chrome:latest (Chrome 144 + Xvfb + VNC + noVNC)
- Üstüne Python 3.14 + pip + undetected-chromedriver kurulu
- start.sh: selenium entry_point.sh (Xvfb/VNC/noVNC) + Flask API'yi birlikte başlatır
- Chrome versiyon algılama: scraper.py'de _get_chrome_major_version() ile otomatik
- pagingSize=50 isteniyor, geçerli ilk 20 ilan alınıyor (reklam/vitrin satırları atlanır)
- restart: unless-stopped → Docker Desktop açıkken container'lar otomatik çalışır

### ÇALIŞMA YÖNTEMİ:
- ADIM ADIM gidiyoruz
- Her adımda: ANLAT → GÖSTER → UYGULAT
- Kullanıcı her adımı anlamak istiyor, sadece kodu yapıştırıp geçme
- Analiz kısmı Python ile DEĞİL, Excel ve Power BI ile yapılacak (kullanıcı tercihi)
- Tüm isimlendirmeler İngilizce olacak (global proje)
- Tablo formatında açıklama yaparken text wrap kullan
