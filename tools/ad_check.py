#!/usr/bin/env python3
"""Name system gate (0.4.0). Single source: plugins/zenit/core/rules/name-map.tsv

  python3 tools/ad_check.py                 -> runs the gates (exit 0 clean, 1 error)
  python3 tools/ad_check.py --kendini-sina  -> breaks each gate in a temp copy; a gate that never breaks is not counted green

Gates: a) skill folder name = name = the new name in the map (alias excluded), b) agents/ = the 3 agents in the map (maker, auditor, jury),
c) skill and agent names are unique in one pool, d) `alias=var`: an alias folder holding only SKILL.md for the old name;
`alias=kaldirildi`: NO folder for the old name (0.6.0: the 8 old names announced for removal in 0.5.0 were deleted),
`alias=birlesti` (v1 phase 2b: radar, spy -> hunter; cut -> studio): NO folder for the old name and it is never mentioned as `skills/<name>` or `zenit:<name>`
("cut", "radar", "spy" as ordinary words in free text are not banned; only a comeback as a skill path/call name is caught),
e) old identifiers do not appear outside allowed places, f) description starts with "<Code name> (",
g) every mode has core/modes/<agent>/<mode>.md; every file under core/modes/ is in the map; the agent file's mode table lists every mode in the map.
"""
import os
import re
import shutil
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUG = os.path.join("plugins", "zenit")
HARITA = os.path.join(PLUG, "core", "rules", "name-map.tsv")
UCUNCU_EKLENTI = "plugins/zenit-media/"   # optional third-party package (signed, contents untouched); this gate does not scan it
METIN = (".md", ".py", ".sh", ".js", ".mjs", ".json", ".yml", ".yaml", ".tsv", ".csv", ".txt", ".swift", ".gitattributes")
ATLA_DIZIN = {".git", "dist", "node_modules", "__pycache__", ".pytest_cache", "licenses"}
ALIAS_ISARET = re.compile(r"<!--\s*alias:\s*([a-z]+)\s*-->")


def oku(yol):
    with open(yol, encoding="utf-8") as f:
        return f.read()


def harita(kok):
    satirlar = oku(os.path.join(kok, HARITA)).splitlines()
    baslik = satirlar[0].split("\t")
    return [dict(zip(baslik, s.split("\t"))) for s in satirlar[1:] if s.strip()]


def on_yazi(yol):
    t = oku(yol)
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    alanlar = {}
    if m:
        for s in m.group(1).splitlines():
            if ":" in s and not s.startswith(" "):
                k, v = s.split(":", 1)
                alanlar[k.strip()] = v.strip().strip('"').strip("'")
    return alanlar, t


