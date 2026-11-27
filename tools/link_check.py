#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bağlantı kapısı: tüm .md dosyalarındaki ${CLAUDE_PLUGIN_ROOT}/... ve ${CLAUDE_SKILL_DIR}/... yollarının gerçekten var olduğunu denetler.

  python3 tools/link_check.py                 → denetler (çıkış 0 temiz · 1 kırık yol var)
  python3 tools/link_check.py --kendini-sina  → kapıyı geçici kopyada kırar; kırılmayan kapı yeşil sayılmaz

Çözüm kuralları
  ${CLAUDE_PLUGIN_ROOT}  = plugins/viral-urun-ekibi
  ${CLAUDE_SKILL_DIR}    = yolun geçtiği belgenin içinde bulunduğu beceri klasörü (skills/<ad>/). Beceri dışındaki belgelerde
                           (agents/, core/, tools/chatgpt/, docs/) çağıran beceri belli olmadığından yol herhangi bir becerinin
                           klasöründe varsa geçer.
Mağaza kolu (skills/builder) ek denetimi (eski üreticinin --check bağlantı/boyut kontrolünün karşılığı): SKILL.md yönlendiricisinde
anılan aşama yolları ve her ASAMA.md'nin andığı references/ ve scripts/ dosyaları var olmalı; router ve aşama dosyaları boyut sınırı
içinde kalmalı (SKILL.md ve ASAMA.md ≤ 5120 bayt, description ≤ 1024 karakter).

ATLAMA LİSTESİ (açık; yalnız bunlar denetlenmez)
  - içinde yer tutucu olan yollar: `<`, `>`, `*`, `…`, `...`, `{`, `}`, `$` (iç içe değişken), `NN`, `YYYY`, `XX` bölümü
  - "örnek" ve "çıktı" yolları: bölümü ornek/örnek/cikti/çıktı olan ya da bu sözcükle başlayan (ör. cikti-klasoru, ornek-plan)
  - örnek dosya adı: son bölümü yalnız `x` / `x.<uzantı>` olan yollar (yazım kuralı örnekleri: CONTRIBUTING.md, docs/SARTNAME.md)
  - kullanıcı proje klasörleri: is/…, .ekip/…, ~/…  (kurulu eklentide değil, kullanıcının çalışma klasöründe yaşar)
  - üçüncü taraf paket (plugins/viral-media: hyperframes*, media-use becerileri): içleri değiştirilmez, bu kapı onları denetlemez
  - kod bloğu içindeki satırlar da dahildir (komut satırı yolları en sık kırılan yerdir); yalnız yukarıdaki atlamalar uygulanır
