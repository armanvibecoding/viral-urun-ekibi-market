# Sıra puanı, kanıt dosyası ve SAT / ELE

Ne zaman okunur: aday sıralanırken ve kısa listeye kanıt dosyası yazılırken (akış adım 5–7).

## 1. Sıra puanı (yalnız K1–K3 kapılarını geçmiş, DNA ≥4 adaylar)
DNA puanı adayları ayırt etmiyor (gerçek listede çoğu 5–7/7 aldı). Sıralama bu dört eksenle yapılır:

| Eksen | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| **A** Mekanizma gücü | akraba yok | akraba var, mekanizma zayıf (M4/M13 tek başına) | akraba 1–2 milyon | akraba ≥3 bağımsız markada milyon ya da M2/M3 |
| **B** Girilebilirlik (pazar) | aynı ürün pazarda çok satıcı + ucuz | aynı ürün var, birkaç satıcı | yalnız niş satıcı / pahalı orijinal | pazarda aynısı yok |
| **C** Marj (hedef satış ÷ normal maliyet+kargo) | <1,5× | 1,5–2× | 2–3× | ≥3× |
| **D** Üretilebilirlik (videoda gösterme) | — | gösterilir ama mekanizma doğrulanmadı / AI bozabilir | gerçek çekim ya da AI ile net gösterilir | — |

Toplam 0–11. Eşitlikte B büyük olan önde. Ölçülemeyen eksen (B "ana oturum" yazılı) puanı düşürmez, `denetle` "sıra puanı eksik" notu yazar. Satış fiyatı hedefi: seçilen pazarda 25–70 $ bandı veya pazardaki en yakın rakibin biraz altı/üstü (gerekçesiyle).

## 2. Karar kuralı — YALNIZ SAT (kurucu kararı 2026-11-25)
Kapı ve puan kaynağı: `${CLAUDE_PLUGIN_ROOT}/core/knowledge/good-product.md` (8 kapı K1–K8, 0–100 puan, TR ithalat eşiği); hüküm `${CLAUDE_SKILL_DIR}/scripts/urun_skor.py` betiğindedir (≥ 65 SAT · 50–64 SAT-KOŞULLU, kullanıcıya SAT olarak gider · < 50 ya da kanıtlı kapı engeli ELE · marj ya da tedarik ölçülmediyse DOĞRULA). Aşağıdaki kurallar korunur; betik onlara ek, daha sıkı bir kapıdır.
Kullanıcıya yalnız SAT ürünleri gider. İZLE ve SAT-KOŞULLU ayrı sınıf değildir; İZLE listesi kullanıcıya sunulmaz.
- **SAT:** kanıt dosyası var **ve** KANITLANMIŞ olumsuz engel yok: veto (lisans/marka görünümü, tehlikeli/yasaklı, riskli kargo) · kanıtlı negatif katkı (marj) · kanıtlı doygunluk ya da "aynı ürün zaten viral" kanıtı (satıcı sayısı eşiğin üstü, ≥500 bin izlenmeli aynı ürün videosu) · eşiğin altında ölçülmüş talep/sıra (sıra <8, DNA <4) · mekanizma çalışmıyor kanıtı (alıcı videosunda/yorumda ürün sözünü tutmuyor; satıcı videosu AI ve ürün kareden kareye değişiyor).
- **Doğrulanamayanlar engel değil nottur:** zaten-viral kontrolü yapılamadı (Amazon/TikTok Shop/Meta), marj/ROAS hesaplanmadı, numune/alıcı videosu yok, sıra puanı eksik, TR gönderim belirsiz → SAT yazılır; durum satırına `SAT-KOŞULLU: <ilk testte kontrol edilecek>` (eski yazım, SAT sayılır) ya da kart notu olarak yazılır ve Excel/özet kartında "ilk testte kontrol et" olur. Ders (mekanizma doğrulanmadan 30 video üretildi) bu yüzden kalkmadı: not kartın en üstündedir, kurucu ilk testte bunu görür.
- **ELE:** yukarıdaki kanıtlı engellerden biri ya da `Google viral: var` (aynı ürün daha önce viral olmuş). Sebep ürüne özgü tek cümle → `is/firsat/elenenler.md` (denetim kaydı; kullanıcıya listelenmez).
- Fiyat: Trendyol'daki fiyat hedef satış/rakip fiyatıdır; alış (`marj.csv` `urun_maliyeti`) tedarikçiden gelir. "Aynı ürün başka yerde daha ucuz" tedarikçi için marjdır, ELE sebebi değildir; yalnız pazar mağazasında aynı ürün BİZİM hedef satışımızın altında çok satıcıdaysa (doygunluk kanıtı) ELE.
- **Kota:** hedef "N SAT bulana kadar" (varsayılan N=5, kullanıcı değiştirebilir); arama/sayfa sayısı üst güvenlik sınırıdır. N'e ulaşılamazsa kullanıcıya tek satır: `Hedef N üründü, k buldum. Sebep: …` (İZLE listesi yok). `firsat_kontrol.py ozet adaylar.md --hedef N` bu özeti üretir.
- Gerekçe ürüne özgü olmalı ("güzel ürün" değil, "aynı ürün Walmart'ta 24 $, bizim maliyet 22 $ → marj yok").

