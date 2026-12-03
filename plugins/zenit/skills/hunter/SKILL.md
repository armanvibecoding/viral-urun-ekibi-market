---
name: hunter
description: Hunter (Ürün avı: AliExpress · Trendyol · Instagram · Meta reklam). Finds products to sell from AliExpress or Trendyol and proves the case. AliExpress'te viral DNA'ya uyan henüz patlamamış ürünü, Trendyol'da ilgi gören ucuz ürünü, Instagram Reels/Keşfet'te ya da Meta Reklam Kütüphanesi'nde (niş × pazar) zaten ölçeklenen ürünü bulur, "zaten viral mi" kontrolünü pazara göre yapar, kanıt dosyası yazar ve kullanıcıya YALNIZ SAT gösterir. "Ürün bul", "AliExpress'ten ürün bul", "Trendyol'dan ürün bul", "Trendyol fırsatı", "henüz patlamamış ürün ara", "winner ürün avı", "Türkiye'de satılacak ürün", "bu ürün tutar mı", "Instagram'dan ürün bul", "Keşfet'ten viral ürün çıkar", "Reels'te ürün avı", "insta taraması yap", "viral ürün listesi", "Meta Reklam Kütüphanesi'nden niş tara", "bu nişte trend ürün ne", "rakip reklamları topla", "kazanan reklam bul", "ad library taraması", "hangi mağaza ölçekleniyor", "Shopify reklam toplayıcı", "pazar başına çok reklam topla", "derin analiz kuyruğu" isteklerinde çağır.
---

# Ürün avı (AliExpress · Trendyol)

## Kaynak seçimi (ilk iş)
| Kullanıcı ne dedi / ne var | Kaynak | Akış |
|---|---|---|
| "Trendyol", "Türkiye'de ucuza alıp markalı satalım", pazar TR ve kullanıcı Trendyol istedi | **Trendyol** | `${CLAUDE_SKILL_DIR}/trendyol/AKIS.md` (betikler `trendyol/scripts/`) |
| "AliExpress", "viral olacak ürün", pazar TR dışı ya da belirtilmedi | **AliExpress** | bu dosyadaki Akış |
| "Instagram'dan / Keşfet'ten / Reels'ten ürün bul", viral ürün listesi | **Instagram keşif** | `${CLAUDE_SKILL_DIR}/sources/radar/KAYNAK.md` |
| "Meta Reklam Kütüphanesi", niş tara, kazanan reklam, hangi mağaza ölçekleniyor | **Meta reklam** | `${CLAUDE_SKILL_DIR}/sources/spy/KAYNAK.md` |
Belirsizse varsayılan AliExpress; kullanıcı ikisini de isterse önce AliExpress, sonra Trendyol (ayrı `is/firsat/` ve `is/firsat/trendyol/`). Instagram ve Meta kaynakları aday bulur (`is/kesfet/`, `is/meta/`); ürün AliExpress akışının kapılarından (zaten-viral, kanıt savcısı) geçmeden SAT olmaz. Aşağıdaki Yalnız-SAT, hafıza ve brief kuralları dört kaynakta da geçerlidir.

## AliExpress kaynağı

**Yalnız SAT:** kullanıcıya (sohbet özeti, Excel ana sayfası, rapor) YALNIZ SAT ürünleri gider; İZLE ve SAT-KOŞULLU ayrı sınıf değildir. ELE yalnız kanıtlı engeldir (veto · kanıtlı negatif marj · kanıtlı doygunluk/zaten viral · eşiğin altında talep/sıra); doğrulanamayan ölçüt (zaten viral, marj, numune, sıra puanı …) engel değil, SAT kartında "ilk testte kontrol et" notudur. Elenenler `elenenler.md` ve Excel'in gizli "Ayrıntı" sayfasında denetim için kalır; kullanıcıya listelenmez.

**Amaç:** seçilen pazarda henüz kimsenin büyütmediği ama viral ürün DNA'sına uyan ürünü kanıtla bulmak.
**Bitiş durumu:** `is/firsat/adaylar.md` sıralı ve denetimden geçmiş; kısa listedeki her ürünün
`is/firsat/kanit/` altında kanıt dosyası var; onaylanan SAT ürününün `urun-paketi.json` dosyası yazılmış; kullanıcıya
5–10 satırlık özet verilmiş; `.ekip/DURUM.md` güncel.

