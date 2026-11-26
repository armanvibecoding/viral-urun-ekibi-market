# v1.0.0 planı: tek sürüm, sade ekip, her makinede aynı davranış, sağlam tema (2026-11-26)

Hedef (kurucu): eklenti danışanın makinesinde üç işi iyi yapar: **iyi ürün bulur · iyi kreatif üretir · iyi mağaza kurar.** Bunun dışındaki her şey ya çıkar ya isteğe bağlı olur.
Aşağıdaki "bulgu" satırları bu oturumda ölçülen ya da koddan okunan şeylerdir; "hipotez" yazanlar ölçülmedi.

## 1. Bulgular

### Yapı
- Depo kökünde 17 ajan + 12 beceri + 137 ortak dosya; **ZIP'in 786 dosyasının 149'u test/sınav dosyası** (kullanıcıda işe yaramaz). Açık boyut 16 MB.
- `moduller/magaza-kurucu` (5,5 MB, 151 dosya) `skills/builder`'ın kaynağı; aynı içerik iki yerde. Tek ürün olacağı için bu çift kopya gereksiz.
- Üçüncü taraf `hyperframes*` + `media-use` becerileri skills boyutunun yarısından fazlası (~3,6 MB); yalnız isteğe bağlı hareketli yazı katmanı için.
- `docs/gelistirici` (47 dosya) halka açık depoda; geliştirme raporları müşteri deposunda durmamalı.
- Adlandırma karışık: `agents/ skills/ hooks/` İngilizce, `ortak/ ekler/ referans/ sablon/` Türkçe (ASCII).
- Mac'e özgü: iPhone Yansıtma (`radar`), `osascript`, `screencapture`, `pbcopy` (26 dosyada iPhone, 4'ünde osascript). 15 `.sh` betiği; 142 dosyada `python3` (Windows'ta `py -3`, yalnız 22'sinde belirtilmiş). `hooks.json` `sh` ile başlıyor: Git for Windows yoksa açılışta çalışmaz.

### Ekip
- 17 ajan tanımı yalnız ince sarmalayıcı (toplam 61 KB); asıl davranış `ortak/roller/<rol>/<mod>.md` mod dosyalarında.
- Ayrımın **gerçekten işe yaradığı** üç yer (ölçüldü): (1) üreten ≠ denetleyen (görseli üreten kendi sadakatini işaretleyince hata kaçmıştı; bağımsız denetçi yakaladı); (2) kör jüri yalnız `Read/Write` ile çalışmalı (Bash ile pano dışına bakınca körlük bozuldu); (3) model katmanı (jüri/kök neden güçlü model, işçi orta model).
- Ayrımın **işe yaramadığı** yer: atlas, muse, architect, copy, forge, mixer, story, decoder, scout aynı tür iş yapıyor (üretmek); sentinel, probe, shopper, skeptic, fixer, director aynı tür iş yapıyor (denetlemek). Aynı tanım iki ayrı çağrıda taze bağlamla çalışırsa bağımsızlık korunur; bağımsızlığı sağlayan tanım adı değil taze bağlam.

### Tema (Ana Tema paketi, 2026-11-04; kayıttaki 11-11 paketi makinede yok)
- Shopify Horizon 4.3.0 tabanı + özel `mt-*` bölümleri + `mt-skin-ana.css` ile bölüm kimliğine (`e-hero-a`) bağlı CSS "kaplaması". 5 niş şablonu (ev, gadget, güzellik, moda, sağlık) × (index + product).
- **Banner gecikmesi, kod incelemesi (ölçülmedi):** (a) `hero.liquid` görsele `loading` vermiyor; Shopify `image_tag` varsayılanı `lazy`, ilk ekrandaki banner'ın tembel yüklenmesi demek; (b) banner için `preload` yok; (c) `srcset` 3840 px'e kadar, ChatGPT çıktısı sıkıştırılmadıysa 1 sn'lik indirme; (d) sayfa geçişi ayarı açıksa `view-transition-opt-in` ilk boyamayı 1800 ms'ye kadar tutuyor. Ölçüm için gecikmenin görüldüğü bir mağaza adresi + Lighthouse (eklentide `web_olcum.py` var) gerekir.
- İnsan düzenlenebilirliği: bölümler Shopify "bölüm ekle" listesinde `presets` ile çıkmalı; bugünkü yaklaşım (sabit bölüm kimliğine CSS yamama) editörden silinip yeniden eklenince bozulur (hipotez, sınanacak).
- Bölüm ↔ eklenti bağı bugün `tema-haritasi-t4.md` (elle yazılmış, 17 KB). Yeni bölüm eklenince eklenti habersiz kalır.

