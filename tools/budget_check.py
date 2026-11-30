#!/usr/bin/env python3
"""Instruction budget and single-source gate (developer script; not shipped in the plugin). Run before commit.

  python3 tools/budget_check.py            -> exit 0 clean, 1 violation
  python3 tools/budget_check.py --kendini-sina   -> tests the gate by breaking it (in a temp copy)

Gates (ERROR -> exit 1):
  0. The skill set is exactly 5 folders: captain, hunter, studio, builder, setup (v1 phase 2b: cut -> studio, radar + spy -> hunter).
  1. Core skill SKILL.md: <= 120 lines AND <= 12,000 bytes (both, so a long line cannot slip past the line limit).
     Out of scope: builder (the module has its own 5,120 byte limit). The third-party package (plugins/zenit-media) is outside this gate (separate plugin, signed).
  2. Agent file (thin router) <= 6,000 bytes and exactly 3 agents (maker, auditor, jury); mode file (core/modes/<agent>/<mode>.md) <= 10,240 bytes.
  3. Single source: the full text of the rules below lives only in `core/rules/guardrails.md`; a fingerprint outside allowed files
     is an ERROR (other files cite the id: SES-01, ICE-01 ...). The id must be defined in `guardrails.md`.
  4. Every cited rule id (`ABC-01`) is defined in `core/rules/guardrails.md`.
  5. No dated narrative in SKILL.md and agent files ("2026-11-17 owner: ..."); a rule's story lives in `core/knowledge/lessons.md`.
  6. Roster: the model column in `core/rules/team.md` = the `model:` in the agent file (for every agent).
WARNING (does not change the exit): count of dated narrative in reference files; reference files >= 10 KB.
"""
import glob
import os
import re
import shutil
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SATIR, BAYT, AJAN_BAYT, MOD_BAYT, AJAN_SAYISI = 120, 12000, 6000, 10240, 3
DISARIDA = ("builder",)
BECERILER = {"captain", "hunter", "studio", "builder", "setup"}
# id -> (fingerprint, allowed path fragments)
TEK_KAYNAK = {
    "SES-01": (re.compile(r"[−-] ?30 dB"), ("core/rules/guardrails.md", "/scripts/", "core/knowledge/", "references/ses-tasarimi.md", "ekler/")),
    "ICE-01": (re.compile(r"organik[^.|\n]{0,40}fiyat (yok|yazıl)|organikte fiyat", re.I),
               ("core/rules/guardrails.md", "/scripts/", "core/knowledge/", "core/tools/bridge.py", "ekler/", "references/agir-kusurlar.md")),
}
KIMLIK = re.compile(r"\b(?:IDD|PLT|SES|ICE|URE)-\d{2}\b")
ANLATI = re.compile(r"20\d\d-\d\d-\d\d[^|\n]{0,25}kurucu|kurucu[^|\n]{0,25}20\d\d-\d\d-\d\d")


def oku(y):
    with open(y, encoding="utf-8", errors="replace") as f:
        return f.read()


