"""Story pipeline shared helpers: finding ffmpeg/ffprobe (studio/scripts/ffaraclar.py), adding to PATH, running commands."""
import os
import subprocess
import sys

BURADA = os.path.dirname(os.path.abspath(__file__))
CUT = os.path.dirname(BURADA)            # skills/studio/scripts
sys.path.insert(0, CUT)
import ffaraclar as _F  # noqa: E402

try:
    FF = _F.ffmpeg_bul()
except SystemExit as _e:  # ffaraclar exits with install instructions; a clear message instead of a traceback
    print("HATA: ffmpeg bulunamadı. Kur: " + _F.kurulum_talimati(), file=sys.stderr)
    sys.exit(3)
FP = _F.ffprobe_bul()  # None if missing: duration/info are read from `ffmpeg -i` output
os.environ["PATH"] = os.path.dirname(FF) + os.pathsep + os.environ.get("PATH", "")
SFX = os.environ.get("HIKAYE_SFX") or os.path.join(os.path.expanduser("~"), ".cache", "zenit", "sfx")


def sfx_hazirla():
    """Generates synthetic effects (numpy; our own synthesis, no license needed) into the cache (~/.cache/zenit/sfx) on first use."""
    if not (os.path.exists(os.path.join(SFX, "pop.wav")) and os.path.exists(os.path.join(SFX, "bubble.wav"))):
        subprocess.run([sys.executable, os.path.join(BURADA, "sfx", "sentez.py")], check=True, env=dict(os.environ, SFX_CIKTI=SFX))
    return SFX


def calis(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def _ffmpeg_i(yol):
    r = subprocess.run([FF, "-hide_banner", "-i", yol], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stderr


def sure(yol):
    """Duration in seconds: ffprobe if present, else the Duration in `ffmpeg -i` output."""
    import re
    if FP:
        r = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", yol], capture_output=True, text=True, encoding="utf-8", errors="replace")
        try:
            return float(r.stdout.strip())
        except ValueError:
            pass
    m = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", _ffmpeg_i(yol))
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def akis_bilgi(yol):
    """Short video stream summary such as '1080x1920 30 fps' (no ffprobe needed)."""
    import re
    m = re.search(r"Video:.*?(\d{2,5}x\d{2,5}).*?(\d+(?:\.\d+)?) fps", _ffmpeg_i(yol))
    return "%s %s fps %.1fs" % (m.group(1), m.group(2), sure(yol)) if m else "%.1fs" % sure(yol)