def denetle(kok):
    hata = []
    h = harita(kok)
    beceri = [r for r in h if r["tur"] == "beceri"]
    ajan = [r for r in h if r["tur"] == "ajan"]
    b_yeni = {r["yeni"] for r in beceri}
    a_yeni = {r["yeni"] for r in ajan}
    kod = {r["yeni"]: r["kod_adi"] for r in h}
    skills = os.path.join(kok, PLUG, "skills")
    agents = os.path.join(kok, PLUG, "agents")

    # a) + f(beceri)
    gercek = set()
    for ad in sorted(os.listdir(skills)):
        y = os.path.join(skills, ad, "SKILL.md")
        if not os.path.isfile(y):
            continue
        alanlar, t = on_yazi(y)
        if ALIAS_ISARET.search(t):
            continue
        gercek.add(ad)
        if alanlar.get("name") != ad:
            hata.append("a) skills/%s: frontmatter name (%s) klasör adıyla aynı değil" % (ad, alanlar.get("name")))
        if ad not in b_yeni:
            hata.append("a) skills/%s: haritada yeni beceri adı değil" % ad)
        elif not alanlar.get("description", "").startswith(kod[ad] + " ("):
            hata.append("f) skills/%s: description '%s (' ile başlamıyor" % (ad, kod[ad]))
    for ad in sorted(b_yeni - gercek):
        hata.append("a) haritadaki beceri skills/%s/ yok" % ad)

    # b) + f(ajan)
    dosyalar = {f[:-3] for f in os.listdir(agents) if f.endswith(".md")}
    if dosyalar != a_yeni:
        hata.append("b) agents/ kümesi haritayla aynı değil: fazla=%s eksik=%s" % (sorted(dosyalar - a_yeni), sorted(a_yeni - dosyalar)))
    for ad in sorted(dosyalar & a_yeni):
        alanlar, _ = on_yazi(os.path.join(agents, ad + ".md"))
        if alanlar.get("name") != ad:
            hata.append("b) agents/%s.md: name (%s) dosya adıyla aynı değil" % (ad, alanlar.get("name")))
        if not alanlar.get("description", "").startswith(kod[ad] + " ("):
            hata.append("f) agents/%s.md: description '%s (' ile başlamıyor" % (ad, kod[ad]))

    # c)
    for ad in sorted(b_yeni | a_yeni):
        if not re.fullmatch(r"[a-z]+", ad):
            hata.append("c) kimlik [a-z]+ değil: " + ad)
    for ad in sorted(b_yeni & a_yeni):
        hata.append("c) beceri ve ajan havuzunda çakışan ad: " + ad)

    modlar = [(r["yeni"], r["mod"]) for r in ajan if r["mod"]]
    if len(modlar) != len(set(modlar)):
        hata.append("c) (ajan, mod) çifti haritada tekrar ediyor: %s" % sorted({m for m in modlar if modlar.count(m) > 1}))
    for k, m in modlar:
        if not re.fullmatch(r"[a-z]+(-[a-z]+)*", m):
            hata.append("c) mod adı [a-z-]+ değil: %s/%s" % (k, m))
    tum_mod = [m for _, m in modlar]
    for m in sorted({x for x in tum_mod if tum_mod.count(x) > 1}):
        hata.append("c) mod adı iki ajanda birden: " + m)
    for ad in sorted(b_yeni):
        if ad in tum_mod:
            hata.append("c) mod adı beceri adıyla çakışıyor: " + ad)

    # d)
    for r in beceri:
        if r["eski"] == "-":
            continue
        d = os.path.join(skills, r["eski"])
        if r.get("alias", "var") in ("kaldirildi", "birlesti"):
            if os.path.exists(d):
                hata.append("d) kaldırılmış/birleşmiş eski ad klasörü hâlâ var: skills/" + r["eski"])
            continue
        if not os.path.isdir(d):
            hata.append("d) alias klasörü yok: skills/" + r["eski"])
            continue
        if os.listdir(d) != ["SKILL.md"]:
            hata.append("d) alias klasöründe SKILL.md dışında dosya var: skills/%s → %s" % (r["eski"], sorted(os.listdir(d))))
        y = os.path.join(d, "SKILL.md")
        if os.path.isfile(y):
            m = ALIAS_ISARET.search(oku(y))
            if not m:
                hata.append("d) alias işareti yok: skills/%s/SKILL.md" % r["eski"])
            elif m.group(1) != r["yeni"] or not os.path.isfile(os.path.join(skills, m.group(1), "SKILL.md")):
                hata.append("d) alias hedefi bozuk: skills/%s → %s" % (r["eski"], m.group(1)))

    # e)
    birlesen = sorted({r["eski"] for r in beceri if r.get("alias") == "birlesti"})
    eskiler = sorted({r["eski"] for r in h if r["eski"] != "-" and r.get("alias") != "birlesti"}, key=len, reverse=True)
    desen = re.compile(r"(?<![\w-])(%s)(?![\w-])" % "|".join(re.escape(e) for e in eskiler))
    birlesen_desen = re.compile(r"(?:skills/|zenit:)(%s)(?![\w-])" % "|".join(re.escape(e) for e in birlesen)) if birlesen else None
    alias_dizin = {os.path.join(skills, r["eski"]) for r in beceri if r["eski"] != "-" and r.get("alias", "var") not in ("kaldirildi", "birlesti")}
    for dizin, altlar, dosyalar_ in os.walk(kok):
        altlar[:] = [a for a in altlar if a not in ATLA_DIZIN]
        goreli_d = os.path.relpath(dizin, kok).replace(os.sep, "/")
        if dizin in alias_dizin:
            continue
        for f in dosyalar_:
            if not f.endswith(METIN):
                continue
            yol = os.path.join(dizin, f)
            goreli = os.path.relpath(yol, kok).replace(os.sep, "/")
            if goreli in (HARITA.replace(os.sep, "/"), "CHANGELOG.md", "docs/MIGRATION.md"):  # history and migration notes may name the old plugin
                continue
            if goreli.startswith(UCUNCU_EKLENTI):
                continue
            try:
                satirlar = oku(yol).splitlines()
            except (UnicodeDecodeError, OSError):
                continue
            for i, s in enumerate(satirlar, 1):
                s2 = s
                if goreli.endswith("analiz_db_aktar.py") and '"kaynak"' in s:
                    continue
                if i == 1 and "/core/modes/" in "/" + goreli and "(eski:" in s:
                    continue
                for m in desen.finditer(s2):
                    hata.append("e) eski kimlik '%s': %s:%d" % (m.group(1), goreli, i))
                    break
                if birlesen_desen:
                    for m in birlesen_desen.finditer(s2):
                        hata.append("e) birleşmiş beceri yolu/çağrı adı '%s': %s:%d" % (m.group(0), goreli, i))
                        break

    # g)
    modlu = {}
    for r in ajan:
        if r["mod"]:
            modlu.setdefault(r["yeni"], []).append(r["mod"])
    for k, modlar_ in sorted(modlu.items()):
        for m in modlar_:
            if not os.path.isfile(os.path.join(kok, PLUG, "core", "modes", k, m + ".md")):
                hata.append("g) core/modes/%s/%s.md yok" % (k, m))
        ajan_yol = os.path.join(agents, k + ".md")
        govde = oku(ajan_yol) if os.path.isfile(ajan_yol) else ""
        for m in modlar_:
            if "core/modes/%s/%s.md" % (k, m) not in govde:
                hata.append("g) agents/%s.md mod tablosunda %s yok" % (k, m))
    modes_dizin = os.path.join(kok, PLUG, "core", "modes")
    if os.path.isdir(modes_dizin):
        for d in sorted(os.listdir(modes_dizin)):
            dd = os.path.join(modes_dizin, d)
            if not os.path.isdir(dd):
                continue
            for f in sorted(os.listdir(dd)):
                if f.endswith(".md") and (d, f[:-3]) not in set(modlar):
                    hata.append("g) core/modes/%s/%s haritada yok" % (d, f))
    return hata


