#!/usr/bin/env python3
"""Beceri birleşimi korunma kapısı (v1 Faz 2b: cut -> studio, radar + spy -> hunter). Geliştirici betiği; eklentiye yüklenmez.

  python3 tools/skills_check.py                 -> eski cut/radar/spy SKILL.md gövdelerinin her anlamlı satırı yeni yerde var mı
  python3 tools/skills_check.py --fark          -> her beceri için sayıları ve yeni yer dosyalarını da basar (rapor için)
  python3 tools/skills_check.py --kendini-sina  -> kapıyı geçici kopyada kırar; kırılmayan kapı yeşil sayılmaz
  python3 tools/skills_check.py --rev <git-rev> -> karşılaştırma tabanı (varsayılan: Faz 2b öncesi son commit)

Kural (1): eski beceri gövdesi (frontmatter hariç) boş olmayan her satırı, yeni yerdeki dosyalarda bulunmalı.
Kural (2): eski description içindeki tırnaklı çağrı ifadeleri ("Klipleri kurgula" gibi) yeni becerinin description'ında bulunmalı
           (kullanıcı eski cümleyle seslenince doğru beceri seçilsin).
Karşılaştırma kelime düzeyindedir (büyük/küçük harf ve noktalama yok sayılır) ve yalnız ad/yol değişimini yok sayar:
yollar son bileşenine indirilir (dizin kısmı atılır), beceri adları (cut, radar, spy, studio, hunter) tek bir işaretle (@) maskelenir.
Yol doğruluğunu link_check.py ölçer; bu kapı kuralın/adımın kaybolmamasını ölçer.
Çıkış: 0 hiç satır kaybolmadı · 1 kayıp var.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUG = "plugins/viral-urun-ekibi"
REV = "b0af389"

# eski beceri -> (yeni beceri, yeni yerdeki dosyalar [eklenti köküne göreli])
ESLEME = {
    "cut": ("studio", ["skills/studio/SKILL.md", "skills/studio/references/kurgu-akisi.md"]),
    "radar": ("hunter", ["skills/hunter/SKILL.md", "skills/hunter/sources/radar/KAYNAK.md"]),
    "spy": ("hunter", ["skills/hunter/SKILL.md", "skills/hunter/sources/spy/KAYNAK.md"]),
}
AD_MASKE = re.compile(r"\b(cut|radar|spy|studio|hunter)\b", re.I)
YOL = re.compile(r"[^\s`\"'()\[\]|,;]*/[^\s`\"'()\[\]|,;]*")
KELIME = re.compile(r"\w+", re.U)


def oku(yol):
    with open(yol, encoding="utf-8") as f:
        return f.read()


def _yol_indir(m):
    parca = m.group(0).rstrip("/").split("/")[-1]
    return parca if "." in parca and not parca.startswith("${") else " "


def kelimeler(satir):
    s = YOL.sub(_yol_indir, satir)
    s = AD_MASKE.sub("@", s)
    return [k.lower().replace("i̇", "i") for k in KELIME.findall(s)]


def anahtar(satir):
    k = kelimeler(satir)
    return " ".join(k)


def govde_ve_aciklama(metin):
    m = re.match(r"---\n(.*?)\n---\n", metin, re.S)
    if not m:
        return metin, ""
    acik = ""
    for s in m.group(1).splitlines():
        if s.startswith("description:"):
            acik = s.split(":", 1)[1].strip()
    return metin[m.end():], acik


def eski_metin(beceri, rev, kok):
    r = subprocess.run(["git", "-C", kok, "show", "%s:%s/skills/%s/SKILL.md" % (rev, PLUG, beceri)],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError("git show başarısız (%s:%s/skills/%s/SKILL.md): %s" % (rev, PLUG, beceri, r.stderr.strip()[:120]))
    return r.stdout


def anlamli(satir):
    """Kapıya girecek satırın kelime anahtarı; kelimesi (en az 2) olmayan satır (çit, ayraç) sayılmaz."""
    k = anahtar(satir)
    return k if len(k.split()) >= 2 else None


def korpus(kok, dosyalar):
    satirlar = []
    for d in dosyalar:
        y = os.path.join(kok, PLUG, d)
        if not os.path.isfile(y):
            continue
        govde, _ = govde_ve_aciklama(oku(y))
        for s in govde.splitlines():
            k = anahtar(s)
            if k:
                satirlar.append(" %s " % k)
    return satirlar


def cagri_ifadeleri(aciklama):
    """description içindeki tırnaklı çağrı ifadeleri ("Klipleri kurgula" gibi); hem \\"…\\" (YAML tırnaklı) hem düz "…" yazımı."""
    a = aciklama.strip()
    if len(a) > 1 and a[0] == '"' and a[-1] == '"':
        a = a[1:-1]
    a = a.replace('\\"', '"')
    return [x for x in re.findall(r'"([^"]{3,80})"', a) if len(x.split()) >= 2]


def yeni_aciklama(kok, yeni):
    y = os.path.join(kok, PLUG, "skills", yeni, "SKILL.md")
    return govde_ve_aciklama(oku(y))[1] if os.path.isfile(y) else ""


def denetle(kok, rev, eski_kok=None):
    """Döner: [(eski beceri, anlamlı satır sayısı, bulunan, [kayıp satırlar], [kayıp çağrı ifadeleri])]"""
    eski_kok = eski_kok or kok
    sonuc = []
    for eski, (yeni, dosyalar) in ESLEME.items():
        metin = eski_metin(eski, rev, eski_kok)
        govde, aciklama = govde_ve_aciklama(metin)
        havuz = korpus(kok, dosyalar)
        n, bulunan, kayip = 0, 0, []
        for s in govde.splitlines():
            k = anlamli(s)
            if k is None:
                continue
            n += 1
            if any((" %s " % k) in h for h in havuz):
                bulunan += 1
            else:
                kayip.append(s.strip())
        yeni_ac = anahtar(yeni_aciklama(kok, yeni))
        kayip_ifade = []
        for ifade in cagri_ifadeleri(aciklama):
            ak = anahtar(ifade)
            if ak and (" %s " % ak) not in (" %s " % yeni_ac):
                kayip_ifade.append(ifade)
        sonuc.append((eski, n, bulunan, kayip, kayip_ifade, len(cagri_ifadeleri(aciklama))))
    return sonuc


def yazdir(sonuc):
    toplam = 0
    for eski, n, b, kayip, ifade, say in sonuc:
        print("  %-6s %3d/%-3d satır · %d/%d çağrı ifadesi bulundu" % (eski, b, n, say - len(ifade), say))
        for s in kayip:
            print("     KAYIP: " + s[:200])
        for s in ifade:
            print("     KAYIP İFADE (description): " + s)
        toplam += len(kayip) + len(ifade)
    return toplam


def fark_listesi(kok, rev):
    """Rapor için: eski satırlardan birebir (kelimesi kelimesine) bulunmayıp yalnız ad/yol maskesiyle eşleşenler."""
    sonuc = {}
    for eski, (yeni, dosyalar) in ESLEME.items():
        govde, _ = govde_ve_aciklama(eski_metin(eski, rev, kok))
        ham = set()
        for d in dosyalar:
            y = os.path.join(kok, PLUG, d)
            if os.path.isfile(y):
                ham |= {s.strip() for s in govde_ve_aciklama(oku(y))[0].splitlines()}
        sonuc[eski] = [s.strip() for s in govde.splitlines() if anlamli(s) and s.strip() not in ham]
    return sonuc


def kendini_sina():
    gecici = tempfile.mkdtemp(prefix="skills_test_")
    try:
        dosyalar = {d for _, (_, ds) in ESLEME.items() for d in ds}
        for yeni in {y for y, _ in ESLEME.values()}:
            dosyalar.add("skills/%s/SKILL.md" % yeni)
        for d in dosyalar:
            kaynak = os.path.join(KOK, PLUG, d)
            if os.path.isfile(kaynak):
                hedef = os.path.join(gecici, PLUG, d)
                os.makedirs(os.path.dirname(hedef), exist_ok=True)
                shutil.copy2(kaynak, hedef)

        def kayip():
            return sum(len(x[3]) + len(x[4]) for x in denetle(gecici, REV, KOK))

        sonuc = [("temiz kopya -> 0 kayıp", kayip() == 0)]

        def degistir(dosya, f):
            y = os.path.join(gecici, PLUG, dosya)
            asil = oku(y)
            with open(y, "w", encoding="utf-8") as g:
                g.write(f(asil))
            return y, asil

        def geri(y, asil):
            with open(y, "w", encoding="utf-8") as g:
                g.write(asil)

        for ad, dosya in (("cut: kurgu akışında satır silindi", "skills/studio/references/kurgu-akisi.md"),
                          ("radar: kaynak dosyasında satır silindi", "skills/hunter/sources/radar/KAYNAK.md"),
                          ("spy: kaynak dosyasında satır silindi", "skills/hunter/sources/spy/KAYNAK.md")):
            def sil(t):
                satirlar = t.splitlines()
                i = next(n for n, s in enumerate(satirlar) if s.startswith("- ") and len(s) > 50)
                return "\n".join(satirlar[:i] + satirlar[i + 1:]) + "\n"
            y, asil = degistir(dosya, sil)
            sonuc.append((ad + " -> kayıp", kayip() > 0))
            geri(y, asil)

        def kelime(t):
            satirlar = t.splitlines()
            i = next(n for n, s in enumerate(satirlar) if s.startswith("- ") and len(s) > 50)
            k = satirlar[i].index(" ", 25)   # satırın ortasında (başına eklenen sözcük kapıyı kırmaz: eski satır yine alt dizidir)
            satirlar[i] = satirlar[i][:k] + " DEĞİŞTİ" + satirlar[i][k:]
            return "\n".join(satirlar) + "\n"
        y, asil = degistir("skills/studio/references/kurgu-akisi.md", kelime)
        sonuc.append(("bir satırda kelime değişti -> kayıp", kayip() > 0))
        geri(y, asil)

        y, asil = degistir("skills/studio/SKILL.md", lambda t: t.replace("Klipleri kurgula", "Xyz"))
        sonuc.append(("description'dan eski çağrı ifadesi çıktı -> kayıp", kayip() > 0))
        geri(y, asil)

        y = os.path.join(gecici, PLUG, "skills/hunter/sources/spy/KAYNAK.md")
        os.rename(y, y + ".gizli")
        sonuc.append(("kaynak dosyası silindi -> kayıp", kayip() > 0))
        os.rename(y + ".gizli", y)
        sonuc.append(("geri alınca yine temiz", kayip() == 0))
    finally:
        shutil.rmtree(gecici, ignore_errors=True)
    for ad, ok in sonuc:
        print(("GEÇTİ " if ok else "KALDI ") + ad)
    kalan = sum(1 for _, ok in sonuc if not ok)
    print("TOPLAM: %d test, %d kaldı" % (len(sonuc), kalan))
    return 1 if kalan else 0


def main():
    rev = REV
    if "--rev" in sys.argv:
        rev = sys.argv[sys.argv.index("--rev") + 1]
    if "--kendini-sina" in sys.argv:
        return kendini_sina()
    try:
        sonuc = denetle(KOK, rev)
    except RuntimeError as e:
        print("ÖLÇÜLEMEDİ: %s" % e)
        return 1
    kayip = yazdir(sonuc)
    if "--fark" in sys.argv:
        for eski, satirlar in fark_listesi(KOK, rev).items():
            print("  %s: %d satır ad/yol maskesiyle eşleşti (birebir değil):" % (eski, len(satirlar)))
            for s in satirlar:
                print("     ~ " + s[:170])
    print("skills_check: %d eski beceri · %d kayıp -> %s" % (len(sonuc), kayip, "KALDI" if kayip else "GEÇTİ"))
    return 1 if kayip else 0


if __name__ == "__main__":
    sys.exit(main())
