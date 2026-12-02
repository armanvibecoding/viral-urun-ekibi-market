# -*- coding: utf-8 -*-
"""Reads text inside an image with OCR and compares it with the expected text (image QA, gate K2).

  python scripts/ocr_kontrol.py <image> <expected.txt | "line1|line2"> [--dil tr|en] [--json]

Expected: each line is one text item (headline lines can be written separately). Comparison is case-insensitive but SENSITIVE to
Turkish letters (dotted vs dotless I, s vs s-cedilla ...). Exit code: 0 = all items found and no extra text, 1 = missing/wrong item or
extra text, 2 = OCR did not run or Turkish letters could not be verified (olculemedi; no error).

Engine (mixed): RapidOCR is the main reader (strong on small and light/dark text) but its Chinese/English model reads the Turkish capital
letters with diacritics as plain Latin I/O/S/G/U/C. So an item with Turkish letters is verified exactly with Tesseract 5 + `tur` data (the
language data folder is given via the `OCR_TESSDATA` environment variable; else `TESSDATA_PREFIX`). Without Tesseract that item stays "gozle" (by eye).
Matching (break test in ARAC-OCR.md): for Latin text (an item with no Turkish special letters) EXACT - the normalized expected text must
appear verbatim in the read line (whitespace and O/0 differences ignored); 1 letter missing/extra/different = error (the old 90% similarity
let "KLEBEBLAT ABZIEHN" and "ANZIEHEN" pass). A Turkish-letter item is exact in Tesseract; without Tesseract it stays "gozle" and the result
is OLCULEMEDI, not KALDI (exit 2): no real typo was found, it could not be measured.
A RapidOCR line of >= 3 letters that matches nothing expected is "extra text" (e.g. a logo carried over from the input photo).
"""
import argparse
import difflib
import json
import os
import re
import sys
import unicodedata

TR_UST = str.maketrans({"i": "İ", "ı": "I"})


def tr_upper(s):
    return s.translate(TR_UST).upper()


