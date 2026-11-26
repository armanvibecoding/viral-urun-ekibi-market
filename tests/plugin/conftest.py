"""pytest toplama kuralı: tests/plugin altındaki eski betik tarzı testler (*_test.py; içe aktarılınca çalışır ve sys.exit eder)
pytest ile toplanmaz; onları CI döngüsü ve tools/ koşucuları doğrudan çalıştırır. Yalnız `def test_` içeren dosyalar pytest'e girer."""
import pathlib


def pytest_ignore_collect(collection_path, config):
    p = pathlib.Path(str(collection_path))
    if p.is_file() and p.suffix == ".py" and p.name != "conftest.py":
        try:
            return "def test_" not in p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return True
    return None
