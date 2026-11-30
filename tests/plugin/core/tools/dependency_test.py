#!/usr/bin/env python3
"""numpy/Pillow guarded-import break test: when the package is missing the script prints
"kurulum eksik: ... pip install ..." (setup missing) and exits 3 instead of a raw ImportError; with the package present (real environment) this message does not appear.
Exit 0 = all passed."""
import os
import subprocess
import sys
import tempfile

import pathlib
KOK = str(pathlib.Path(__file__).resolve().parents[4] / "plugins" / "zenit")
# (script, which missing package must make it fail)
BETIKLER = [
    ("skills/studio/scripts/ekran_tasi.py", "numpy"), ("skills/studio/scripts/ses_olc.py", "numpy"),
    ("skills/studio/scripts/hizli_kurgu.py", "PIL"), ("skills/studio/scripts/hikaye/ses.py", "numpy"),
    ("skills/studio/scripts/hikaye/sfx/sentez.py", "numpy"), ("skills/studio/scripts/hikaye/kes.py", "numpy"),
    ("skills/studio/scripts/hikaye/pano.py", "PIL"), ("skills/studio/scripts/ses_tasarla.py", "numpy"),
    ("skills/studio/scripts/kurgu_kontrol.py", "numpy"), ("skills/builder/gorseller/scripts/duzelt.py", "PIL"),
    ("skills/builder/gorseller/scripts/sablon.py", "PIL"), ("skills/studio/hf-templates/muzik_sentez.py", "numpy"),
]
sonuc = []
SFX_TMP = tempfile.mkdtemp(prefix="bagimlilik_sfx_")


def t(ad, ok, ayrinti=""):
    sonuc.append(bool(ok))
    print(("GEÇTİ " if ok else "KALDI ") + ad + ("" if ok else " | " + str(ayrinti)[:300]))


def kos(betik, pythonpath=None):
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env["SFX_CIKTI"] = SFX_TMP  # sentez.py runs without arguments and writes a wav: into a temp folder, not the repo
    if pythonpath:
        env["PYTHONPATH"] = pythonpath
    return subprocess.run([sys.executable, os.path.join(KOK, betik), "--yardim-yok"], capture_output=True, text=True,
                          env=env, cwd=tempfile.gettempdir(), timeout=60)


with tempfile.TemporaryDirectory() as d:
    # fake modules that hide the package: ImportError at import time
    for ad in ("numpy", "PIL"):
        os.makedirs(os.path.join(d, ad))
        with open(os.path.join(d, ad, "__init__.py"), "w") as f:
            f.write("raise ImportError('gizli test', name=%r)\n" % ad)
    for betik, paket in BETIKLER:
        r = kos(betik, d)
        cikti = r.stdout + r.stderr
        t("KIRMA %s: %s yok -> çıkış 3 + 'kurulum eksik' + pip komutu, ham Traceback yok" % (betik.split("/")[-1], paket),
          r.returncode == 3 and "kurulum eksik" in cikti and "pip install" in cikti and "Traceback" not in cikti,
          "çıkış %d: %s" % (r.returncode, cikti))
        r2 = kos(betik)
        t("paket varken %s 'kurulum eksik' demez" % betik.split("/")[-1], "kurulum eksik" not in r2.stdout + r2.stderr,
          r2.stdout + r2.stderr)
import shutil
shutil.rmtree(SFX_TMP, ignore_errors=True)
kalan = sonuc.count(False)
print("TOPLAM: %d test, %d kaldı" % (len(sonuc), kalan))
sys.exit(1 if kalan else 0)
