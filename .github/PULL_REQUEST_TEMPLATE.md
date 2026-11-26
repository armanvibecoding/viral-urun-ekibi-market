## Ne değişti ve neden?
<!-- Tek paragraf. Hangi beceri/ajan/betik, hangi sorun. -->

## Nasıl denedim?
<!-- Çalıştırdığın komut ve çıktısı (çıkış kodu). -->

## Kontrol listesi
- [ ] `claude plugin validate plugins/viral-urun-ekibi` ve `claude plugin validate .` geçti
- [ ] `python3 tests/repo/contracts_test.py` çıkış 0
- [ ] `python3 tools/budget_check.py` çıkış 0
- [ ] Mağaza kolu değiştiyse: `python3 -m pytest -q tests/builder`
- [ ] `sh tools/package.sh` iki ZIP'i üretti
- [ ] `sh tools/privacy_check.sh` temiz (kara listen varsa) ve metinde kişisel bilgi, mutlak yol, anahtar yok
- [ ] Davranış değiştiyse `plugin.json` içindeki `version` arttı ve `CHANGELOG.md` güncellendi
- [ ] Kullanıcıya görünen metin Türkçe
