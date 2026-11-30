#!/usr/bin/env python3
"""Environment check: does this computer have the tools the plugin needs? (Windows, macOS, Linux)

  python3 env_check.py [--proje FOLDER] [--ortam claude|chatgpt] [--json] [--izin-onerisi]

Output: FOLDER/.ekip/ortam.json (no personal data; no paths, only true/false and version per tool).
Exit: 0 all fine, 2 something missing (measured; a fix is printed line by line), 3 could not run (file not writable etc.).
--izin-onerisi: shows the recommended permission list WITHOUT writing; writing it to a settings file is the user's explicit decision and in their hands.
"""
import json
import os
import platform
import shutil
import subprocess
import sys

SURUM = 1
NODE_MIN = 22
PY_MIN = (3, 9)

IZIN_ONERISI = [
    "Read",
    "Bash(ffprobe *)",
    "Bash(ffmpeg -version)",
    "Bash(node --version)",
    "Bash(git status *)",
    "Bash(git log *)",
    "Bash(python3 *preflight.py*)",
    "Bash(python3 *kapi.py*)",
    "Bash(python3 *ses_olc.py*)",
    "Bash(python3 *kurgu_kontrol.py*)",
    "Bash(python3 *klip_qc.py*)",
    "Bash(python3 *message_check.py*)",
    "Bash(python3 *viral_db.py*)",
]


def isletim():
    s = platform.system()
    return {"Darwin": "macOS", "Windows": "Windows"}.get(s, s or "bilinmiyor")


def cozum(arac, os_adi):
    """One-line fix text (Turkish, user-facing) for a missing tool."""
    tablo = {
        "ffmpeg": ("brew install ffmpeg", "winget install Gyan.FFmpeg", "sudo apt install ffmpeg"),
        "ffprobe": ("brew install ffmpeg", "winget install Gyan.FFmpeg", "sudo apt install ffmpeg"),
        "node": ("brew install node", "winget install OpenJS.NodeJS.LTS", "nodejs.org adresinden LTS (22 ve üstü) kur"),
        "git": ("brew install git", "winget install Git.Git", "sudo apt install git"),
        "bash": ("brew install bash", "winget install Git.Git", "sudo apt install bash"),
        "python": ("brew install python", "winget install Python.Python.3.12", "sudo apt install python3"),
    }[arac]
    i = 0 if os_adi == "macOS" else 1 if os_adi == "Windows" else 2
    komut = tablo[i]
    ne = {
        "ffmpeg": "ffmpeg yok (video kurgu ve ölçüm çalışmaz)",
        "ffprobe": "ffprobe yok (klip süresi ve çözünürlük ölçülemez; ffmpeg ile birlikte gelir)",
        "node": "Node.js %d+ yok (hareketli yazı ve web ölçümü çalışmaz)" % NODE_MIN,
        "git": "git yok (sürüm ve geçmiş işleri çalışmaz)",
        "bash": "bash yok (bazı Mac betikleri ve Windows'ta .sh kancaları için Git Bash gerekir)",
        "python": "Python komutu yok (oturum kancası çalışmaz)",
    }[arac]
    return "%s → %s" % (ne, komut)


def surum_oku(ikili, arg="--version"):
    try:
        r = subprocess.run([ikili, arg], capture_output=True, timeout=15)
        return (r.stdout + r.stderr).decode("utf-8", "replace").strip().splitlines()[0] if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError, IndexError):
        return ""


def node_ana_surum(metin):
    ham = metin.strip().lstrip("vV").split(".")[0]
    return int(ham) if ham.isdigit() else 0


def ffmpeg_var():
    if shutil.which("ffmpeg"):
        return True
    if os.environ.get("ENV_CHECK_YEDEK_YOK") == "1":
        return False
    try:
        import imageio_ffmpeg  # noqa: F401  (embedded binary fallback)
        return bool(imageio_ffmpeg.get_ffmpeg_exe())
    except Exception:
        return False


def zenit_media_var():
    """Is the optional zenit-media plugin (HyperFrames skills) installed? Checks the sibling folder (repo or plugin cache) and the installed
    plugin record; False if not found. Not counted as missing: without it the motion-text layer stays on the ffmpeg path.
    """
    from pathlib import Path
    try:
        kok = Path(__file__).resolve().parents[3]   # <plugin>/skills/setup/scripts/env_check.py -> plugin root
        adaylar = [kok.parent / "zenit-media"]
        adaylar += list(kok.parent.glob("zenit-media*"))
        ev = Path(os.path.expanduser("~")) / ".claude" / "plugins"
        if (ev / "installed_plugins.json").is_file():
            if '"zenit-media@' in (ev / "installed_plugins.json").read_text(encoding="utf-8", errors="replace"):
                return True
        adaylar += list(ev.glob("cache/*/zenit-media")) if ev.is_dir() else []
        return any((a / ".claude-plugin" / "plugin.json").is_file() for a in adaylar)
    except OSError:
        return False