def alias_fikstur_ekle(gecici):
    """v1: no real old-name redirect (alias=var) is left. To break-test gate (d), a synthetic alias is added to the temp copy
    (the real map/folders stay unchanged); if an alias=var already exists it is left alone.
    """
    yol = os.path.join(gecici, HARITA)
    satirlar = oku(yol).splitlines()
    baslik = satirlar[0].split("\t")
    satir = [dict(zip(baslik, s.split("\t"))) for s in satirlar[1:] if s.strip()]
    if any(r["tur"] == "beceri" and r["eski"] != "-" and r.get("alias", "var") == "var" for r in satir):
        return
    ornek = next(r for r in satir if r["tur"] == "beceri" and r["mod"] == "")
    sentetik = "eski" + "ad"  # written in pieces: so this file itself is not caught as an old identifier by gate (e)
    yeni = dict(ornek, eski=sentetik, alias="var")
    with open(yol, "a", encoding="utf-8") as f:
        f.write("\t".join(yeni[k] for k in baslik) + "\n")
    d = os.path.join(gecici, PLUG, "skills", sentetik)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8") as f:
        f.write("---\nname: %s\ndescription: yönlendirme\n---\n<!-- alias: %s -->\n" % (sentetik, ornek["yeni"]))


def kendini_sina():
    """The copy carries only the needed files; every break must produce an ERROR under the matching letter code."""
    gecici = tempfile.mkdtemp(prefix="ad_test_")
    atla = shutil.ignore_patterns(".git", "dist", "node_modules", "__pycache__", ".pytest_cache", "*.ttf", "*.woff2", "*.mp3",
                                  "*.jpg", "*.png", "zenit-media")
    shutil.copytree(KOK, gecici, dirs_exist_ok=True, ignore=atla)
    sonuc = []
    alias_fikstur_ekle(gecici)
    temiz = denetle(gecici)
    sonuc.append(("temiz kopya → 0 hata", not temiz))
    h = harita(gecici)
    b0 = next(r for r in h if r["tur"] == "beceri" and r["eski"] != "-" and r["eski"] != r["yeni"] and r["mod"] == ""
              and r.get("alias", "var") == "var")
    bk = next((r for r in h if r["tur"] == "beceri" and r.get("alias") == "kaldirildi"), None)
    bb = next((r for r in h if r["tur"] == "beceri" and r.get("alias") == "birlesti"), None)
    a0 = next(r for r in h if r["tur"] == "ajan")
    am = next(r for r in h if r["tur"] == "ajan" and r["mod"])
    skills = os.path.join(gecici, PLUG, "skills")
    agents = os.path.join(gecici, PLUG, "agents")

    def kir(ad, yol, degistir, harf):
        eski = oku(yol) if os.path.isfile(yol) else None
        yeni = degistir(eski)
        klasor = os.path.dirname(yol)
        yeni_klasor = not os.path.isdir(klasor)
        os.makedirs(klasor, exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(yeni)
        bulunan = denetle(gecici)
        sonuc.append((ad, any(x.startswith(harf + ")") for x in bulunan)))
        if eski is None:
            os.remove(yol)
            if yeni_klasor:
                os.rmdir(klasor)
        else:
            with open(yol, "w", encoding="utf-8") as f:
                f.write(eski)

    kir("a) name klasör adından farklı → HATA", os.path.join(skills, b0["yeni"], "SKILL.md"),
        lambda t: re.sub(r"^name: .*$", "name: yanlis", t, count=1, flags=re.M), "a")
    kir("b) fazladan ajan dosyası → HATA", os.path.join(agents, "fazlalik.md"), lambda t: "---\nname: fazlalik\n---\n", "b")
    b1 = next(r for r in h if r["tur"] == "beceri")
    kir("c) beceri adı ajan havuzunda da → HATA", os.path.join(gecici, HARITA),
        lambda t: t.replace("\t%s\t%s\t" % (a0["yeni"], a0["kod_adi"]), "\t%s\t%s\t" % (b1["yeni"], a0["kod_adi"])), "c")
    kir("d) alias klasörüne ikinci dosya → HATA", os.path.join(skills, b0["eski"], "EKSTRA.md"), lambda t: "x\n", "d")
    if bk:
        kir("d) kaldırılmış eski ad klasörü geri geldi → HATA", os.path.join(skills, bk["eski"], "SKILL.md"), lambda t: "x\n", "d")
    kir("e) eski kimlik serbest metinde → HATA", os.path.join(gecici, "README.md"),
        lambda t: t + "\nBkz. %s becerisi.\n" % b0["eski"], "e")
    if bb:
        kir("d) birleşmiş eski ad klasörü geri geldi → HATA", os.path.join(skills, bb["eski"], "SKILL.md"), lambda t: "x\n", "d")
        kir("e) birleşmiş becerinin yolu yeniden anıldı → HATA", os.path.join(gecici, "README.md"),
            lambda t: t + "\nBkz. `skills/%s/scripts/x.py`.\n" % bb["eski"], "e")
        kir("e) birleşmiş becerinin çağrı adı yeniden anıldı → HATA", os.path.join(gecici, "README.md"),
            lambda t: t + "\nÇağır: zenit:%s\n" % bb["eski"], "e")
        sonuc.append(("e) birleşmiş adın sıradan kelime olarak geçmesi yasak DEĞİL (yanlış alarm yok)",
                      not any("birleşmiş" in x for x in denetle(gecici))))
    kir("f) description kod adıyla başlamıyor → HATA", os.path.join(agents, a0["yeni"] + ".md"),
        lambda t: re.sub(r"^description: .*$", "description: Başka bir şey.", t, count=1, flags=re.M), "f")
    modyol = os.path.join(gecici, PLUG, "core", "modes", am["yeni"], am["mod"] + ".md")
    gizli = modyol + ".gizli"
    if os.path.isfile(modyol):
        os.rename(modyol, gizli)
        sonuc.append(("g) mod dosyası yok → HATA", any(x.startswith("g)") for x in denetle(gecici))))
        os.rename(gizli, modyol)
    else:
        sonuc.append(("g) mod dosyası yok → HATA (dosya zaten yok)", any(x.startswith("g)") for x in denetle(gecici))))
    kir("g) haritada olmayan mod dosyası → HATA", os.path.join(gecici, PLUG, "core", "modes", am["yeni"], "fazlalik.md"), lambda t: "x\n", "g")
    kir("g) ajan mod tablosunda mod eksik → HATA", os.path.join(agents, am["yeni"] + ".md"),
        lambda t: t.replace("core/modes/%s/%s.md" % (am["yeni"], am["mod"]), "core/modes/yok.md"), "g")
    kir("c) aynı (ajan, mod) çifti iki kez → HATA", os.path.join(gecici, HARITA),
        lambda t: t.rstrip("\n") + "\n" + "\t".join(am[k] for k in am) + "\n", "c")
    sonuc.append(("geri alınca yine temiz", not denetle(gecici)))
    shutil.rmtree(gecici, ignore_errors=True)
    for ad, ok in sonuc:
        print(("GEÇTİ " if ok else "KALDI ") + ad)
    kalan = sum(1 for _, ok in sonuc if not ok)
    print("TOPLAM: %d test, %d kaldı" % (len(sonuc), kalan))
    return 1 if kalan else 0


def main():
    if "--kendini-sina" in sys.argv:
        return kendini_sina()
    hata = denetle(KOK)
    for x in hata:
        print("HATA  " + x)
    print("ad kapısı: %d hata → %s" % (len(hata), "KALDI" if hata else "GEÇTİ"))
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
