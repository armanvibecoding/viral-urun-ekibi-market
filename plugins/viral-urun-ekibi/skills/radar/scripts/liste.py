#!/usr/bin/env python3
"""liste.py: Instagram keşif listesi yardımcıları (Windows, macOS, Linux; kabuk gerekmez).

  liste.py baslat                     is/kesfet/ dosyalarını (yoksa) oluşturur; var olana dokunmaz
  liste.py platform                   çalışma modu: iphone | tarayici (MOD ortam değişkeni önceliklidir)
  liste.py kontrol KELIME [KELIME..]  listede var mı: çıkış 0 = YENİ, 1 = VAR (eşleşen satırlar yazılır), 2 = kullanım hatası
  liste.py ekle "ürün|@hesap|izlenme|beğeni|profil notu|site / fiyat|KARAR|neden"
                                      numaralı satır ekler; çıkış 0 eklendi, 2 hata, 3 hesap zaten var (ZORLA=1 ile eklenir)

Eski baslat.sh / platform.sh / kontrol.sh / ekle.sh betikleriyle aynı çıktı ve çıkış kodları; onlar artık bu betiğe yönlendirir.
Proje klasörü: CLAUDE_PROJECT_DIR ya da çalışılan klasör.
"""
import os
import re
import shutil
import sys

SATIR = re.compile(r"^\| [0-9]")
SABLON = {
    "urunler.md": "# Instagram keşif — ürün listesi\n\n| # | Ürün | Hesap | İzlenme | Beğeni | Profil notu | Site / fiyat | Karar | Neden |\n|---|------|-------|---------|--------|-------------|--------------|-------|-------|\n",
    "rakipler.md": "# Rakipler, elenenler ve notlar\n\n",
    "marka-skorlari.md": "# Marka skorları (rubrik: eklentideki core/knowledge/brand-score.md)\n\n| # (urunler.md) | Hesap | Odak | Süreklilik | Kimlik | Site | Tekrar | TOPLAM | Sınıf | Etiket | Not |\n|---|---|---|---|---|---|---|---|---|---|---|\n",
    "DURUM.md": "# Keşif tur kaydı (yalnız ekleme)\n\n",
}
EKIP = {
    "DURUM.md": "# DURUM\n\n- Aktif iş: Instagram keşif\n- Aşama: başlangıç\n- Sıradaki adım: ilk tarama turu\n",
    "KARARLAR.md": "# KARARLAR (yalnız ekleme: \"- YYYY-AA-GG | konu | karar\")\n\n",
    "DERSLER.md": "# DERSLER (yalnız ekleme: \"- konu: ders (kanıt dosyası)\")\n\n",
}


def proje():
    return os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def oku(yol):
    with open(yol, encoding="utf-8", errors="replace") as f:
        return f.read()


def yaz(yol, metin):
    with open(yol, "w", encoding="utf-8", newline="\n") as f:
        f.write(metin)


def say(yol):
    return sum(1 for s in oku(yol).splitlines() if SATIR.match(s))


def baslat():
    p = proje()
    k = os.path.join(p, "is", "kesfet")
    os.makedirs(os.path.join(k, "kareler"), exist_ok=True)
    os.makedirs(os.path.join(k, "kreatif", "notlar"), exist_ok=True)
    os.makedirs(os.path.join(p, ".ekip"), exist_ok=True)
    for ad, metin in SABLON.items():
        if not os.path.isfile(os.path.join(k, ad)):
            yaz(os.path.join(k, ad), metin)
    for ad, metin in EKIP.items():
        if not os.path.isfile(os.path.join(p, ".ekip", ad)):
            yaz(os.path.join(p, ".ekip", ad), metin)
    print("HAZIR: %s (%d ürün kayıtlı)" % (k, say(os.path.join(k, "urunler.md"))))
    return 0


def platform_modu():
    if os.environ.get("MOD"):
        print(os.environ["MOD"])
        return 0
    mac = sys.platform == "darwin"
    if mac and os.path.isdir("/System/Applications/iPhone Mirroring.app") and shutil.which("swiftc"):
        print("iphone")
    else:
        print("tarayici")
    return 0


def kontrol(kelimeler):
    if not kelimeler:
        print("kullanım: liste.py kontrol KELIME [KELIME...]", file=sys.stderr)
        return 2
    k = os.path.join(proje(), "is", "kesfet")
    dosyalar = [os.path.join(k, "urunler.md"), os.path.join(k, "rakipler.md")]
    bulundu = False
    for kel in kelimeler:
        kel = re.sub(r"^@", "", kel).lower()
        for d in dosyalar:
            if not os.path.isfile(d):
                continue
            for n, s in enumerate(oku(d).splitlines(), 1):
                if kel in s.lower():
                    print("%s:%d:%s" % (d, n, s))
                    bulundu = True
    if bulundu:
        print("VAR")
        return 1
    print("YENİ")
    return 0


def ekle(arg):
    f = os.path.join(proje(), "is", "kesfet", "urunler.md")
    if not os.path.isfile(f):
        print("HATA: %s yok — önce liste.py baslat" % f, file=sys.stderr)
        return 2
    if not arg:
        print("kullanım: liste.py ekle \"ürün|@hesap|izlenme|beğeni|profil|site|KARAR|neden\"", file=sys.stderr)
        return 2
    alanlar = arg.split("|")
    if len(alanlar) != 8:
        print("HATA: 8 alan gerekli, %d geldi (alan içinde | kullanma)" % len(alanlar), file=sys.stderr)
        return 2
    hesap = re.sub(r"^@", "", alanlar[1].strip(" "))
    karar = alanlar[6].lstrip(" ")
    if not karar.startswith(("AL", "YEDEK", "ELE")):
        print("HATA: KARAR AL / AL (sezonluk) / YEDEK / ELE ile başlamalı, geldi: '%s'" % karar, file=sys.stderr)
        return 2
    satirlar = oku(f).splitlines()
    if hesap and os.environ.get("ZORLA", "0") != "1":
        eslesen = [(n, s) for n, s in enumerate(satirlar, 1) if ("@" + hesap).lower() in s.lower()]
        if eslesen:
            print("VAR — @%s zaten listede, eklenmedi:" % hesap)
            for n, s in eslesen:
                print("%d:%s" % (n, s))
            return 3
    n = sum(1 for s in satirlar if SATIR.match(s)) + 1
    satir = re.sub(r" *\| *", " | ", arg)
    with open(f, "a", encoding="utf-8", newline="\n") as fh:
        fh.write("| %d | %s |\n" % (n, satir))
    print("#%d eklendi" % n)
    return 0


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    komut, geri = argv[0], argv[1:]
    if komut == "baslat":
        return baslat()
    if komut == "platform":
        return platform_modu()
    if komut == "kontrol":
        return kontrol(geri)
    if komut == "ekle":
        return ekle(geri[0] if geri else "")
    print("bilinmeyen komut: %s" % komut, file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass
    sys.exit(main(sys.argv[1:]))
