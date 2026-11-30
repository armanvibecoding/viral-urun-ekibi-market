#!/usr/bin/env python3
"""Bire bir korunma kapısı (v1 Faz 2: 17 ajan -> 3 ajan + mod dosyaları). Geliştirici betiği; eklentiye yüklenmez.

  python3 tools/modes_check.py                 -> eski 17 ajanın her gövde satırı yeni mod dosyalarında var mı
  python3 tools/modes_check.py --fark          -> ek olarak "değişen/bölünen satır" listesini basar (rapor için)
  python3 tools/modes_check.py --kendini-sina  -> kapıyı geçici kopyada kırar; kırılmayan kapı yeşil sayılmaz
  python3 tools/modes_check.py --rev <git-rev> -> karşılaştırma tabanı (varsayılan: v1 Faz 2 öncesi son commit)

Kural (1): eski ajan gövdesi (frontmatter hariç) boş olmayan her satırı, o ajanın yeni mod dosyalarında bulunmalı.
Kural (2): önceden var olan 17 mod dosyasının (7 ince yönlendirici ajanın asıl içeriği) her satırı yeni yoldaki dosyada bulunmalı.
Karşılaştırma kelime düzeyindedir (büyük/küçük harf ve noktalama yok sayılır) ve yalnız ad/yol değişimini yok sayar:
eski ajan adları, eski ve yeni mod adları, `zenit:<ajan>` ve mod dosyası yolları tek bir işaretle (@) maskelenir.
Beceri birleşimi (Faz 2b) yol önekleri de maskelenir: `skills/<cut|studio|radar|spy>/…` ve `hunter/sources/<radar|spy>/…` aynı sayılır.
Yönlendirici satırlar (başlık, "Kullanıcıya ... diye anılırsın", ortak sözleşme/yol atfı, `mod:` tablosu) ayrı sınıfta sayılır.
Çıkış: 0 hiç satır kaybolmadı · 1 kayıp var.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUG = os.path.join("plugins", "zenit")


ESKI_AD = "viral-urun-" + "ekibi"   # pre-rename plugin name: old git revisions still live under this path


def git_show(kok, rev, goreli):
    """git show of a plugin-relative path; tries the current dir, then the pre-rename one (text mapped to the new name)."""
    for dizin, eski in (("plugins/zenit", False), ("plugins/" + ESKI_AD, True)):
        r = subprocess.run(["git", "-C", kok, "show", "%s:%s/%s" % (rev, dizin, goreli)],
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode == 0:
            return r.stdout.replace(ESKI_AD, "zenit") if eski else r.stdout
    raise RuntimeError("git show %s:%s/%s başarısız: %s" % (rev, "plugins/zenit", goreli, r.stderr.strip()[:120]))
REV = "23f7644"

# eski ajan -> yeni mod dosyaları (core/modes/ altında, uzantısız)
ESLEME = {
    "scout": ["maker/scout"], "story": ["maker/story"], "decoder": ["maker/decoder"], "mixer": ["maker/mixer"],
    "atlas": ["maker/atlas-strategy", "maker/atlas-identity", "maker/atlas-style"],
    "muse": ["maker/muse-reference", "maker/muse-logo"],
    "copy": ["maker/copy-image", "maker/copy-site"],
    "forge": ["maker/forge-prompt", "maker/forge-produce"],
    "architect": ["maker/architect-sections", "maker/architect-typography"],
    "skeptic": ["auditor/skeptic"], "fixer": ["auditor/fixer"], "director": ["auditor/director"],
    "sentinel": ["auditor/sentinel-lock", "auditor/sentinel-spelling", "auditor/sentinel-series"],
    "probe": ["auditor/probe-speed", "auditor/probe-access", "auditor/probe-search"],
    "shopper": ["auditor/shopper-conversion", "auditor/shopper-voice"],
    "jury": ["jury/video"], "panel": ["jury/image"],
}
ESKI_MOD = ["strateji", "kimlik", "stil", "referans", "logo", "istem", "uretim", "kilit", "yazim", "seri", "hiz", "erisim",
            "arama", "donusum", "ses", "bolum", "tipografi", "gorsel", "site"]
AD = set(ESLEME) | set(ESKI_MOD) | {"maker", "auditor"} | {m.split("/")[1] for v in ESLEME.values() for m in v}


# Taşınan (önceden var olan) 17 mod dosyası: eski yol -> yeni yol. İnce yönlendirici olan 7 eski ajanın asıl içeriği bunlardadır;
# her satırı yeni dosyada (ad/yol maskesiyle) bulunmalı.
TASINAN = {
    "atlas/strateji": "maker/atlas-strategy", "atlas/kimlik": "maker/atlas-identity", "atlas/stil": "maker/atlas-style",
    "muse/referans": "maker/muse-reference", "muse/logo": "maker/muse-logo", "forge/istem": "maker/forge-prompt",
    "forge/uretim": "maker/forge-produce", "architect/bolum": "maker/architect-sections",
    "architect/tipografi": "maker/architect-typography", "sentinel/kilit": "auditor/sentinel-lock",
    "sentinel/yazim": "auditor/sentinel-spelling", "sentinel/seri": "auditor/sentinel-series",
    "probe/hiz": "auditor/probe-speed", "probe/erisim": "auditor/probe-access", "probe/arama": "auditor/probe-search",
    "shopper/donusum": "auditor/shopper-conversion", "shopper/ses": "auditor/shopper-voice",
}

YONLENDIRICI = [
    re.compile(r"^<!--\s*kol:"),
    re.compile(r"^# \w+( · .*)?$"),
    re.compile(r"anılırsın"),
    re.compile(r"^Ortak sözleşme ve rapor şablonu"),
    re.compile(r"^Yollar, çıktı yerleri ve eksik dosya kuralı"),
    re.compile(r"^Brief'te `mod:` satırı vardır"),
    re.compile(r"^\| (Mod \| Dosya|---)"),
    re.compile(r"^\|[-| ]+\|$"),
    re.compile(r"^\| \w+ \| `[^`]*core/modes/"),
]
YON_CUMLE = re.compile(r"^Brief'te(ki)? `mod:` satırı")
KELIME = re.compile(r"\w+(?:-\w+)*", re.U)


def oku(yol):
    with open(yol, encoding="utf-8") as f:
        return f.read()


def eski_govde(ajan, rev, kok):
    t = git_show(kok, rev, "agents/%s.md" % ajan)
    return t.split("\n---\n", 1)[1] if t.startswith("---") else t


def norm(s):
    """Kelime düzeyi karşılaştırma anahtarı: küçük harf, noktalama yok, ad/yol işaretleri maskeli."""
    s = s.replace("${CLAUDE_PLUGIN_ROOT}/", "")
    # Faz 2b: beceri birleşimi (cut -> studio, radar/spy -> hunter/sources/*) yalnız yol önekini değiştirir; kural sözcükleri aynı kalır
    s = re.sub(r"(?:skills/)?(?:hunter/sources/)?(?:radar|spy|cut|studio)/(?=(?:scripts|references|hf-templates)/)", "", s)
    # v1 tema entegrasyonu: harita dosyası yer değiştirdi (yalnız dosya yolu/adı değişti; satırın kuralı aynı kalır)
    s = s.replace("skills/builder/metinler/references/tema-haritasi-t4.md", "skills/builder/shopify-kurulum/references/tema-notlari.md")
    s = re.sub(r"(`[\w-]+`)'\w+", r"\1", s)   # `ad`'e / `ad`'a gibi Türkçe ek: ad değişince ek de değişir
    s = re.sub(r"zenit:\w+", "@", s)
    s = re.sub(r"core/modes/[\w/.*-]+", "@", s)
    s = s.replace("agents/*.md", "@")
    s = s.replace("İ", "i").replace("I", "ı").lower()
    out = []
    for w in KELIME.findall(s):
        out.append("@" if w in AD else w)
    # art arda gelen maskeler (örn. "Maker · scout" <-> "Scout") tek işarete iner
    k = []
    for w in out:
        if w == "@" and k and k[-1] == "@":
            continue
        k.append(w)
    # "<ajan> mod <mod>" yazımı ile yalnız "<ajan>" (eski yazım) aynı sayılır: ad değişimi, anlam değişimi değil
    metin = " ".join(k)
    return re.sub(r"@( mod @)+", "@", metin)


def cumleler(satir):
    return [c.strip() for c in re.split(r"(?<=\.)\s+", satir) if c.strip()]


def denetle(kok, rev=REV, git_kok=None):
    sonuc = []      # (ajan, toplam, birebir, degisen, yonlendirici, kayip, degisen_listesi, kayip_listesi)
    mod_dizin = os.path.join(kok, PLUG, "core", "modes")
    for ajan, dosyalar in sorted(ESLEME.items()):
        yeni_satir = []
        for d in dosyalar:
            y = os.path.join(mod_dizin, d + ".md")
            if not os.path.isfile(y):
                yeni_satir.append(None)
                continue
            yeni_satir += oku(y).splitlines()
        eksik_dosya = [d for d, s in zip(dosyalar, [1] * len(dosyalar)) if not os.path.isfile(os.path.join(mod_dizin, d + ".md"))]
        yeni_ham = {s.strip() for s in yeni_satir if s}
        yeni_norm = {norm(s) for s in yeni_satir if s}
        yeni_metin = " | ".join(sorted(yeni_norm))
        govde = [s.rstrip() for s in eski_govde(ajan, rev, git_kok or kok).splitlines() if s.strip()]
        birebir = degisen = yon = 0
        kayip, fark = [], []
        for s in govde:
            st = s.strip()
            if st in yeni_ham:
                birebir += 1
            elif norm(st) in yeni_norm:
                degisen += 1
                fark.append((st, "ad/yol maskesiyle eşleşti"))
            elif any(p.search(st) for p in YONLENDIRICI):
                yon += 1
            else:
                parcalar = cumleler(st)
                tamam = len(parcalar) > 1
                for c in parcalar:
                    if YON_CUMLE.search(c) or (norm(c) and norm(c) in yeni_metin):
                        continue
                    tamam = False
                if tamam:
                    degisen += 1
                    fark.append((st, "cümle düzeyinde eşleşti (satır bölünmüş)"))
                else:
                    kayip.append(st)
        for d in eksik_dosya:
            kayip.append("[mod dosyası yok: core/modes/%s.md]" % d)
        sonuc.append((ajan, len(govde), birebir, degisen, yon, len(kayip), fark, kayip))
    return sonuc


def eski_mod_govde(eski, rev, kok):
    return git_show(kok, rev, "core/modes/%s.md" % eski)


def denetle_tasinan(kok, rev=REV, git_kok=None):
    """(eski yol, toplam, eşleşen, kayıp listesi) — 7 ince yönlendirici ajanın asıl içeriği olan mod dosyaları."""
    sonuc = []
    for eski, yeni in sorted(TASINAN.items()):
        y = os.path.join(kok, PLUG, "core", "modes", yeni + ".md")
        yeni_satir = oku(y).splitlines() if os.path.isfile(y) else []
        ham = {s.strip() for s in yeni_satir}
        nrm = {norm(s) for s in yeni_satir}
        govde = [s.strip() for s in eski_mod_govde(eski, rev, git_kok or kok).splitlines() if s.strip()]
        kayip = [s for s in govde if s not in ham and norm(s) not in nrm and not s.startswith("# ")]
        if not os.path.isfile(y):
            kayip.append("[mod dosyası yok: core/modes/%s.md]" % yeni)
        sonuc.append((eski, len(govde), len(govde) - len(kayip), kayip))
    return sonuc


def yazdir(sonuc, fark=False):
    print("%-10s %6s %8s %8s %12s %6s" % ("eski ajan", "satır", "birebir", "değişen", "yönlendirici", "kayıp"))
    top = [0, 0, 0, 0, 0]
    for ajan, n, b, d, y, k, fl, kl in sonuc:
        print("%-10s %6d %8d %8d %12d %6d  -> %d/%d eşleşti" % (ajan, n, b, d, y, k, b + d, n - y))
        for i, v in enumerate((n, b, d, y, k)):
            top[i] += v
        for s in kl:
            print("   KAYIP: " + s[:200])
        if fark:
            for s, neden in fl:
                print("   DEĞİŞEN (%s): %s" % (neden, s[:200]))
    print("%-10s %6d %8d %8d %12d %6d" % ("TOPLAM", *top))
    return top[4]


def yazdir_tasinan(sonuc):
    print("\ntaşınan mod dosyaları (eski yol -> eşleşen/toplam satır):")
    kayip = 0
    for eski, n, e, kl in sonuc:
        print("  %-22s %3d/%-3d" % (eski, e, n))
        for s in kl:
            print("     KAYIP: " + s[:200])
        kayip += len(kl)
    return kayip


def kendini_sina():
    gecici = tempfile.mkdtemp(prefix="modes_test_")
    try:
        os.makedirs(os.path.join(gecici, PLUG, "core"))
        shutil.copytree(os.path.join(KOK, PLUG, "core", "modes"), os.path.join(gecici, PLUG, "core", "modes"))
        # eski gövdeler gerçek depodan (git), yeni mod dosyaları kopyadan okunur
        def koş(k):
            return sum(x[5] for x in denetle(k, REV, KOK)) + sum(len(x[3]) for x in denetle_tasinan(k, REV, KOK))
        sonuc = [("temiz kopya -> 0 kayıp", koş(gecici) == 0)]
        yol = os.path.join(gecici, PLUG, "core", "modes", "maker", "scout.md")
        asil = oku(yol)
        satirlar = asil.splitlines()
        i = next(n for n, s in enumerate(satirlar) if s.startswith("- ") and len(s) > 40)
        for ad, yeni in (("bir kural satırı silindi -> kayıp", satirlar[:i] + satirlar[i + 1:]),
                         ("bir satırda kelime değişti -> kayıp", satirlar[:i] + [satirlar[i].replace(" ", " DEĞİŞTİ ", 1)] + satirlar[i + 1:])):
            with open(yol, "w", encoding="utf-8") as f:
                f.write("\n".join(yeni) + "\n")
            sonuc.append((ad, koş(gecici) > 0))
        with open(yol, "w", encoding="utf-8") as f:
            f.write(asil)
        ty = os.path.join(gecici, PLUG, "core", "modes", "maker", "atlas-style.md")
        tasil = oku(ty)
        tl = tasil.splitlines()
        j = next(n for n, s in enumerate(tl) if len(s) > 40 and not s.startswith("#"))
        with open(ty, "w", encoding="utf-8") as f:
            f.write("\n".join(tl[:j] + tl[j + 1:]) + "\n")
        sonuc.append(("taşınan mod dosyasında satır silindi -> kayıp", koş(gecici) > 0))
        with open(ty, "w", encoding="utf-8") as f:
            f.write(tasil)
        jy = os.path.join(gecici, PLUG, "core", "modes", "jury", "video.md")
        os.rename(jy, jy + ".gizli")
        sonuc.append(("mod dosyası silindi -> kayıp", koş(gecici) > 0))
        os.rename(jy + ".gizli", jy)
        sonuc.append(("geri alınca yine temiz", koş(gecici) == 0))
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
    kayip = yazdir(sonuc, "--fark" in sys.argv)
    try:
        kayip += yazdir_tasinan(denetle_tasinan(KOK, rev))
    except RuntimeError as e:
        print("ÖLÇÜLEMEDİ: %s" % e)
        return 1
    print("modes_check: %d eski ajan · %d kayıp satır -> %s" % (len(sonuc), kayip, "KALDI" if kayip else "GEÇTİ"))
    return 1 if kayip else 0


if __name__ == "__main__":
    sys.exit(main())
