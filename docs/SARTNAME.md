# Geliştirici şartnamesi (paketi geliştirenler için — eklentiye yüklenmez)

Bu depo bir Claude Code eklenti pazarıdır. Pazardaki tek eklenti: `plugins/viral-urun-ekibi/`. Mağaza kolu (`builder`
becerisi, tek kaynak `skills/builder/`) aynı eklentinin içindedir; kollar dosyayla konuşur (§8).
Kullanıcıya görünen her metin **Türkçe**; kod, değişken, dosya adı İngilizce veya ASCII Türkçe olabilir.

## Sözlük (tek terim, tek anlam)
| Terim | Anlamı | Kullanma |
|---|---|---|
| eklenti | Claude Code plugin'i (`plugins/viral-urun-ekibi/`) | "plugin", "paket" (ChatGPT ZIP'i hariç: "ChatGPT paketi") |
| beceri | skill (`skills/<ad>/SKILL.md`); kod, yol ve dosya adlarında `skill`/`skills` aynen kalır | "skill" (düz yazıda) |
| ajan | alt ajan (`agents/<ad>.md`; üç ajan: maker, auditor, jury; iş mod dosyasıyla belirlenir) | "rol" yalnız ChatGPT'de ajanın beceriye çevrilmiş hâli için |
| eklenti kataloğu | marketplace (`.claude-plugin/marketplace.json`) | "pazar" |
| hedef ülke / pazar | satış yapılan ülke (Türkiye, ABD) | marketplace anlamında "pazar" |
| kol | ürün, mağaza, video: köprü dosyasıyla bağlanan üç iş alanı | "hat" (yalnız `uctan-uca-hat` dosya adında) |

## 1. Amaç
Kod bilmeyen bir e-ticaret girişimcisi eklentiyi kurar ve şu "Üç İş"i Claude'a yaptırır (5 beceri: `captain`, `hunter`, `studio`, `builder`, `setup`):
1. `hunter` — ürün bul. Kaynaklar: AliExpress (viral ürünlerin ortak DNA'sından henüz viral olmamış ürün), Trendyol, Instagram Reels/Keşfet (Mac: iPhone Yansıtma; Windows/her yer: Chrome'da instagram.com) ve Meta Reklam Kütüphanesi (`hunter/sources/radar`, `hunter/sources/spy`).
2. `studio` — kreatif üret: ChatGPT (görsel) + Google Flow (video) ile 30 senaryo ve örnek video; klip kontrolü, ffmpeg kurgu, yazı, ses, teslim da burada (aşama 7–9).
3. `builder` — mağaza kur (Shopify).
`captain` hepsini yönetir ve hafızayı tutar; `setup` ortamı ölçer. HyperFrames hareketli tasarım katmanı isteğe bağlı ayrı eklentidir (`plugins/viral-media`).

## 2. Klasör sözleşmesi
```
plugins/viral-urun-ekibi/
  skills/<beceri>/SKILL.md      ← ≤ 120 satır VE ≤ 12 000 bayt, ≤ 40 talimat. Ayrıntı referans dosyalara. (kapı: tools/budget_check.py)
  skills/<beceri>/references/*.md ← gerektiğinde okunur (SKILL.md hangi durumda hangisini okuyacağını söyler)
  skills/<beceri>/scripts/      ← çalıştırılabilir yardımcılar
  agents/<ajan>.md              ← frontmatter: name, description, tools, model; ≤ 7 000 bayt; model core/rules/team.md ile aynı
  core/                         ← birden çok becerinin kullandığı çalışma zamanı dosyaları:
    rules/ knowledge/ contracts/ modes/ playbooks/ tools/   (kurallar · bilgi · köprü sözleşmesi · rol modları · tarifler · ortak araçlar)
  core/rules/guardrails.md      ← kalıcı kuralların TEK kaynağı (kimlikli: SES-01, ICE-01 …); diğer dosyalar kimliğe atıf yapar
(eklenti dışı, depoda) tools/chatgpt/overlay/ ← ChatGPT'ye yapıştırılacak sürümler · tests/ ← testler ve sınav fikstürleri · tools/ ← geliştirici/yayın araçları
  hooks/                        ← SessionStart hafıza yükleyici (hazır, dokunma)
```
- Beceri içinden dosya yolu: `${CLAUDE_SKILL_DIR}/references/x.md`, eklenti kökü: `${CLAUDE_PLUGIN_ROOT}/core/x.md`.
  Bu değişkenler Bash ortamında YOKTUR; yalnız markdown gövdesinde yazılır, Claude yüklerken yerine koyar.
