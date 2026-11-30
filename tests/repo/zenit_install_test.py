#!/usr/bin/env python3
"""tools/zenit_install.py tests: idempotent, takes a backup, never touches text outside the block, refuses broken markers.
Run: python3 tests/repo/zenit_install_test.py  (exit 0 pass, 1 fail)
"""
import contextlib
import importlib.util
import io
import os
import pathlib
import sys
import tempfile

KOK = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("zenit_install", KOK / "tools" / "zenit_install.py")
zi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(zi)

KULLANICI = "# Benim kurallarım\n\n- Türkçe yaz\n- Kısa ol\n"


def kos(*args):
    cikti = io.StringIO()
    with contextlib.redirect_stdout(cikti):
        rc = zi.main(list(args))
    return rc, cikti.getvalue()


def yedekler(d):
    return sorted(p for p in os.listdir(d) if ".bak-" in p)


def test_dry_run_changes_nothing():
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "CLAUDE.md")
        open(f, "w", encoding="utf-8").write(KULLANICI)
        rc, out = kos("--file", f)
        assert rc == 0 and "Dry-run" in out
        assert open(f, encoding="utf-8").read() == KULLANICI and not yedekler(d)


def test_apply_appends_block_keeps_user_text_and_backs_up():
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "CLAUDE.md")
        open(f, "w", encoding="utf-8").write(KULLANICI)
        assert kos("--file", f, "--apply")[0] == 0
        s = open(f, encoding="utf-8").read()
        assert s.startswith(KULLANICI), "user text must stay byte for byte at the top"
        assert s.count("<!-- zenit:begin") == 1 and s.count("<!-- zenit:end -->") == 1
        assert "SENİN kuralın kazanır" in s
        b = yedekler(d)
        assert len(b) == 1 and open(os.path.join(d, b[0]), encoding="utf-8").read() == KULLANICI


def test_idempotent_second_apply_writes_nothing():
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "CLAUDE.md")
        open(f, "w", encoding="utf-8").write(KULLANICI)
        kos("--file", f, "--apply")
        once = open(f, encoding="utf-8").read()
        rc, out = kos("--file", f, "--apply")
        assert rc == 0 and "Değişiklik yok" in out
        assert open(f, encoding="utf-8").read() == once and len(yedekler(d)) == 1


def test_update_replaces_only_the_block():
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "CLAUDE.md")
        eski_blok = "<!-- zenit:begin v0.0.1 -->\neski\n<!-- zenit:end -->\n"
        open(f, "w", encoding="utf-8").write(KULLANICI + "\n" + eski_blok + "\n## Sonrası\nkalsın\n")
        assert kos("--file", f, "--apply")[0] == 0
        s = open(f, encoding="utf-8").read()
        assert "eski\n" not in s and "v1.0.0" in s and "v0.0.1" not in s
        assert s.startswith(KULLANICI) and s.endswith("\n## Sonrası\nkalsın\n")


def test_uninstall_restores_original_exactly():
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "CLAUDE.md")
        open(f, "w", encoding="utf-8").write(KULLANICI)
        kos("--file", f, "--apply")
        assert kos("--file", f, "--uninstall")[0] == 0
        assert open(f, encoding="utf-8").read() == KULLANICI
        assert kos("--file", f, "--uninstall")[1].startswith("Değişiklik yok")


def test_creates_missing_file_without_backup():
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "sub", "AGENTS.md")
        assert kos("--file", f, "--apply")[0] == 0
        assert os.path.isfile(f) and not yedekler(os.path.dirname(f))


def test_broken_markers_refused_and_file_untouched():
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "CLAUDE.md")
        bozuk = KULLANICI + "<!-- zenit:begin v1 -->\nyarım\n"
        open(f, "w", encoding="utf-8").write(bozuk)
        for bayrak in ("--apply", "--uninstall"):
            assert kos("--file", f, bayrak)[0] == 2
        assert open(f, encoding="utf-8").read() == bozuk and not yedekler(d)


def test_block_comes_from_rule_files():
    blok = zi.blok_uret()
    kural = (KOK / "plugins" / "zenit" / "core" / "rules" / "constitution.md").read_text(encoding="utf-8")
    assert "Çalışma anayasası" in blok and kural.split("\n", 2)[2].strip().splitlines()[0][:30] in blok
    assert "Karakter: Captain" in blok


if __name__ == "__main__":
    kaldi = 0
    for ad, fn in sorted(globals().items()):
        if ad.startswith("test_") and callable(fn):
            try:
                fn()
                print("GEÇTİ", ad)
            except AssertionError as e:
                kaldi += 1
                print("KALDI", ad, e)
    sys.exit(1 if kaldi else 0)
