# Düzeltme döngüsü ve kural terfisi (captain §5b ayrıntısı)

Amaç: kullanıcı aynı şeyi iki kez yazmasın; ama tek ürünün özel kuralı herkese açık eklentiye de sızmasın (URE-02).

## Defter satırı (`.ekip/GERI-BILDIRIM.md`, şablon `hafiza-sablonlari.md`)
tarih · kaynak (kullanıcı / direktör) · anahtar (ör. `ani-muzik`, `organik-fiyat`) · geri bildirim · işlenen dosya:bölüm · durum ·
bildirildi. Kullanıcı bir mesajda 5 şey söylediyse 5 satır.

## Basamak 1 — ilk örnek: ürün kontratı
- Kural bu ürünün kontratına (`is/NN/kurgu/KURALLAR.md`) ya da `.ekip/DERSLER.md`'ye yazılır; defterde "İşlenen dosya" o yoldur
  (`is/…` ya da `.ekip/…`), durum `İŞLENDİ`.
- İlk örnekte "İşlenen dosya" bir eklenti dosyasıysa (`agents/`, `skills/`, `core/`) kapı KALIR: "tek örnekten eklenti kuralı".
- İstisna yok; kullanıcı kuralın hemen herkese geçmesini istiyorsa bu bir aşımdır (`kapi-asimi` satırı, kendi cümlesiyle).

## Basamak 2 — ikinci örnek: eklentiye terfi
- Aynı anahtar ikinci kez (başka ürün ya da başka video) görüldüğünde kural yetmemiştir. O kusuru ÜRETEN ajan/beceri dosyası
  yerinde düzeltilir: yanlış yönlendiren cümleyi bul ve değiştir (yalnız kural eklemek yetmez; eski cümle silinmeden yenisi
  eklenirse ajan çelişkiyi eskisinden okur).
- Kural metni tek yerde yaşar: `core/rules/guardrails.md`'ye kimlikle (alan öneki + sıra no) yazılır; diğer dosyalar yalnız kimliğe atıf yapar.
  Kapsam etiketi yazılır (sektör, pazar, format). Sektöre özgüyse `skills/studio/references/sektor/<sektör>.md`'ye girer.
- Ölçülebiliyorsa kapıya çevir (betik eşiği) ve kırma testiyle kanıtla; kapıya çevrilen kuralın metni tek satıra iner.
- Yeni satırın durumu `TEKRAR-DÜZELTİLDİ`, dosya sütunu üretici dosya (`agents/…` ya da `skills/…`).
- Ders: `core/knowledge/lessons.md`'ye tarihli madde (ne yapılır/yapılmaz, çünkü, kanıt) ve `.ekip/DERSLER.md`'ye bir satır.

## Kapı (`geri_bildirim_kontrol.py`; `kapi.py` her iki geçişte koşturur)
AÇIK satır · dosyası olmayan satır · bildirilmemiş satır · ilk örnekte eklenti dosyası · tekrar eden kusurda üretici
düzeltilmemiş · defter hiç yok → geçiş kalır.

## Aylık budama (en güçlü modelle, ayda bir ya da sürüm başına)
Depo kökünde (kurulan eklentide değil, GitHub deposunda) `python3 tools/budget_check.py` çıktısına bakılır (beceri boyutu, tekrar eden kural, tarihli anlatı). 30 gündür hiçbir defter
satırında ya da kapıda tetiklenmeyen ve kapıya çevrilmiş kural metinden çıkar; çıkarılan, depo dışındaki özel geliştirme arşivine kaydedilir.

## Adımlar (captain §5b'den taşındı)
Kaynaklar: kullanıcının her geri bildirimi + direktör raporundaki REÇETE satırları.
1. **Deftere yaz (aynı an):** `.ekip/GERI-BILDIRIM.md`'ye satır (anahtar = kısa kusur etiketi; aynı kusur hep aynı anahtar), durum `AÇIK`.
2. **İlk örnek ürün kontratına:** kural `is/NN/kurgu/KURALLAR.md`'ye ya da `.ekip/DERSLER.md`'ye girer. Tek örnekten eklenti kuralı çıkmaz.
3. **İkinci örnek eklentiye (terfi):** aynı anahtar başka ürün ya da videoda yeniden görülürse o kusuru ÜRETEN dosya
   (`core/modes/<ajan>/<mod>.md`, `agents/<üretici>.md` ya da `skills/<beceri>/…`) yerinde düzeltilir: yanlış yönlendiren cümle değiştirilir, kural tek kaynağa
   (`core/rules/guardrails.md`, kimlikle) yazılır, ölçülebiliyorsa kapıya çevrilip kırma testiyle kanıtlanır. Durum `TEKRAR-DÜZELTİLDİ`.
4. **Bildir:** raporun son satırı "Geri bildiriminiz işlendi: <anahtar> → <dosya:bölüm>"; `bildirildi` = `evet`.
5. Kapı: defter `kapi.py`nin içindedir (§5c). Jüri hükmü ile yayın sonucu çelişirse bu kural değil kalibrasyon verisidir (hüküm hattı).
