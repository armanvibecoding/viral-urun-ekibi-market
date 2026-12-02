#!/usr/bin/env python3
"""Rename gate: the pre-rename names must not appear outside a short allow-list.

Scans tracked and untracked (not ignored) text files. The GitHub repository slug ending in `-market`
is allowed because the repository itself is not renamed. `--kendini-sina` proves the gate can fail.
Exit codes: 0 pass, 1 fail, 2 could not run.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Built from pieces so this file does not contain the old names itself.
ESKI = ("viral-urun-" + "ekibi", "viral-" + "media", "viral-urun-" + "market", "Viral Ürün " + "Ekibi", "Viral Urun " + "Ekibi", "Viral " + "Medya")
DESEN = re.compile("(?:%s)" % "|".join(re.escape(e) for e in ESKI) + "(?!-market)", re.I)
# viral-urun-market (marketplace id) must stay forbidden even though it ends in "-market".
DESEN_MARKET = re.compile(re.escape("viral-urun-" + "market"), re.I)
IZINLI = {
    "CHANGELOG.md",                                 # migration note
    "plugins/zenit/core/rules/name-map.tsv",        # old -> new rows
    "docs/MIGRATION.md",                            # reinstall steps
    "tools/rename_check.py",
}
YASAK_YOL = ("plugins/" + "viral-urun-" + "ekibi", "plugins/" + "viral-" + "media")


def dosyalar(kok):
    r = subprocess.run(["git", "-C", kok, "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError("git ls-files failed: " + r.stderr.strip()[:120])
    return [f for f in r.stdout.split("\0") if f]


def tara(kok):
    hata = []
    for f in dosyalar(kok):
        if not os.path.isfile(os.path.join(kok, f)):
            continue
        if f.startswith(YASAK_YOL):
            hata.append("old directory still present: " + f)
            continue
        if f in IZINLI:
            continue
        try:
            with open(os.path.join(kok, f), encoding="utf-8") as fh:
                for n, satir in enumerate(fh, 1):
                    if DESEN.search(satir) or DESEN_MARKET.search(satir):
                        hata.append("%s:%d" % (f, n))
        except (UnicodeDecodeError, OSError):
            continue  # binary file
    return hata


def kendini_sina():
    """Copy the tree, inject an old name into a normal file (must fail), then into an allowed one (must pass)."""
    gecici = tempfile.mkdtemp(prefix="rename-check-")
    try:
        hedef = os.path.join(gecici, "r")
        os.makedirs(hedef)
        subprocess.run(["git", "-C", KOK, "init", "-q", hedef], check=True)
        for f in ("README.md", "CHANGELOG.md"):
            shutil.copy(os.path.join(KOK, f), os.path.join(hedef, f))
        subprocess.run(["git", "-C", hedef, "add", "README.md", "CHANGELOG.md"], check=True)
        if tara(hedef):
            print("self-test: clean copy already fails")
            return 1
        with open(os.path.join(hedef, "README.md"), "a", encoding="utf-8") as fh:
            fh.write("\n/plugin install " + ESKI[0] + "@x\n")
        if not tara(hedef):
            print("self-test: injected old name was NOT caught")
            return 1
        shutil.copy(os.path.join(KOK, "README.md"), os.path.join(hedef, "README.md"))
        with open(os.path.join(hedef, "CHANGELOG.md"), "a", encoding="utf-8") as fh:
            fh.write("\n" + ESKI[0] + "\n")
        if tara(hedef):
            print("self-test: allowed file was flagged")
            return 1
        print("self-test: OK (injected name caught, allow-list respected)")
        return 0
    finally:
        shutil.rmtree(gecici, ignore_errors=True)


def main():
    try:
        if "--kendini-sina" in sys.argv:
            return kendini_sina()
        hata = tara(KOK)
    except Exception as e:  # noqa: BLE001
        print("could not run:", e)
        return 2
    for h in hata:
        print("ERROR old name:", h)
    print("rename gate: %d error -> %s" % (len(hata), "FAILED" if hata else "PASSED"))
    return 1 if hata else 0


if __name__ == "__main__":
    sys.exit(main())
