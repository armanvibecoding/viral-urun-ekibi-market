# Tarif 07 — Excel teslim

## Amaç
Ürün bulma becerisinin (hunter: Instagram, Meta reklam, AliExpress, Trendyol kaynakları) çıktısını tek biçimli, doğrulanmış `.xlsx` olarak teslim etmek.

## Girdi
`urunler.tsv` (12 alan: urun, link, ilgi, ilgi_sayi, alis, satis, para, marj_kat, karar, neden, kaynak, tarih) · isteğe bağlı ham tablo (`--ayrinti`) · teslim yeri (kopya klasörü ya da dosya yolu).

## Adımlar
1. `urunler.tsv` yaz; `karar` `SAT`, `İZLE`, `ELE` (Instagram ve Meta reklam kaynakları). hunter AliExpress/Trendyol (YALNIZ SAT): `urunler.tsv` yalnız SAT satırı taşır; eski `SAT (koşullu)` SAT'a çevrilir.
2. Yaz: `python3 "${CLAUDE_PLUGIN_ROOT}/core/tools/excel_writer.py" --urunler urunler.tsv --kaynak trendyol --cikti is/NN/liste.xlsx --ayrinti ham.tsv --kopya teslim/Urun-Listesi.xlsx`
   - `--kopya` bir **dosya yolu** (`.xlsx`) ya da klasör olabilir: dosya yolu verilirse o ada kopyalanır, klasör verilirse aynı adla içine konur (kırma testi, depoda: `tests/plugin/core/tools/excel_writer_test.py`).
   - hunter (aliexpress/trendyol) için `--ayrinti-gizli` (ham tablo gizli "Ayrıntı" sayfasında denetim için kalır) ve SAT yoksa `--bos-izinli`.
3. Çıktı satırı: `TAMAM … · N ürün (SAT a / İZLE c / ELE d)`; hunter: `TAMAM … · N SAT`; çıkış 0.
4. openpyxl yoksa çıkış 3: `python3 -m pip install --user openpyxl`.

## Kalite çıtası
Tam 3 sayfa (Ürünler, Ayrıntı, Nasıl okunur) · yazıdan sonra dosya yeniden açılıp ölçülür · sıralama SAT, İZLE, ELE (her grupta ilgi büyükten küçüğe) · kopya dosyası gerçekten dosya.

## Kapılar
`excel_writer.py` çıkış 0 · `tests/plugin/core/tools/excel_writer_test.py` çıkış 0 (depoda).

## Sık hata ve düzeltmesi
- `--kopya` klasör sanıp dosya adıyla klasör açıyordu → düzeltildi; dosya yolu dosyaya kopyalanır.
- Çıkış 1 "karar … izinli" → karar yazımı (büyük/küçük, Türkçe İ) kontrol et.

## Bitti tanımı
`.xlsx` hem `is/NN/` altında hem kullanıcının istediği yerde (dosya olarak), ölçüm satırı raporda.
