# İyi ürün nedir (kapılar + puan + TR ithalat eşiği)

Hunter her adayı aynı sekiz kapı ve aynı puanla değerlendirir; karar `skills/hunter/scripts/urun_skor.py` betiğindedir, bu belge ölçüttür. Sayılar aşağıdaki tabloyla betikte aynıdır (test kilitler); eşik gevşetilmez.

## Kapılar (hepsi geçmeli)
KANITLI engel varsa ELE. Ölçülemeyen kapı engel değildir: "ilk testte doğrula" notu olur ve puanı düşürür.
| Kapı | Ölçüt |
|---|---|
| K1 Marj | Reklam öncesi net marj ≥ %50 (çarpan ≥ 2,0); iniş maliyeti tam: ürün, kargo, gümrük/KDV, beyanname, ödeme komisyonu, iade payı |
| K2 Rekabet | Aynı/çok benzer ürünü satan TR satıcı ≤ 5 ve en düşük TR fiyat ≥ bizim fiyatın %90'ı |
| K3 Talep | En az 1 bağımsız kaynak (2 tercih): benzer ürün yorum ≥ 150 ya da favori ≥ 5.000; Meta Reklam Kütüphanesi'nde ≥ 3 reklamveren; arama ilgisi yükselen/sabit yüksek. Hiçbiri yoksa doğrulanamadı |
| K4 Mevsim | Yıl boyu; ya da pencere ≥ 4 ay ve test tarihi pencerenin içinde |
| K5 Risk | Sağlık/kozmetik ürün kategorisi, gıda/takviye, ilaç, pil/şarj, çocuk güvenliği, marka/IP taklidi, CE/TSE zorunlu, jel/kimyasal, kırılgan/camlı → ELE (metin dili ayrı konudur, `IDD-01` değişmez) |
| K6 Tedarik | AYNI ürün tedarikçide doğrulandı (benzer sayılmaz); TR'ye gönderim ≤ 20 gün okundu ya da yerli fiyat teklifi var; iade/değişim koşulu belli |
| K7 Fiyat | Satış 450–3.000 TL (ithalatta ≥ 900 TL) |
| K8 Gösterilebilirlik | Kullanım/sonuç ilk 3 sn tek planda gösterilir |

## Puan (0–100) ve karar
Yalnız kapıları geçenler sıralanır. Talep 25 (1 kaynak 15, 2 kaynak 22, 3 kaynak 25) · marj çarpanı 20 (2,0→10, 2,5→15, ≥3,0→20) · rekabet boşluğu 15 (0 satıcı 15 · 1–2: 12 · 3: 9 · 4: 6 · 5: 3) · wow/viral DNA 15 · sepet büyütme 10 · içerik üretilebilirlik 5 · hediye/duygusal tetikleyici 5 · iade ve risk düşüklüğü 5. Wow, sepet, içerik, hediye ve risk kalemleri 0–3 derecelendirilir (puan = ağırlık × derece ÷ 3); ölçülmeyen derece 0 sayılır. Doğrulanamayan her kapı −5.
Karar: ≥ 65 SAT · 50–64 SAT-KOŞULLU (kullanıcıya SAT olarak gider, "ilk testte doğrula" notlarıyla) · < 50 ya da kanıtlı engel ELE. K1 ya da K6 ölçülmediyse karar DOĞRULA'dır (ELE değil, SAT da değil: önce marj ve tedarik ölçülür). Her karar şunları taşır: neden güçlü, Google'da viral olmuş mu, eşiğe uzaklık (ör. "marj %42,7: hedefe %7,3 puan eksik").

## Eşik sabitleri (betikle aynı)
| Anahtar | Değer |
|---|---|
| `marj_carpan_min` | 2,0 |
| `satici_max` | 5 |
| `fiyat_orani_min` | 90 |
| `yorum_min` | 150 |
| `favori_min` | 5000 |
| `reklamveren_min` | 3 |
| `pencere_ay_min` | 4 |
| `teslim_gun_max` | 20 |
| `fiyat_min` | 450 |
| `fiyat_max` | 3000 |
| `ithalat_fiyat_min` | 900 |
| `sat_puan` | 65 |
| `kosullu_puan` | 50 |
| `ceza_dogrulanamadi` | 5 |
| `agirlik_talep` | 25 |
| `agirlik_marj` | 20 |
| `agirlik_rekabet` | 15 |
| `agirlik_wow` | 15 |
| `agirlik_sepet` | 10 |
| `agirlik_icerik` | 5 |
| `agirlik_hediye` | 5 |
| `agirlik_risk` | 5 |

## Kaynak modelleri (hunter her aramada hangisini kullandığını yazar)
(a) `ithalat`: Çin ithalatı, aşağıdaki eşik tablosu. (b) `yerli`: yerli toptan/üretim; tedarikçi fiyat teklifi, gümrük yok, K1 yerli iniş maliyetiyle. (c) `tr_bosluk`: TR'de ≤ 5 satıcılı, yerli üretilebilen ürün. (d) Pazar sinyali kaynakları: Meta Reklam Kütüphanesi (salt okuma), Trendyol çok-satan/favori, Instagram/Keşfet (izle, kaydır). Üç tur ithalat avında (evcil hayvan, hobi kiti, yüksek bilet) aday geçmedi: ithalat yalnız ≥ 900 TL + ≤ ~5 USD maliyet ya da TR'de yüksek taban varsa tutar; değilse (b) ve (c) modeline bak.

## Dört örnek (anonim)
- Serinletici mat benzeri: tedarikte aynı ürün bulunamadı (yalnız benzeri), TR'de 5'ten fazla markalı satıcı, satış 899 TL → K2 + K6 + K1 engel, ELE.
- Katlanır oyun tüneli benzeri: 6 satıcı, birkaçı hedef fiyatın altında → K2 engel, ELE.
- Karton tırmalama benzeri: ithalat çarpanı ~1,3 (marj %23) → K1 engel, ELE.
- Çemberli iğne keçe kiti benzeri: 4,66 USD maliyet, 899 TL satış, çarpan 1,74 (marj %42,7: hedefe %7,3 puan eksik) → K1 engel, ELE. Geçen tür: yıl boyu satılan, TR'de ≤ 3 satıcılı, 400+ yorumlu, tedariği doğrulanmış, çarpan ≥ 2,5 ürün → SAT.

## Türkiye ithalat eşiği kuralı
Varsayımlar (resmî kaynakla teyit edilene kadar DOĞRULANMADI; betik UYARI basar): paket başı gümrük %60, beyanname ~150 TL, KDV %20, kur ≥ 50 TL/USD, kargo 0. Kapıda ödeme profili varsa inişe ayrıca girer. Ödeme komisyonu ve iade payı varsayılmaz: kaynaklı değerle girilir (örnek: %4,29 + 0,25 TL; iade %10 × 150 TL).
Formül: satış fiyatı ≈ 216 TL × (USD maliyet) + 442 TL altında marj %50'yi geçmez.
| Ürün maliyeti (USD) | Satış en az (TL) |
|---|---|
| 2 | ~874 |
| 5 | ~1.522 |
| 10 | ~2.602 |
| 20 | ~4.762 |
Satış < 900 TL ithalat ürünü ELE'dir. Eşiği geçmenin yolu: gerçek TR en düşük fiyatı tablonun üstündedir ya da yerli stok / toplu ithalat modeli ölçülmüştür (yeni satır, yeni kaynak, yeni tarih).