- Kullanıcı verisi eklentiye ASLA yazılmaz. Çalışma klasörü = kullanıcının projesi (`.ekip/` + `is/`).
- Üst düzey `bin/` klasörü YASAK (claude.ai/Cowork kurmaz).

## 3. Hafıza protokolü (bağlam unutmasının çözümü — her beceri uyar)
Kullanıcının proje klasöründe:
```
.ekip/DURUM.md     ← ≤ 40 satır. Aktif iş, aşama, Sıradaki adım, açık sorular, bekleyen onaylar. ÜZERİNE yazılır.
.ekip/KARARLAR.md  ← yalnız ekleme. "- YYYY-AA-GG | konu | karar" (pazar, ürün, bütçe, yasak). Kullanıcı ne dediyse.
.ekip/DERSLER.md   ← yalnız ekleme. "- konu: ders (kanıt dosyası)". Tekrarlanan hata / ölçülmüş bulgu.
is/NN-urun-adi/    ← her ürünün tüm çıktıları; içinde DURUM.md (o ürünün aşama kaydı)
```
- SessionStart kancası (startup/resume/clear/compact) DURUM + son kararları bağlama basar. Yani bağlam sıkışsa da kayıt geri gelir.
- **Kural:** her aşama sonunda ve her kullanıcı kararından hemen sonra ilgili dosya güncellenir. Güncellenmeyen karar yok sayılır.
- Ağır işler (tarama, 30 senaryo, kurgu) alt ajana verilir; ana oturuma yalnız özet + dosya yolu döner (bağlamı korur).
- Uzun çıktı (tablo, senaryo) sohbete değil dosyaya yazılır; sohbete 5–10 satır özet.

## 4. Platform desteği
- **macOS:** tam (iPhone Yansıtma yalnız Mac; Swift araçları kaynak olarak gelir, ilk kurulumda `swiftc` ile derlenir).
- **Windows:** iPhone yerine Chrome'da instagram.com/reels (Claude in Chrome eklentisi). Çalıştırılan betikler ve oturum kancası Python 3'tür (kabuk betiği yok); kalan `.sh` dosyaları yalnız Mac iPhone modundadır (`skills/hunter/sources/radar/scripts`). ffmpeg bulma sırası: `shutil.which("ffmpeg")` → `imageio_ffmpeg.get_ffmpeg_exe()` → kurulum talimatı (winget install Gyan.FFmpeg / brew install ffmpeg).
- Mutlak yol, kişisel e-posta, hesap/mağaza adı, oturum klasörü YASAK. Teslimden önce `sh tools/privacy_check.sh` 0 ile çıkmalı (kara liste depo dışında, hazırlayanın bilgisayarında).

## 5. ChatGPT desteği
Her beceri için `tools/chatgpt/overlay/<beceri>.md`: ChatGPT (Çalışma modu / Proje talimatı) için tek parça, kopyala-yapıştır sürüm.
Claude'a özgü araç adları (Agent, Bash, computer-use) yerine ChatGPT karşılığı (kod yorumlayıcı, tarayıcı, dosya yükleme) yazılır.
Bilinen ChatGPT sınırları (ölçüldü):
- Chrome eklentisi modunda dosyaları Google Flow'a YÜKLEYEMİYOR (Flow'un dosya girişi geçici; sürükle-bırak aracı yok).
- Bulut tarayıcısında Google girişi kullanıcıda; her oturumda bir kez.
- Kod ortamında ffmpeg var (7.x), moviepy yok. Görsel üretimi talimata birebir uymaz → ölçümle kontrol gerekir.

## 6. Yazım kuralları (talimat bütçesi)
- Talimat sayısı ≤ 40 / SKILL.md. Niyet + bitiş durumu yaz; adım yalnız kırılgan işlemde (komut, koordinat).
- "Bilmiyorum / doğrulanamadı" her çıktıda geçerli bir sonuçtur; uydurmak yasak.
- Tek terim tek kavram: "kanca" (hook), "sahne", "başlangıç karesi", "klip", "kurgu", "aday", "kanıt".
- Tarih içeren kural yazma; kişiyi "kullanıcı" diye an. Kuralın hikâyesi `core/knowledge/lessons.md`'de durur.
- **Tek kaynak:** kalıcı kural bir kez `core/rules/guardrails.md`'ye kimlikle yazılır; başka dosyada metni tekrarlanmaz (kapı HATA verir).
- **Kural terfisi iki basamak (URE-02):** tek örnekten eklenti kuralı çıkmaz. Yeni kural önce ürün kontratına; eklentiye aynı
  kusur ikinci kez (başka ürün/video) görülünce, kapsam etiketiyle girer. Sektöre özgü kural `references/sektor/<sektör>.md`'ye.
