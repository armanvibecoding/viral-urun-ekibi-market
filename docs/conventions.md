# Kurallar

Bu kurallar kalıcıdır; PR kontrol listesi ve [CONTRIBUTING.md](../CONTRIBUTING.md) özeti buradan türer.

## Kod
- Yorumlar ve docstring İngilizce, kısa; "neden"i anlatır, "ne"yi tekrar etmez.
- Kullanıcıya dönük CLI ve çıktı metinleri Türkçe.
- Her Python, sh ve js dosyasının başında 1-3 satırlık modül açıklaması bulunur (ne yapar, çıkış kodları).
- Mutlak yol, ev klasörü, kişi ya da marka adı yazılmaz. Yollar `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_SKILL_DIR}` ya da göreli olur.

## Adlandırma
- Yeni dosya ve dizin adları İngilizce kebab-case (Python betikleri mevcut `snake_case` örüntüsüne uyar).
- Mevcut Türkçe adlar korunur; toplu taşıma ve toplu yeniden adlandırma yapılmaz.
- Ajan ve beceri adları tek kelimelik küçük harfli İngilizce kod adıdır (`name-map.tsv` tek kaynak).

## Commit
- Biçim: `type(scope): özet`, en çok 72 karakter. Tür: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `ci`.
- Dosyalar adıyla eklenir; toplu ekleme (`git add -A`, `git add .`) kullanılmaz.
- Geçmiş yeniden yazılmaz, zorla itme yok.

## Kapılar ve testler
- Kapı ve test eşikleri gevşetilmez; kırma testi tutmayan kapı ölçülmemiş sayılır.
- Değişen kodun testi vardır ve geçer. Ölçülemeyen şey "geçti" sayılmaz, `olculemedi` yazılır.
- Kişisel veri denetimi: `bash tools/privacy_check.sh` temiz çıkmalı.
- Kapı: `python3 tools/style_check.py` (çıkış 0; kırma testi `tests/repo/style_check_test.py`, istisnalar `tools/style-exempt.txt`).

## PR kontrol listesi
1. Dal açıldı, ana dala doğrudan yazılmadı.
2. `python3 tools/ad_check.py`, `budget_check.py`, `link_check.py`, `modes_check.py`, `skills_check.py`, `constitution_check.py`, `rename_check.py` çıkış 0.
3. `bash tools/privacy_check.sh` temiz.
4. `python3 -m pytest -q tests/builder tests/plugin` geçti.
5. `PAKETLE_TASLAK=1 sh tools/package.sh`: Claude ZIP en çok 450 dosya.
6. Davranış değiştiyse `version` ve `CHANGELOG.md` güncel.
7. Kullanıcıya görünen metin Türkçe, yeni yorumlar İngilizce.
