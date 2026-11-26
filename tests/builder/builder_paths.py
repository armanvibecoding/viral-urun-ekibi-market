# -*- coding: utf-8 -*-
"""tests/builder ortak yolları: denetlenen şey `plugins/viral-urun-ekibi/skills/builder` (tek kaynak; üretici kalktı)."""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
KOK = str(REPO / "plugins" / "viral-urun-ekibi" / "skills" / "builder")
ASAMALAR = ["urun-analiz", "teklif", "marka", "metinler", "gorseller", "shopify-kurulum"]


def _coz(p):
    """Eski üretici düzenindeki göreli yolu (skills/<aşama>/SKILL.md, src/ortak/<dosya>, src/tek/SKILL.md)
    üretilen builder klasöründeki karşılığına çevirir."""
    p = tuple(p)
    if p[:1] == ("skills",):
        p = p[1:]
        if p[-1:] == ("SKILL.md",):
            p = p[:-1] + ("ASAMA.md",)
        return p
    if p[:2] == ("src", "tek"):
        return p[2:]
    if p[:2] == ("src", "ortak"):
        for s in ASAMALAR:  # ortak dosyanın kopyası aşamaların references/ klasörlerinde durur (hepsi birebir aynı)
            y = os.path.join(KOK, s, "references", *p[2:])
            if os.path.isfile(y):
                return (s, "references") + p[2:]
    return p


def yol(*p):
    return os.path.join(KOK, *_coz(p))


def oku(*p):
    with open(yol(*p), encoding="utf-8") as f:
        return f.read()
