#!/usr/bin/env python3
"""Legacy data-dir fallback: after the rename, `~/.local/share/zenit/...` wins, the old dir is used only when the new one is missing."""
import importlib.util
import os
import pathlib
import sys
import tempfile

ARAC = pathlib.Path(__file__).resolve().parents[4] / "plugins" / "zenit" / "core" / "tools"
ESKI = "viral-urun-" + "ekibi"


def _yukle():
    spec = importlib.util.spec_from_file_location("preflight_under_test", ARAC / "preflight.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _py(home, ad, dizin):
    p = os.path.join(home, ".local", "share", dizin, ad, "Scripts" if os.name == "nt" else "bin", "python.exe" if os.name == "nt" else "python")
    os.makedirs(os.path.dirname(p))
    open(p, "w").close()
    return p


def test_new_path_when_nothing_exists():
    m = _yukle()
    with tempfile.TemporaryDirectory() as h:
        m.HOME = h
        assert os.sep + "zenit" + os.sep in m.venv_py("ocr-venv")


def test_legacy_path_used_when_only_old_exists():
    m = _yukle()
    with tempfile.TemporaryDirectory() as h:
        m.HOME = h
        eski = _py(h, "ocr-venv", ESKI)
        assert m.venv_py("ocr-venv") == eski


def test_new_path_wins_when_both_exist():
    m = _yukle()
    with tempfile.TemporaryDirectory() as h:
        m.HOME = h
        _py(h, "ocr-venv", ESKI)
        yeni = _py(h, "ocr-venv", "zenit")
        assert m.venv_py("ocr-venv") == yeni


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q"]))
