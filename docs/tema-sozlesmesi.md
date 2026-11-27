# Tema sözleşmesi (tema sahipleri için — eklentiye yüklenmez)

Eklenti (`builder`) mağaza temasını elle yazılmış bir haritayla değil, **temanın kendisinden** okur: `core/tools/theme_manifest.py` temayı tarar ve bölümleri, yuvaları ve üretilecek görselleri bir bildirime (manifest) çıkarır. Bir tema eklentiyle uyumlu sayılmak için aşağıdakileri sağlar. Tema kodu ve zip bu depoya girmez; zip tema sahibinden gelir ve `skills/builder/shopify-kurulum/references/tema.json` kaydıyla (dosya adı, boyut, sha256) eşleşir.

## 1. İşlev adlı bölümler ve `presets`
- Şablonlarda yerleşik her bölümün tipi işlevini söyler (`mt-trust-strip`, `mt-reviews`, `mt-faq-panel` gibi). Genel kap tipi (`section`) şablonlarda bulunmaz; eklenti de genel kap tiplerini yeni bölüm olarak eklemez.
- Danışanın editörden ekleyebileceği her bölüm `schema` içinde en az bir `presets` girdisine sahiptir. Manifestin `kutuphane` listesi tam olarak `presets`'i olan bölüm tiplerinden oluşur; eklenti yalnız bu listedeki tipleri ekler, başka tip uydurmaz.
- Şablon bölüm kimlikleri ve blok ağacı sürümler arasında korunur (eklentinin `t4_yama.py` yama yolları bunlara dayanır); değişirse ayar sözlüğü `t4_yama.py --sozluk-uret <tema>` ile yeniden üretilir.

## 2. Görsel ve metin yuvası etiketleri
Her görsel yuvasının (`image_picker`) `info` metni şu etiketle **biter**; eklenti etiketi okuyup hangi görselin üretileceğini bilir:

`[ai-gorsel: <rol> | <oran> | <px>]` — örnek: `[ai-gorsel: bolum-arka-plan | 16:9 | 1920]`

- `rol`: görselin işi (boşluksuz, küçük harf, tire ile); `oran`: `en:boy`; `px`: uzun kenar piksel.
- Üretilecek metin yuvaları için `[ai-metin: <rol>]`.
- Etiketi olmayan görsel yuvası manifestte "etiketsiz yuva" uyarısı verir ve görsel listesi elle çıkarılır.

## 3. Tarafsız bölümler
Geri sayım, stok, yorum, sayaç gibi bölümlerin değeri danışandan gelir ya da gerçek veriden okunur. Bölüm şablonda ya da presette uydurma değer (sahte süre, stok adedi, yorum, puan) taşımaz; değer boşsa bölüm vitrinde görünmez.

## 4. `theme_manifest.py` çıkış 0 hedefi
```
python3 plugins/viral-urun-ekibi/core/tools/theme_manifest.py <tema-klasörü veya zip> --cikti .ekip/tema-manifest.json
```
Çıkış 0 = tamam; 2 = uyarı (etiketsiz görsel yuvası ya da tanınmayan bölüm tipi); 3 = tema okunamadı (bozuk JSON, güvensiz zip). Sürüm teslim edilen tema 0 vermelidir. Araç `/* … */` yorumuyla başlayan şablon JSON'unu okur, `t:` etiketlerini `locales/*.schema.json` ile çözer, yeni bölüm eklenince kendiliğinden görür.

## 5. Şablon üreticisi
Şablonlar bir üreticiyle üretiliyorsa (ör. `nis-sablon-uret.mjs`), üretici de işlev adlı bölüm tiplerini ve `presets`'i üretmelidir. Aksi halde yeniden üretimde genel `section` tipi geri gelir ve manifest ile eklenti kuralları bozulur.