def norm(s, dil):
    s = unicodedata.normalize("NFC", s)
    s = tr_upper(s) if dil == "tr" else s.upper()
    s = re.sub(r"[\"“”'’`]", "", s)
    s = re.sub(r"[·•∙⋅|]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def ocr_satirlar(yol, buyut=False):
    """buyut=False: whole image in one pass. buyut=True: 5 overlapping horizontal strips, each 2x
    (small-print technical lines were not detected on the full image; measured on a customer gallery)."""
    import numpy as np
    import cv2
    from rapidocr_onnxruntime import RapidOCR
    im = cv2.imdecode(np.fromfile(yol, dtype=np.uint8), cv2.IMREAD_COLOR)
    if im is None:
        raise RuntimeError("görsel okunamadı")
    ocr = RapidOCR()
    out = []
    h = im.shape[0]
    parcalar = [(0, h)] if not buyut else [(max(0, int(i * h / 5 - h * 0.04)), min(h, int((i + 1) * h / 5 + h * 0.04))) for i in range(5)]
    for y0, y1 in parcalar:
        kaynak = im[y0:y1]
        olcek = 2 if buyut else 1
        if buyut:
            kaynak = cv2.resize(kaynak, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        for kutu, metin, guven in (ocr(kaynak)[0] or []):
            if float(guven) >= 0.5:
                out.append({"metin": metin, "guven": round(float(guven), 2), "kutu": [[int(x / olcek), int(y / olcek + y0)] for x, y in kutu]})
    return out, im


TESS_EXE = [os.environ.get("OCR_TESSERACT", ""), "tesseract"]


def tesseract_bul(dil):
    import shutil
    exe = next((e for e in TESS_EXE if e and (os.path.exists(e) or shutil.which(e))), None)
    dd = os.environ.get("OCR_TESSDATA") or os.environ.get("TESSDATA_PREFIX") or ""
    gerek = ["tur", "eng"] if dil == "tr" else ["eng"]
    if exe and all(os.path.exists(os.path.join(dd, g + ".traineddata")) for g in gerek):
        return exe, dd, "+".join(gerek)
    return None


def tesseract_satirlar(yol, motor, buyut=False):
    import subprocess
    import tempfile
    from PIL import Image
    exe, dd, lang = motor
    kaynak = yol
    with tempfile.TemporaryDirectory() as t:
        if buyut:
            im = Image.open(yol).convert("RGB")
            im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
            kaynak = os.path.join(t, "b.png")
            im.save(kaynak)
        r = subprocess.run([exe, kaynak, "stdout", "-l", lang, "--tessdata-dir", dd, "--psm", "11"],
                           capture_output=True, text=True, encoding="utf-8")
    return [{"metin": l.strip(), "guven": None, "kutu": None} for l in r.stdout.splitlines() if l.strip()]


def yeniden_oku(im, kutu):
    import cv2
    from rapidocr_onnxruntime import RapidOCR
    xs = [p[0] for p in kutu]
    ys = [p[1] for p in kutu]
    h, w = im.shape[:2]
    pad = 12
    k = im[max(0, min(ys) - pad):min(h, max(ys) + pad), max(0, min(xs) - pad):min(w, max(xs) + pad)]
    k = cv2.resize(k, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    r = RapidOCR()(k)[0] or []
    return " ".join(m for _, m, g in r if float(g) >= 0.5)


def oran_hesap(nb, o):
    # OCR's O/0 confusion is not a typo (both map to O)
    nb, o = nb.replace("0", "O"), o.replace("0", "O")
    r = difflib.SequenceMatcher(None, nb, o).ratio()
    r = max(r, difflib.SequenceMatcher(None, nb.replace(" ", ""), o.replace(" ", "")).ratio())
    if nb and (nb in o or nb.replace(" ", "") in o.replace(" ", "")):
        r = 1.0
    return r


def birebir(nb, o):
    """Latin text: the normalized expected text appears EXACTLY in the read line (whitespace and O/0 ignored). Returns ratio 1.0 or 0.0."""
    a, b = nb.replace("0", "O").replace(" ", ""), o.replace("0", "O").replace(" ", "")
    return 1.0 if a and a in b else 0.0


TR_OZEL = set("İıŞşĞğÜüÖöÇçÂâÎîÛû")  # circumflex vowels too (RapidOCR cannot read them)


def latin(b):
    return not (set(b) & TR_OZEL)
KATLA = str.maketrans("İIŞĞÜÖÇÂÎÛ", "IISGUOCAIU")


def katla(s):
    return s.translate(KATLA)


def en_iyi(nb, on, kati=False):
    en, en_i = 0.0, None
    for i, o in enumerate(on):
        r = birebir(nb, o) if kati else oran_hesap(nb, o)
        if r > en:
            en, en_i = r, i
    return en, en_i


def kontrol(yol, beklenen, dil):
    """Mixed: RapidOCR is the main reader (strong on small light/dark text, cannot see Turkish letters); Tesseract `tur`
    verifies only items with Turkish letters exactly. A Turkish-letter item stays "gozle" if Tesseract is missing or
    cannot read it (not counted as passed)."""
    satirlar, im = ocr_satirlar(yol)
    on = [norm(s["metin"], dil) for s in satirlar]
    eksik = [b for b in beklenen if en_iyi(katla(norm(b, dil)), [katla(o) for o in on], latin(b))[0] < (0.999 if latin(b) else 0.90)]
    if eksik:  # small print: second pass on 2x enlarged strips
        ek, _ = ocr_satirlar(yol, buyut=True)
        satirlar = satirlar + [dict(x, ek=True) for x in ek if norm(x["metin"], dil) not in on]
        on = [norm(s["metin"], dil) for s in satirlar]
    motor = tesseract_bul(dil) if dil == "tr" else None
    ton = []
    if motor and any(set(b) & TR_OZEL for b in beklenen):
        ton = [norm(x["metin"], dil) for x in tesseract_satirlar(yol, motor) + tesseract_satirlar(yol, motor, buyut=True)]
    kullanilan = set()
    sonuc = []
    for b in beklenen:
        nb = norm(b, dil)
        kati = latin(b)
        esik = 0.999 if kati else 0.90
        en, en_i = en_iyi(katla(nb), [katla(o) for o in on], kati)
        okunan = satirlar[en_i]["metin"] if en_i is not None else ""
        if kati and en < esik:  # not found exactly: still mark the most similar line as used (so it is not counted as extra text)
            _, yakin = en_iyi(katla(nb), [katla(o) for o in on])
            if yakin is not None:
                en_i = yakin
                okunan = satirlar[en_i]["metin"]
        if not en >= esik and en_i is not None and satirlar[en_i]["kutu"]:
            ikinci = yeniden_oku(im, satirlar[en_i]["kutu"])
            r2 = (birebir if kati else oran_hesap)(katla(nb), katla(norm(ikinci, dil)))
            if r2 > en:
                en, okunan = r2, ikinci
        if en_i is not None and (en >= 0.6 or kati):
            kullanilan.add(en_i)
        durum = "tamam" if en >= esik else "hata"
        if durum == "tamam" and dil == "tr" and set(b) & TR_OZEL:
            # Turkish letter: RapidOCR cannot see it; Tesseract must read it exactly
            t_en, t_i = en_iyi(nb, ton) if ton else (0.0, None)
            if t_en >= 0.999:
                okunan = okunan + " | tesseract: " + ton[t_i]
            elif ton and t_i is not None and en_iyi(katla(nb), [katla(ton[t_i])])[0] >= 0.999:
                durum, okunan = "hata", "tesseract: " + ton[t_i]  # letters are the same, the Turkish letter differs = typo
            else:
                durum = "gozle"
        oran_g = en if not kati else (1.0 if durum == "tamam" else round(oran_hesap(katla(nb), katla(norm(okunan.split(" | ")[0], dil))), 2) if okunan else 0.0)
        sonuc.append({"beklenen": b, "okunan": okunan, "oran": round(oran_g, 2), "tamam": durum == "tamam", "durum": durum})
    nbs = [katla(norm(b, dil)) for b in beklenen]
    fazla = []
    for i in range(len(satirlar)):
        if satirlar[i].get("ek"):
            continue  # strip-pass lines only serve to find missing items; a strip edge produces half lines
        if i in kullanilan or len(re.sub(r"[^\w]", "", satirlar[i]["metin"])) < 3:
            continue
        o = katla(on[i])
        if max(oran_hesap(nb, o) for nb in nbs) >= 0.8 or any(o in nb for nb in nbs):
            continue
        fazla.append(satirlar[i]["metin"])
    return sonuc, fazla, "rapidocr" + (" + tesseract " + motor[2] if ton else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gorsel")
    ap.add_argument("beklenen")
    ap.add_argument("--dil", default="tr", choices=["tr", "en"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if os.path.exists(a.beklenen):
        beklenen = [s.strip() for s in open(a.beklenen, encoding="utf-8") if s.strip()]
    else:
        beklenen = [s.strip() for s in a.beklenen.split("|") if s.strip()]
    try:
        sonuc, fazla, motor = kontrol(a.gorsel, beklenen, a.dil)
    except Exception as e:
        print("OCR çalışmadı:", e)
        return 2
    gecti = all(s["tamam"] for s in sonuc) and not fazla
    hata_var = bool(fazla) or any(s["durum"] == "hata" for s in sonuc)
    olculemedi = not hata_var and any(s["durum"] == "gozle" for s in sonuc)  # only Turkish letters could not be verified: olculemedi, not KALDI
    if a.json:
        print(json.dumps({"gecti": gecti, "motor": motor, "ogeler": sonuc, "fazla": fazla}, ensure_ascii=False, indent=1))
    else:
        for s in sonuc:
            isaret = {"tamam": "✅", "hata": "❌", "gozle": "👁 gözle (Türkçe harf doğrulanamadı)"}[s["durum"]]
            print(isaret, f"{s['oran']:.2f}", "beklenen:", s["beklenen"], "| okunan:", s["okunan"])
        for f in fazla:
            print("❌ fazla yazı:", f)
        print("motor:", motor)
        if "tesseract" not in motor and a.dil == "tr" and any(x["durum"] == "gozle" for x in sonuc):
            print("UYARI: RapidOCR Türkçe harfleri (İ Ö Ş Ğ Ü Ç) ayırt etmez; Türkçe harf kontrolü gözle yapılmalı ya da Tesseract tur kurulmalı.")
        print("K2", "GEÇTİ" if gecti else ("OLCULEMEDI (Türkçe harf doğrulanamadı; yazım hatası bulunmadı, geçti de sayılmaz)" if olculemedi
                                              else "KALDI (❌ öğeleri gözle doğrula: küçük puntoda OCR yanılabilir)"))
    return 0 if gecti else (2 if olculemedi else 1)


if __name__ == "__main__":
    sys.exit(main())