def denetle(kok):
    e = os.path.join(kok, "plugins", "zenit")
    hata, uyari = [], []
    goreli = lambda y: os.path.relpath(y, e).replace(os.sep, "/")
    beceriler = [y for y in sorted(glob.glob(os.path.join(e, "skills", "*", "SKILL.md")))
                 if os.path.basename(os.path.dirname(y)) not in DISARIDA and "<!-- alias:" not in oku(y)]
    mevcut = {d for d in os.listdir(os.path.join(e, "skills")) if os.path.isdir(os.path.join(e, "skills", d))}
    if mevcut != BECERILER:
        hata.append("skills/ kümesi beklenen 5 beceri değil: fazla=%s eksik=%s" % (sorted(mevcut - BECERILER), sorted(BECERILER - mevcut)))
    if len(beceriler) < 4:
        hata.append("çekirdek beceri sayısı %d (< 4): kapı ölçecek dosya bulamadı" % len(beceriler))
    for y in beceriler:
        t = oku(y)
        n, b = t.count("\n"), len(t.encode("utf-8"))
        if n > SATIR or b > BAYT:
            hata.append("%s: %d satır / %d bayt (sınır %d satır ve %d bayt) → ayrıntıyı referans dosyasına taşı" % (goreli(y), n, b, SATIR, BAYT))
    ajanlar = sorted(glob.glob(os.path.join(e, "agents", "*.md")))
    for y in ajanlar:
        b = len(oku(y).encode("utf-8"))
        if b > AJAN_BAYT:
            hata.append("%s: %d bayt (sınır %d)" % (goreli(y), b, AJAN_BAYT))
    if len(ajanlar) != AJAN_SAYISI:
        hata.append("agents/: %d ajan dosyası (olması gereken %d: maker, auditor, jury)" % (len(ajanlar), AJAN_SAYISI))
    for y in sorted(glob.glob(os.path.join(e, "core", "modes", "*", "*.md"))):
        b = len(oku(y).encode("utf-8"))
        if b > MOD_BAYT:
            hata.append("%s: %d bayt (mod dosyası sınırı %d) → ayrıntıyı referans dosyasına taşı" % (goreli(y), b, MOD_BAYT))
    kurallar_yol = os.path.join(e, "core", "rules", "guardrails.md")
    kurallar = oku(kurallar_yol) if os.path.exists(kurallar_yol) else ""
    tanimli = set(re.findall(r"^\| ((?:IDD|PLT|SES|ICE|URE)-\d{2}) \|", kurallar, re.M))
    for k in TEK_KAYNAK:
        if k not in tanimli:
            hata.append("core/rules/guardrails.md: %s tanımlı değil (tek kaynak satırı yok)" % k)
    metinler = [y for y in glob.glob(os.path.join(e, "**", "*"), recursive=True)
                if os.path.isfile(y) and y.endswith((".md", ".tsv")) and not any("/skills/%s/" % d in y.replace(os.sep, "/") for d in DISARIDA)]
    for y in metinler:
        g, t = goreli(y), oku(y)
        for k, (iz, izinli) in TEK_KAYNAK.items():
            if not any(p in "/" + g or g == p for p in izinli):
                for no, s in enumerate(t.splitlines(), 1):
                    if iz.search(s):
                        hata.append("%s:%d: %s kuralının metni tekrar yazılmış → kimliğe atıf yap (tek kaynak core/rules/guardrails.md)" % (g, no, k))
        if not g.startswith("core/knowledge/"):
            for kim in set(KIMLIK.findall(t)) - tanimli:
                hata.append("%s: %s kimliğine atıf var ama core/rules/guardrails.md'de tanımlı değil" % (g, kim))
    for y in beceriler + ajanlar:
        for no, s in enumerate(oku(y).splitlines(), 1):
            if ANLATI.search(s):
                hata.append("%s:%d: tarihli anlatı (kuralın hikâyesi core/knowledge/lessons.md'de durur)" % (goreli(y), no))
    kadro_yol = os.path.join(e, "core", "rules", "team.md")
    kadro = oku(kadro_yol) if os.path.exists(kadro_yol) else ""
    for y in ajanlar:
        ad = os.path.basename(y)[:-3]
        m = re.search(r"^model: (\w+)$", oku(y), re.M)
        satir = [l for l in kadro.splitlines() if "`%s`" % ad in l and l.startswith("|")]
        if not m:
            hata.append("agents/%s.md: model alanı yok" % ad)
        elif not satir:
            hata.append("core/rules/team.md: `%s` satırı yok" % ad)
        elif "| %s |" % m.group(1) not in satir[0] and "| %s (" % m.group(1) not in satir[0]:
            hata.append("core/rules/team.md: `%s` modeli ajan dosyasıyla aynı değil (dosya: %s)" % (ad, m.group(1)))
    anlati = sum(len(ANLATI.findall(oku(y))) for y in metinler if "/references/" in y.replace(os.sep, "/"))
    if anlati:
        uyari.append("referans dosyalarında %d tarihli anlatı cümlesi (sonraki budamada lessons.md'ye taşınır)" % anlati)
    buyuk = [(goreli(y), os.path.getsize(y)) for y in metinler if "/references/" in y.replace(os.sep, "/") and os.path.getsize(y) >= 10240]
    if buyuk:
        uyari.append("≥ 10 KB referans: " + ", ".join("%s (%d)" % b for b in sorted(buyuk, key=lambda x: -x[1])[:8]))
    return hata, uyari, len(beceriler), len(ajanlar)


