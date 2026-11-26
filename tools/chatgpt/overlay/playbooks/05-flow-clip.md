# Tarif 05 — Flow klibi · betiksiz ChatGPT sürümü

## Amaç
Google Flow'da (Omni, 9:16) üretilecek klip istemlerini ve kredi defterini hazırlamak. Flow'u **kullanıcı** çalıştırır; ChatGPT Flow'a giriş yapmaz, "kullanım hakları"/yeni şart onayını kabul etmez.

## Adımlar
1. Kredi planı (5 satır): hedef klip sayısı · klip başına kredi (kullanıcı onay kartından okur; örnek Omni 9:16 720p ×1 = 12) · toplam · tavan · durma ölçütü. Kullanıcı onaylamadan klip istemi verme.
2. Başlangıç karesi: gerçek stok karesi ya da ChatGPT görseli (`production-prompts.md` §1); tek kare = tek klip.
3. Klip istemi: `production-prompts.md` §2 şablonu; tek hareket; AUDIO satırı yalnız görüntüde OLAN olayı yazar.
4. Kullanıcıya talimat: Flow'da 9:16, Omni, ×1; kare yükle; onay kartındaki krediyi oku ve söyle; üret; tek tek indir; **yeni onay kutusu çıkarsa kendisi karar verir**.
5. QC: klibi 4 fps karelerle (kullanıcı yükler/ekran görüntüsü) kontrol et: ürün kendi kendine çalışıyor mu, uzuv/yüz/renk değişiyor mu, ışınlanma var mı. Başarısızsa kırp ya da bir kez yeniden üret; ikincisinde stokla çöz. **Politika reddinde aynı istem kelime oyunuyla tekrar denenmez.**
6. Kredi defteri tablosu (# · klip · kare · kredi · toplam · sonuç) her klipten sonra güncellenir.

**Pazar:** klip pazardan bağımsız; kanca/CTA yazısı pazar kuralına uyar (ABD güçlü, AB/UK eşik yarı, TR verisi zayıf). Müzik ölçülmedi.

## Kalite çıtası
Klip ≈ 4 sn · ≥ 720p · 4 fps panoda ürün mekaniği doğru · yüz/ırk/renk değişimi yok · defter toplamı ≤ tavan.

## Kendi çıktını şu 10 maddeyle denetle
1. Kredi planı kullanıcıya gösterildi ve onaylandı. 2. Tavan yazılı, defter toplamı ≤ tavan. 3. Tek kare = tek klip. 4. İstem tek hareket. 5. AUDIO satırı görüntüde olmayan olay içermiyor. 6. "no text, no logo" var. 7. Onay kutusu kabulü kullanıcıda. 8. Politika reddi tekrarlanmadı. 9. QC 4 fps kareyle yapıldı. 10. Defter satırı eksiksiz.

## Bitti tanımı
İstemler + defter + QC sonucu; DURUM bloğunda kalan kredi satırı.
