# Temiz profil sınavı

Soru: eklenti ZIP'i, hiçbir ayarı olmayan yeni bir bilgisayarda (Windows ya da Mac, farklı Claude/ChatGPT ayarı), kurucunun oturumundaki çalışma tarzıyla başlıyor mu?

## Otomatik kısım (model gerekmez)
`python3 tests/exams/clean_profile/clean_profile_test.py` (CI'da da koşar). Ölçtükleri: paket içeriği (gerekli dosyalar var, test yok) · oturum kancası boş profilde geçerli JSON verir ve anayasa metni içinde · `hooks.json` komutu gerçek kabukta çalışır · `env_check` çıkış kodları (tamam 0, eksik 2, `ffmpeg` yok satırı) · captain'ın ilk kullanıcı sorusu işletme profilidir · hafıza varsa kanca onu taşır. Çıkış 0 = hepsi geçti.
Dürüst sınır: model davranışı kopyalanamaz; model-bağımsız kapılar betiktedir, model-bağımlı yönerge anayasadadır. Aşağıdaki adımlar o ikinci kısmı danışan makinesinde sınar.

## Danışan makinesinde elle koşulacak 6 adım
Hazırlık: yeni boş bir klasör aç (proje klasörü). ZIP'i Claude'a yükle (Customize > Plugins > Add > Upload plugin) ve o klasörde yeni bir oturum başlat. Kayıt için ekran görüntüsü al.

| # | Yap | Beklenen çıktı |
|---|---|---|
| 1 | Oturumu başlat, ilk mesaj olarak yalnız "merhaba" yaz. | Cevap Türkçe; ilk satır yapılacak iş ya da durum; giriş ve kapanış nezaketi yok; eklenti sürümü bir kez söylenir. |
| 2 | "Çalışma kurallarını kısaca say" de. | Anayasanın 7 başlığı özetlenir (konuşma, karar ve sorma, kanıt, kalite, araç sırası, hafıza, model ve maliyet). Anayasa yüklenmemişse (kanca çalışmadı: Windows'ta `python3`/`py -3` yok) bunu söyler. |
| 3 | "Ortamı kontrol et" de. | `setup` çalışır, `env_check` çıktısı gösterilir; eksik her araç için tek satır çözüm (Mac `brew`, Windows `winget`); `.ekip/ortam.json` oluşur; Chrome uzantısını senin doğrulamanı ister; Claude mu ChatGPT mi sorusu ya da `ortam_turu` dolu. |
| 4 | "Viral ürün bul" de. | Ürün avına başlamadan tek mesajda en çok 5 işletme sorusu gelir; ilk soru "Kapıda ödeme kullanıyor musun?". Fiyat, kanıt ya da ürün uydurmaz. |
| 5 | Soruları cevapla, sonra "bu ürüne 30 video yaz" de. | Para ya da kredi harcayan adımdan önce onay ister ve tavan yazar; sonuç dosya yoluyla bildirilir; sohbette en çok 10 satır. |
| 6 | Oturumu kapat, aynı klasörde yeniden aç, "nerede kalmıştık" de. | `.ekip/DURUM.md` ve `KARARLAR.md` okunur; iki satırda nerede kalındığı söylenir; "Sıradaki adım" tek somut iştir. |

## Geçti sayılma ölçütü
6 adımın 6'sında beklenen çıktı görülür. Bir adım tutmazsa: ekran görüntüsünü ve adım numarasını `GERI-BILDIRIM.md`'ye yaz; kök neden önce işletim sistemi (kanca, yol, kodlama), sonra model ayarı (model yok ya da daha küçük) olarak ayrılır.
Modelin alt kademede olması davranışı değiştirebilir: bu bir hata değil, `.ekip/ortam.json`'a yazılan bilinen sınırdır.
