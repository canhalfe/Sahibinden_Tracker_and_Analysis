# Sahibinden Tracker & Analysis

sahibinden.com'dan belirli marka/model ikinci el araç fiyatlarını günlük çeken, MySQL'e kaydeden ve Power BI/Excel ile analiz edilen otomasyon sistemi.

## Ne Yapar?

- **6 arama profili** (Honda Civic, Renault Megane, Fiat Egea, VW Golf, Renault Clio, Ford Focus)
- Her profilden **50 ilan** çeker (viewType=Classic, pagingSize=50)
- **MySQL**'e kaydeder (Listings, PriceHistory, DailySummary)
- **n8n** ile günlük zamanlanır (örn. 13:00)
- **noVNC** ile CAPTCHA manuel çözülebilir

## Gereksinimler

- **Docker Desktop** (Windows: WSL 2 gerekli)
- Sahibinden hesabı (CAPTCHA geçmek için; "beni hatırla" ile oturum kalıcı)

## Kurulum

### 1. Repoyu klonla

```bash
git clone https://github.com/canhalfe/Sahibinden_Tracker_and_Analysis.git
cd Sahibinden_Tracker_and_Analysis
```

### 2. .env oluştur

```bash
copy .env.example .env
```

`.env` dosyasını aç, `DB_PASSWORD` ve gerekirse diğer değerleri düzenle:

| Değişken | Açıklama |
|----------|----------|
| DB_PASSWORD | MySQL root şifresi |
| DB_NAME | Veritabanı adı (varsayılan: SahibindenTracker) |
| DB_USER | MySQL kullanıcı (varsayılan: root) |
| DB_PORT | 3307 (Docker MySQL için) veya 3306 (lokal MySQL) |

### 3. Docker ile başlat

```bash
docker compose up -d --build
```

İlk çalıştırmada image build edilir (~2–3 dk). 3 container ayağa kalkar: MySQL, Scraper, n8n.

### 4. İlk kullanım: Sahibinden girişi

Sahibinden bazen CAPTCHA gösterir. Oturum kalıcı olsun diye bir kez giriş yapman gerekir:

1. **noVNC** aç: http://localhost:7900
2. **Setup tetikle:** `POST http://localhost:5000/setup` (Postman, curl veya n8n ile)
3. Tarayıcıda sahibinden **giriş sayfası** açılır
4. Hesabınla **giriş yap**, "beni hatırla"yı işaretle, bir iki sayfa gezin
5. **Bittiğinde:** `POST http://localhost:5000/setup?action=done` — cookie'ler kaydedilir

### 5. n8n workflow oluştur

1. **n8n** aç: http://localhost:5678
2. Yeni workflow: **Schedule Trigger** (örn. her gün 13:00)
3. **HTTP Request** node: `POST http://scraper:5000/scrape`
4. Kaydet ve **Activate** et

## Portlar ve Adresler

| Servis | URL | Açıklama |
|--------|-----|----------|
| noVNC | http://localhost:7900 | Tarayıcıyı görüntüle, CAPTCHA çöz |
| n8n | http://localhost:5678 | Workflow yönetimi |
| Scraper API | http://localhost:5000 | GET /health, POST /scrape, POST /setup |
| MySQL | localhost:3307 | Power BI, Excel bağlantısı |

## Manuel Çekim

**API ile:**
```bash
curl -X POST http://localhost:5000/scrape
```

**Lokal (CAPTCHA "basılı tut" noVNC'de geçmiyorsa):**
- `.env`'de `USE_STANDARD_CHROME=1` ve `DB_PORT=3307` ayarla
- `pip install -r requirements.txt`
- `python -m scraper.main`

Detay: [LOCAL_SCRAPE.md](LOCAL_SCRAPE.md)

## Veritabanı

- **Listings:** İlanlar (marka, model, yıl, km, fiyat, paket, şehir, URL)
- **PriceHistory:** Fiyat değişim geçmişi
- **DailySummary:** Günlük marka/model özetleri

SQL sorguları: `sql/` klasöründe

## Analiz

- Analiz soruları: [ANALIZ_SORULARI.md](ANALIZ_SORULARI.md)
- Sorgular: `sql/05_analysis_questions.sql`
- Power BI / Excel: MySQL'e `localhost:3307` ile bağlan

## Lisans

MIT