**Ders (kaynak çalışma):** en yüksek puanlı aday seçildi, satıcı videosu AI'dı ve ürün kareden kareye değişiyordu; mekanizma hiç doğrulanmadan 30 video üretildi ve kullanılamadı.
→ Mekanizma doğrulanmadıysa SAT kartının ilk notu "ilk testte mekanizmayı alıcı videosuyla doğrula (numune)" olur; mekanizma ÇALIŞMADIĞI kanıtlanırsa ELE.

## 3. Kanıt dosyası şablonu — `is/firsat/kanit/NN-urun-adi.md`
```
# NN — <ürün adı> — Karar: SAT | ELE
Neden güçlü: <ürüne özgü tek cümle; kullanıcıya AYNEN gider: kim, hangi derdi için alır ve neden bu ürün>
Google viral: <yok|aile|var> · arama: "<Google sorgusu>" · kanıt: <URL|yok> · YYYY-AA-GG
(Karar ELE ise üçüncü satır: Neden elendi: <ürüne özgü tek cümle, kanıtla; kullanıcıya aynen gider>)
Pazar: <TR/ABD/…> · Tarih: YYYY-AA-GG · Aday satırı: is/firsat/adaylar.md #N

## Çürütme denemeleri (önce bunlar; her biri bulgu + URL)
1. Daha önce denendi mi? (TikTok/YouTube/Instagram, Shopify mağazaları; denenip öldüyse neden)
2. Doygunluk (pazar mağazası: aynı ürün kaç satıcı, fiyat)
3. İlgi trendi (Google Trends = göreli ilgi, satış değildir)
4. Marj (tablo aşağıda; alış tedarikçiden, Trendyol fiyatı satış/rakip fiyatı)
5. Risk: reklam politikası, kargo (kırılgan/ağır/pil/sıvı), iade, IP/tasarım tescili, gümrük
6. Gösterilebilirlik: fayda 3 sn'de gösterilir mi, hangi mekanizma (M kodu)?
7. Mekanizma doğrulama: gerçek alıcı fotoğrafı/videosu linki — yoksa "doğrulanamadı"

## İlk testte kontrol et (doğrulanamayanlar; SAT'ı engellemez, kartta not olur)
Numune/alıcı videosu · zaten-viral kontrolü yapılamayan kaynak · marj/ROAS · gönderim süresi — hangisi doğrulanamadıysa tek satır.

## Lehte kanıt (çürütme bittikten sonra)
## Marj tablosu (iniş maliyetiyle — `marj_hesap.py` çıktısından kopyala; `references/marj-ivme-puan.md` §1)
| Pazar | Ürün | Kargo | Gümrük/tarife | Aracı | Ödeme | İade/COD reddi | İniş | Satış (net) | Kâr | Çarpan | Teslim (gün) | Rakip fiyatı (URL) |
UYARI satırları (doğrulanmamış oran) "Bulunamayan veri"ye aynen yazılır.
## İvme (t0 → t7, `ivme_olc.py bant`)
| Sinyal | t0 (tarih) | t7 (tarih) | Bant |
## Ürün puanı (P1–P10, 0–20; eşik deneme)
## Riskler
## Nasıl viral olur: en uygun 3 kanca + format (mekanizma kodu ve akraba not no ile)
## Bulunamayan veri
```
Bulunamayan veri "bulunamadı/doğrulanamadı" yazılır, tahminle doldurulmaz.

**Kullanıcı kartı (kurucu kararı 2026-11-26; `core/tools/evidence_card.py`):** ilk iki satır zorunludur. `Neden güçlü` etiket değil açıklamadır ("SAT", "güçlü ürün" yazılmaz; ölçülmüş bir şey söyler). `Google viral` için Google'da EN AZ iki sorgu yapılır (ürün adı + "viral"/"tiktok"; pazarın dilinde) ve sonuç yazılır: `yok` = aynı ürünün viral olduğuna dair iz yok · `aile` = benzer ürün viral olmuş (talep işareti, kanıt linki şart) · `var` = AYNI ürün bu pazarda daha önce viral olmuş (kanıt linki şart) → ELE. Google açılamadıysa satır yazılmaz: ürün kullanıcıya gitmez ("kontrol bekliyor").

## 4. Sınama (ajan çıktısı kabulünden önce, zorunlu)
1. `python3 "<beceri klasörü>/scripts/firsat_kontrol.py" sinama is/firsat/adaylar.md` → rastgele 3 satır.
2. Üçünün ürün sayfasını aç: satış, normal fiyat, ürün kimliği (benzer ≠ aynı) tutuyor mu?
3. Desen iddiası varsa (akraba not no): `core/knowledge/viral-dna.md`'de o not o mekanizmada geçiyor mu?
4. Biri tutmazsa tablonun tamamı "şüpheli" → ajan bulguyla tekrar çağrılır; hata türü `.ekip/DERSLER.md`'ye yazılır.
   Aynı hata türü 2. kez görülürse ajan talimatındaki yanlış yönlendiren cümle değiştirilir (kural eklemek yetmez).
