"""bridge.py denetci-raporu break tests: missing file / self-check / unproven PASSED -> olculemedi; KALDI -> KALDI; full report -> PASSED; breaks if the threshold is loosened."""
import pathlib
import sys

BURADA = pathlib.Path(__file__).resolve().parents[4] / "plugins" / "zenit" / "core" / "tools"
sys.path.insert(0, str(BURADA))
import bridge as arc  # noqa: E402

BASLIK = "ÜRETEN: builder\nKİM DENETLEDİ: auditor probe\nHÜKÜM: GEÇTİ\nKRİTİK: yok\n"


def probe(alanlar=6, ek=""):
    s = BASLIK + "CANLI SAYFA: https://magaza.example/products/x\n"
    for i in range(1, alanlar + 1):
        s += "BULGU %d: ✅ | küçük | ölçüm alan %d: görsel 1600x1600 px, yazısız\n" % (i, i)
    return s + ek


def shopper(n=5, ek=""):
    s = BASLIK
    for i in range(1, n + 1):
        s += 'BULGU %d: ✅ | küçük | konum: ürün sayfası, bölüm %d · "Ücretsiz iade 14 gün %d"\n' % (i, i, i)
    return s + ek


def test_a_rapor_yok(tmp_path):
    assert arc.rapor_dosya_denetle("probe-search", str(tmp_path / "yok.md"))[0] == arc.R_OLCULEMEDI


def test_b_oz_denetim():
    assert arc.rapor_denetle("probe-search", probe().replace("auditor probe", "ÖZ-DENETİM"))[0] == arc.R_OLCULEMEDI
    assert arc.rapor_denetle("shopper-conversion", shopper().replace("auditor probe", "builder"))[0] == arc.R_OLCULEMEDI  # = PRODUCER
    assert arc.rapor_denetle("shopper-conversion", shopper().replace("auditor probe", "maker"))[0] == arc.R_OLCULEMEDI  # producer role
    assert arc.rapor_denetle("probe-search", probe().replace("KİM DENETLEDİ: auditor probe\n", ""))[0] == arc.R_OLCULEMEDI


def test_hukum_yok():
    assert arc.rapor_denetle("probe-search", probe().replace("HÜKÜM: GEÇTİ\n", ""))[0] == arc.R_OLCULEMEDI


def test_c_kanitsiz_gecti():
    assert arc.rapor_denetle("probe-search", probe(alanlar=5))[0] == arc.R_OLCULEMEDI          # field 6 has no evidence
    assert arc.rapor_denetle("probe-search", probe().replace("CANLI SAYFA: https://magaza.example/products/x\n", ""))[0] == arc.R_OLCULEMEDI
    assert arc.rapor_denetle("shopper-conversion", shopper(n=4))[0] == arc.R_OLCULEMEDI        # 4 < 5
    yersiz = shopper().replace("konum: ", "").replace('"', "")
    assert arc.rapor_denetle("shopper-conversion", yersiz)[0] == arc.R_OLCULEMEDI              # no location/quote
    assert arc.rapor_denetle("probe-search", probe().replace("ölçüm alan", "<ölçüm alan")  .replace("yazısız", "yazısız>"))[0] == arc.R_OLCULEMEDI  # yer tutucu
    assert arc.rapor_denetle("probe-search", probe().replace("✅", "OLCULEMEDI", 1))[0] == arc.R_OLCULEMEDI


def test_d_kaldi():
    assert arc.rapor_denetle("probe-search", probe().replace("HÜKÜM: GEÇTİ", "HÜKÜM: KALDI"))[0] == arc.R_KALDI
    assert arc.rapor_denetle("shopper-conversion", shopper(ek="KRİTİK: test ürünü herkese açık\n").replace("KRİTİK: yok\n", ""))[0] == arc.R_KALDI
    assert arc.rapor_denetle("probe-search", probe(ek="BULGU 2: ❌ | kritik | feed görseli 600x600 px, yazılı\n"))[0] == arc.R_KALDI


def test_e_gecerli_rapor():
    assert arc.rapor_denetle("probe-search", probe())[0] == arc.R_GECTI
    assert arc.rapor_denetle("shopper-conversion", shopper())[0] == arc.R_GECTI


def test_f_esik_gevsemez():
    assert arc.R_MIN_SHOPPER == 5 and arc.R_MIN_KANIT >= 12 and len(arc.R_ALANLAR["probe-search"]) == 6
    # with the threshold at 0 an unproven report would pass: the loosening test breaks it
    assert arc.rapor_denetle("shopper-conversion", shopper(n=0))[0] != arc.R_GECTI
    assert arc.rapor_denetle("probe-search", probe(alanlar=0))[0] != arc.R_GECTI
