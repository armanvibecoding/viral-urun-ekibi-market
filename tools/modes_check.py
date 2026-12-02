#!/usr/bin/env python3
"""One-to-one preservation gate (17 agents -> 3 agents + mode files). Dev script; not shipped in the plugin.

  python3 tools/modes_check.py                 -> is every body line of the 17 old agents present in the new mode files
  python3 tools/modes_check.py --fark          -> also prints the "changed/split line" list (for reports)
  python3 tools/modes_check.py --kendini-sina  -> breaks the gate on a temp copy; a gate that does not break is not counted green
  python3 tools/modes_check.py --rev <git-rev> -> comparison base (default: last commit before the merge)

Rule 1: every non-empty line of the old agent body (without frontmatter) must exist in that agent's new mode files.
Rule 2: every line of the 17 pre-existing mode files (the real content of 7 thin router agents) must exist in the file at the new path.
Comparison is word-level (case and punctuation ignored) and ignores only name/path changes: old agent names, old and new mode names,
`zenit:<agent>` and mode file paths are masked with one marker (@).
Skill-merge path prefixes are masked too: `skills/<cut|studio|radar|spy>/…` and `hunter/sources/<radar|spy>/…` count as equal.
Router lines (heading, "you are called ...", shared contract/path references, `mod:` table) are counted in a separate class.
Exit: 0 no line lost, 1 loss found.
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

# old agent -> new mode files (under core/modes/, no extension)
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


# The 17 pre-existing mode files that moved: old path -> new path. They hold the real content of the 7 thin router agents;
# every line must exist in the new file (with the name/path mask).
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
    """Word-level comparison key: lowercase, no punctuation, name/path markers masked."""
    s = s.replace("${CLAUDE_PLUGIN_ROOT}/", "")
    # skill merge (cut -> studio, radar/spy -> hunter/sources/*) changes only the path prefix; rule words stay the same
    s = re.sub(r"(?:skills/)?(?:hunter/sources/)?(?:radar|spy|cut|studio)/(?=(?:scripts|references|hf-templates)/)", "", s)
    # the theme map file moved (only its path/name changed; the line's rule is the same)
    s = s.replace("skills/builder/metinler/references/tema-haritasi-t4.md", "skills/builder/shopify-kurulum/references/tema-notlari.md")
    s = re.sub(r"(`[\w-]+`)'\w+", r"\1", s)  # Turkish suffix after `name` (e.g. `ad`'e): the suffix changes when the name changes
    s = re.sub(r"zenit:\w+", "@", s)
    s = re.sub(r"core/modes/[\w/.*-]+", "@", s)
    s = s.replace("agents/*.md", "@")
    s = s.replace("İ", "i").replace("I", "ı").lower()
    out = []
    for w in KELIME.findall(s):
        out.append("@" if w in AD else w)
    # consecutive masks (e.g. "Maker · scout" <-> "Scout") collapse to one marker
    k = []
    for w in out:
        if w == "@" and k and k[-1] == "@":
            continue
        k.append(w)
    # "<agent> mod <mode>" and plain "<agent>" (old wording) count as equal: a name change, not a meaning change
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
    """(old path, total, matched, lost list): mode files that hold the real content of the 7 thin router agents."""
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
        # old bodies come from the real repo (git), new mode files from the copy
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
