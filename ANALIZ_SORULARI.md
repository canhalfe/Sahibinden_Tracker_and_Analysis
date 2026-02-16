# Analiz Soruları – Sahibinden Fiyat Takip

## Plan

- **Yarın** sahibinden’den bir çekim daha yapılacak → 3 günlük veri.
- Analiz, yarınki çekimden sonra yapılacak (daha net sonuçlar için).
- Aklına gelen ek soruları aşağıdaki "Ek sorular" bölümüne ekleyebilirsin; analiz öncesi SQL’e taşırız.

---

## Elimizdeki veri

- **Tablo:** `Listings` (ilanlar), `PriceHistory` (fiyat geçmişi), `DailySummary` (günlük özet)
- **Gün sayısı:** Şu an **2 gün** (ilk gün – son gün). Daha fazla gün biriktikçe trend analizleri güçlenir.
- **Modeller:** Honda Civic, Renault Megane, Fiat Egea, VW Golf, Renault Clio, Ford Focus (profil sayısına göre değişir)

---

## Analiz soruları (liste)

1. **Hangi modelin ortalama fiyatında yüzdesel olarak en çok artış olmuş?**  
   (İlk gün vs son gün DailySummary ortalama fiyat karşılaştırması.)

2. **Hangi modelin ortalama fiyatında en çok düşüş olmuş?**  
   (Aynı hesaplama, en negatif yüzde.)

3. **Marka/model bazında son gün ortalama fiyat sıralaması**  
   (En ucuzdan pahalıya veya tam tersi.)

4. **Günlük ortalama fiyat trendi**  
   (Her gün için marka/model bazında ortalama fiyat – zaman serisi.)

5. **Hangi ilanlar fiyat değiştirdi?**  
   (PriceHistory’de birden fazla kayıt olan ilanlar; ilk fiyat vs güncel fiyat.)

6. **Km–fiyat ilişkisi**  
   (Aynı model içinde düşük km’li ilanların fiyatları; scatter veya tablo.)

7. **Paket (donanım) bazında ortalama fiyat**  
   (Executive Plus, Joy, Touch vb. – paket başına ortalama/min/max fiyat.)

8. **Şehir bazında ilan dağılımı ve ortalama fiyat**  
   (Hangi şehirde kaç ilan var, ortalama fiyat ne?)

---

## SQL nerede?

- **Veri kapsamı + yukarıdaki soruların sorguları:** `sql/05_analysis_questions.sql`  
- Çalıştırmak: MySQL client veya Power BI/Excel’de bu sorguları kullanabilirsin.

---

## Not

- **Yüzdesel artış/azalış** için en az **2 gün** DailySummary verisi gerekir; şu an var.
- **Fiyat değişen ilan** analizi, aynı ilanın farklı günlerde tekrar çekilmesine bağlı; günlük scrape ile zamanla zenginleşir.
- Daha fazla gün biriktikçe: “Son 7 günde en çok artan model”, “Son 30 günde ortalama fiyat trendi” gibi sorular eklenebilir.

---

## Ek sorular (sonradan eklenebilir)

- *(Buraya aklına gelen yeni analiz sorularını ekleyebilirsin.)*
