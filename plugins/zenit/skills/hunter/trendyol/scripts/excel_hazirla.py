#!/usr/bin/env python3
"""excel_hazirla.py [FOLDER] [OUTPUT.xlsx] [--marj-sonuc marj-sonuc.tsv]

Trendyol hunt preparer (SAT ONLY): FOLDER/adaylar.tsv (+ marj-sonuc.tsv) -> Excel on the shared template (3 sheets, 10 columns).
FOLDER defaults to is/firsat/trendyol; output defaults to FOLDER/urunler.xlsx.
This script does only two things: prepares urunler.tsv, then calls core/tools/excel_writer.py as a subprocess and returns its exit code unchanged.
The user sheet ("Urunler") carries ONLY SAT rows: decision SAT (or, when empty, on_karar SAT-ADAYI) AND an evidence file (is/firsat/kanit/NN-*.md) exists.
IZLE/ELE/awaiting-evidence rows do not enter "Urunler"; the raw table (adaylar.tsv) stays in the hidden "Ayrinti" sheet for audit.
SAT-CONDITIONAL is not a separate class: missing/unmeasurable criteria are a "Kontrol et: ..." note in the reason column of the SAT card.
Ilgi = "N reviews · rating". The margin multiple comes from tr_marj.py's marj-sonuc.tsv; the script does not compute it itself.
Exit: same as excel_writer.py (0 OK · 1 data error · 2 usage · 3 no openpyxl).
"""
import csv
import datetime
import glob
import os
import re
import subprocess
import sys
import tempfile

BURADA = os.path.dirname(os.path.abspath(__file__))
ALANLAR = ["urun", "link", "ilgi", "ilgi_sayi", "alis", "satis", "para", "marj_kat", "karar", "neden", "kaynak", "tarih"]
ADAY_ALANLAR = ["no", "urun", "trendyol_link", "alis_tl", "yorum", "puan", "satici_sayisi", "satici", "gorsel_bakildi",
                "mekanizma", "aile", "viral_db", "viral_video", "meta_reklam", "onerilen_satis_tl", "on_karar", "karar",
                "neden", "okuma_tarihi"]
EK_ALANLAR = ["rakip_tl", "alis_kaynak", "veto"]
NEDEN_MAX = 140


def excel_yaz_yolu():
    adaylar = [os.path.join(BURADA, "..", "..", "..", "..", "core", "tools", "excel_writer.py"),
               os.path.join(BURADA, "..", "..", "..", "ekip-bilgi", "references", "tools", "excel_writer.py"),
               os.path.join(BURADA, "excel_writer.py")]
    kok = os.environ.get("CLAUDE_PLUGIN_ROOT")
    if kok:
        adaylar.insert(0, os.path.join(kok, "core", "tools", "excel_writer.py"))
    for a in adaylar:
        if os.path.isfile(a):
            return os.path.abspath(a)
    sys.exit("HATA: core/tools/excel_writer.py bulunamadı")


def kisalt(s, n=NEDEN_MAX):
    s = " ".join((s or "").split())
    if len(s) <= n:
        return s
    kes = s[:n - 1].rsplit(" ", 1)[0] if " " in s[:n - 1] else s[:n - 1]
    return kes.rstrip(" ,;:.-") + "…"


def tsv_satirlar(yol):
    with open(yol, encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.reader(f, delimiter="\t") if any(h.strip() for h in r)]


def neden_kart(neden):
    """SAT card: 'Kontrol et' notes must not be cut at 140 characters; the shortened part is the core of the reason."""
    m = re.search(r"\s*Kontrol et:.*$", neden)
    if not m:
        return kisalt(neden or "Kanıt dosyası var; Trendyol kontrolleri tamam.")
    temel, ek = neden[:m.start()].strip(), m.group(0).strip()
    ek = kisalt(ek, NEDEN_MAX - 10)
    kalan = NEDEN_MAX - len(ek) - 1
    return ((kisalt(temel, kalan) + " ") if temel and kalan >= 25 else "") + ek


