#!/usr/bin/env python3
"""env_check.py tests (pytest or directly: python3 env_check_test.py -> 0 if all passed).

Fake PATH: only the fake tools in the test folder are visible. No ffmpeg -> exit 2 and the right fix line;
all present -> exit 0; --izin-onerisi writes no file; ortam.json carries no path/personal data; unwritable folder -> exit 3.
Also runs on Windows (fake tool .cmd); seen on the first run in the CI matrix.
"""
import json
import os
import pathlib
import subprocess
import sys
import tempfile

BETIK = str(pathlib.Path(__file__).resolve().parents[4] / "plugins" / "zenit" / "skills" / "setup" / "scripts" / "env_check.py")
WIN = os.name == "nt"
HEPSI = ["python3", "py", "ffmpeg", "ffprobe", "node", "git", "bash"]


def sahte_arac(klasor, ad, cikti="v22.4.0"):
    if WIN:
        yol = os.path.join(klasor, ad + ".cmd")
        with open(yol, "w", encoding="utf-8") as f:
            f.write("@echo off\r\necho %s\r\n" % cikti)
    else:
        yol = os.path.join(klasor, ad)
        with open(yol, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\necho %s\n" % cikti)
        os.chmod(yol, 0o755)


def kos(araclar, proje, *args, node_surum="v22.4.0"):
    bin_klasor = tempfile.mkdtemp(prefix="sahte_bin_")
    for a in araclar:
        sahte_arac(bin_klasor, a, node_surum if a == "node" else "ok 1.0")
    env = {"PATH": bin_klasor, "ENV_CHECK_YEDEK_YOK": "1", "PYTHONUTF8": "1"}
    for k in ("SystemRoot", "TEMP", "TMP"):
        if os.environ.get(k):
            env[k] = os.environ[k]
    r = subprocess.run([sys.executable, BETIK, "--proje", proje, "--ortam", "claude", *args], capture_output=True, env=env)
    return r.returncode, r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")


def test_ffmpeg_yok_cikis_2_ve_dogru_satir():
    with tempfile.TemporaryDirectory() as d:
        rc, out = kos([a for a in HEPSI if a != "ffmpeg"], d)
        assert rc == 2, (rc, out)
        satir = [s for s in out.splitlines() if s.startswith("EKSİK:") and "ffmpeg yok" in s]
        assert len(satir) == 1, out
        assert ("winget install Gyan.FFmpeg" if WIN else "brew install ffmpeg") in satir[0] or sys.platform.startswith("linux"), satir
        veri = json.load(open(os.path.join(d, ".ekip", "ortam.json"), encoding="utf-8"))
        assert veri["araclar"]["ffmpeg"] is False and veri["araclar"]["ffprobe"] is True


def test_zenit_media_istege_bagli_eksik_sayilmaz():
    """zenit-media (HyperFrames plugin) is optional: a line is printed, a bool goes into the JSON, its absence does not change the exit code."""
    with tempfile.TemporaryDirectory() as d:
        rc, out = kos(HEPSI, d)
        assert rc == 0, (rc, out)
        assert "zenit-media (isteğe bağlı)" in out, out
        veri = json.load(open(os.path.join(d, ".ekip", "ortam.json"), encoding="utf-8"))
        assert isinstance(veri["istege_bagli"]["zenit_media"], bool)
        assert "zenit_media" not in veri["araclar"]
        assert not any("zenit-media" in s for s in veri["eksik"])


def test_hepsi_var_cikis_0():
    with tempfile.TemporaryDirectory() as d:
        rc, out = kos(HEPSI, d)
        assert rc == 0, (rc, out)
        assert "EKSİK" not in out
        veri = json.load(open(os.path.join(d, ".ekip", "ortam.json"), encoding="utf-8"))
        assert all(veri["araclar"][k] for k in ("ffmpeg", "ffprobe", "node", "git"))
        assert veri["ortam_turu"] == "claude" and veri["chrome_uzantisi"] == "kullanici-dogrulasin"


def test_eski_node_eksik_sayilir():
    with tempfile.TemporaryDirectory() as d:
        rc, out = kos(HEPSI, d, node_surum="v18.1.0")
        assert rc == 2 and "Node.js 22+" in out, (rc, out)


def test_ortam_json_yol_ve_kisisel_veri_tasimaz():
    with tempfile.TemporaryDirectory() as d:
        kos(HEPSI, d)
        ham = open(os.path.join(d, ".ekip", "ortam.json"), encoding="utf-8").read()
        for iz in (os.path.expanduser("~"), "sahte_bin_", d, "/Us" + "ers/", "C:" + "\\"):
            assert iz not in ham, iz


def test_izin_onerisi_yazmaz():
    with tempfile.TemporaryDirectory() as d:
        rc, out = kos([], d, "--izin-onerisi")
        assert rc == 0 and "YAZILMADI" in out and '"allow"' in out, out
        assert os.listdir(d) == [], os.listdir(d)


def test_yazilamayan_klasor_cikis_3():
    with tempfile.TemporaryDirectory() as d:
        dosya = os.path.join(d, "dosya")
        open(dosya, "w").close()
        rc, out = kos(HEPSI, os.path.join(dosya, "alt"))
        assert rc == 3 and "çalıştırılamadı" in out, (rc, out)


if __name__ == "__main__":
    kalan = 0
    for ad, fn in sorted((k, v) for k, v in globals().items() if k.startswith("test_") and callable(v)):
        try:
            fn()
            print("GEÇTİ " + ad)
        except AssertionError as ex:
            kalan += 1
            print("KALDI %s | %s" % (ad, str(ex)[:300]))
    print("TOPLAM: %d kaldı" % kalan)
    sys.exit(1 if kalan else 0)
