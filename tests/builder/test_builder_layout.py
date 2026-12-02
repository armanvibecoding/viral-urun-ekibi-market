# -*- coding: utf-8 -*-
"""Builder skill (single-package layout): one SKILL.md at the root, valid YAML, router paths exist,
stage files are ASAMA.md (no frontmatter), LF, size. The counterpart of the old generator test (which built a zip) that checks the folder directly.
"""
import os
import re
import unittest

import yaml

from builder_paths import ASAMALAR, KOK

SKILL_MAX_BAYT = 5120
DESC_MAX = 1024
METIN_UZANTI = (".md", ".py", ".json", ".yaml", ".yml", ".txt")


def router_yollari(metin):
    out = []
    for t in re.findall(r"`([^`\s]+)`", metin):
        if any(c in t for c in "<>*…"):
            continue
        if "/" in t and t.split("/")[0] in ASAMALAR + ["agents"]:
            out.append(t)
    return out


def dosyalar():
    for k, _, fs in os.walk(KOK):
        if "__pycache__" in k:
            continue
        for f in fs:
            yield os.path.join(k, f)


class BuilderDuzeni(unittest.TestCase):
    def test_kokte_tek_skill_md(self):
        skill = [os.path.relpath(p, KOK) for p in dosyalar() if os.path.basename(p) == "SKILL.md"]
        self.assertEqual(skill, ["SKILL.md"])

    def test_router_yaml_ve_boyut(self):
        p = os.path.join(KOK, "SKILL.md")
        metin = open(p, encoding="utf-8").read()
        self.assertLessEqual(os.path.getsize(p), SKILL_MAX_BAYT)
        m = re.match(r"^---\n(.*?)\n---\n", metin, re.S)
        self.assertIsNotNone(m)
        fm = yaml.safe_load(m.group(1))
        self.assertEqual(fm["name"], "builder")
        self.assertIsInstance(fm["description"], str)
        self.assertLessEqual(len(fm["description"]), DESC_MAX)
        self.assertIn("mağaza kur", fm["description"].lower())

    def test_asama_dosyalari(self):
        for ad in ASAMALAR:
            with self.subTest(ad):
                p = os.path.join(KOK, ad, "ASAMA.md")
                m = open(p, encoding="utf-8").read()
                self.assertFalse(m.startswith("---"), "ASAMA.md frontmatter'sız olmalı")
                self.assertLessEqual(os.path.getsize(p), SKILL_MAX_BAYT)
                self.assertTrue(os.path.isfile(os.path.join(KOK, ad, "references", "01-kurallar.md")))

    def test_router_yollari_var(self):
        metin = open(os.path.join(KOK, "SKILL.md"), encoding="utf-8").read()
        yollar = router_yollari(metin)
        self.assertTrue(yollar)
        for ad in ASAMALAR:
            self.assertIn("%s/ASAMA.md" % ad, yollar)
        for t in yollar:
            with self.subTest(t):
                self.assertTrue(os.path.exists(os.path.join(KOK, t.rstrip("/"))))

    def test_asamalarin_andigi_dosyalar_var(self):
        for ad in ASAMALAR:
            m = open(os.path.join(KOK, ad, "ASAMA.md"), encoding="utf-8").read()
            for klasor in ("references", "scripts"):
                for f in sorted(set(re.findall(klasor + r"/([A-Za-z0-9_.\-]+\.[a-z]+)", m))):
                    with self.subTest("%s/%s/%s" % (ad, klasor, f)):
                        self.assertTrue(os.path.isfile(os.path.join(KOK, ad, klasor, f)))

    def test_betikler_ve_varliklar(self):
        for p in ("shopify-kurulum/scripts/t4_yama.py", "shopify-kurulum/scripts/ayar-sozlugu.json",
                  "gorseller/scripts/duzelt.py", "gorseller/scripts/sablon.py",
                  "gorseller/assets/fonts/Anton-Regular.ttf", "shopify-kurulum/references/tema.json"):
            self.assertTrue(os.path.isfile(os.path.join(KOK, p)), p)

    def test_lf_ve_agents_yok(self):
        for p in dosyalar():
            if p.endswith(METIN_UZANTI):
                with open(p, "rb") as h:
                    self.assertNotIn(b"\r", h.read(), p)
        self.assertFalse(os.path.exists(os.path.join(KOK, "agents")))


if __name__ == "__main__":
    unittest.main()
