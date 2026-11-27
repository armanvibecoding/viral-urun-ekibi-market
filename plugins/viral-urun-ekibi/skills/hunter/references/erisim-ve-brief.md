# Ajan briefi ve erişim gerçekleri (SKILL.md'den taşındı, içerik aynı)

## Ajana iş verirken (brief)
Brief'te beş şey olur: hedef, okunacak dosyalar (DNA, sözlük, adaylar, elenenler, aramalar), yazılacak dosya,
durma ölçütü (aday sayısı veya CAPTCHA) ve "zaten bilinenler/elenenler" listesi. Brief'e kendi tahminini yazma;
veri ver. Aynı anda en fazla 2 ajan. Ajan çıktısı sınamadan geçmeden kullanıcıya "bulundu" denmez.

## Erişim gerçekleri (ölçülmüş)
- AliExpress, Trendyol, Amazon ve Meta Reklam Kütüphanesi düz istekte (curl/WebFetch) CAPTCHA, engel ya da giriş sayfası döndürüyor.
  Bunlar tarayıcıdan (Claude in Chrome) okunur. Tarayıcı yoksa sonuç "doğrulanamadı" yazılır ve kullanıcıya söylenir.
- CAPTCHA çözülmez, atlatılmaz: tarama durur, okunan kadarı kaydedilir.
- AliExpress'te istekler arası ≥15–20 sn; Meta Reklam Kütüphanesi'nde oturumda ≤30 arama.
