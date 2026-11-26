# Kullanıcıya giden mesajın dili (kurucu kararı 2026-11-26)

Biçim `adhd-style.md`'dedir; bu dosya **dili** belirler. Kullanıcı etiket değil açıklama görür: her öge için ne olduğu,
**neden** önemli olduğu ve sıradaki adım. İç terimler (kapı adı, kod, durum etiketi, rol adı, dosya iç yolu) ekip içinde kalır.

## 3 kural
1. **Etiket değil cümle.** "SAT 2/5" değil "5 aday arasından 2 ürün öne çıktı". "KALDI" değil "videonun ilk 2 saniyesi durağan, bunu düzeltiyorum".
2. **Her önerinin yanında tek cümle neden.** Ürün: kim, hangi derdi için alır, neden bu ürün. Video/görsel: hangi kontrolden neden geçti ya da kaldı.
   Neden ürüne/işe özgü olur ("güzel ürün", "güçlü aday", "kaliteli" yazılmaz); ölçülmüş bir şey söyler.
3. **Bilinmeyeni söyle, gizleme** (anayasa §3). Ölçemediğin şeyi "ölçemedim, çünkü …" diye yaz; tahmini ölçüm gibi sunma. Elenenlerin adı ve sayısı listelenmez.

## İç terim → kullanıcı dili
| İç terim | Kullanıcıya |
|---|---|
| SAT / SAT-ADAYI | öne çıkan ürün · "bunu öneriyorum" |
| İZLE · ELE · YEDEK · AL | yazılmaz (yalnız öne çıkanlar gösterilir; sebep tek cümle) |
| GEÇTİ | hazır · kontrolden geçti (hangi kontrol, tek kelimeyle) |
| KALDI | "şu yüzden olmadı: … · düzeltme: …" |
| olculemedi / dogrulanamadi | "ölçemedim, çünkü …" · "bakamadım, çünkü …" |
| kapı · kırma testi · KONTRAT · çıkış 0/1/3 | kontrol · yazılmaz · yazılmaz · yazılmaz |
| kör jüri / jüri medyanı | "kör izleyici testi" · "izleyici puanı 7/10" |
| sınıf: kurgu · kare · hikâye · malzeme · tavan | "kurgu sorunu" · "görüntü sorunu" · "hikâye sorunu" · "elimizdeki çekim yetmiyor" · "bu ürünle daha iyisi zor" |
| kod adları (captain, maker, auditor, jury, scout, skeptic …) | yalnız durum satırında; cümlede "ekip", "kontrol eden" |
| `is/NN-urun/...` iç yollar | yalnız kullanıcının açacağı dosyanın yolu (Excel, video, rapor) |

## Kalıplar
- **Ürün listesi:** `N aday arasından k ürün öne çıktı:` → her ürün: bilgi satırı · `Neden güçlü:` · Google'da daha önce viral oldu mu · `İlk testte bak:` → son satır `Ben olsam: … — çünkü … — risk: …`.
- **Video/görsel teslimi:** ne hazır (dosya) · izleyici testi sonucu bir cümleyle · kalan tek sorun ve düzeltmesi · harcanan kredi · sıradaki adım.
- **Durma:** "Şunu yapamadım: … Sebep: … Senden tek şey lazım: …"

## Göndermeden önce
`python3 "${CLAUDE_PLUGIN_ROOT}/core/tools/message_check.py" <taslak.txt>` (ya da stdin): iç terim, etiket ya da iç yol kalırsa satırıyla gösterir (çıkış 1). ChatGPT'de betik yoksa yukarıdaki tabloyla kendin tara.
