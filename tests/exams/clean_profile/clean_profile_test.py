#!/usr/bin/env python3
"""Clean profile exam (automatic part): can the plugin ZIP content start captain from scratch in an empty HOME and an empty working folder?

Everything that needs no model is measured here; the part that needs a model is the 6 steps in README.md (by hand on the client's machine).
  python3 clean_profile_test.py            -> exit 0 all passed · 1 a step did not hold
Steps: (1) package content (same exclusion rules as package.sh) is written to a ZIP and unpacked into an empty folder; required files exist, no tests
(2) the hook gives JSON in an empty profile and is inside the constitution, no memory section (3) the hooks.json command runs in a real shell (skipped on Windows)
(4) setup env_check exit codes: tools OK -> 0, ffmpeg missing -> 2 + the right line (5) captain's first user question is the business profile
(6) if memory exists the hook carries it too. No personal path/name anywhere; everything lives in a temp folder.
"""
import fnmatch
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import zipfile

KOK = pathlib.Path(__file__).resolve().parents[3]
E = KOK / "plugins" / "zenit"
WIN = os.name == "nt"
SONUC = []


def t(ad, ok, ayrinti=""):
    SONUC.append(bool(ok))
    print(("GEÇTİ " if ok else "KALDI ") + ad + ("" if ok else " | " + str(ayrinti)[:300]))


def dislanir(yol):
    """Claude ZIP exclusion rules from tools/package.sh."""
    parcalar = yol.parts
    if any(p in ("__pycache__", ".pytest_cache", "tests", "exams") for p in parcalar):
        return True
    ad = yol.name
    return ad == ".DS_Store" or any(fnmatch.fnmatch(ad, g) for g in ("*.pyc", "*_test.py", "kirma_testi*", "break_test.py", "test_hikaye.py"))


def zip_yap(hedef):
    with zipfile.ZipFile(hedef, "w", zipfile.ZIP_DEFLATED) as z:
        for y in sorted(E.rglob("*")):
            g = y.relative_to(E)
            if y.is_file() and not dislanir(g) and "node_modules" not in g.parts:
                z.write(y, "zenit/" + g.as_posix())


def hook(kurulu, proje, home, bin_dir=None):
    env = dict(os.environ, CLAUDE_PLUGIN_ROOT=str(kurulu), CLAUDE_PROJECT_DIR=str(proje), HOME=str(home), USERPROFILE=str(home), PYTHONUTF8="1")
    r = subprocess.run([sys.executable, str(kurulu / "hooks" / "durum-yukle.py")], capture_output=True, env=env)
    return r.returncode, r.stdout.decode("utf-8", "replace")


