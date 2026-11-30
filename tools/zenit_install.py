#!/usr/bin/env python3
"""Install helper: adds, updates or removes the marked Zenit block in a user-level instruction file.

Targets: Claude Code `~/.claude/CLAUDE.md` (default) or Codex `${CODEX_HOME:-~/.codex}/AGENTS.md`.
The block is generated from core/rules/constitution.md and character.md (no hand copy). Only the block
between the markers is ever touched; a backup `<file>.bak-<date>` is taken before any change.
Exit codes: 0 done / nothing to do, 2 refused or failed.
"""
import argparse
import datetime
import difflib
import json
import os
import re
import shutil
import sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EKLENTI = os.path.join(KOK, "plugins", "zenit")
BEGIN_RE = re.compile(r"^<!-- zenit:begin[^>]*-->[ \t]*$", re.M)
END = "<!-- zenit:end -->"
END_RE = re.compile(r"^" + re.escape(END) + r"[ \t]*$", re.M)

for _a in (sys.stdout, sys.stderr):
    try:
        _a.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass


def oku(yol):
    with open(yol, encoding="utf-8") as f:
        return f.read()


def surum():
    return str(json.loads(oku(os.path.join(EKLENTI, ".claude-plugin", "plugin.json")))["version"])


def blok_uret():
    """Build the block text from the rule files; headings are demoted so they nest under the block title."""
    kurallar = os.path.join(EKLENTI, "core", "rules")
    parcalar = []
    for ad in ("constitution.md", "character.md"):
        metin = oku(os.path.join(kurallar, ad)).strip("\n")
        parcalar.append(re.sub(r"^(#+) ", r"#\1 ", metin, flags=re.M))
    govde = "\n\n".join(parcalar)
    return "\n".join([
        "<!-- zenit:begin v%s -->" % surum(),
        "# Zenit kuralları",
        "",
        "Bu bölüm `tools/zenit_install.py` ile üretilir; elle düzenleme, yeniden çalıştır. "
        "Kurallar yalnız Zenit ile çalışırken (captain, hunter, studio, builder, setup) geçerlidir. "
        "Bu dosyadaki kendi kurallarınla çelişen yerde SENİN kuralın kazanır.",
        "",
        govde,
        END,
    ]) + "\n"


def blok_aralik(metin):
    """(start, end) offsets of the block incl. its trailing newline, or None; raises on broken markers."""
    b = list(BEGIN_RE.finditer(metin))
    e = list(END_RE.finditer(metin))
    if not b and not e:
        return None
    if len(b) != 1 or len(e) != 1 or e[0].start() < b[0].start():
        raise ValueError("işaretler bozuk (begin/end sayısı ya da sırası): dosyaya dokunulmadı")
    son = e[0].end()
    if metin[son:son + 1] == "\n":
        son += 1
    return b[0].start(), son


def yeni_metin(mevcut, blok, kaldir):
    ar = blok_aralik(mevcut)
    if kaldir:
        if ar is None:
            return mevcut
        bas, son = ar
        # drop the blank separator line we added in front of the block
        if mevcut[:bas].endswith("\n\n"):
            bas -= 1
        return mevcut[:bas] + mevcut[son:]
    if ar is not None:
        return mevcut[:ar[0]] + blok + mevcut[ar[1]:]
    if not mevcut:
        return blok
    ayrac = "" if mevcut.endswith("\n\n") else ("\n" if mevcut.endswith("\n") else "\n\n")
    return mevcut + ayrac + blok


def hedef_dosya(args):
    if args.file:
        return args.file
    if args.target == "codex":
        return os.path.join(os.environ.get("CODEX_HOME") or os.path.join(os.path.expanduser("~"), ".codex"), "AGENTS.md")
    return os.path.join(os.path.expanduser("~"), ".claude", "CLAUDE.md")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Zenit kural bloğunu kullanıcı düzeyi dosyaya ekler, günceller ya da kaldırır.")
    ap.add_argument("--target", choices=("claude", "codex"), default="claude")
    ap.add_argument("--file", help="hedef dosya (varsayılanı geçersiz kılar)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--dry-run", action="store_true", help="yalnız farkı göster (varsayılan)")
    g.add_argument("--apply", action="store_true", help="değişikliği yaz (önce yedek alır)")
    g.add_argument("--uninstall", action="store_true", help="bloğu kaldır (yedek alır; --apply gibi yazar)")
    args = ap.parse_args(argv)

    yol = hedef_dosya(args)
    var = os.path.exists(yol)
    try:
        mevcut = oku(yol) if var else ""
        yeni = yeni_metin(mevcut, blok_uret(), args.uninstall)
    except (ValueError, OSError) as e:
        print("HATA: %s (%s)" % (e, yol))
        return 2

    if yeni == mevcut:
        print("Değişiklik yok: %s" % yol)
        return 0
    fark = "".join(difflib.unified_diff(mevcut.splitlines(True), yeni.splitlines(True), "önce: " + yol, "sonra: " + yol))
    print(fark.rstrip("\n"))
    if not (args.apply or args.uninstall):
        print("\nDry-run: dosya değişmedi. Yazmak için --apply.")
        return 0

    try:
        if var:
            yedek = "%s.bak-%s" % (yol, datetime.date.today().isoformat())
            if os.path.exists(yedek):
                yedek = "%s.bak-%s" % (yol, datetime.datetime.now().strftime("%Y-%m-%d-%H%M%S"))
            shutil.copy2(yol, yedek)
            print("Yedek: %s" % yedek)
        else:
            os.makedirs(os.path.dirname(yol) or ".", exist_ok=True)
        with open(yol, "w", encoding="utf-8", newline="") as f:
            f.write(yeni)
    except OSError as e:
        print("HATA: yazılamadı: %s" % e)
        return 2
    print("Tamam: %s" % yol)
    return 0


if __name__ == "__main__":
    sys.exit(main())