def kendini_sina():
    """Break the gate one by one in a temp copy; every break must produce an ERROR (a gate that never breaks is not counted green)."""
    gecici = tempfile.mkdtemp(prefix="butce_test_")
    hedef = os.path.join(gecici, "plugins", "zenit")
    shutil.copytree(os.path.join(KOK, "plugins", "zenit"), hedef,
                    ignore=shutil.ignore_patterns("*.ttf", "*.jpg", "__pycache__"))
    temiz, _, _, _ = denetle(gecici)
    sonuc = [("temiz kopya → 0 hata", not temiz)]

    def kir(ad, yol, degistir, aranan):
        tam = os.path.join(hedef, yol)
        eski = oku(tam)
        with open(tam, "w", encoding="utf-8") as f:
            f.write(degistir(eski))
        h, _, _, _ = denetle(gecici)
        sonuc.append((ad, any(aranan in x for x in h)))
        with open(tam, "w", encoding="utf-8") as f:   # undo with the reverse replacement
            f.write(eski)
    kir("SKILL.md 121 satır → HATA", "skills/studio/SKILL.md", lambda t: t + "\n" * 40, "satır /")
    kir("SKILL.md > 12 000 bayt (uzun satır) → HATA", "skills/studio/SKILL.md", lambda t: t + "x" * 6000, "bayt (sınır")
    kir("ajan > 6 000 bayt → HATA", "agents/jury.md", lambda t: t + "x" * 5000, "bayt (sınır 6000)")
    kir("mod dosyası > 10 240 bayt → HATA", "core/modes/maker/scout.md", lambda t: t + "x" * 6000, "mod dosyası sınırı")
    fazla = os.path.join(hedef, "skills", "cut")
    os.makedirs(fazla)
    with open(os.path.join(fazla, "SKILL.md"), "w", encoding="utf-8") as f:
        f.write("---\nname: cut\n---\n")
    h, _, _, _ = denetle(gecici)
    sonuc.append(("6. beceri klasörü (cut geri geldi) → HATA", any("skills/ kümesi" in x for x in h)))
    shutil.rmtree(fazla)
    ekstra = os.path.join(hedef, "agents", "fazlalik.md")
    with open(ekstra, "w", encoding="utf-8") as f:
        f.write("---\nname: fazlalik\nmodel: sonnet\n---\n")
    h, _, _, _ = denetle(gecici)
    sonuc.append(("4. ajan dosyası → HATA", any("ajan dosyası (olması gereken" in x for x in h)))
    os.remove(ekstra)
    kir("müzik kuralı başka dosyada yeniden yazıldı → HATA", "skills/studio/SKILL.md",
        lambda t: t + "\nMüzik 0. sn'de −30 dB'den başlar.\n", "SES-01 kuralının metni")
    kir("fiyat kuralı başka dosyada yeniden yazıldı → HATA", "core/modes/maker/story.md",
        lambda t: t + "\nOrganik videoda ekranda fiyat yok.\n", "ICE-01 kuralının metni")
    kir("tanımsız kural kimliğine atıf → HATA", "skills/studio/SKILL.md", lambda t: t + "\nBkz. SES-99.\n", "SES-99")
    kir("tek kaynak satırı silindi → HATA", "core/rules/guardrails.md", lambda t: t.replace("| SES-01 |", "| SES-XX |"), "SES-01 tanımlı değil")
    kir("tarihli anlatı beceriye girdi → HATA", "skills/captain/SKILL.md", lambda t: t + "\n(2026-11-17 kurucu: şöyle dedi)\n", "tarihli anlatı")
    kir("kadro modeli ajan dosyasından farklı → HATA", "agents/maker.md",
        lambda t: re.sub(r"^model: \w+$", "model: fable", t, flags=re.M), "modeli ajan dosyasıyla aynı değil")
    son, _, _, _ = denetle(gecici)
    sonuc.append(("geri alınca yine temiz", not son))
    shutil.rmtree(gecici, ignore_errors=True)
    for ad, ok in sonuc:
        print(("GEÇTİ " if ok else "KALDI ") + ad)
    kalan = sum(1 for _, ok in sonuc if not ok)
    print("TOPLAM: %d test, %d kaldı" % (len(sonuc), kalan))
    return 1 if kalan else 0


def main():
    if "--kendini-sina" in sys.argv:
        return kendini_sina()
    hata, uyari, nb, na = denetle(KOK)
    for h in hata:
        print("HATA  " + h)
    for u in uyari:
        print("UYARI " + u)
    print("bütçe: %d beceri, %d ajan denetlendi · %d hata · %d uyarı → %s" % (nb, na, len(hata), len(uyari), "KALDI" if hata else "GEÇTİ"))
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
