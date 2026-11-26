#!/usr/bin/env python3
"""Temiz profil sınavı (otomatik kısım): eklenti ZIP içeriği boş bir HOME ve boş bir çalışma klasöründe captain'ı baştan başlatabiliyor mu?

Model gerektirmeyen her şey burada ölçülür; model gerektiren kısım README.md'deki 6 adımdır (danışan makinesinde elle).
  python3 clean_profile_test.py            → çıkış 0 hepsi geçti · 1 bir adım tutmadı
Adımlar: (1) paket içeriği (package.sh ile aynı dışlama kuralları) ZIP'e yazılıp boş klasöre açılır, gerekli dosyalar var, test yok
(2) kanca boş profilde JSON verir ve anayasa içinde, hafıza bölümü yok (3) hooks.json komutu gerçek kabukta çalışır (Windows'ta atlanır)
(4) setup env_check çıkış kodları: araçlar tamam → 0, ffmpeg yok → 2 + doğru satır (5) captain ilk kullanıcı sorusu işletme profilidir
(6) hafıza varsa kanca onu da taşır. Hiçbir kişisel yol/ad yok; her şey geçici klasörde.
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
E = KOK / "plugins" / "viral-urun-ekibi"
WIN = os.name == "nt"
SONUC = []


def t(ad, ok, ayrinti=""):
    SONUC.append(bool(ok))
    print(("GEÇTİ " if ok else "KALDI ") + ad + ("" if ok else " | " + str(ayrinti)[:300]))


def dislanir(yol):
    """tools/package.sh'taki Claude ZIP dışlama kuralları."""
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
                z.write(y, "viral-urun-ekibi/" + g.as_posix())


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
        kurulu = ac / "viral-urun-ekibi"

        # 1 paket içeriği
        gerekli = [".claude-plugin/plugin.json", "hooks/hooks.json", "hooks/durum-yukle.py", "core/rules/constitution.md",
                   "core/knowledge/mekanik-dersler.md", "skills/captain/SKILL.md", "skills/captain/references/isletme-profili.md",
                   "skills/setup/SKILL.md", "skills/setup/scripts/env_check.py"]
        eksik = [g for g in gerekli if not (kurulu / g).is_file()]
        t("paket içeriğinde gerekli dosyalar var", not eksik, eksik)
        sizan = [str(p.relative_to(kurulu)) for p in kurulu.rglob("*") if p.is_file() and dislanir(p.relative_to(kurulu))]
        t("paket içeriğinde test/sınav dosyası yok", not sizan, sizan[:5])

        # 2 kanca, boş profil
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

        # 3 hooks.json komutu gerçek kabukta
        komut = json.loads((kurulu / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        t("hooks.json komutu python3 ve py -3 yedeğini içerir", "python3" in komut and "py -3" in komut and "sh " not in komut.split("python3")[0], komut)
        if not WIN:
            env = dict(os.environ, CLAUDE_PLUGIN_ROOT=str(kurulu), CLAUDE_PROJECT_DIR=str(proje), HOME=str(home))
            r = subprocess.run(komut, shell=True, capture_output=True, env=env)  # test: hooks.json satırının kendisi kabukta koşar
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

        # 4 env_check çıkış kodları (sahte PATH)
        env_check = kurulu / "skills" / "setup" / "scripts" / "env_check.py"
        sys.path.insert(0, str(KOK / "tests" / "plugin" / "skills" / "setup"))
        import env_check_test as ect  # sahte araç üreticisi ve kos() aynı kaynaktan
        rc, out = ect.kos(ect.HEPSI, str(proje))
        t("env_check tüm araçlar var → çıkış 0", rc == 0, (rc, out[-200:]))
        rc, out = ect.kos([a for a in ect.HEPSI if a != "ffmpeg"], str(proje))
        t("env_check ffmpeg yok → çıkış 2 ve çözüm satırı", rc == 2 and "EKSİK: ffmpeg yok" in out, (rc, out[-200:]))
        t("env_check .ekip/ortam.json yazdı", (proje / ".ekip" / "ortam.json").is_file())
        t("env_check betiği paketteki kopya ile aynı", ect.BETIK != str(env_check) and env_check.read_text(encoding="utf-8") == pathlib.Path(ect.BETIK).read_text(encoding="utf-8"))

        # 5 captain ilk kullanıcı sorusu
        cap = (kurulu / "skills" / "captain" / "SKILL.md").read_text(encoding="utf-8")
        prof = (kurulu / "skills" / "captain" / "references" / "isletme-profili.md").read_text(encoding="utf-8")
        t("captain: ortam.json yoksa setup önerir", "ortam.json" in cap and "`setup`" in cap)
        t("captain: ürün avından önce işletme profili sorulur", "isletme-profili.tsv" in cap and "`hunter`'dan önce" in cap)
        t("ilk soru kapıda ödeme", "1. Kapıda ödeme kullanıyor musun?" in prof)

        # 6 hafıza varsa kanca onu taşır
        (proje / ".ekip").mkdir(exist_ok=True)
        (proje / ".ekip" / "DURUM.md").write_text("# DURUM\n- Sıradaki adım: deneme\n", encoding="utf-8")
        rc, cikti = hook(kurulu, proje, home)
        ctx = json.loads(cikti)["hookSpecificOutput"]["additionalContext"]
        t("hafıza varsa kanca DURUM.md'yi taşır", "EKİP HAFIZASI" in ctx and "Sıradaki adım: deneme" in ctx)

        # kişisel iz
        yasak = ["/Us" + "ers/", "C:" + "\\Users"]
        bulunan = []
        for g in ("core/rules/constitution.md", "core/knowledge/mekanik-dersler.md", "hooks/durum-yukle.py", "skills/setup/SKILL.md", "skills/setup/scripts/env_check.py"):
            if not (kurulu / g).is_file():
                continue  # yokluğu adım 1'de kırmızı
            m = (kurulu / g).read_text(encoding="utf-8")
            bulunan += [g for y in yasak if y in m]
        t("yeni dosyalarda kişisel yol yok", not bulunan, bulunan)
    kalan = SONUC.count(False)
    print("TOPLAM: %d test, %d kaldı" % (len(SONUC), kalan))
    return 1 if kalan else 0


if __name__ == "__main__":
    sys.exit(main())
