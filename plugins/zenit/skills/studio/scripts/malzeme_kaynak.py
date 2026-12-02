#!/usr/bin/env python3
"""Material source and license record (KAYNAK.tsv): clip <-> source matching and license status. Gates use this module
(kurgu_kontrol `malzeme` rule, kapi.py yayin `lisans@V`). The record is kept by the owner/leader; the decision is the owner's, the record is at the gate.

KAYNAK.tsv (tab separated, first line is the header; lines starting with `#` are ignored). Columns:
  vaka, dosya, kaynak, cekim, kullanilacak_aralik, not          (old columns; `dosya` is the matching key)
  lisans    kurucu (owner's own shot) | uretim (produced by us: Flow/ChatGPT) | stok (licensed stock, LISANS.md) |
            yazili (seller/supplier written commercial permission) | empty/yok/sinav-ici = unlicensed
  kullanim  sinav | yayin   (only material marked `yayin` goes to release)
  yapay_mi  evet | hayir    (is the supplier video AI-generated; `evet` + license != uretim = not real product footage)
  bakildi   YYYY-MM-DD      (the last day the source's existence and license text were checked)
An empty column = KALDI (at the release gate). If an old file has none of these columns, all are treated as empty.
"""
import csv
import os
import re

URUN_TURLERI = ("urun", "urun_elde", "telefon", "sokum")   # clip kinds that show the product itself (klip_etiket.json `tur`)
LISANS_TAMAM = ("kurucu", "uretim", "stok", "yazili")


def bul(baslangic, acik=None):
    """KAYNAK.tsv path: the one given explicitly, else going up from the start folder (at most 6 levels) KAYNAK.tsv, tedarikci/ or malzeme/. None if absent."""
    if acik:
        return acik if os.path.isfile(acik) else None
    d = os.path.abspath(baslangic if os.path.isdir(baslangic) else os.path.dirname(baslangic))
    for _ in range(7):
        for alt in ("", "tedarikci", "malzeme"):
            y = os.path.join(d, alt, "KAYNAK.tsv")
            if os.path.isfile(y):
                return y
        ust = os.path.dirname(d)
        if ust == d:
            break
        d = ust
    return None


def oku(yol):
    with open(yol, encoding="utf-8-sig", newline="") as f:
        satirlar = [s for s in f if s.strip() and not s.lstrip().startswith("#")]
    return [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(satirlar, delimiter="\t")]


def esle(satirlar, metin, vaka=None):
    """Links the label's source text (e.g. "supplier listing video ae-3256812808567181.mp4 17.6s") to KAYNAK.tsv rows.
    A row matches if its file-name column (with or without extension) appears in the text. If `vaka` is a case name in KAYNAK.tsv, only that case's
    rows count (another case's clip = wrong product).
    """
    m = (metin or "").lower()
    vakalar = {s.get("vaka", "") for s in satirlar}
    havuz = [s for s in satirlar if not (vaka and vaka in vakalar) or s.get("vaka") == vaka]
    out = []
    for s in havuz:
        d = s.get("dosya", "").lower()
        if d and (d in m or os.path.splitext(d)[0] in m):
            out.append(s)
    return out


def kullanilabilir(satir):
    return not re.match(r"\s*kullanma", satir.get("kullanilacak_aralik", ""), re.I)


def lisans_sorunu(satir):
    """License gaps for release (empty list = ok)."""
    s = []
    if satir.get("lisans", "").lower() not in LISANS_TAMAM:
        s.append("lisans %s (kurucu|uretim|stok|yazili olmalı)" % (satir.get("lisans") or "boş"))
    if satir.get("kullanim", "").lower() != "yayin":
        s.append("kullanim %s (yayin olmalı)" % (satir.get("kullanim") or "boş"))
    if satir.get("yapay_mi", "").lower() not in ("evet", "hayir", "hayır"):
        s.append("yapay_mi boş")
    if not satir.get("bakildi"):
        s.append("bakildi boş")
    return s


def klip_kaynaklari(ayar, etiketler, klasor_vaka=None, satirlar=None):
    """[(clip name, kind, source text, [matching rows])], only product-kind clips. ayar: hizli_kurgu config (dict)."""
    out, gorulen = [], set()
    for p in ayar.get("planlar", []):
        if not isinstance(p, dict):
            continue
        ad = os.path.splitext(os.path.basename(p["klip"]))[0]
        if ad in gorulen:
            continue
        gorulen.add(ad)
        e = etiketler.get(ad) or {}
        if e.get("tur") in URUN_TURLERI:
            metin = e.get("malzeme") or e.get("kaynak") or ""
            out.append((ad, e["tur"], metin, esle(satirlar or [], metin, klasor_vaka)))
    return out
