# Sürüm hazırlama

1. Dal aç, değişikliği yap, [conventions.md](conventions.md) kurallarına uy.
2. `plugins/zenit/.claude-plugin/plugin.json` içindeki `version` ve `CHANGELOG.md` en üst başlığı aynı olmalı (CI bunu denetler). Ortam eklentisinin sürümü `plugins/zenit-media/.claude-plugin/plugin.json`'dadır.
3. Sürüm öncesi kapı: `sh tools/pre_release.sh <sınav-çıktı-kökü>` (birim testleri, 7 sınav, anonimlik; sınav çıktı kökü yoksa çıkış 2, ölçülmeyen sınav yeşil sayılmaz). Çıkış 0 olmadan sürüm paketi çıkmaz.
4. Paketleme: `sh tools/package.sh` üç dosya üretir (`dist/` içinde, depoya girmez):
   - `zenit-CLAUDE-v<sürüm>.zip` (en çok 450 dosya; test ve sınav dosyası içermez; `skills/` altında yalnız 5 beceri)
   - `zenit-media-CLAUDE-v<sürüm>.zip`
   - `zenit-CHATGPT-v<sürüm>.zip`
   Taslak için `PAKETLE_TASLAK=1 sh tools/package.sh` (sürüm öncesi kapıyı atlar; sürüm sayılmaz).
5. Etiket ve Releases: ZIP'ler Releases sayfasına yüklenir; "Source code" bağlantısı yanlış dosyadır, notta söyle.
6. Eski sürüm notları: [releases/](releases/).

## Kapılar (hepsi çıkış 0)

`tools/ad_check.py`, `budget_check.py`, `link_check.py`, `modes_check.py`, `skills_check.py`, `constitution_check.py`, `rename_check.py` (her biri `--kendini-sina` ile kırılabildiğini kanıtlar), `bash tools/privacy_check.sh`, `python3 -m pytest -q tests/builder tests/plugin`. Eşik gevşetilmez; kırma testi tutmayan kapı ölçülmemiş sayılır.