## 2. Kararlar (öneri → gerekçe)

| # | Karar | Öneri |
|---|---|---|
| K1 | Ekip | **17 ajan → 3 ajan + lider.** `usta` (üretir: avla, senaryo, marka, stil, referans, logo, metin, istem, üretim, bölüm, tipografi, ses), `denetci` (bağımsız denetler: kanıt, kilit, yazım, seri, hız, erişim, arama, dönüşüm, ses, kök-neden-video, kök-neden-görsel), `juri` (kör puanlar: video/görsel/site; yalnız Read+Write). Lider = `captain` becerisi. Tek karakter OLMAZ: üreten kendini denetleyemez (ölçüldü). Kod adları (Scout, Atlas…) mod adı olarak kalır, durum satırında görünür. |
| K2 | Mod başına model | Tanımda varsayılan `sonnet`; strateji/kök neden/jüri çağrısında lider `model` verir (fable → yoksa opus → yoksa sonnet; kurulumda ölçülür). |
| K3 | Kıtlık, geri sayım, yorum, indirim bölümleri | Danışanın girdisiyle çalışan **nötr bölümler** olarak temaya girer (zamanlayıcı bitiş tarihi, stok gerçek envanterden ya da danışan değeri, yorum bölümü danışanın yorumlarını gösterir). Eklenti bu bölümlere kendisi sahte sayı/yorum UYDURMAZ; danışan girdisi "danışan beyanı" diye işaretlenir. Danışan yazarsa engellenmez; sözleşme riski onun. |
| K4 | Dağıtım | Tek paket: `viral-urun-ekibi` v1.0.0. Hareketli yazı (hyperframes, media-use) çekirdekten çıkar, ayrı isteğe bağlı eklenti (`viral-urun-ekibi-motion`). ChatGPT sürümü aynı kaynaktan üretilir, ayrı elle bakım yok. |
| K5 | Yapı | Kullanıcıya giden eklenti yalnız çalışma zamanı dosyası içerir. Testler, sınav fikstürleri, koşucu, geliştirme raporları depo dışına/ayrı klasöre. Çift kaynak (`moduller/`) kalkar; `skills/builder` tek kaynak. |
| K6 | Adlandırma | Klasör ve dosya adları İngilizce (`shared/ references/ templates/ tests/ tools/`), kullanıcıya görünen metin Türkçe. |

### Onaylanan kararlar (kurucu, 2026-11-26)
- K1: **3 ajan + lider** (`maker`, `auditor`, `jury`; lider `captain` becerisi).
- K6: İngilizce adlar, yapı **"Üç İş"**: `agents/` · `skills/{captain,hunter,studio,builder,setup}` · `core/{rules,contracts,knowledge,playbooks,tools}` · `hooks/`. Testler, sınavlar, geliştirme raporları eklenti dışında.
- Beceri sadeleştirme (Faz 2b): `cut` → `studio` içine; `radar` ve `spy` → `hunter` kaynakları; `hyperframes*` + `media-use` → ayrı isteğe bağlı eklenti.

## 3. Fazlar ve kabul ölçütleri