"""
import os
import re
import shutil
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUG = os.path.join("plugins", "viral-urun-ekibi")
UCUNCU = ("hyperframes", "hyperframes-cli", "hyperframes-registry", "media-use")
ATLA_DIZIN = {".git", "dist", "node_modules", "__pycache__", ".pytest_cache", ".hyperframes"}
SLASHSIZ = re.compile(r"\$\{(?:CLAUDE_PLUGIN_ROOT|CLAUDE_SKILL_DIR)\}(?=[A-Za-z0-9_.~-])")
VAR = re.compile(r"\$\{(CLAUDE_PLUGIN_ROOT|CLAUDE_SKILL_DIR)\}((?:/[^\s`\"'<>()\[\]|;,]*)?)")
YER_TUTUCU = re.compile(r"[<>*…{}$]|\.\.\.|(^|/)(NN|XX|YYYY)([-_./]|$)")
ORNEK_CIKTI = re.compile(r"(^|/)(ornek|örnek|cikti|çıktı)([-_.][^/]*)?(/|$)", re.I)
KULLANICI = ("is/", ".ekip/", "~/")
ROUTER_MAX_BAYT = 5120
DESC_MAX = 1024
ASAMALAR = ["urun-analiz", "teklif", "marka", "metinler", "gorseller", "shopify-kurulum"]


def oku(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def md_dosyalari(kok):
    for dizin, altlar, dosyalar in os.walk(kok):
        altlar[:] = sorted(a for a in altlar if a not in ATLA_DIZIN)
        for f in sorted(dosyalar):
            if f.endswith(".md"):
                yield os.path.join(dizin, f)


def beceri_klasoru(kok, md):
    """md bir becerinin içindeyse beceri adı, değilse None."""
    rel = os.path.relpath(md, os.path.join(kok, PLUG, "skills")).replace(os.sep, "/")
    if rel.startswith(".."):
        return None
    return rel.split("/")[0]


def atla(yol):
    yol = yol.strip("/")
    if not yol:
        return True
    if YER_TUTUCU.search(yol) or ORNEK_CIKTI.search(yol) or (yol + "/").startswith(KULLANICI) or re.fullmatch(r"x(\.[a-z]+)?", yol.split("/")[-1]):
        return True
    return False


def yollar(kok):
    """(belge, satır no, değişken, yol) üretir."""
    for md in md_dosyalari(kok):
        goreli = os.path.relpath(md, kok).replace(os.sep, "/")
        if goreli.startswith("plugins/viral-media/") or ("/skills/" in "/" + goreli and any(("/skills/%s/" % u) in "/" + goreli for u in UCUNCU)):
            continue
        for no, satir in enumerate(oku(md).splitlines(), 1):
            if SLASHSIZ.search(satir):
                yield md, no, "EGIK_CIZGISIZ", satir[SLASHSIZ.search(satir).start():][:60]
            for m in VAR.finditer(satir):
                yol = m.group(2).rstrip(".:")
                # satır sonu noktalaması yola yapışmasın (… dosya.md. / dosya.md:)
                yield md, no, m.group(1), yol


def var_mi(kok, md, degisken, yol):
    rel = yol.strip("/")
    skills = os.path.join(kok, PLUG, "skills")
    if degisken == "CLAUDE_PLUGIN_ROOT":
        return os.path.exists(os.path.join(kok, PLUG, rel))
    ad = beceri_klasoru(kok, md)
    if ad:
        return os.path.exists(os.path.join(skills, ad, rel))
    return any(os.path.exists(os.path.join(skills, s, rel)) for s in sorted(os.listdir(skills)) if os.path.isdir(os.path.join(skills, s)))


def kontrol_yollar(kok):
    hatalar, say = [], 0
    for md, no, degisken, yol in yollar(kok):
        if degisken == "EGIK_CIZGISIZ":
            say += 1
            hatalar.append("eğik çizgisiz değişken yolu: %s:%d  %s" % (os.path.relpath(md, kok).replace(os.sep, "/"), no, yol))
            continue
        if atla(yol):
            continue
        say += 1
        if not var_mi(kok, md, degisken, yol):
            hatalar.append("kırık yol: %s:%d  ${%s}%s" % (os.path.relpath(md, kok).replace(os.sep, "/"), no, degisken, yol))
    return hatalar, say


def router_yollari(metin):
    out = []
    for t in re.findall(r"`([^`\s]+)`", metin):
        if any(c in t for c in "<>*…"):
            continue
        if "/" in t and t.split("/")[0] in ASAMALAR + ["agents"]:
            out.append(t)
    return out


def kontrol_builder(kok):
    """Mağaza kolu: router yolları, aşamaların andığı dosyalar, boyut sınırları."""
    hatalar = []
    b = os.path.join(kok, PLUG, "skills", "builder")
    router = os.path.join(b, "SKILL.md")
    if not os.path.isfile(router):
        return ["builder/SKILL.md yok"]
    metin = oku(router)
    if os.path.getsize(router) > ROUTER_MAX_BAYT:
        hatalar.append("builder/SKILL.md %d bayt > %d" % (os.path.getsize(router), ROUTER_MAX_BAYT))
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", metin, re.S)
    if not m:
        hatalar.append("builder/SKILL.md frontmatter yok")
    else:
        d = re.search(r"^description:\s*(.*)$", m.group(1), re.M)
        if not d or not d.group(1).strip():
            hatalar.append("builder/SKILL.md description yok")
        elif len(d.group(1).strip().strip('"').strip("'")) > DESC_MAX:
            hatalar.append("builder/SKILL.md description > %d karakter" % DESC_MAX)
    for t in router_yollari(metin):
        if not os.path.exists(os.path.join(b, t.rstrip("/"))):
            hatalar.append("builder router'da anılan yol yok: %s" % t)
    for ad in ASAMALAR:
        p = os.path.join(b, ad, "ASAMA.md")
        if not os.path.isfile(p):
            hatalar.append("builder/%s/ASAMA.md yok" % ad)
            continue
        if os.path.getsize(p) > ROUTER_MAX_BAYT:
            hatalar.append("builder/%s/ASAMA.md %d bayt > %d" % (ad, os.path.getsize(p), ROUTER_MAX_BAYT))
        t = oku(p)
        for klasor in ("references", "scripts"):
            for f in sorted(set(re.findall(klasor + r"/([A-Za-z0-9_.\-]+\.[a-z]+)", t))):
                if not os.path.isfile(os.path.join(b, ad, klasor, f)):
                    hatalar.append("builder/%s/ASAMA.md'nin andığı %s/%s yok" % (ad, klasor, f))
    return hatalar


def denetle(kok):
    hatalar, say = kontrol_yollar(kok)
    hatalar += kontrol_builder(kok)
    return hatalar, say


def kendini_sina():
    """Kapıyı geçici kopyada kırar: her kırma HATA üretmeli; temiz kopya 0 hata vermeli."""
    gecici = tempfile.mkdtemp(prefix="link_test_")
    atla_d = shutil.ignore_patterns(".git", "dist", "node_modules", "__pycache__", ".pytest_cache", "*.ttf", "*.woff2", "*.mp3",
                                    "*.jpg", "*.png", "*.mp4", "*.zip")
    shutil.copytree(KOK, gecici, dirs_exist_ok=True, ignore=atla_d)
    sonuc = []
    h0, n0 = denetle(gecici)
    sonuc.append(("temiz kopya → 0 hata", not h0))
    sonuc.append(("en az 50 yol denetlendi (kapı boş çalışmıyor)", n0 >= 50))
    skills = os.path.join(gecici, PLUG, "skills")
    # 1) kırık CLAUDE_PLUGIN_ROOT yolu
    hedef = os.path.join(gecici, PLUG, "skills", "captain", "SKILL.md")
    eski = oku(hedef)
    with open(hedef, "a", encoding="utf-8") as f:
        f.write("\nBkz. ${CLAUDE_PLUGIN_ROOT}/core/rules/yok-boyle-dosya.md\n")
    sonuc.append(("kırık ${CLAUDE_PLUGIN_ROOT} yolu → HATA", any("yok-boyle-dosya" in x for x in denetle(gecici)[0])))
    with open(hedef, "w", encoding="utf-8") as f:
        f.write(eski)
    # 2) kırık CLAUDE_SKILL_DIR yolu
    with open(hedef, "a", encoding="utf-8") as f:
        f.write("\nÇalıştır: python3 \"${CLAUDE_SKILL_DIR}/scripts/yok_betik.py\"\n")
    sonuc.append(("kırık ${CLAUDE_SKILL_DIR} yolu → HATA", any("yok_betik" in x for x in denetle(gecici)[0])))
    with open(hedef, "w", encoding="utf-8") as f:
        f.write(eski)
    # 2b) eğik çizgisiz ${CLAUDE_SKILL_DIR}scripts/... (eskiden sessizce atlanıyordu)
    with open(hedef, "a", encoding="utf-8") as f:
        f.write("\nÇalıştır: python3 \"${CLAUDE_SKILL_DIR}scripts/var_sayilan.py\"\n")
    sonuc.append(("eğik çizgisiz ${CLAUDE_SKILL_DIR}scripts yolu → HATA", any("var_sayilan" in x for x in denetle(gecici)[0])))
    with open(hedef, "w", encoding="utf-8") as f:
        f.write(eski)
    # 3) yer tutucu atlanır (yanlış alarm yok)
    with open(hedef, "a", encoding="utf-8") as f:
        f.write("\n`${CLAUDE_PLUGIN_ROOT}/is/<NN>/yok.md` ve `${CLAUDE_SKILL_DIR}/ornek/yok.md`\n")
    sonuc.append(("yer tutucu ve örnek yolları atlanır", not denetle(gecici)[0]))
    with open(hedef, "w", encoding="utf-8") as f:
        f.write(eski)
    # 4) builder: router'da anılan aşama dosyası silinirse
    asama = os.path.join(skills, "builder", "marka", "ASAMA.md")
    os.rename(asama, asama + ".gizli")
    sonuc.append(("builder aşama dosyası yok → HATA", any("marka/ASAMA.md" in x for x in denetle(gecici)[0])))
    os.rename(asama + ".gizli", asama)
    # 5) builder: router boyut sınırı
    router = os.path.join(skills, "builder", "SKILL.md")
    eski_r = oku(router)
    with open(router, "a", encoding="utf-8") as f:
        f.write("x" * (ROUTER_MAX_BAYT + 10))
    sonuc.append(("builder router boyut sınırı aşıldı → HATA", any("bayt >" in x for x in denetle(gecici)[0])))
    with open(router, "w", encoding="utf-8") as f:
        f.write(eski_r)
    sonuc.append(("geri alınca yine temiz", not denetle(gecici)[0]))
    shutil.rmtree(gecici, ignore_errors=True)
    for ad, ok in sonuc:
        print(("GEÇTİ " if ok else "KALDI ") + ad)
    kalan = sum(1 for _, ok in sonuc if not ok)
    print("TOPLAM: %d test, %d kaldı" % (len(sonuc), kalan))
    return 1 if kalan else 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if "--kendini-sina" in sys.argv:
        return kendini_sina()
    hatalar, say = denetle(KOK)
    for h in hatalar:
        print("HATA  " + h)
    print("bağlantı kapısı: %d yol denetlendi · %d kırık → %s" % (say, len(hatalar), "KALDI" if hatalar else "GEÇTİ"))
    return 1 if hatalar else 0


if __name__ == "__main__":
    sys.exit(main())
