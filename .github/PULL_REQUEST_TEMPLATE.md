## Ne değişti ve neden?
<!-- Tek paragraf. Hangi beceri, ajan ya da betik; hangi sorun. -->

## Nasıl denedim?
<!-- Çalıştırdığın komut ve çıkış kodu. -->

## Kontrol listesi
- [ ] Dal ana dal değil; commit mesajları `type(scope): özet` (en çok 72 karakter)
- [ ] `python3 tools/ad_check.py`, `budget_check.py`, `link_check.py`, `modes_check.py`, `skills_check.py`, `constitution_check.py`, `rename_check.py` çıkış 0
- [ ] `python3 -m pytest -q tests/builder tests/plugin` geçti
- [ ] `bash tools/privacy_check.sh` temiz; metinde kişisel bilgi, mutlak yol, anahtar yok
- [ ] `PAKETLE_TASLAK=1 sh tools/package.sh`: Claude ZIP en çok 450 dosya
- [ ] Davranış değiştiyse `version` arttı ve `CHANGELOG.md` güncellendi
- [ ] Kapı ve test eşiği gevşetilmedi
- [ ] Kullanıcıya görünen metin Türkçe, yeni yorumlar İngilizce
