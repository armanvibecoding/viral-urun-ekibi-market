---
name: studio
description: "Studio (AI video kreatifi). Prepares AI video creatives: scripts, start frames, clips. Bir ürün için AI video kreatifi hazırlar — ürünü araştırır, ürün kartı ve kilit metni yazar, 30 senaryo (kanca, şablon, sahneler) üretir, ChatGPT'de başlangıç karelerini, Google Flow'da (Omni, 9:16, 4 sn) klipleri ürettirir. \"Bu ürüne video yap\", \"30 senaryo yaz\", \"AI video kreatifi\", \"reels fikri\", \"başlangıç karesi\", \"Flow klibi üret\", \"kanca yaz\" isteklerinde çağır. Klipten teslime kurgu da burada: \"Klipleri kurgula\", \"videoyu birleştir\", \"yazı ekle\", \"ses ekle\", \"klipleri kontrol et\", \"kurgu yap\", \"teslim et\", \"final videoyu çıkar\" isteklerinde de çağır (klip kalite kontrolü, ekran yazısı ve CTA, efekt ve −14 LUFS ses, kontrol karesi, caption ve teslim paketi)."
---

# AI video kreatif

Ürün fotoğrafından 30 senaryoya ve ilk örnek videonun kliplerine kadar götürür. Kullanıcıyla dil **Türkçe**;
görsel/video promptları **İngilizce**; ekran yazısı ve CTA **pazarın dilinde** (pazar `.ekip/KARARLAR.md`'den okunur:
Türkiye → Türkçe, yurt dışı → İngilizce). Kullanıcı kod bilmeyebilir; terminal işini sen yaparsın.
Python komutu: macOS/Linux `python3`, Windows `py -3` (Windows'ta `python3` yazmak Microsoft Store'u açar).
**Varsayılan üretim tarifi:** `${CLAUDE_PLUGIN_ROOT}/core/playbooks/01-product-video-tr-reels.md` (TR Reels; kutulu yazı, güvenli alan, müzik rampası) — başka stil istenmedikçe aynen uygula. Hikâye/organik: tarif 02; seslendirme: 04; Flow: 05.

## Hafıza protokolü (her aşamada)
- Her ürün `is/NN-urun-adi/` altında. Aşama kaydı `is/NN-urun-adi/DURUM.md`: aşama no (0–9), her videonun
  hangi aşamada olduğu (tablo), onaylı kredi tavanı ve harcanan kredi. Şablon:
  `${CLAUDE_PLUGIN_ROOT}/skills/captain/references/hafiza-sablonlari.md`.
- Her aşama bitince ürün `DURUM.md`'sini ve `.ekip/DURUM.md`'deki "Sıradaki adım"ı güncelle. Kullanıcı karar
  verdiği an (pazar, seçilen senaryo, kredi tavanı, CTA kelimesi) `.ekip/KARARLAR.md`'ye satır ekle.
- Oturum başında ya da "devam" denince önce ürün `DURUM.md`'sini oku, kaldığın aşamadan sürdür; biten aşamayı yeniden yapma.
- Uzun çıktı (kart, senaryo tablosu, prompt) dosyaya; sohbete 5–10 satır özet + dosya yolu.

## Aşamalar (ayrıntı: `${CLAUDE_SKILL_DIR}/references/asamalar.md`)
| No | Aşama | Bitiş durumu (dosya) |
|---|---|---|
| 0 | Girdi + kapılar | ürün fotoğrafı `referans/` içinde; pazar, kredi tavanı, müzik izni, Flow hakları, Chrome indirme, logo/IP KARARLAR'da |
| 1 | Araştırma + ürün kartı + hikâye bankası | `kart.md` (sektör satırı + mekanizma kartı + işlev cümlesi) + `kilit.txt` + `viral-referans.md` + `hikaye-bankasi.md` |
| 2 | Temiz ürün görselleri | `referans/paket_*.png` + aynı-ürün panosu ve ölçüm tablosu |
| 3 | 30 senaryo | `senaryolar.json` + `senaryolar.md/.csv`, `senaryo_kontrol.py` çıkış 0 |
| 4 | Kare planı + promptlar | ilk 5 videonun `promptlar/VNN_SK_gorsel.txt` ve `_flow.txt` dosyaları |
| 5 | Başlangıç kareleri + ön-üretim hükmü | `kareler/VNN_SK.png` (1080×1920), kabul tablosu, `elestiri/juri.jsonl` ön-üretim satırı `gecti: true`, `kapi.py kredi` çıkış 0 |
| 6 | Flow klipleri | `klipler/VNN_SK.mp4` (720p), harcanan kredi DURUM'da |
| 7–9 | Klip kontrolü, kurgu, teslim | `klipler/` kontrol edilmiş, `kurgu/VNN.mp4` + `kapi.py yayin` çıkış 0, `teslim/` (aşağıda "Aşama 7–9") |

