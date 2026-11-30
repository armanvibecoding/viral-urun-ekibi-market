#!/usr/bin/env python3
"""Break tests for tools/style_check.py: every rule must fail on a violating sample.

Exit 0 when all rules fire (and a clean sample passes), 1 otherwise.
"""
import importlib.util
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
spec = importlib.util.spec_from_file_location("style_check", os.path.join(ROOT, "tools", "style_check.py"))
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)

CLEAN_PY = '"""Sample module."""\n# keeps the order stable\nprint("Merhaba çalışıyor")\n'
CASES = [
    ("py missing module description", "x.py", "import os\nprint(os.name)\n", "missing module description"),
    ("py dated marker", "x.py", '"""Sample."""\n# audit 2026-11-25 fixed this\nx = 1\n', "marker"),
    ("py TODO", "x.py", '"""Sample."""\n# TODO later\nx = 1\n', "marker"),
    ("py hash-number marker", "x.py", '"""Sample."""\n# see item #11\nx = 1\n', "marker"),
    ("py commented code", "x.py", '"""Sample."""\n# a = 1\n# b = foo(a)\n# print(b)\nx = 1\n', "commented-out code"),
    ("py personal path", "x.py", '"""Sample."""\nP = "/Us' + 'ers/someone/work"\n', "personal path"),
    ("py Turkish comment", "x.py", '"""Sample."""\n# bu yorum Türkçe\nx = 1\n', "non-English"),
    ("py Turkish docstring", "x.py", '"""Örnek modül."""\nx = 1\n', "non-English"),
    ("sh missing description", "x.sh", "#!/bin/sh\necho hi\n", "missing module description"),
    ("sh Turkish comment", "x.sh", "#!/bin/sh\n# sample script\n# şunu yap\necho hi\n", "non-English"),
    ("sh commented code", "x.sh", "#!/bin/sh\n# sample\n# cd $DIR\n# rm -rf $X\n# echo $Y > z\necho hi\n", "commented-out code"),
    ("js missing description", "x.mjs", "const a = 1;\n", "missing module description"),
    ("js Turkish comment", "x.js", "// sample module\n// çıkış kodu\nconst a = 1;\n", "non-English"),
    ("js FIXME", "x.js", "// sample module\n// FIXME later\nconst a = 1;\n", "marker"),
]


def run(name, text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, name)
        open(p, "w", encoding="utf-8").write(text)
        return sc.check_file(p, name)


def main():
    fails = []
    if run("x.py", CLEAN_PY):
        fails.append("clean sample was flagged: %s" % run("x.py", CLEAN_PY))
    for label, name, text, want in CASES:
        got = run(name, text)
        if not any(want in g for g in got):
            fails.append("rule did not fire: " + label)
    # two commented code lines are below the threshold and must pass
    if any("commented-out" in g for g in run("x.py", '"""Sample."""\n# a = 1\n# b = foo(a)\nx = 1\n')):
        fails.append("threshold too strict: 2 lines flagged")
    if sc.COMMENTED_CODE_MIN != 3:
        fails.append("COMMENTED_CODE_MIN was changed from 3")
    for f in fails:
        print("KALDI:", f)
    print("style_check_test: %d cases, %d failures" % (len(CASES) + 3, len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
