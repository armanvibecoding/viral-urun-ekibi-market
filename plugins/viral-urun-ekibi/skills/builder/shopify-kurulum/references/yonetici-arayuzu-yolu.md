# Yönetici arayüzü yolu (ölçüldü): tema, içerik, dosya, ayar

Ne zaman: Shopify MCP/CLI yok ya da tema yazamıyor; mağaza yönetici paneli Chrome aracıyla açık. `theme-bash-yolu.md` ölçülmedi; bu yol gerçek mağazada ölçüldü. Kırmızı çizgiler `ASAMA.md`'de aynen geçerli (canlı temaya yazılmaz, ad/dil/ödeme kullanıcının).

## 1. Kod editörüyle yazma (VS Code tabanlı yönetici editörü)
Dosya başına sıra: `cmd+p` yol yaz, aç; sekme adını doğrula (`cmd+p` benzer adlı yanlış dosyayı açabilir); `cmd+a`; `pbcopy` ile panoya konan içeriği `cmd+v`; `cmd+s`.
- İçeriği önce yerel dosyadan `pbcopy` ile panoya al; bir yapıştırma = bir dosya.
- Doğrulama: durum çubuğunda `Ln` = yerel `wc -l` + 1. Tutmuyorsa yapıştırma eksik ya da çift; dosyayı yeniden yaz.
- Bitişte "Close Saved Editors": kapanmayan sekme kaydedilmemiş demektir; onu bul ve kaydet.
- Tek `wait` ≤ 10 sn. Aşılırsa eylem grubu yarıda kesilir ve iki yapıştırma üst üste biner.
- Büyük yapıştırmada sekme çökebilir: sayfayı yenile, dosyayı baştan yaz, `Ln` ile doğrula.
- Preset içinde `{{ settings.color_palette.colorN }}` gibi dinamik kaynak editörde reddedilir: o ayar sabit değerle yazılır ya da tema ayarlarından seçilir.

## 2. Dosya yükleme
- Yalnız ana sayfadaki gerçek `<input type=file>` ile (Dosyalar sayfası, ürün medyası). Chrome aracının dosya yükleme çağrısı buna yazar.
- "Upload theme" penceresi iframe'dir: Chrome aracıyla çalışmaz; tema zip'ini kullanıcı yükler (kullanıcı adımı olarak numaralı yaz).

## 3. Parolasız önizleme bağlantısı
Önizleme çubuğundaki "Copy link" → `pbpaste` → bu bağlantıyı Lighthouse ya da denetçiye ver. Parola girilmez, vitrin şifresine dokunulmaz.

## 4. Ayarlar (kullanıcı AÇIKÇA istediyse; yoksa dokunma, bekleyen yaz)
- Mağaza adı: Ayarlar › Genel › Mağaza iletişim bilgileri.
- Para biçimi: Genel › Mağaza varsayılanları › para birimi "…" › biçimlendirmeyi değiştir; örnek `{{amount_no_decimals_with_comma_separator}} TL`.
- Varsayılan dil: Ayarlar › Diller › "…" › Varsayılanı değiştir. Açılır listede Türkçe harfli adlar yazarak seçilemez: type-ahead "T" Tamilce'ye düşer; "Tel" yazıp ardından tek "T" ile Türkçe'ye gelinir.
  - Kaydetmeden önce seçimi metindeki "<dil> çevirileri…" satırından doğrula.
  - Kaydettikten sonra önizlemede `html lang` değerini oku.
- Yayına açma, ödeme yöntemi, vitrin şifresi yine kullanıcının işidir.
