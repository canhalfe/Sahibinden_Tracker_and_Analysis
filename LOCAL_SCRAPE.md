# CAPTCHA "Basılı Tut" Geçemediğinde: Lokal Çekim

noVNC üzerinden **"basılı tut"** CAPTCHA’sı genelde düzgün çalışmaz (fare olayları uzun basma olarak gitmeyebilir). Böyle günlerde çekimi **kendi bilgisayarında**, gerçek Chrome ile çalıştır: CAPTCHA’yı normal basılı tutarak geçersin, veri yine Docker’daki MySQL’e yazılır.

---

## Adımlar

1. **MySQL’in çalıştığından emin ol**  
   Docker’da ise: `docker compose up -d mysql` (scraper’ı açmana gerek yok).

2. **Lokal çalıştırma için .env**  
   Proje kökündeki `.env` dosyasında şunları ayarla:
   - **Standart Chrome kullan** (undetected_chromedriver Windows’ta sorun çıkarıyorsa):
     - `USE_STANDARD_CHROME=1`
   - **MySQL Docker’daysa:**
     - `DB_HOST=localhost`
     - `DB_PORT=3307`  
   (Sadece lokal MySQL kullanıyorsan DB_PORT=3306 kalsın.)

3. **Bağımlılık (ilk seferde):**  
   `pip install webdriver-manager` (veya `pip install -r requirements.txt`)

4. **Proje kökünden çalıştır:**
   ```bash
   cd c:\Users\deedr\Desktop\Car-Info-Tracker_
   python -m scraper.main
   ```
   Chrome **senin bilgisayarında** açılır. CAPTCHA çıkarsa "basılı tut"u normal şekilde çöz; scraper aynı şekilde devam eder.

5. **İşin bitince**  
   İstersen `.env`’deki `DB_PORT`’u tekrar 3306 yap (lokal MySQL kullanıyorsan). Sadece Docker MySQL kullanıyorsan 3307’de bırakabilirsin.

---

## Özet

| Ortam        | Ne zaman / neden                          |
|-------------|--------------------------------------------|
| **Docker**  | Günlük otomatik (n8n), CAPTCHA çıkmayınca |
| **Lokal**   | CAPTCHA "basılı tut" çıktığında, noVNC’siz çözmek için |

Veri her iki durumda da aynı MySQL’e (Docker’daki) yazılır; sadece tarayıcı senin makinede açılır.