def olc(ortam_bayragi):
    os_adi = isletim()
    araclar, eksik = {}, []
    py_ok = sys.version_info >= PY_MIN
    py_komut = "python3" if shutil.which("python3") else ("py -3" if shutil.which("py") else "yok")
    if not py_ok or py_komut == "yok":
        eksik.append(cozum("python", os_adi))
    araclar["ffmpeg"] = ffmpeg_var()
    araclar["ffprobe"] = bool(shutil.which("ffprobe"))
    node_yolu = shutil.which("node")
    node_s = surum_oku("node") if node_yolu else ""
    araclar["node"] = bool(node_yolu) and node_ana_surum(node_s) >= NODE_MIN
    araclar["git"] = bool(shutil.which("git"))
    araclar["bash"] = bool(shutil.which("bash"))
    for ad in ("ffmpeg", "ffprobe", "node", "git"):
        if not araclar[ad]:
            eksik.append(cozum(ad, os_adi))
    if os_adi == "Windows" and not araclar["bash"]:
        eksik.append(cozum("bash", os_adi))
    notlar = []
    if os_adi == "Windows" and os.environ.get("PYTHONUTF8") != "1":
        notlar.append("Windows: betikleri PYTHONUTF8=1 ile çalıştır (PowerShell: $env:PYTHONUTF8=1); yoksa Türkçe ve ok işaretli çıktı hata verebilir.")
    if os_adi == "Windows":
        notlar.append("Windows: iPhone Yansıtma modu yok; ürün avı Chrome'da instagram.com ile yapılır. hunter/sources/radar .sh/.swift dosyaları yalnız Mac içindir.")
    if ortam_bayragi in ("claude", "chatgpt"):
        tur = ortam_bayragi
    elif os.environ.get("CLAUDECODE") or os.environ.get("CLAUDE_PLUGIN_ROOT"):
        tur = "claude"
    else:
        tur = "sorulacak"
    return {
        "surum": SURUM,
        "isletim_sistemi": os_adi,
        "python": "%d.%d.%d" % sys.version_info[:3],
        "python_komutu": py_komut,
        "node_surum": node_s.lstrip("vV") if node_s else "yok",
        "araclar": araclar,
        "istege_bagli": {"zenit_media": zenit_media_var()},
        "ortam_turu": tur,
        "chrome_uzantisi": "kullanici-dogrulasin",
        "eksik": eksik,
        "notlar": notlar,
    }


def main(argv):
    proje, ortam_bayragi, json_yaz, izin = ".", "", False, False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--proje" and i + 1 < len(argv):
            proje = argv[i + 1]
            i += 1
        elif a == "--ortam" and i + 1 < len(argv):
            ortam_bayragi = argv[i + 1]
            i += 1
        elif a == "--json":
            json_yaz = True
        elif a == "--izin-onerisi":
            izin = True
        else:
            print("bilinmeyen seçenek: %s" % a, file=sys.stderr)
            return 3
        i += 1
    if izin:
        print("Önerilen izin listesi (YAZILMADI). Eklenti ayar dosyanı kendi başına değiştirmez.")
        print("Yazmak istersen ayar dosyanın (kullanıcı: ~/.claude/settings.json ya da proje: .claude/settings.json)")
        print("\"permissions\" > \"allow\" listesine kendin ekle ya da onay ver, ben ekleyeyim:")
        print(json.dumps({"permissions": {"allow": IZIN_ONERISI}}, ensure_ascii=False, indent=2))
        return 0
    try:
        sonuc = olc(ortam_bayragi)
        klasor = os.path.join(proje, ".ekip")
        os.makedirs(klasor, exist_ok=True)
        with open(os.path.join(klasor, "ortam.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(sonuc, f, ensure_ascii=False, indent=2)
            f.write("\n")
    except Exception as ex:  # could not run: say why, never counted as passed
        print("ortam denetimi çalıştırılamadı: %s" % ex, file=sys.stderr)
        return 3
    if json_yaz:
        print(json.dumps(sonuc, ensure_ascii=False, indent=2))
    print("Ortam: %s · Python %s · komut: %s" % (sonuc["isletim_sistemi"], sonuc["python"], sonuc["python_komutu"]))
    for ad, var in sonuc["araclar"].items():
        print("  %-8s %s" % (ad, "var" if var else "YOK"))
    print("  zenit-media (isteğe bağlı): %s" % ("var" if sonuc["istege_bagli"]["zenit_media"] else
          "yok (video efekti istersen: /plugin install zenit-media@zenit; yoksa hareketli yazı ffmpeg ile kalır)"))
    print("  Chrome + Claude uzantısı: ben göremem; Chrome'u açıp uzantının bağlı olduğunu sen doğrula.")
    if sonuc["ortam_turu"] == "sorulacak":
        print("  Soru: Bu oturum Claude'da mı, ChatGPT'de mi çalışıyor? (ayırt edemedim; cevabı `--ortam claude|chatgpt` ile yaz)")
    for s in sonuc["eksik"]:
        print("EKSİK: " + s)
    for s in sonuc["notlar"]:
        print("NOT: " + s)
    print("Yazıldı: %s" % os.path.join(proje, ".ekip", "ortam.json").replace("\\", "/"))
    return 2 if sonuc["eksik"] else 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass
    sys.exit(main(sys.argv[1:]))
