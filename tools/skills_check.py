#!/usr/bin/env python3
"""Beceri birleşimi korunma kapısı (v1 Faz 2b: cut -> studio, radar + spy -> hunter) ve tema haritası kural-kayıp kapısı
(v1 tema entegrasyonu: tema-haritasi-t4.md -> tema-notlari.md). Geliştirici betiği; eklentiye yüklenmez.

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
Tema haritası kapısı (harita_denetle): eski `tema-haritasi-t4.md` (HARITA_REV'deki hâli) temadan ÜRETİLEN bilgi (A sınıfı: bölüm listesi, tip, blok
sayısı, şablon sırası; satır numarasıyla HARITA_A) ve insan bilgisi (B sınıfı: niş mantığı, boşken davranışı, uyarılar, kurallar) satırlarından oluşur.
A sınıfı yerine `core/tools/theme_manifest.py` çıktısı okunur. B sınıfı hiçbir satırı kaybolmamalı: eski satırın `...` içindeki tanımlayıcılar
(yuva yolu, bölüm kimliği, tip) maskelenir; kalan düz metin parçalarının (en az 2 kelime) HER BİRİ yeni dosyalarda (HARITA_YENI) bulunmalı.
HARITA_DEGISEN: bilinçli kural değişikliği (yeni bölüm yasağı -> yalnız kütüphane tipleri); yerine geçen kuralın varlığı HARITA_ZORUNLU ile denetlenir.
Çıkış: 0 hiç satır kaybolmadı · 1 kayıp var.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUG = "plugins/zenit"


ESKI_AD = "viral-urun-" + "ekibi"   # pre-rename plugin name: old git revisions still live under this path


def git_show(kok, rev, goreli):
    """git show of a plugin-relative path; tries the current dir, then the pre-rename one (text mapped to the new name)."""
    for dizin, eski in (("plugins/zenit", False), ("plugins/" + ESKI_AD, True)):
        r = subprocess.run(["git", "-C", kok, "show", "%s:%s/%s" % (rev, dizin, goreli)],
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode == 0:
            return r.stdout.replace(ESKI_AD, "zenit") if eski else r.stdout
    raise RuntimeError("git show %s:%s/%s başarısız: %s" % (rev, "plugins/zenit", goreli, r.stderr.strip()[:120]))
REV = "b0af389"

# eski beceri -> (yeni beceri, yeni yerdeki dosyalar [eklenti köküne göreli])
ESLEME = {
    "cut": ("studio", ["skills/studio/SKILL.md", "skills/studio/references/kurgu-akisi.md"]),
    "radar": ("hunter", ["skills/hunter/SKILL.md", "skills/hunter/sources/radar/KAYNAK.md"]),
    "spy": ("hunter", ["skills/hunter/SKILL.md", "skills/hunter/sources/spy/KAYNAK.md"]),
}
HARITA_REV = "3a5ddfd"
HARITA_ESKI = ["skills/builder/shopify-kurulum/references/tema-haritasi-t4.md", "skills/builder/metinler/references/tema-haritasi-t4.md"]
HARITA_YENI = ["skills/builder/shopify-kurulum/references/tema-notlari.md",
               "skills/builder/shopify-kurulum/references/t4-5-yazma-tarifi.md",
               "skills/builder/shopify-kurulum/ASAMA.md", "skills/builder/metinler/ASAMA.md",
               "core/modes/maker/architect-sections.md"]
# A sınıfı (temadan üretilir; satır numaraları HARITA_REV'deki dosyaya göre, 1 tabanlı):
#   1-13 başlık, kaynak notu, içindekiler · 23, 25-26, 39 bölüm listesi başlığı ve blok sayısı açıklaması · 40-44 niş başına bölüm listesi
#   47-48 ana sayfa sırası + tablo başlığı · 74 ürün sayfası tablo başlığı
HARITA_A = set(range(1, 14)) | {23, 25, 26, 39, 40, 41, 42, 43, 44, 47, 48, 74}
# Bilinçli kural değişikliği: 18 (yazma kuralı: yeni bölüm yasağı), 24 ("üretmek" tanımı), 45 (harita yerine manifest karşılaştırması)
HARITA_DEGISEN = {18, 24, 45}
# Yerine geçen kuralın yeni yerde bulunması şart (dosya, kelime dizisi)
HARITA_ZORUNLU = [
    ("skills/builder/shopify-kurulum/references/tema-notlari.md", "theme_manifest.py"),
    ("skills/builder/shopify-kurulum/references/tema-notlari.md", "kutuphane"),
    ("skills/builder/shopify-kurulum/references/tema-notlari.md", "ai-gorsel"),
    ("skills/builder/shopify-kurulum/references/tema-notlari.md", "etiketsiz yuva"),
    ("skills/builder/shopify-kurulum/ASAMA.md", "tema-notlari.md"),
    ("skills/builder/metinler/ASAMA.md", "tema-notlari.md"),
    ("core/modes/maker/architect-sections.md", "kutuphane"),
]
BACKTICK = re.compile(r"`[^`]*`")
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
    return git_show(kok, rev, "skills/%s/SKILL.md" % beceri)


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


def harita_parcalari(satir):
    """Satırdaki `...` tanımlayıcılarını ve tablo çizgilerini ayraç sayıp düz metin parçalarını (>=1 kelime) döner: ' k1 k2 ' biçiminde."""
    out = []
    for p in BACKTICK.sub("|", satir).split("|"):
        k = [x.lower().replace("i̇", "i") for x in KELIME.findall(p)]
        if k:
            out.append(" %s " % " ".join(k))
    return out


def harita_eski(kok, rev):
    metinler = []
    for y in HARITA_ESKI:
        metinler.append(git_show(kok, rev, y))
    if len(set(metinler)) != 1:
        raise RuntimeError("eski harita kopyaları (shopify-kurulum, metinler) %s sürümünde aynı değil" % rev)
    return metinler[0]


def harita_denetle(kok, rev, eski_kok=None):
    """Döner: (B sınıfı satır sayısı, bulunan, [kayıp parçalar [satır no, metin]], [eksik yerine-geçen kural])"""
    eski = harita_eski(eski_kok or kok, rev).splitlines()
    havuz = []
    for d in HARITA_YENI:
        y = os.path.join(kok, PLUG, d)
        if os.path.isfile(y):
            for s in govde_ve_aciklama(oku(y))[0].splitlines():
                havuz += harita_parcalari(s)
    n, bulunan, kayip = 0, 0, []
    for no, s in enumerate(eski, 1):
        if no in HARITA_A or no in HARITA_DEGISEN:
            continue
        parcalar = [p for p in harita_parcalari(s) if len(p.split()) >= 2]
        if not parcalar:
            continue
        n += 1
        eksik = [p for p in parcalar if not any(p in h for h in havuz)]
        if eksik:
            kayip += [(no, p.strip()) for p in eksik]
        else:
            bulunan += 1
    eksik_kural = []
    for d, kelime in HARITA_ZORUNLU:
        y = os.path.join(kok, PLUG, d)
        if not (os.path.isfile(y) and kelime in oku(y)):
            eksik_kural.append("%s içinde '%s' yok" % (d, kelime))
    return n, bulunan, kayip, eksik_kural


def harita_yazdir(sonuc):
    n, b, kayip, kural = sonuc
    print("  harita %3d/%-3d B satırı yeni yerde · %d yerine-geçen kural eksik" % (b, n, len(kural)))
    for no, p in kayip:
        print("     KAYIP (eski satır %d): %s" % (no, p[:200]))
    for k in kural:
        print("     EKSİK KURAL: " + k)
    return len(kayip) + len(kural)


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

        # --- tema haritası kapısı ---
        for d in HARITA_YENI:
            kaynak = os.path.join(KOK, PLUG, d)
            if os.path.isfile(kaynak):
                hedef = os.path.join(gecici, PLUG, d)
                os.makedirs(os.path.dirname(hedef), exist_ok=True)
                shutil.copy2(kaynak, hedef)

        def h_kayip():
            n, b, k, kural = harita_denetle(gecici, HARITA_REV, KOK)
            return len(k) + len(kural)
        notlar = "skills/builder/shopify-kurulum/references/tema-notlari.md"
        sonuc.append(("harita: temiz kopya -> 0 kayıp", h_kayip() == 0))

        def b_satiri_sil(t):
            # eski haritadan gelen bir B satırı (ürün sayfası alt bölümleri tablosundan) silinir
            satirlar = t.splitlines()
            i = next(n for n, s in enumerate(satirlar) if "Boşken: Kaynak yoksa kapat" in s)
            return "\n".join(satirlar[:i] + satirlar[i + 1:]) + "\n"
        y, asil = degistir(notlar, b_satiri_sil)
        sonuc.append(("harita: notlardan bir B satırı silindi -> kayıp", h_kayip() > 0))
        geri(y, asil)

        def b_kelime(t):
            # eski haritadan gelen B cümlesinin ortasına kelime eklenir (eski parça artık bitişik bulunmaz)
            hedef = "Boş hücre gizlenmez: gerçek bilgiyle yaz"
            return t.replace(hedef, hedef.replace("gerçek ", "gerçek DEĞİŞTİ "))
        y, asil = degistir(notlar, b_kelime)
        sonuc.append(("harita: bir B satırında kelime değişti -> kayıp", h_kayip() > 0))
        geri(y, asil)

        y, asil = degistir(notlar, lambda t: t.replace("kutuphane", "xxxx"))
        sonuc.append(("harita: yerine geçen kural (kütüphane) çıktı -> kayıp", h_kayip() > 0))
        geri(y, asil)
        y = os.path.join(gecici, PLUG, notlar)
        os.rename(y, y + ".gizli")
        sonuc.append(("harita: notlar dosyası silindi -> kayıp", h_kayip() > 0))
        os.rename(y + ".gizli", y)
        sonuc.append(("harita: geri alınca yine temiz", h_kayip() == 0))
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
    try:
        kayip += harita_yazdir(harita_denetle(KOK, HARITA_REV))
    except RuntimeError as e:
        print("ÖLÇÜLEMEDİ: %s" % e)
        return 1
    if "--fark" in sys.argv:
        for eski, satirlar in fark_listesi(KOK, rev).items():
            print("  %s: %d satır ad/yol maskesiyle eşleşti (birebir değil):" % (eski, len(satirlar)))
            for s in satirlar:
                print("     ~ " + s[:170])
    print("skills_check: %d eski beceri · %d kayıp -> %s" % (len(sonuc), kayip, "KALDI" if kayip else "GEÇTİ"))
    return 1 if kayip else 0


if __name__ == "__main__":
    sys.exit(main())