| Faz | İş | Biter, çünkü | Süre |
|---|---|---|---|
| 1 Yapı | dev/yayın ayrımı, `moduller/` ve eski kopyalar silinir, raporlar çıkar, K6 adlandırma betikle uygulanır | tüm testler yeni düzende yeşil · ZIP'te test dosyası 0 · ZIP ≤ 450 dosya · anonimlik temiz | 1 gün |
| 2 Ekip | K1+K2: 3 ajan tanımı, mod dosyaları taşınır, fikstürler (ajan, mod) olur, `ad_testi` güncellenir | eksik girdi sınavı 28/28 yeniden · 4 özelliğin rol koşusu | ½ gün |
| 3 Taşınabilirlik | (a) `ortak/calisma-anayasasi.md` her oturumda hook ile yüklenir; (b) `kurulum` becerisi: OS, python, ffmpeg, Chrome uzantısı, bilgisayar kontrolü, model, izin listesi (danışan onayıyla) → `.ekip/ortam.json`; (c) `.sh` → Python, hook çapraz platform; (d) CI: macOS + Windows + Ubuntu testleri; (e) **temiz profil sınavı**: boş Claude yapılandırması + yalnız eklenti | 3 işletim sisteminde CI yeşil · temiz profilde `captain` açılış görevi sınavı geçer | 1 gün |
| 4 Tema | banner kök nedeni ölçülür ve çözülür; bölüm bildirimi (`sections.manifest.json`: her bölümün görsel/metin/ayar ihtiyacı) eklentiyi sürer; yeni bölümler (geri sayım, stok göstergesi, sabit sepete-ekle, paket/indirim, güven rozetleri, SSS, önce-sonra); "yapay zekâ tasarımı" ölçütleri ve gözden geçirme; editörden düzenleme testi | geliştirme mağazasında mobil LCP ≤ 2,5 sn, CLS ≤ 0,1 · bölüm ekle/sil/sırala editörden bozulmadan · tasarım eleştirisi (ölçütlü) geçer | 2–3 gün |
| 5 Canlı sınav | eklentiyle uçtan uca gerçek site: ürün avı → kreatif → mağaza | ölçülmüş sonuç raporu, kalan kusur listesi | ½ gün |
| 6 Yayın | v1.0.0; eski sürümler silinir (aşağıda); CHANGELOG sıfırdan | yayın doğrulandı, eski sürüm bağlantıları 404 | 2 saat |

## 4. "Her makinede aynı karakter" için dürüst sınır
- Model, hesap planı, izin modu ve araçlar danışandan danışana değişir; bu oturumdaki davranış **birebir kopyalanamaz**.
- Birebir yapılabilen: (1) çalışma kuralları + ölçülmüş dersler (marka/kişisel veri çıkarılmış) her oturumda yüklenir; (2) kapılar betikte olduğu için modelden bağımsız çalışır (en güçlü garanti); (3) kurulum kontrolü eksik izin/araç/modeli ilk açılışta bulur; (4) temiz profil sınavı farkı ölçer.
- İzin istemeden çalışma: eklenti kullanıcının izin ayarını kendisi değiştiremez. `kurulum` becerisi gereken izin kurallarını (yalnız eklentinin kendi betikleri) önerir ve danışan onaylarsa ekler.

## 5. Silinecek eski sürümler (v1 yayınında, onayınla)
GitHub sürümleri v0.5.0, v0.5.1 ve etiketleri; `referans-0.6.0` dalı. Git geçmişi (commit'ler) kalır; geçmişi yeniden yazmak yasak kuralımız.

## 6. Senden gerekenler
1. K1 ve K6 onayı (K3 ve K4'ü yukarıdaki gibi uygularım; itirazın varsa söyle).
2. Tema: kayıttaki `Ana-Tema-temiz-2026-11-11.zip` (makinede yalnız 11-04 var).
3. Banner'ın geç geldiği bir mağaza adresi (ölçüm için).
4. Shopify bağlantısı için `/mcp` ile yeniden giriş (oturum süresi dolmuş; giriş bilgisi bende yok) + site için ürün ve geliştirme mağazası.
