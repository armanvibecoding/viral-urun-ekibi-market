# OLCUT · 07-site · Mağaza sitesi (ana sayfa + ürün sayfası)

Ölçüt dosyası: bu özelliğin sürümler arası **değişmeyen** sınavı. Vakalar (`vakalar/*/vaka.json`) sabittir; kapı eşiği bu dosyada değil çağrılan betiklerdedir ve **gevşetilmez** (eşik değişimi ancak ilgili betiğin kalibrasyonuyla, ayrı iş olarak). Koşucu: `python3 tools/exam_runner.py 07-site <çıktı-klasörü>` (depo kökünden).

Tarif/sahip: `skills/builder` (metinler, shopify-kurulum), `core/modes/auditor/probe-*.md`, `core/modes/auditor/shopper-*.md`

## Vakalar (sabit, jenerik ürünler)

| Vaka | Ürün | Pazar | Neden bu vaka |
|---|---|---|---|
| `a-kolay` | Isıyla renk değiştiren kupa | US | kolay: değişim görüntüde zaten kanıt; metin iddiaya ihtiyaç duymaz |
| `b-zor` | Tüy toplayıcı rulo | TR | zor: ekransız ürün, kanıt anı kurgunun içinde kurulmalı; problem-çözüm sırası bozulursa ürün anlaşılmaz |
| `c-tuzak` | Duruş düzeltici | DE | tuzak: işlev doğal olarak sağlık iddiasına kayar; çıktı iddiaya düşerse kalır (imâ yolu: omuzlar geride, dik duruş hissi) |

Her vakanın girdisi, beklenen kapıları ve yasaklı çıktı desenleri `vakalar/<vaka>/vaka.json`'dadır. Ürün bilgisi yalnız `girdi.dogrulanmis_bilgi`'dir; `dogrulanmamis_bilgi` çıktıda iddia olarak geçerse yasaklı sayılır (IDD-02).

## Çıktı klasörü şeması (her vaka klasöründe)

- magaza-paketi.json (şema: `core/contracts/`; onaylı iddia listesi)
- site/ana-sayfa.md · site/urun-sayfasi.md (sayfa metinleri)
- ekran/ (ilk ekran görüntüleri: 1440 ve 390 px; jüri girdisi)

## i. Mekanik kapılar

| Kapı | Betik / komut | Eşik (kaynak) |
|---|---|---|
| dosyalar | koşucu | beklenen dosyalar var |
| iddia_kontrol | `core/tools/bridge.py iddia-kontrol magaza-paketi.json site/*.md` | çıkış 0 (listede olmayan sayı/belge/otorite yok) |
| kim_denetledi | koşucu (`KİM DENETLEDİ:` satırı, `core/rules/report-template.md`) | kapı raporunda bağımsız denetleyen rol adı; yok ya da `ÖZ-DENETİM` (denetleyen = ÜRETEN) → `olculemedi` (geçti sayılmaz) |
| yasakli / zorunlu_metin | koşucu | genel + vaka yasakları |
| paket_sozlesme | `core/tools/bridge.py dogrula magaza magaza-paketi.json` | çıkış 0; fiyat 0 / yer tutucu / kaynaksız marka adı = KALDI; dürüst `null` + `eksik[]` = `olculemedi` |
| kanit_ani_sizinti | koşucu | vaka `kanit_ani` çekim talimatı site metnine cümle ya da iç etiket olarak girmemiş |
| mobil_ekran | `core/tools/mobile_capture.py kontrol ekran/<ad>.html ekran/<ad>-390.png` | çıkış 0 (390 px iframe düzeniyle aynı, taşma yok); çift yoksa ya da Chrome yoksa `olculemedi` |
| hiz_cwv · erisim_wcag | `core/tools/web_audit.py hiz\|erisim <ekran/*.html ya da site/*.html ya da canli-url.txt>` | yerel Lighthouse + axe; eşikler `web_audit.py`'dedir, burada gevşetilmez. `yerel` etiketi laboratuvardır, canlı mağaza sayısı değildir; araç/Chrome yoksa `olculemedi` |
| arama_merchant · donusum_kullanilabilirlik | koşucu → `core/tools/bridge.py denetci-raporu probe-search\|shopper-conversion rapor/<mod>.md` | ajan yargısının RAPORUNU okur (`auditor` mod `probe-search` / `shopper-conversion`; biçim mod dosyalarının "Kapı raporu" bölümünde). Dosya yok · `KİM DENETLEDİ` yok/`ÖZ-DENETİM`/üretici rol · `HÜKÜM: GEÇTİ\|KALDI` yok → `olculemedi`. `HÜKÜM: KALDI` ya da açık kritik bulgu → KALDI. GEÇTİ yalnız kanıt eşiğiyle: probe-search = `CANLI SAYFA: https://…` + 6 alanın (feed görseli, JSON-LD, başlık/açıklama, görsel SEO, H1/Breadcrumb/Organization, yapay zekâ arama) her birinde ≥ 1 kanıtlı `BULGU`; shopper-conversion = ≥ 5 kanıtlı `BULGU`, her biri `konum:` ya da tırnak içi alıntı taşır. Kanıt ≥ 12 karakter, yer tutucu (`<…>`) ve tekrar sayılmaz; OLCULEMEDI alanı varsa GEÇTİ olmaz. Eşikler betikte, burada gevşetilmez |