def hazirla(klasor, marj_yol, tsv_cikti):
    adaylar_yol = os.path.join(klasor, "adaylar.tsv")
    s = tsv_satirlar(adaylar_yol)
    baslik = [h.strip() for h in s[0]] if s else []
    if baslik not in (ADAY_ALANLAR, ADAY_ALANLAR + EK_ALANLAR):
        raise SystemExit("HATA: adaylar.tsv başlığı tam %d (ek alanlı %d) alan olmalı (trendyol_kontrol.py denetle)" % (len(ADAY_ALANLAR), len(ADAY_ALANLAR) + len(EK_ALANLAR)))
    mtime = datetime.date.fromtimestamp(os.path.getmtime(adaylar_yol)).isoformat()
    marj = {}
    if marj_yol and os.path.isfile(marj_yol):
        m = tsv_satirlar(marj_yol)
        for r in m[1:]:
            d = dict(zip(m[0], r))
            marj[d.get("urun", "").strip().lower()] = d
    sys.path.insert(0, BURADA)
    import trendyol_kontrol as bk
    n_yazilan = 0
    with open(tsv_cikti, "w", encoding="utf-8", newline="") as f:
        f.write("\t".join(ALANLAR) + "\n")
        for ham in s[1:]:
            r = dict.fromkeys(ADAY_ALANLAR + EK_ALANLAR, "")
            r.update(zip(baslik, [h.strip() for h in ham + [""] * (len(baslik) - len(ham))]))
            # only SAT goes to the user: SAT (decision or on_karar) + evidence file. Others (ELE, old IZLE, awaiting evidence) are not written.
            if bk.nihai(r, klasor) != "SAT":
                continue
            neden = r["neden"]
            km = re.match(r"^\s*SAT\s*[-–]\s*KO[SŞ]ULLU\s*(?:[:：]\s*(?P<eksik>.*?))?\s*$", r["karar"], re.I)  # old form -> SAT + note
            if km and (km.group("eksik") or "").strip() and "Kontrol et" not in neden:
                neden = (neden + " " if neden else "") + "Kontrol et: %s" % km.group("eksik").strip()
            puan = r["puan"].replace(".", ",")
            ilgi = ("%s yorum" % r["yorum"]) + ((" · " + puan) if puan else "") if r["yorum"] else ""
            yorum_sayi = re.sub(r"[.,\s]", "", r["yorum"])
            mr = marj.get(r["urun"].lower(), {})
            kat = (mr.get("carpan") or "").replace("hesaplanmadi", "")
            alan = [r["urun"], r["trendyol_link"], ilgi, yorum_sayi if yorum_sayi.isdigit() else "", r["alis_tl"],
                    r["onerilen_satis_tl"], "TRY", kat, "SAT", neden_kart(neden), "Trendyol",
                    r["okuma_tarihi"] if re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["okuma_tarihi"]) else mtime]
            f.write("\t".join(h.replace("\t", " ").replace("\n", " ") for h in alan) + "\n")
            n_yazilan += 1
    return n_yazilan


def main():
    arg = sys.argv[1:]
    marj = None
    if "--marj-sonuc" in arg:
        i = arg.index("--marj-sonuc")
        marj = arg[i + 1]
        del arg[i:i + 2]
    klasor = arg[0] if arg else os.path.join("is", "firsat", "trendyol")
    cikti = arg[1] if len(arg) > 1 else os.path.join(klasor, "urunler.xlsx")
    marj = marj or os.path.join(klasor, "marj-sonuc.tsv")
    if not os.path.isfile(os.path.join(klasor, "adaylar.tsv")):
        sys.exit("HATA: %s yok" % os.path.join(klasor, "adaylar.tsv"))
    with tempfile.TemporaryDirectory(prefix="trendyol_excel_") as d:
        urunler = os.path.join(d, "urunler.tsv")
        n = hazirla(klasor, marj, urunler)
        if n == 0:
            print("UYARI: kanıt dosyalı SAT yok: Ürünler sayfası boş yazılır (SAT bulunamadı); denetim kaydı gizli Ayrıntı sayfasında")
        r = subprocess.run([sys.executable, excel_yaz_yolu(), "--urunler", urunler, "--kaynak", "trendyol",
                            "--cikti", cikti, "--ayrinti", os.path.join(klasor, "adaylar.tsv"),
                            "--ayrinti-gizli", "--bos-izinli"])
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