Önce oku: `${CLAUDE_PLUGIN_ROOT}/core/knowledge/viral-dna.md` (ölçüt) ve `${CLAUDE_PLUGIN_ROOT}/core/rules/glossary.md` (terimler).
Terimler (aday, kanıt, tutmamış, tutabilir, SAT/ELE) yalnız sözlükteki anlamıyla kullanılır.
**Tarif:** `${CLAUDE_PLUGIN_ROOT}/core/playbooks/06-trendyol-and-aliexpress-hunt.md` (ürün SAYFASINDAN oku; AliExpress "This seller: N | Total sales: M" ayrımı; öneri bölümü sayıları alınmaz; sınama 3/3; estetik filtre).

## Hafıza protokolü (her aşamada)
| Ne zaman | Ne yapılır |
|---|---|
| Başlarken | `.ekip/DURUM.md` ve `.ekip/KARARLAR.md` okunur. `is/firsat/` yoksa `${CLAUDE_SKILL_DIR}/references/dosya-sablonlari.md`'ye göre kurulur. |
| Başlarken (ivme) | `is/firsat/ivme.csv` varsa `python3 "${CLAUDE_SKILL_DIR}/scripts/ivme_olc.py" bekleyen is/firsat/ivme.csv` → t7 günü gelen ürünler önce ölçülür. |
| Pazar | KARARLAR.md'de `\| pazar \|` satırı varsa o kullanılır. Yoksa kullanıcıya **bir kez** sorulur (TR / ABD / diğer: hangi ülke) ve `- YYYY-AA-GG \| pazar \| <cevap>` eklenir. Alt ajan ya da sınav modunda pazar brifte/vaka dosyasında verildiyse sorulmaz, o kullanılır. |
| Her terim aranmadan önce | `is/firsat/aramalar.md`'de var mı bakılır; aranan terim aynı satıra sonucuyla yazılır. |
| Her ürün önerilmeden önce | Tekrar kontrolü (aşağıdaki komut). "DAHA ONCE GORULDU" çıkan ürün önerilmez. |
| Her aşama sonunda | `.ekip/DURUM.md` üzerine yazılır (aktif iş, aşama, son çıktı, sıradaki adım, bekleyen onay). |
| Kullanıcı karar verince | Hemen `.ekip/KARARLAR.md`'ye eklenir (pazar, onaylanan ürün, yasak, harcama onayı). Yazılmayan karar yok sayılır. |
| Hata tekrarlanınca | `.ekip/DERSLER.md`'ye "- konu: ders (kanıt dosyası)" eklenir. |