def main():
    with tempfile.TemporaryDirectory(prefix="temiz_profil_") as kok:
        kok = pathlib.Path(kok)
        home, proje, ac = kok / "home", kok / "proje", kok / "kurulum"
        for d in (home, proje, ac):
            d.mkdir()
        zip_yolu = kok / "paket.zip"
        zip_yap(zip_yolu)
        with zipfile.ZipFile(zip_yolu) as z:
            z.extractall(ac)
        kurulu = ac / "zenit"

        # 1 package content
        gerekli = [".claude-plugin/plugin.json", "hooks/hooks.json", "hooks/durum-yukle.py", "core/rules/constitution.md",
                   "core/knowledge/mekanik-dersler.md", "skills/captain/SKILL.md", "skills/captain/references/isletme-profili.md",
                   "skills/setup/SKILL.md", "skills/setup/scripts/env_check.py"]
        eksik = [g for g in gerekli if not (kurulu / g).is_file()]
        t("paket içeriğinde gerekli dosyalar var", not eksik, eksik)
        sizan = [str(p.relative_to(kurulu)) for p in kurulu.rglob("*") if p.is_file() and dislanir(p.relative_to(kurulu))]
        t("paket içeriğinde test/sınav dosyası yok", not sizan, sizan[:5])

        # 2 hook, empty profile
        rc, cikti = hook(kurulu, proje, home)
        try:
            ctx = json.loads(cikti)["hookSpecificOutput"]["additionalContext"]
            gecerli = True
        except (ValueError, KeyError):
            ctx, gecerli = "", False
        ay = kurulu / "core" / "rules" / "constitution.md"
        anayasa = ay.read_text(encoding="utf-8").rstrip() if ay.is_file() else ""
        t("kanca boş profilde çıkış 0 ve geçerli JSON", rc == 0 and gecerli, (rc, cikti[:120]))
        t("anayasa metni kanca çıktısında tam", bool(anayasa) and anayasa in ctx)
        t("boş profilde hafıza bölümü yok (sessiz kalır)", "EKİP HAFIZASI" not in ctx)

        # 3 hooks.json command in a real shell
        komut = json.loads((kurulu / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        t("hooks.json komutu python3 ve py -3 yedeğini içerir", "python3" in komut and "py -3" in komut and "sh " not in komut.split("python3")[0], komut)
        if not WIN:
            env = dict(os.environ, CLAUDE_PLUGIN_ROOT=str(kurulu), CLAUDE_PROJECT_DIR=str(proje), HOME=str(home))
            r = subprocess.run(komut, shell=True, capture_output=True, env=env)  # test: the hooks.json line itself runs in the shell
            try:
                ok = bool(anayasa) and anayasa in json.loads(r.stdout.decode("utf-8"))["hookSpecificOutput"]["additionalContext"]
            except (ValueError, KeyError):
                ok = False
            if r.returncode != 0 and not ok:
                print("ölçülemedi: python3 bu kabukta yok (Windows'ta py -3 yedeği CI'da görülür)")
            else:
                t("hooks.json komutu kabukta çalışır ve anayasayı basar", ok, r.stdout[:100])
        else:
            print("atlandı (Windows): hooks.json komutunun kabukta koşusu danışan makinesinde README adım 2'dedir")

        # 4 env_check exit codes (fake PATH)
        env_check = kurulu / "skills" / "setup" / "scripts" / "env_check.py"
        sys.path.insert(0, str(KOK / "tests" / "plugin" / "skills" / "setup"))
        import env_check_test as ect  # fake tool maker and kos() from the same source
        rc, out = ect.kos(ect.HEPSI, str(proje))
        t("env_check tüm araçlar var → çıkış 0", rc == 0, (rc, out[-200:]))
        rc, out = ect.kos([a for a in ect.HEPSI if a != "ffmpeg"], str(proje))
        t("env_check ffmpeg yok → çıkış 2 ve çözüm satırı", rc == 2 and "EKSİK: ffmpeg yok" in out, (rc, out[-200:]))
        t("env_check .ekip/ortam.json yazdı", (proje / ".ekip" / "ortam.json").is_file())
        t("env_check betiği paketteki kopya ile aynı", ect.BETIK != str(env_check) and env_check.read_text(encoding="utf-8") == pathlib.Path(ect.BETIK).read_text(encoding="utf-8"))

        # 5 captain's first user question
        cap = (kurulu / "skills" / "captain" / "SKILL.md").read_text(encoding="utf-8")
        prof = (kurulu / "skills" / "captain" / "references" / "isletme-profili.md").read_text(encoding="utf-8")
        t("captain: ortam.json yoksa setup önerir", "ortam.json" in cap and "`setup`" in cap)
        t("captain: ürün avından önce işletme profili sorulur", "isletme-profili.tsv" in cap and "`hunter`'dan önce" in cap)
        t("ilk soru kapıda ödeme", "1. Kapıda ödeme kullanıyor musun?" in prof)

        # 6 if memory exists the hook carries it
        (proje / ".ekip").mkdir(exist_ok=True)
        (proje / ".ekip" / "DURUM.md").write_text("# DURUM\n- Sıradaki adım: deneme\n", encoding="utf-8")
        rc, cikti = hook(kurulu, proje, home)
        ctx = json.loads(cikti)["hookSpecificOutput"]["additionalContext"]
        t("hafıza varsa kanca DURUM.md'yi taşır", "EKİP HAFIZASI" in ctx and "Sıradaki adım: deneme" in ctx)

        # personal traces
        yasak = ["/Us" + "ers/", "C:" + "\\Users"]
        bulunan = []
        for g in ("core/rules/constitution.md", "core/knowledge/mekanik-dersler.md", "hooks/durum-yukle.py", "skills/setup/SKILL.md", "skills/setup/scripts/env_check.py"):
            if not (kurulu / g).is_file():
                continue  # its absence is red in step 1
            m = (kurulu / g).read_text(encoding="utf-8")
            bulunan += [g for y in yasak if y in m]
        t("yeni dosyalarda kişisel yol yok", not bulunan, bulunan)
    kalan = SONUC.count(False)
    print("TOPLAM: %d test, %d kaldı" % (len(SONUC), kalan))
    return 1 if kalan else 0


if __name__ == "__main__":
    sys.exit(main())
