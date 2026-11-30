# -*- coding: utf-8 -*-
"""Shared paths for tests/builder: the subject under test is `plugins/zenit/skills/builder` (single source; the generator is gone)."""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
KOK = str(REPO / "plugins" / "zenit" / "skills" / "builder")
ASAMALAR = ["urun-analiz", "teklif", "marka", "metinler", "gorseller", "shopify-kurulum"]


def _coz(p):
    """Maps a relative path from the old generator layout (skills/<stage>/SKILL.md, src/core/<file>, src/tek/SKILL.md)
    to its counterpart in the generated builder folder.
    """
    p = tuple(p)
    if p[:1] == ("skills",):
        p = p[1:]
        if p[-1:] == ("SKILL.md",):
            p = p[:-1] + ("ASAMA.md",)
        return p
    if p[:2] == ("src", "tek"):
        return p[2:]
    if p[:2] == ("src", "ortak"):
        for s in ASAMALAR:  # a copy of the shared file lives in each stage's references/ folder (all byte-identical)
            y = os.path.join(KOK, s, "references", *p[2:])
            if os.path.isfile(y):
                return (s, "references") + p[2:]
    return p


def yol(*p):
    return os.path.join(KOK, *_coz(p))


def oku(*p):
    with open(yol(*p), encoding="utf-8") as f:
        return f.read()