Tekrar kontrolü — macOS/Linux `python3`, Windows `py -3` (orada `python3` Microsoft Store'u açar):
`python3 "${CLAUDE_SKILL_DIR}/scripts/firsat_kontrol.py" tekrar is/firsat "<AliExpress linki veya ürün adı>"`

Uzun tablo sohbete yazılmaz, dosyaya yazılır. Sohbete yalnız özet + dosya yolu.

## Akış
1. **Pazar** — yukarıdaki kurala göre. Pazar belli olmadan "zaten viral" kontrolü yapılmaz.
2. **DNA ölçütü** — `viral-dna.md` §3'ten 3–5 mekanizma seç; yüksek paylaşımlı (M14, M11, M7, M8, M6) ve
   yüksek izlenmeli (M3, M2) gruplardan en az birer tane. Kullanıcının kendi keşif notları (Instagram kaynağının çıktısı) varsa
   onlardaki milyonluk ürünler akraba olarak eklenir.
2b. **Eşik önce (ithalat)** — taramadan ÖNCE: `python3 "${CLAUDE_SKILL_DIR}/scripts/urun_skor.py" --esik <tedarik_USD> [kur]` ile tedarik fiyatına göre asgari satış fiyatı bilinir (K1 marj ≥ %50 ve ithalat tabanı 900 TL; ör. 1,5 $ ürün ≈ 900 TL, 5 $ ≈ 1.500 TL). 1–5 $'lık ucuz gadget, TR'de 150–600 TL satıldığı için kapıdan geçmez; taramayı ≥900 TL satılabilen, yerli (`yerli`) ya da `tr_bosluk` modelli ürünlere yönelt. Eşikler gevşetilmez. Hedef sayıda SAT çıkmazsa "0 buldum" deme: en yakın 3 adayı ve her birinin "eşiğe uzaklık" satırını (`urun_skor.py` çıktısı) göster, hangi eşiğin tuttuğunu söyle.
3. **Arama terimleri** — mekanizmadan üretilir, ürün adından değil: `aliexpress-okuma.md` §2.
4. **Aday listesi** — ağır tarama `zenit:maker` ajanına verilir (brief ilk satırı `mod: scout`). Her aday: ürün sayfası linki, normal fiyat,
   **ürün sayfasındaki** satış, görsele bakıldı mı, mekanizma + akraba not no, DNA. Hedef varsayılan 20–30 aday.
5. **Zaten viral mi** — `zaten-viral-kontrolu.md` (TR: Trendyol; ABD: Amazon + TikTok Shop; ayrıca video ve Meta Reklam Kütüphanesi).
6. **Denetim + sınama** — `firsat_kontrol.py denetle is/firsat/adaylar.md` hatasız dönmeli; sonra `sinama` ile rastgele 3 satır
   ürün sayfasından açılıp kontrol edilir (`kanit-ve-karar.md` §4).
7. **Kanıt dosyası** — sıra puanı en yüksek ≤5 aday `zenit:auditor` ajanına (brief ilk satırı `mod: skeptic`; son 3 adayda çağrıda `model: fable`); `is/firsat/kanit/NN-urun-adi.md`.
   Kısa listeye giren her aday için aynı gün: `is/firsat/marj.csv` satırı (iniş maliyeti: gümrük/tarife, aracı, ödeme,
   iade/COD reddi, teslim günü) ve `is/firsat/ivme.csv` `t0` satırı. `marj_hesap.py` çıkış 0 olmadan marj yazılmaz;
   7 gün sonra `t7` ölçülür, `ivme_olc.py bant` → ERKEN DALGA / BOŞ / DOYMUŞ. Kanıt dosyasına 10 ölçütlü puan (0–20) tablosu
   girer: `marj-ivme-puan.md`.
8. **Karar** — SAT ya da ELE (`kanit-ve-karar.md` §2). ELE olanlar sebebiyle `is/firsat/elenenler.md`'ye (kullanıcıya gösterilmez). Hedef "N SAT bulana kadar" (varsayılan N=5, kullanıcı değiştirebilir); arama/sayfa sayısı yalnız üst güvenlik sınırıdır.
   SAT olan ürün için `is/NN-urun-adi/DURUM.md` açılır; kullanıcı onaylarsa KARARLAR.md'ye yazılır.
9. **Ürün paketi** — mağaza kurulacaksa onaylanan SAT ürünü için lider `is/NN-urun-adi/magaza/urun-paketi.json` yazar (mağaza kolunun
   girdisi; `captain` §2b adım 3): `python3 "${CLAUDE_PLUGIN_ROOT}/core/tools/bridge.py" urun-yaz --cikti is/NN-urun-adi/magaza/urun-paketi.json
   --kanit-md is/firsat/kanit/NN-urun-adi.md --marj-csv is/firsat/marj.csv …` çıkış 0 olmalı. Kanıt dosyasındaki her URL + ölçü satırı
   `kanit[]`, `marj.csv` satırı tedarik fiyatı olur; bu yüzden kanıt satırında URL + tarih + ölçü eksik bırakılmaz. Okunamayan alan
   verilmez (seçenek tablosu: `dosya-sablonlari.md` sonu).

## Ajan briefi ve erişim gerçekleri
`aliexpress-okuma.md` §6: brief'in beş öğesi, en fazla 2 ajan, düz istekte engel (tarayıcıdan oku), CAPTCHA çözülmez.

## Kurallar
- Sayı uydurmak yasak. Okunamayan her alan `doğrulanamadı` yazılır; bu geçerli bir sonuçtur.
- Ürün satışı yalnız ürün sayfasının başlık satırından okunur; mağaza toplamı ("5,000+") ve arama kartı sayısı ürün satışı değildir.
- Marj normal fiyattan hesaplanır; yeni-müşteri/erken-kuş fiyatı ayrıca not edilir.
- Marj **iniş maliyetiyle** (`marj_hesap.py`) hesaplanır; oran bilinmiyorsa satır hesaplanmaz, "doğrulanamadı" yazılır.
  Betik değişirse önce `python3 tests/plugin/skills/hunter/scripts/break_test.py` (16 test; depoda) çıkış 0 vermeli.
- TR'ye ithalatta önce `marj-ivme-puan.md` §4 eşik tablosuna bak.
- Benzer ürün aynı ürün değildir: form + ana parça + mekanizma fotoğrafla eşleşmeden satış/video/yorum aktarılmaz.
- Mekanizma gerçek alıcı fotoğrafı/videosuyla doğrulanamadıysa SAT verilir ama kartın ilk notu "ilk testte mekanizmayı doğrula" olur; mekanizmanın ÇALIŞMADIĞI kanıtlanırsa ELE.
- Veto (lisans/marka görünümü, bebek güvenliği iddiası, riskli kargo) olan ürün puanlanmaz. Sağlık/sonuç faydası veto değildir
  (IDD-01, `${CLAUDE_PLUGIN_ROOT}/core/rules/guardrails.md`): ürün puanlanır; kanıt dosyasına bilgi notu ve platform reklam riski (PLT-01) yazılır.
- Satın alma, sepet, numune siparişi, ücretli araç: kullanıcı onayı olmadan yok; onay KARARLAR.md'ye yazılır. TrendTrack kullanılmaz.
- Instagram/TikTok'ta yalnız izle ve oku; takip, yorum, mesaj yok.
- Her SAT/ELE gerekçesi ürüne özgü tek cümledir.

## Referanslar (gerektiğinde oku)
| Dosya | Ne zaman |
|---|---|
| `${CLAUDE_SKILL_DIR}/references/aliexpress-okuma.md` | Terim üretme, ürün sayfası okuma, satış/fiyat/görsel tuzakları |
| `${CLAUDE_SKILL_DIR}/references/zaten-viral-kontrolu.md` | Pazara göre mağaza, video, reklam kontrolü |
| `${CLAUDE_SKILL_DIR}/references/kanit-ve-karar.md` | Sıra puanı, kanıt dosyası şablonu, SAT/ELE, sınama |
| `${CLAUDE_SKILL_DIR}/references/dosya-sablonlari.md` | `is/firsat/` ve `.ekip/` dosya biçimleri |
| `${CLAUDE_SKILL_DIR}/references/marj-ivme-puan.md` | İniş maliyeti, ivme, 10 ölçütlü puan, §4 TR ithalat eşiği |
| `${CLAUDE_SKILL_DIR}/references/pazar-oranlari.tsv` | Pazar başına gümrük eşiği/KDV (tarihli, kaynaklı); değişince güncelle |
| `${CLAUDE_PLUGIN_ROOT}/core/knowledge/good-product.md` | 8 kapı, 0–100 puan, TR ithalat eşiği. Aday listesi hazır olunca `python3 "${CLAUDE_SKILL_DIR}/scripts/urun_skor.py" aday.tsv`; karar betiğindir |
| `${CLAUDE_PLUGIN_ROOT}/core/knowledge/brand-score.md` | Akraba hesap örnek alınır mı |
| `${CLAUDE_PLUGIN_ROOT}/core/contracts/interface-contract.md` | `urun-paketi.json` alanları (mağaza koluyla dosya sözleşmesi) |

Tur sonunda: `python3 "${CLAUDE_SKILL_DIR}/scripts/excel_hazirla.py"` → `is/firsat/firsat-urunler.xlsx` (ana sayfada yalnız SAT, denetim kaydı gizli "Ayrıntı" sayfasında); çıktıda `TAMAM` görmelisin.

## Kullanıcıya özet (her tur sonunda, ≤10 satır, YALNIZ SAT)
`python3 "${CLAUDE_SKILL_DIR}/scripts/firsat_kontrol.py" ozet is/firsat/adaylar.md --hedef N` (Trendyol: `trendyol/scripts/trendyol_kontrol.py ozet`) çıktısı aynen verilir: her ürün için bilgi satırı + **Neden güçlü** (kanıt dosyasından) + **Google'da daha önce viral oldu mu** + "İlk testte bak". Kullanıcıya etiket ("SAT") değil açıklama gider; doğal, kısa, sen dili. Sonra sınama sonucu (3/3) ve sıradaki adım. Elenen/izlenen ürün adı ve sayısı yazılmaz. Son satır: `Ben olsam: <ürün> — <üründen 1 gerekçe> — risk: <1 risk>`.
