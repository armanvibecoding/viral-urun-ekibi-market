# Mekanik dersler (ortamdan ve işten bağımsız, ölçülmüş)

Kısa kural listesi: her ders kural · neden · nasıl uygulanır. Ürün ve video ayrıntısı `lessons.md`'dedir. Kişi, marka ve hesap adı yoktur.

## Kanıt ve test
1. **Betik çıktısı olmadan "geçti" deme.** Neden: tahmin ölçüm değildir. Uygula: çıkış kodunu ve çıktı dosyasını göster.
2. **Elle yazılmış liste kapı değildir.** Neden: listede olmayan sayfa sessizce kaldı. Uygula: kapı listesini kendi üretsin (klasörü tara) ve listenin boş olmadığını say.
3. **Kırma tutmadıysa kapı yeşil sayılmaz.** Neden: kırdığını sanıp kırmayan test, koruma varmış gibi okunur. Uygula: kırdıktan sonra çıktıya bak; kapı yine 0 verdiyse önce kırmandan şüphelen.
4. **Test bugünü değil hedefi kilitler.** Neden: "şu 6 alan eksik" testi doğru iş yapınca kırıldı. Uygula: "bu iyileşirse test kırılır mı?" diye sor; kırılıyorsa kuralı kilitle, durumu değil.
5. **Varsayılan doğru davranış olsun.** Neden: eski ama geçerli görünen varsayılan her yeni sayfayı sessizce yanlış yapar. Uygula: istisna açıkça yazılsın.
6. **Geri almayı ölç.** Neden: izlenmeyen (yeni) dosyada `git checkout --` hiçbir şey geri almaz. Uygula: işlemin tersini yap ve testin yeşile döndüğünü gör.

## Canlı kod ve deploy
7. **Health 200 kanıt değildir.** Neden: portu tutan eski süreç yeni sürümü öldürür, 200 eski koddan gelir. Uygula: süreci porttan kapat, port boşaldı mı bak, sonra değişen davranışı canlı uçtan geri oku.
8. **Aynı kodu yükleyen her servisi say ve yeniden başlat.** Neden: biri eski kodla kalır. Uygula: başlama zamanını değişen dosyanın zamanıyla karşılaştır.
9. **Kurulu kopya depo değildir.** Neden: eklenti ajanları kurulu sürümü çalıştırır; sınav eski davranışı ölçer. Uygula: önce kurulu sürümü oku; depoyu sınarken rol dosyasını okutarak çalıştır.

## Tarayıcıda ölçüm
10. **Ölçüm aracı ölçtüğünü değiştirir.** Neden: enjekte betik ayrı dünyada çalışır (sayfa betiğiyle değişken paylaşmaz, scroll ve görünürlük olayları gelmez, zorla verilen `display` yerleşimi bozar). Uygula: akışı sayfa bağlamından başlat, sonucu DOM'a yaz; gerçek kaydırmayı tarayıcı aracının kaydırma eylemiyle yap.
11. **Pencere arkadaysa ölçüm ve tıklama geçersizdir.** Neden: gizli sekmede tablolar boş çizilir, CSS animasyonları ilk karede donar. Uygula: işe başlamadan `document.visibilityState` oku; `hidden` ise pencereyi öne almasını iste; yerleşim ölçmeden animasyonu kapat.
12. **Suçlu görünen şey sebep değildir.** Neden: "reklam engelleyici" diyaloğu hep DOM'dadır. Uygula: önce şeyin gerçekten aktif olduğunu yemle ölç (yem betik, yem sınıflı kutu), sonra kaldırınca belirtinin geçtiğini ölç.
13. **`naturalWidth` yanıltır.** Neden: `sizes` yoksa görünüm genişliği gelir. Uygula: `currentSrc`'yi oku ya da dosyayı indirip pikseli say.
14. **Mobil görünümü pencere boyutundan doğrulama.** Neden: pencere küçültme `innerWidth`'i değiştirmeyebilir. Uygula: sayfayı dar bir iframe içinde aç (görünüm genişliği iframe'inkidir) ve taşma, dokunma hedefi, yazı boyutunu sayıyla ölç.
15. **Tarayıcı tuhafsa önce hangi makinede olduğuna bak.** Neden: iki bilgisayarın tarayıcısı bağlıysa yanlışı sürmek sekme kaybı ve boş sayfa gibi görünür. Uygula: bağlı tarayıcıları listele, bu bilgisayarın işletim sistemine ait olanı seç; kullanıcının aktif çalıştığı makineyi sürme.
16. **Veri toplarken çıktı kırpılır** (yaklaşık 1000 karakter, 45 sn zaman aşımı). Uygula: veriyi sayfa içinde sakla, sayfa metni olarak oku.

## İndirme ve dosya
17. **İndirmeyi ölç, güvenme.** Neden: tarayıcı çoklu indirmeyi sessizce keser; dosya tür ve boyutu beklenenden farklı olabilir. Uygula: her indirmeden sonra klasörü listele (ad, boyut, zaman); indirme düğmesine gerçek tıkla, betikle tetikleme; indirileni çalıştırma; `core/tools/safe_download.py` kullan.
18. **Bilgisayar kontrolüyle yapılan işi kullanıcıya devretme.** Uygula: önce dene; yalnız parola, ödeme, hesap açma, güvenlik ayarı ya da izin sisteminin reddettiği adımda dön; neyi denediğini tek satır yaz.

## Veri
19. **Alan adı kaydının yokluğu "boşta" demek değildir.** Uygula: "DNS yok, kayıt şirketinde teyit şart" yaz; adayı adresine gidip aç ve oku.
20. **Hacim ve para tabloları ülke ve dil ister.** Uygula: ülke + dil belirtmeden gelen hacmi 50 kat şişmiş say; 2–3 dar kelimeyi kendin ölç; para birimini çevirmeden "$" yazma.
