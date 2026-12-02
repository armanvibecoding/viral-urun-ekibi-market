"""pytest collection rule: the old script-style tests under tests/plugin (*_test.py; they run on import and call sys.exit)
are not collected by pytest; the CI loop and the tools/ runners run them directly. Only files containing `def test_` enter pytest.
"""
import pathlib


def pytest_ignore_collect(collection_path, config):
    p = pathlib.Path(str(collection_path))
    if p.is_file() and p.suffix == ".py" and p.name != "conftest.py":
        try:
            return "def test_" not in p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return True
    return None
