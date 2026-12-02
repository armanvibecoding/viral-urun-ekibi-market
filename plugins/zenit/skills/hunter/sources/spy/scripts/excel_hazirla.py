#!/usr/bin/env python3
"""excel_hazirla.py [PROJECT_FOLDER] [OUTPUT.xlsx] [--tsv sayfalar.tsv]

Spy preparer (0.4.0): is/meta/sayfalar.tsv -> shared-template Excel (3 sheets, 10 columns): is/meta/reklam-urunler.xlsx.
This script does only two things: prepares urunler.tsv, then calls core/tools/excel_writer.py as a subprocess and returns its exit code as is.
Decision mapping: OLCEKLENIYOR -> IZLE (reason: "enters the Hunter mapping"), ESKI-KAZANAN -> ELE, TEST and BILINMIYOR only in the Ayrinti sheet.
Spy never writes SAT (this skill has no sales evidence). Interest = "N ads, G days".
Exit: same as excel_writer.py (0 OK, 1 data error, 2 usage, 3 openpyxl missing).
"""
import csv
import datetime
import os
import re
import subprocess
import sys
import tempfile

BURADA = os.path.dirname(os.path.abspath(__file__))
ALANLAR = ["urun", "link", "ilgi", "ilgi_sayi", "alis", "satis", "para", "marj_kat", "karar", "neden", "kaynak", "tarih"]
KARAR = {"OLCEKLENIYOR": "İZLE", "ESKI-KAZANAN": "ELE"}
GORUNMUYOR = {"", "görünmüyor", "gorunmuyor", "-"}
NEDEN_MAX = 140


def excel_yaz_yolu():
    adaylar = [os.path.join(BURADA, "..", "..", "..", "..", "..", "core", "tools", "excel_writer.py"),
               os.path.join(BURADA, "..", "..", "..", "..", "ekip-bilgi", "references", "tools", "excel_writer.py"),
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


def tam_sayi(s):
    s = (s or "").strip()
    return int(s) if re.fullmatch(r"\d+", s) else None


def hazirla(tsv_girdi, tsv_cikti):
    mtime = datetime.date.fromtimestamp(os.path.getmtime(tsv_girdi)).isoformat()
    with open(tsv_girdi, encoding="utf-8-sig", newline="") as f:
        satirlar = list(csv.DictReader(f, delimiter="\t"))
    yazilan = 0
    with open(tsv_cikti, "w", encoding="utf-8", newline="") as f:
        f.write("\t".join(ALANLAR) + "\n")
        for r in satirlar:
            etiket = (r.get("etiket") or "").strip().upper()
            if etiket not in KARAR:
                continue
            birim = (r.get("birim") or "").strip()
            ad = (r.get("sayfa_adi") or "").strip() or birim
            link = "https://" + birim if re.match(r"^[\w.-]+\.[a-z]{2,}$", birim, re.I) else ""
            n = tam_sayi(r.get("reklam_sayisi"))
            gun = tam_sayi(r.get("max_aktif_gun"))
            parcalar = []
            if n is not None:
                parcalar.append("%d reklam" % n)
            if gun is not None:
                parcalar.append("%d gün" % gun)
            bolge = " · ".join(x for x in ((r.get("ulke") or "").strip(), (r.get("nis") or "").strip()) if x)
            if etiket == "OLCEKLENIYOR":
                neden = "%s: %s aktif reklam; Hunter eşlemesine girer." % (bolge, " ".join(parcalar[:1]) or "reklam sayısı görünmüyor")
                if gun is not None:
                    neden = "%s: %s, en uzun %d gün; Hunter eşlemesine girer." % (bolge, " ".join(parcalar[:1]) or "reklam", gun)
            else:
                neden = "%s: eski kazanan (>180 gün), yeni dalga değil." % bolge
            tarih = (r.get("son_okuma") or "").strip()
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", tarih):
                tarih = mtime
            alan = [ad, link, " · ".join(parcalar), "" if n is None else str(n), "", "", "", "", KARAR[etiket],
                    kisalt(neden.replace("\t", " ").lstrip(": ")), "Meta reklam", tarih]
            f.write("\t".join(h.replace("\t", " ").replace("\n", " ") for h in alan) + "\n")
            yazilan += 1
    return yazilan


def main():
    arg = sys.argv[1:]
    tsv = None
    if "--tsv" in arg:
        i = arg.index("--tsv")
        tsv = arg[i + 1]
        del arg[i:i + 2]
    proje = arg[0] if len(arg) > 0 else os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    meta = os.path.join(proje, "is", "meta")
    cikti = arg[1] if len(arg) > 1 else os.path.join(meta, "reklam-urunler.xlsx")
    tsv = tsv or os.path.join(meta, "sayfalar.tsv")
    if not os.path.exists(tsv):
        sys.exit("HATA: %s yok — önce meta_kayit.py ile sayfa kaydı üret" % tsv)
    with tempfile.TemporaryDirectory(prefix="spy_excel_") as d:
        urunler = os.path.join(d, "urunler.tsv")
        if hazirla(tsv, urunler) == 0:
            print("HATA: OLCEKLENIYOR ya da ESKI-KAZANAN etiketli sayfa yok (TEST ve BILINMIYOR Excel'e girmez); önce kazanan_puan.py")
            return 1
        r = subprocess.run([sys.executable, excel_yaz_yolu(), "--urunler", urunler, "--kaynak", "spy",
                            "--cikti", cikti, "--ayrinti", tsv])
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
