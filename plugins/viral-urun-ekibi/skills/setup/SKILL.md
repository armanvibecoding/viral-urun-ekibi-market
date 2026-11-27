---
name: setup
description: "Setup (Ortam kurulumu ve denetimi). Checks the machine and settings: tools, operating system, allow-list suggestion. Bu bilgisayarda eklentinin ihtiyaç duyduğu araçlar (ffmpeg, ffprobe, Node.js, git, Python komutu) var mı ölçer, eksik her araç için tek satır kurulum komutunu (Mac: brew, Windows: winget) yazar, sonucu .ekip/ortam.json'a kaydeder. \"Kurulum\", \"ortamı kontrol et\", \"neden çalışmıyor\", \"başka bilgisayarda çalışsın\", \"izin listesi öner\", \"ffmpeg yok\" isteklerinde ve captain oturum başında .ekip/ortam.json yoksa çağır."
---

# Ortam kurulumu ve denetimi

Amaç: kullanıcının makinesinde (Windows ya da Mac) eklenti aynı davranışla çalışsın. Ölç, tahmin etme; yalnız eksik olanı söyle.
Kullanıcı kod bilmeyebilir: komutu sen çalıştırırsın, ona yalnız sonucu ve yapması gereken tek şeyi yazarsın (`core/rules/user-language.md`).

## 1. Ölç (her seferinde)
```
python3 "${CLAUDE_SKILL_DIR}/scripts/env_check.py" --proje .
```
`python3` yoksa Windows'ta `py -3`. Çıkış kodu:
- **0** hepsi tamam. Kullanıcıya tek cümle söyle, işine dön.
- **2** eksik var (ölçüldü). Çıktıdaki her `EKSİK:` satırı tek satır Türkçe çözümdür; kullanıcıya olduğu gibi ilet, komutu kullanıcı onayıyla çalıştır.
- **3** çalıştırılamadı (klasör yazılamıyor vb.); sebebi yaz, "tamam" deme.

Sonuç `.ekip/ortam.json` dosyasına yazılır (işletim sistemi, Python sürümü, araç var/yok; yol ve kişisel veri yok). Sonraki oturumlarda önce onu oku.

## 2. Sorulacaklar (ölçemediğin)
- Çıktıda `Soru:` satırı varsa: oturum Claude'da mı ChatGPT'de mi? Cevabı `--ortam claude` ya da `--ortam chatgpt` ile yeniden koşarak kaydet.
- **Chrome + Claude uzantısı** ölçülemez: kullanıcıdan Chrome'u açıp uzantının bağlı olduğunu doğrulamasını iste (kurulum: `captain/references/kurulum-kontrol.md`).
- Windows: `.sh` betikleri (yalnız Mac iPhone modu: `hunter/sources/radar/scripts`) çalışmaz. Windows'ta bu mod yoktur; ürün avı Chrome'da yapılır. Git Bash kuruluysa `bash` var görünür.

## 3. İzin listesi önerisi (yazmaz)
```
python3 "${CLAUDE_SKILL_DIR}/scripts/env_check.py" --izin-onerisi
```
Rutin okuma ve ölçüm komutları için önerilen listeyi **yazmadan** gösterir. Kullanıcı "ekle" derse: kendi ayar dosyasına
(`~/.claude/settings.json` ya da proje `.claude/settings.json`) onayıyla ekle; eklenti ayarı kendi başına değiştirmez, hesap ve güvenlik ayarına dokunulmaz.

## 4. Bitir
Kullanıcıya iki satır: ne hazır, ne eksik (varsa tek komut). Sonra isteğine dön; kurulum bahanesiyle işi geciktirme.
Ayrıntı (tüm araç tablosu, HyperFrames ön koşulu, hesaplar): `${CLAUDE_PLUGIN_ROOT}/skills/captain/references/kurulum-kontrol.md`.
