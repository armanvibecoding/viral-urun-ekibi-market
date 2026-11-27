#!/usr/bin/env python3
"""radar/scripts/liste.py testleri (eski baslat/platform/kontrol/ekle .sh betiklerinin Python karşılığı; çıktı ve çıkış kodları aynı).
pytest ya da doğrudan: python3 liste_test.py → 0 hepsi geçti."""
import os
import pathlib
import subprocess
import sys
import tempfile

BETIK = str(pathlib.Path(__file__).resolve().parents[6] / "plugins" / "viral-urun-ekibi" / "skills" / "hunter" / "sources" / "radar" / "scripts" / "liste.py")
SATIR = "Ürün A | @hesapA | 1M|20K|marka değil|site 10€|AL|iyi"


def kos(proje, *args, env=None):
    e = dict(os.environ, CLAUDE_PROJECT_DIR=proje, PYTHONUTF8="1")
    e.pop("MOD", None)
    e.pop("ZORLA", None)
    e.update(env or {})
    r = subprocess.run([sys.executable, BETIK, *args], capture_output=True, env=e)
    return r.returncode, r.stdout.decode("utf-8"), r.stderr.decode("utf-8")


def test_baslat_dosyalari_kurar_ve_tekrarinda_dokunmaz():
    with tempfile.TemporaryDirectory() as d:
        rc, out, _ = kos(d, "baslat")
        assert rc == 0 and "(0 ürün kayıtlı)" in out, out
        for y in ("is/kesfet/urunler.md", "is/kesfet/rakipler.md", "is/kesfet/marka-skorlari.md", "is/kesfet/DURUM.md", ".ekip/DURUM.md", ".ekip/KARARLAR.md", ".ekip/DERSLER.md"):
            assert os.path.isfile(os.path.join(d, *y.split("/"))), y
        f = os.path.join(d, "is", "kesfet", "urunler.md")
        open(f, "a", encoding="utf-8").write("| 1 | a | @b | 1 | 2 | 3 | 4 | AL | n |\n")
        rc, out, _ = kos(d, "baslat")
        assert "(1 ürün kayıtlı)" in out and sum(1 for s in open(f, encoding="utf-8").read().splitlines() if s.startswith("| 1 |")) == 1


def test_ekle_numaralar_ve_hesap_tekrarini_reddeder():
    with tempfile.TemporaryDirectory() as d:
        kos(d, "baslat")
        rc, out, _ = kos(d, "ekle", SATIR)
        assert rc == 0 and out.strip() == "#1 eklendi", (rc, out)
        son = open(os.path.join(d, "is", "kesfet", "urunler.md"), encoding="utf-8").read().splitlines()[-1]
        assert son == "| 1 | Ürün A | @hesapA | 1M | 20K | marka değil | site 10€ | AL | iyi |", son
        rc, out, _ = kos(d, "ekle", "x|@HESAPA|1|2|3|4|ELE|n")
        assert rc == 3 and out.startswith("VAR — @HESAPA zaten listede"), (rc, out)
        rc, out, _ = kos(d, "ekle", "y|@hesapa|1|2|3|4|YEDEK x|n", env={"ZORLA": "1"})
        assert rc == 0 and out.strip() == "#2 eklendi", out


def test_ekle_hatali_girdi_cikis_2():
    with tempfile.TemporaryDirectory() as d:
        assert kos(d, "ekle", SATIR)[0] == 2  # baslat yok
        kos(d, "baslat")
        assert kos(d, "ekle", "a|b|c")[0] == 2  # 8 alan değil
        rc, _, err = kos(d, "ekle", "a|@z|1|2|3|4|SAT|n")
        assert rc == 2 and "KARAR" in err
        assert kos(d, "ekle", "")[0] == 2


def test_kontrol_yeni_ve_var():
    with tempfile.TemporaryDirectory() as d:
        kos(d, "baslat")
        kos(d, "ekle", SATIR)
        rc, out, _ = kos(d, "kontrol", "zzz")
        assert rc == 0 and out.strip() == "YENİ"
        rc, out, _ = kos(d, "kontrol", "@HESAPA", "yok")
        assert rc == 1 and out.strip().endswith("VAR") and "hesapA" in out, out
        assert kos(d, "kontrol")[0] == 2


def test_platform_mod_ortam_degiskeni_onceliklidir():
    with tempfile.TemporaryDirectory() as d:
        rc, out, _ = kos(d, "platform", env={"MOD": "tarayici"})
        assert rc == 0 and out.strip() == "tarayici"
        rc, out, _ = kos(d, "platform")
        assert out.strip() in ("iphone", "tarayici")
        if sys.platform != "darwin":
            assert out.strip() == "tarayici"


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