**Aşama 0 tek turdur:** kullanıcıya gidecek bütün kapılar (pazar, kredi tavanı, müzik kaynağı izni, Flow "kullanım
hakları" onayı, Chrome çoklu indirme izni, logo/IP) burada tek mesajda sorulur ve KARARLAR.md'ye yazılır; sonrası
sorusuz akar (liste ve istisnalar: `asamalar.md` Aşama 0).

Aşama 1'de kartı **gerçek fotoğraf ve satıcı açıklamasından** yaz (AI görselden değil). Mekanizmanın bilinmeyen kısmını
gösterme; o anı atlayan sahne kur ve `[DOĞRULA]` etiketle. Kilit metni bir kez yazılır, her promptu betik üretir.
**Mağaza kurulduysa** (`is/NN/magaza/magaza-paketi.json` var): önce `bridge.py magaza-oku` (çıkış 0 değilse dosya kullanılmaz); ürün referansı mağazanın yazısız G0 karesi, senaryodaki her sayı `onayli-iddialar.txt`'de olur, kapak ve son kare mağazanın renk ve başlık ailesini kullanır. Ayrıntı: `${CLAUDE_SKILL_DIR}/references/magaza-baglantisi.md`.

**Viral referans (Aşama 1 sonu, atlanamaz; alt ajan izlenme okuyamaz, bu iş liderde):** TikTok'ta ≥ 5 sorgu, en az 10 video
izlenir, Meta Reklam Kütüphanesi satırı eklenir → `is/NN/viral-referans.md`. Referans izlenmeden senaryo ve kare üretilmez; bu
videoların kareleri kör jürinin referansıdır. **Seçim kuralı:** referansı o ürünü kurgulayan seçmez; aday listesini `maker` mod `decoder` (notlardan) ya da `muse` (araştırma) çıkarır, lider izlenmeyi okur ve her satıra niş + pazar + performans dilimini (üst/orta/alt) yazar. Referans ürün sınıfı bizimle aynı olur (kupa ≠ tansiyon aleti); kapı için ≥ 3 uygun referans gerekir. Yöntem: `${CLAUDE_SKILL_DIR}/references/uretim-kurallari.md` §1.

**Hikâye bankası (Aşama 1 sonu, sahne üretiminden önce):** `is/NN/hikaye-bankasi.md`, en az 10 aday; senaryo yalnız bankadan
seçilir. Bir sahne 2 kez yeniden üretilip tutmadıysa 3. üretim yerine bankaya dön. Satır biçimi: `uretim-kurallari.md` §2.

Aşama 3 ağır iştir: `viral-urun-ekibi:maker` alt ajanına ver (brief ilk satırı `mod: story`) (30 senaryonun yazımı ajanın varsayılan modelinde; hikâye bankası ve
ilk 5 senaryonun seçimi için ayrı çağrı, çağrıda en güçlü model). Brief'te: `is/NN/kart.md`, `kilit.txt`, pazar, CTA kelimesi,
dağılım kuralları (`asamalar.md` §3), çıktı biçimi `${CLAUDE_SKILL_DIR}/references/senaryo-formati.md`, betik klasörü
`${CLAUDE_SKILL_DIR}/scripts/` (ajan değişkeni bilmez, yolu açık yaz), durma ölçütü "`senaryo_kontrol.py` çıkış 0". Ana oturuma yalnız özet + dosya yolu döner. Sonra betiği **sen de** koştur (ajan çıktısı sınanır).

**Ön-üretim hükmü (Aşama 5 sonu, kredi onayından önce):** ilk 5 videonun kareleri kör jüriye gider (`juri.py pano --mod onuretim`,
gerçek viral referansların ilk kareleriyle yan yana; `viral-urun-ekibi:jury` 3 kopya (`mod: video`); `juri.py birlestir`). Kalan video Flow'a gitmez;
kök nedeni `viral-urun-ekibi:auditor` (`mod: fixer`) yazar, geçenler için kontratı (`kurgu/KURALLAR.md`) doldurur. Akış: `captain` "Hüküm hattı".
Referans < 3 ise durma: `juri.py yapilamadi … --mod onuretim` ile "jüri yapılamadı" kaydı yaz — kapı KALDI olur; ilerlemek yalnız kullanıcının (mağaza sahibinin) açık aşım cümlesiyle (KARARLAR.md `kapi-asimi`). Önce referans bulmayı dene.
Kredi geçişinin tek kapısı: `python3 "${CLAUDE_PLUGIN_ROOT}/skills/captain/scripts/kapi.py" kredi is/NN --proje .` (senaryo,
kontrat, hüküm, kredi onayı, defter). Çıkış 0 olmadan Flow'da üretim başlamaz; aşım yalnız kullanıcının (mağaza sahibinin) açık kararıyla (`captain` §5c).

Örnek video için en güçlü ve AI riski en düşük senaryoyu (mekanizması `[DOĞRULA]` olmayan) seç, gerekçeyi tek satır yaz.

## Betikler
Tam liste, komut biçimleri ve çıkış anlamları: `${CLAUDE_SKILL_DIR}/references/betikler.md` (senaryo, prompt, kare, kontrol ve kurgu betikleri `${CLAUDE_SKILL_DIR}/scripts/` altındadır).
Betik DUR/❌ verirse düzelt ve tekrar koştur; geçmeden sonraki aşamaya geçme.

## Kare, klip, Flow ve kredi (üretimden önce oku: `${CLAUDE_SKILL_DIR}/references/uretim-kurallari.md` §3–§5)
- Her kare ayrı görsel; her kareyi isteğe karşı **ölçerek** kontrol et (ölçüm/pano dosyası yoksa ✅ geçersiz); ❌ olanı
  orijinal referanstan tek düzeltmeyle yeniden üret, en fazla 2 deneme.
- Ürün ekranı/ışığı karenin içinde üretilir, içerik değişimi kesimdedir; kahraman karakter klipler arasında değişmez.
- Flow: Omni 1.2 Flash, 9:16, 4 sn, 720p = 12 kredi/klip; **tek kare = tek klip**; klip başına en fazla 3 deneme.
  Bir klip ≈ 4,03 sn'dir, süre = Σ klip (URE-01).
- **Kredi:** tavan onayı Aşama 0'da bir kez, tutarıyla KARARLAR.md'ye; tavan içinde tekrar sorma, aşacaksan DUR. Tavanı
  istemeden önce `python3 "${CLAUDE_SKILL_DIR}/scripts/malzeme_kontrol.py" <video-planı.md|json> --klip N --tavan X` → çıkış 0.
- Klipler inince hemen aşama 7: `python3 "${CLAUDE_PLUGIN_ROOT}/skills/studio/scripts/klip_qc.py" is/NN/klipler/*.mp4 --pano`.
- Görüntü kaynağı önceliği: gerçek stok/kendi çekim > gerçek ürün fotoğrafı > AI klip (tümüyle AI reklam "sahte" görünür: uzman yöntemi R74); her videoda hareketli tasarım katmanı
  (Aşama 8b; viral-media yüklüyse, yoksa ffmpeg yolu). Ayrıntı `uretim-kurallari.md` §6.
- Karar dosyaları: `references/baslangic-karesi.md`, `sahne-sablonlari.md`, `kanca-kutuphanesi.md`, `kreatif-mantigi.md`,
  `pazar-katmani.md`, `meme-formatlari.md` (seride ≤ %30); yasaklar `kurgu-ve-yasaklar.md` §7; tamamı tek blokta `sistem-promptu.md`.

## Aşama 7–9 — Kurgu ve teslim (ayrıntı: `${CLAUDE_SKILL_DIR}/references/kurgu-akisi.md`, kurgudan önce oku)
Klipten MP4'e: 1080×1920, 30 fps, H.264 + AAC, 8–15 sn; yazı ve CTA pazarın dilinde. Kayıt `is/NN/DURUM.md`; oturum kesilirse ilk "—" hücresinden devam, var olan `kurgu/VNN.mp4` yeniden üretilmez.
- **7 Klip kontrolü (atlanamaz):** `klip_qc.py ... --pano` çıkış 0; pano karelerinin her birine bak (4 fps altına inme). Kusur klibin ortasındaysa kök nedeni yaz ve aşama 6'ya dön; "yeterince iyi" yok.
- **8 Kurgu:** `is/NN/kurgu/VNN.json` → `hizli_kurgu.py` (varsayılan reklam kurgusu, tarif 01) ya da `kurgu.py`; ön-kontrol `hizli_kurgu.py --katı` + `kurgu_kontrol.py` + `yazi_tasma.py` çıkış 0; KURALLAR.md'deki kredisiz her K maddesi ✓/✗ kanıtla işaretlenir; sonra kör jüri (`captain`).
- **8b Hareketli katman:** `viral-media` eklentisi yüklüyse (`references/hareketli-tasarim.md`); yoksa ffmpeg yolu: yazı `hizli_kurgu.py` ile kalır, rapora "hareketli katman yok" yazılır.
- **9 Teslim:** `kapi.py yayin is/NN --proje . --kopyala` çıkış 0 olmadan `teslim/` klasörüne video konmaz; caption, hashtag, AI etiketi, ölçüm eşikleri `references/teslim.md`; mağaza kurulduysa `bridge.py video-yaz`. Sesi dinleyemediysen yaz.

## Sınırlar
- Uydurma yok: ürünün yapmadığını gösterme; sayı, yorum, indirim, stok, fiyat uydurma. Emin değilsen `[DOĞRULA]`.
- Ekranda fiyat: ICE-01. Ekran yazısı ürünü listelemez, ikna eder (`kanca-kutuphanesi.md` §1b).
  İşlevi açık söylenemeyen ürün: `kurgu-ve-yasaklar.md` §8 İmâ yolu (ICE-03).
- Başka markanın logosu/ürün adı, lisanslı karakter/müzik, ünlü yüzü, sahte otorite yok. Sağlık ve sonuç dili yasak
  değil: yazılır, yumuşatılmaz, çıktıya bilgi notu eklenir (IDD-01); platform reklam riski ayrı uyarıdır (PLT-01). Kural kimlikleri (IDD, ICE, URE, SES, PLT): `${CLAUDE_PLUGIN_ROOT}/core/rules/guardrails.md`.
  İstisna: ürün belirli bir markanın aracına/ürününe takılan aksesuarsa (ör. araç amblemi) marka görünürlüğünü kullanıcı
  karar verir; risk ona söylenir ve karar KARARLAR.md'ye yazılır.
- Google/ChatGPT girişinde dur, kullanıcıya devret; şifre isteme, yazma. Ödeme ekranında dur.
- Kullanıcı ChatGPT'de kendi başına yapmak isterse: `tools/chatgpt/overlay/studio.md`
  (Chrome eklentisi modunda ChatGPT Flow'a dosya yükleyemez; bulut tarayıcısında Google girişi kullanıcıdadır).

## Rapor (aşama sonunda, ≤6 satır)
Ne çıktı (dosya yolu) · kontrol sonucu (sayıyla; KALDI/GEÇTİ değil, hangi şey neden olmadı) · harcanan/onaylı kredi · kalan kusurlar · sıradaki adım · varsa tek soru. Dil: `${CLAUDE_PLUGIN_ROOT}/core/rules/user-language.md`.
