#!/usr/bin/env python3
"""Break test for hooks/durum-yukle.py (output JSON: hookSpecificOutput.additionalContext; inside the constitution text): at session start 'Eklenti surumu: <plugin.json version>' is written; 'bilinmiyor' if plugin.json is missing;
the old '0.4.0 NAME CHANGE' line is gone. Exit 0 = all passed.
"""
import json
import os
import subprocess
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EKLENTI = os.path.join(KOK, "plugins", "zenit")
HOOK = os.path.join(EKLENTI, "hooks", "durum-yukle.py")
sonuc = []


def t(ad, ok, ayrinti=""):
    sonuc.append(bool(ok))
    print(("GEÇTİ " if ok else "KALDI ") + ad + ("" if ok else " | " + str(ayrinti)[:300]))


def kos(kok, proje):
    env = dict(os.environ, CLAUDE_PLUGIN_ROOT=kok, CLAUDE_PROJECT_DIR=proje)
    ham = subprocess.run([sys.executable, HOOK], capture_output=True, env=env).stdout.decode("utf-8")
    return json.loads(ham)["hookSpecificOutput"]["additionalContext"]


with tempfile.TemporaryDirectory() as d:
    surum = json.load(open(os.path.join(EKLENTI, ".claude-plugin", "plugin.json"), encoding="utf-8"))["version"]
    c = kos(EKLENTI, d)
    t("sürüm satırı plugin.json sürümünü (%s) yazar" % surum, "Eklenti sürümü: %s " % surum in c, c)
    t("güncelleme uyarısı: ChatGPT zip'i elle güncellenir", "ChatGPT zip" in c and "elle" in c, c)
    t("eski '0.4.0' AD DEĞİŞİKLİĞİ satırı kalktı", "AD DEĞİŞİKLİĞİ" not in c and "0.4.0" not in c, c)
    # break: if the version file differs the output changes (read from the file, not fixed text)
    sahte = os.path.join(d, "sahte")
    os.makedirs(os.path.join(sahte, ".claude-plugin"))
    json.dump({"name": "x", "version": "9.8.7"}, open(os.path.join(sahte, ".claude-plugin", "plugin.json"), "w"))
    t("KIRMA sürüm dosyadan okunur (sahte 9.8.7)", "Eklenti sürümü: 9.8.7 " in kos(sahte, d))
    t("KIRMA plugin.json yoksa 'bilinmiyor' (uydurma sürüm yok)", "Eklenti sürümü: bilinmiyor " in kos(os.path.join(d, "yok"), d))
kalan = sonuc.count(False)
print("TOPLAM: %d test, %d kaldı" % (len(sonuc), kalan))
sys.exit(1 if kalan else 0)