- **Hüküm üç elde:** ölçü betikte (`kapi.py`), zevk kör jüride (`jury` mod `video`, performans kalibrasyonlu), kök neden direktörde.
  Ölçülebilir bir kuralı ajan talimatına yazma; betiğe eşik + kırma testi olarak yaz.
- **Sağlık/sonuç dili yasak değil** (IDD-01: bilgi notu); uydurma veri yasak (IDD-02). Yeni hukuki yasak kullanıcıya sorulmadan eklenmez.
- **Model:** en güçlü model yalnız jüri, kök neden, strateji ve aylık budamada; mekanik iş betikte ya da ucuz modelde (`core/rules/team.md`).
- Para/kredi harcayan her adım (Flow kredisi, sipariş, reklam) kullanıcı onayı ister; onay KARARLAR.md'ye yazılır.
- Instagram'da takip/yorum/DM/satın alma yok; yalnız izle, kaydır, profil/site oku (beğeni kullanıcı izin verirse).
- Marka/IP: başka markanın logosu veya ürün adı üretilen görsel/videoda kullanılmaz.

## 7. Bitti ölçütü (her beceri için)
1. `SKILL.md` frontmatter: `name`, `description` (ne zaman çağrılır — tetik cümleleri Türkçe).
2. Betikler gerçekten koşturuldu (çıkış kodu 0, örnek çıktı) — en az biri örnek veriyle.
3. Kişisel veri grep'i boş.
4. `tools/chatgpt/overlay/<beceri>.md` var.
5. Hafıza protokolü SKILL.md'de bir bölüm olarak yer alıyor (hangi aşamada neyi yazar).

## 8. Kollar arası arayüz sözleşmesi
```
hunter (SAT) ──urun-paketi.json──▶ builder ──magaza-paketi.json──▶ studio / cut
                                                   ▲                                         │
                                                   └────────────── video-paketi.json ────────┘
```
- Sözleşmenin tek kaynağı `plugins/viral-urun-ekibi/core/contracts/` klasörüdür (şemalar, `ornek/`, `package_validate.py`,
  `interface-contract.md`; ikinci kopya yok). `summary.json` dosya özetlerini tutar, `python3 tests/repo/contracts_test.py` denetler.
  Sürüm 2 alanları: `teklif` (urun), `magaza.tema_modu`.
- Betik `core/tools/bridge.py`: `dogrula`, `urun-yaz` (SAT ürünü; `--teklif-tsv` verilirse sürüm 2, `--nis-kodu` `core/knowledge/niche-map.tsv`
  ile çevrilir), `fiyat` (fiyatın tek kaynağı), `magaza-oku` (`marka-kilidi.md` + `--cikti-dizin` ile `video-ayar.json`,
  `onayli-iddialar.txt`), `iddia-kontrol` (kurgu_kontrol.py da kullanır), `video-yaz`, `video-sec`. Yazmadan önce şemadan geçirir;
  hata varsa dosya yazılmaz.
- Test (PR öncesi zorunlu): `python3 tests/repo/contracts_test.py` — kopya denetimi, örnekler, kırma testleri ve üretim yapmadan
  uçtan uca zincir. Çıkış 0 olmalı.

## 9. Commit öncesi kapılar (hepsi çıkış 0)
`sh tools/privacy_check.sh` · `sh tools/build_project_pack.sh` · `sh tools/build_chatgpt.sh` · `sh tools/package.sh` (iki ZIP) · `claude plugin validate plugins/viral-urun-ekibi` ·
`python3 tests/repo/contracts_test.py` · `python3 tools/budget_check.py` (+ `--kendini-sina`) · `python3 -m pytest -q tests/builder` ·
eklenti testleri (`tests/plugin/<eklentideki göreli yol>/`): `skills/captain/scripts/kapi_test.py`, `karne_test.py` · `skills/studio/scripts/kendini_test.py`, `juri_test.py` ·
`skills/hunter/sources/spy/scripts/kendini_test.py`, `toplayici_test.py` · `skills/builder/teklif/scripts/break_test.py` ·
`skills/hunter/scripts/break_test.py` · `skills/hunter/trendyol/scripts/break_test.py` · `core/tools/excel_writer_test.py` · `python3 tools/link_check.py` · `python3 tools/ad_check.py` (+ `--kendini-sina`). Aylık budama ve çıkarılanlar kayıtları depo dışında, özel geliştirme arşivindedir.
- Alan adı değişmez; yeni alan `core/contracts/` içinde eklenir, `surum` artar, `summary.json` yenilenir.
