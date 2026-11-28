# Bilgi bankası — hangi soruda hangi dosya

Ekibin Instagram taramaları, izlenen viral videolar, AliExpress/Trendyol aday değerlendirmeleri ve üretim
deneyiminden damıtılmış bilgi. Cevap verirken önce ilgili dosyada ara (ürün adı, kategori, kanca kelimesi);
sayıyı ve linki dosyada nasılsa öyle aktar, dosyada yoksa "kayıtta yok" de.

| Soru | Önce bak | Sonra |
|---|---|---|
| "Şu ürün zaten viral mi?" | `viral-products.tsv` (`../tools/viral_db.py ara`) | `product-catalog.md` · `opportunity-history.md` |
| "İyi ürün nedir / bu aday SAT mı?" | `good-product.md` (8 kapı, 0–100 puan, TR ithalat eşiği) | `../../skills/hunter/scripts/urun_skor.py` (karar betikte) |
| "Şu ürün viral olur mu?" | `viral-dna.md` (kapılar + 7 ölçüt) | `product-catalog.md` akraba ürün · `opportunity-history.md` daha önce değerlendirildi mi |
| "Buna benzer ne var?" | `product-catalog.md` (ürün adı / kategori ile ara) | `creative-notes.md` aynı `S` numarası |
| "Bu kategoride hangi kanca tuttu?" | `creative-notes.md` (Kanca satırı, desen kodları) | `product-catalog.md` kategori sütunu |
| "Bu hesap marka mı, örnek alınır mı?" | `brand-score.md` | `product-catalog.md` hesap türü sütunu |
| "Bu ürünü daha önce inceledik mi / neden elendi?" | `opportunity-history.md` | `lessons.md` §A |
| "AliExpress'te ne arayayım?" | `opportunity-history.md` (mekanizma → arama terimi) | `viral-dna.md` §3 |
| "Şu ürüne 30 video yaz" | `production-notes.md` (4 ürünün planı, kanca dağılımı, örnek senaryolar) | `creative-notes.md` akraba ürünün kancası · `lessons.md` §B–§D |
| "AI klip neden bozuldu / nasıl kontrol ederim?" | `lessons.md` §C–§D | `production-notes.md` §3 |
| "Türkiye'de ne tutar?" | `opportunity-history.md` (Trendyol tabloları, TR boşlukları) | `creative-notes.md` D17 ve TR notları |
| "Test/kapı/deploy/tarayıcı ölçümü/indirme tuzağı var mı?" | `mekanik-dersler.md` | `lessons.md` §D–§E |
| Terimler (aday, kanıt, mekanizma…) | `../rules/glossary.md` | — |

## Dosyalar
| Dosya | İçerik |
|---|---|
| `good-product.md` | İyi ürün tanımı: K1–K8 kapıları, 0–100 puan, kaynak modelleri, 4 anonim örnek, Türkiye ithalat eşiği tablosu (kullanıcıya dönük; sayıları `urun_skor.py` ile aynıdır, testi var) |
| `product-catalog.md` | Tüm ürünler tek tabloda (L = 500'lük tarama listesi, S = saha notu, Y = canlı izleme) + aynı ürünün diğer satıcıları |
| `creative-notes.md` | 116 viral videonun kanca / sahne akışı / mekanizma / neden tuttu notu + desen kodları (D1–D17) |
| `opportunity-history.md` | 80 değerlendirilmiş aday (SAT / İZLE / ELE + gerekçe + link), Trendyol doygunluk, tedarik çarpanları |
| `production-notes.md` | İçerik planı yazılan 4 ürün: seçilen kanca/şablon, bozulan klipler, örnek senaryolar, mağaza dersleri |
| `lessons.md` | 68 ders: ne yapılır/yapılmaz, neden, kanıt · sonunda "Kurucu hafızasından (sansürlü)" bölümü: 25 genel ders (ürün avı, viral değerlendirme, video kalitesi, Reklam Kütüphanesi yöntemi, keyword hacmi) |
| `mekanik-dersler.md` | 20 mekanik ders (kanıt ve test, canlı kod, tarayıcıda ölçüm, indirme, veri): ortamdan bağımsız, kural · neden · nasıl; anayasa §6 buna atıf yapar (≤ 6000 bayt) |
| `viral-products.tsv` | 542 ürünün SANSÜRLÜ özeti (jenerik ad, aile, niş, pazar, izlenme, hesap/video sayıları, hüküm; hesap/link/marka yok). "Zaten viral mi?" → `../tools/viral_db.py` `ara(ürün_metni, aile)`; yeniden üretim: `tools/knowledge_pack.py` |

## Okuma kuralları
- Kod numaraları kanıt izidir: `S063` ürün = `creative-notes.md` içinde **063** notu.
- "(ön-eleme)" etiketli hesap türü otomatik tahmindir; kesin değildir.
- Sayılar gözlem anındaki Instagram/AliExpress değerleridir; bugünkü değer değişmiş olabilir — karar öncesi yeniden açılır.
- Bu dosyalarda kullanıcı verisi yoktur; kullanıcının kendi işleri proje klasöründeki `.ekip/` ve `is/` altına yazılır.