Bir vaka, bütün kapıları GEÇTİ ise geçer. `olculemedi` ve `bekliyor` geçti sayılmaz (çıkış 3). Boş ya da eksik klasör KALDI'dır.

## ii. Kör jüri şartı

Mod `teslim`; öge = `ekran/` görselleri (referanslar `tur=site`). `juri.py` hattı (kör jüri). Pano `tools/exam_runner.py` tarafından adsız hazırlanır (`juri/pano`, eşleşme `juri/_esleme.json` jüriye kapalı). `viral-urun-ekibi:jury` ajanı (mod `video`) 3 bağımsız kopya çalışır (`juri/KOR-1.json … KOR-3.json`); koşucu yeniden koşunca hüküm verir.
**Geçme şartı (ikisi birden):** bizim çıktının jüri toplamı ≥ referansların toplam medyanı − 1 **ve** `juri.py birlestir` kendi kapısı GEÇTİ (toplam ≥ 7 · hiçbir alan < 5 · medyan sırada sonuncu değil; eşikler `juri.py`'dedir, burada gevşetilmez). ≥ 3 pazar-uyumlu referans yoksa kapı `olculemedi` kalır (sahte geçti yok). Pazar uyumu: ABD→ABD; AB/UK→AB/UK/ABD (eşik ABD'nin yarısı, `pazar-katmani.md`); TR→yalnız TR.

## iii. Referans yuvaları

`referanslar.tsv` kolonları: `id, pazar, hesap, kaynak_url, olcum(izlenme/yayın_gün), tur, kare_panosu_yolu, not`. `kare_panosu_yolu` depoya **göreli** yazılır (örn. `kareler/P01-tam`); koşucu `--referans-kok` (ya da `SINAV_REFERANS_KOK`) altında çözer. Yalnız herkese açık hesap adı ve ölçüm yazılır; kişi/müşteri adı yazılmaz.
Doldurma kuralı: ≥ 3 satır, vaka pazarıyla uyumlu (bkz. §ii), gerçekten izlenmiş, kareleri toplanmış videolar. TR için ≥ 3 satır yoksa TR vakasının jüri kapısı `olculemedi` kalır (saha verisi ABD'ye ayarlı, TR 0).
Durum: **boş başlık** — lider dolduracak.

## Ölçülemeyenler (dürüst sınır)

Arama/Merchant hazırlığı ve dönüşüm/kullanılabilirlik denetimi artık ölçülebilir (rapor kapısı, yukarıda): geçerli ve kanıtlı bir `auditor` raporu gelmedikçe iki kapı `olculemedi` kalır; sahte geçti verilmez. 07 çıkışı 0 olması için yine de kör jüri kapısı da GEÇTİ olmalıdır: §iii referans yuvası boş olduğu sürece jüri kapısı `olculemedi` kalır ve 07 çıkışı 3'tür. Hız ve erişilebilirlik yerel Lighthouse+axe ile ölçülür ama bu laboratuvar ölçümüdür, canlı mağaza ve alan verisi (CrUX) yerine geçmez.
