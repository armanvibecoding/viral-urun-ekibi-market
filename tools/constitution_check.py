#!/usr/bin/env python3
"""Working constitution gate (dev script; not shipped in the plugin).

  python3 tools/constitution_check.py              -> exit 0 clean · 1 violation
  python3 tools/constitution_check.py --kendini-sina -> breaks the gate on a temp copy; a gate that does not break is not counted green

Gates: a) core/rules/constitution.md exists · b) <= 4500 bytes (enters context every session) · c) seven headings (## 1. ... ## 7.)
exist and in order · d) no forbidden word/trace (words specific to the owner and the dev machine, home path, drive path; list YASAK_SOZCUK) ·
e) the hook output (hooks/durum-yukle.py) is valid JSON and the constitution text is wholly inside additionalContext ·
f) the lessons pack core/knowledge/mekanik-dersler.md exists, <= 6000 bytes, is listed in knowledge/README.md, the constitution references it, no forbidden word.
g) character core/rules/character.md exists, <= 2500 bytes, the constitution references it, no forbidden word, passes wholly in the hook output (additionalContext).
The person/brand-name scan lives separately in tools/privacy_check.sh.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GORELI = os.path.join("plugins", "zenit")
BUTCE = 4500
DERS_BUTCE = 6000
KARAKTER_BUTCE = 2500
BASLIK = re.compile(r"^## ([1-7])\. ", re.M)
# words are written piece by piece so this file itself does not trip the anonymity scan
YASAK_SOZCUK = ("foun" + "der", "scratch" + "pad")
YASAK = re.compile("|".join(YASAK_SOZCUK) + "|/Us" + "ers/|/home/[a-z]" + r"|[A-Za-z]:\\\\|C:\\", re.I)


def oku(y):
    with open(y, encoding="utf-8") as f:
        return f.read()


def kanca_cikti(kok):
    e = os.path.join(kok, GORELI)
    proje = tempfile.mkdtemp(prefix="anayasa_proje_")
    try:
        env = dict(os.environ, CLAUDE_PLUGIN_ROOT=e, CLAUDE_PROJECT_DIR=proje)
        r = subprocess.run([sys.executable, os.path.join(e, "hooks", "durum-yukle.py")], capture_output=True, env=env)
        if r.returncode != 0:
            return None, "kanca çıkış %d: %s" % (r.returncode, r.stderr.decode("utf-8", "replace")[:200])
        try:
            return json.loads(r.stdout.decode("utf-8"))["hookSpecificOutput"]["additionalContext"], ""
        except (ValueError, KeyError, TypeError) as ex:
            return None, "kanca çıktısı geçerli JSON/hookSpecificOutput değil: %s" % ex
    finally:
        shutil.rmtree(proje, ignore_errors=True)


def denetle(kok):
    hata = []
    y = os.path.join(kok, GORELI, "core", "rules", "constitution.md")
    if not os.path.isfile(y):
        return ["anayasa dosyası yok: core/rules/constitution.md"]
    t = oku(y)
    b = len(t.encode("utf-8"))
    if b > BUTCE:
        hata.append("anayasa %d bayt (sınır %d): metni kısalt, ayrıntıyı kural dosyasına taşı" % (b, BUTCE))
    bulunan = [int(x) for x in BASLIK.findall(t)]
    if bulunan != [1, 2, 3, 4, 5, 6, 7]:
        hata.append("yedi başlık (## 1. … ## 7.) sırayla yok; bulunan: %s" % bulunan)
    for m in YASAK.finditer(t):
        hata.append("yasak ifade: %r" % m.group(0))
    d = os.path.join(kok, GORELI, "core", "knowledge")
    yd = os.path.join(d, "mekanik-dersler.md")
    if not os.path.isfile(yd):
        hata.append("dersler paketi yok: core/knowledge/mekanik-dersler.md")
    else:
        td = oku(yd)
        if len(td.encode("utf-8")) > DERS_BUTCE:
            hata.append("mekanik-dersler.md %d bayt (sınır %d)" % (len(td.encode("utf-8")), DERS_BUTCE))
        if YASAK.search(td):
            hata.append("mekanik-dersler.md: yasak ifade")
        if "mekanik-dersler.md" not in oku(os.path.join(d, "README.md")):
            hata.append("mekanik-dersler.md knowledge/README.md içinde listeli değil")
        if "mekanik-dersler.md" not in t:
            hata.append("anayasa mekanik-dersler.md'ye atıf yapmıyor")
    ky = os.path.join(kok, GORELI, "core", "rules", "character.md")
    kt = None
    if not os.path.isfile(ky):
        hata.append("karakter dosyası yok: core/rules/character.md")
    else:
        kt = oku(ky)
        kb = len(kt.encode("utf-8"))
        if kb > KARAKTER_BUTCE:
            hata.append("character.md %d bayt (sınır %d)" % (kb, KARAKTER_BUTCE))
        if YASAK.search(kt):
            hata.append("character.md: yasak ifade")
        if "character.md" not in t:
            hata.append("anayasa character.md'ye atıf yapmıyor")
    c, neden = kanca_cikti(kok)
    if c is None:
        hata.append(neden)
    else:
        if t.rstrip() not in c:
            hata.append("anayasa metni kanca çıktısında (additionalContext) tam olarak geçmiyor")
        if kt is not None and kt.rstrip() not in c:
            hata.append("karakter metni kanca çıktısında (additionalContext) tam olarak geçmiyor")
    return hata


def kendini_sina():
    gecici = tempfile.mkdtemp(prefix="anayasa_sina_")
    sonuc = []
    try:
        for g in (os.path.join(GORELI, "core", "rules"), os.path.join(GORELI, "core", "knowledge"), os.path.join(GORELI, "hooks"), os.path.join(GORELI, ".claude-plugin")):
            shutil.copytree(os.path.join(KOK, g), os.path.join(gecici, g))
        y = os.path.join(gecici, GORELI, "core", "rules", "constitution.md")
        asil = oku(y)
        sonuc.append(("temiz kopya → 0 hata", not denetle(gecici)))

        def kir(ad, yeni, ara):
            with open(y, "w", encoding="utf-8", newline="\n") as f:
                f.write(yeni)
            h = denetle(gecici)
            sonuc.append((ad, any(ara in x for x in h)))
            with open(y, "w", encoding="utf-8", newline="\n") as f:
                f.write(asil)

        kir("bütçe aşılınca kırmızı", asil + "\n" + "x" * (BUTCE + 10), "bayt (sınır")
        kir("başlık silinince kırmızı", asil.replace("## 5. ", "## "), "yedi başlık")
        kir("yasak sözcük girince kırmızı", asil + "\n" + YASAK_SOZCUK[0] + " kararı\n", "yasak ifade")
        kir("ikinci yasak sözcük girince kırmızı", asil + "\n" + YASAK_SOZCUK[1] + "\n", "yasak ifade")
        dy = os.path.join(gecici, GORELI, "core", "knowledge", "mekanik-dersler.md")
        dasil = oku(dy)
        with open(dy, "w", encoding="utf-8", newline="\n") as f:
            f.write(dasil + "x" * DERS_BUTCE)
        sonuc.append(("dersler bütçesi aşılınca kırmızı", any("mekanik-dersler.md" in x and "bayt" in x for x in denetle(gecici))))
        with open(dy, "w", encoding="utf-8", newline="\n") as f:
            f.write(dasil)
        kr = os.path.join(gecici, GORELI, "core", "knowledge", "README.md")
        kasil = oku(kr)
        with open(kr, "w", encoding="utf-8", newline="\n") as f:
            f.write(kasil.replace("mekanik-dersler.md", "baska.md"))
        sonuc.append(("dersler README'de listelenmezse kırmızı", any("listeli değil" in x for x in denetle(gecici))))
        with open(kr, "w", encoding="utf-8", newline="\n") as f:
            f.write(kasil)
        os.remove(dy)
        sonuc.append(("dersler dosyası silinince kırmızı", any("dersler paketi yok" in x for x in denetle(gecici))))
        with open(dy, "w", encoding="utf-8", newline="\n") as f:
            f.write(dasil)
        ky = os.path.join(gecici, GORELI, "core", "rules", "character.md")
        kasil2 = oku(ky)
        with open(ky, "w", encoding="utf-8", newline="\n") as f:
            f.write(kasil2 + "x" * KARAKTER_BUTCE)
        sonuc.append(("karakter bütçesi aşılınca kırmızı", any("character.md" in x and "bayt" in x for x in denetle(gecici))))
        with open(ky, "w", encoding="utf-8", newline="\n") as f:
            f.write(kasil2 + "\n" + YASAK_SOZCUK[0] + "\n")
        sonuc.append(("karakterde yasak sözcük girince kırmızı", any("character.md: yasak" in x for x in denetle(gecici))))
        os.remove(ky)
        sonuc.append(("karakter dosyası silinince kırmızı", any("karakter dosyası yok" in x for x in denetle(gecici))))
        with open(ky, "w", encoding="utf-8", newline="\n") as f:
            f.write(kasil2)
        os.remove(y)
        sonuc.append(("dosya silinince kırmızı", any("yok" in x for x in denetle(gecici))))
        with open(y, "w", encoding="utf-8", newline="\n") as f:
            f.write(asil)
        k = os.path.join(gecici, GORELI, "hooks", "durum-yukle.py")
        kan = oku(k)
        with open(k, "w", encoding="utf-8", newline="\n") as f:
            f.write(kan.replace('s.append(anayasa.rstrip())', 's.append("")'))
        sonuc.append(("kanca anayasayı basmazsa kırmızı", any("kanca çıktısında" in x for x in denetle(gecici))))
        with open(k, "w", encoding="utf-8", newline="\n") as f:
            f.write(kan.replace('s.append(karakter.rstrip())', 's.append("")'))
        sonuc.append(("kanca karakteri basmazsa kırmızı", any("karakter metni kanca" in x for x in denetle(gecici))))
        with open(k, "w", encoding="utf-8", newline="\n") as f:
            f.write("import sys\nprint('düz metin')\n")
        sonuc.append(("kanca JSON basmazsa kırmızı", any("JSON" in x for x in denetle(gecici))))
    finally:
        shutil.rmtree(gecici, ignore_errors=True)
    kotu = 0
    for ad, ok in sonuc:
        print(("GEÇTİ " if ok else "KALDI ") + ad)
        kotu += 0 if ok else 1
    print("kendini sınama: %d test, %d kaldı" % (len(sonuc), kotu))
    return 1 if kotu else 0


def main():
    if "--kendini-sina" in sys.argv:
        return kendini_sina()
    hata = denetle(KOK)
    for x in hata:
        print("HATA  " + x)
    print("anayasa kapısı: %d hata → %s" % (len(hata), "KALDI" if hata else "GEÇTİ"))
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
