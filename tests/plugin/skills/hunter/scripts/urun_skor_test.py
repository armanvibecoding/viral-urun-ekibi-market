#!/usr/bin/env python3
"""urun_skor.py testleri: gercek vaka sabitleri (anonim), marj_hesap.py tutarliligi, belge-kod esik esitligi, kirma testi.
Kullanim: python3 urun_skor_test.py (cikis 0 = hepsi gecti) ya da pytest."""
import csv
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

KOK = pathlib.Path(__file__).resolve().parents[5]
E = KOK / "plugins" / "zenit"
BETIK = E / "skills" / "hunter" / "scripts" / "urun_skor.py"
MARJ = E / "skills" / "hunter" / "scripts" / "marj_hesap.py"
BELGE = E / "core" / "knowledge" / "good-product.md"

ODEME = dict(odeme_yuzde=4.29, odeme_sabit=0.25, iade_orani=10, iade_birim_tl=150)
KUR = 50.4

VAKALAR = {
    # (1) sicak/soguk mat benzeri: ayni urun tedarikte yok (yalniz benzeri) + TR'de >5 markali satici
    "mat": dict(ad="mat", model="ithalat", satis_tl=899, usd_maliyet=5.85, kur=KUR, beyanname_tl=0, satici=8, en_dusuk_tl=700,
                ayni_urun="hayir", teslim_gun=15, **ODEME),
    # (2) katlanir tunel benzeri: 6 satici, fiyat hedefin altinda
    "tunel": dict(ad="tunel", model="ithalat", satis_tl=1300, usd_maliyet=3, kur=KUR, satici=6, en_dusuk_tl=900,
                  ayni_urun="evet", teslim_gun=15, iade_kosulu="belli", **ODEME),
    # (3) karton tirmalama benzeri: ithalat carpani ~1,3
    "tirmalama": dict(ad="tirmalama", model="ithalat", satis_tl=1100, carpan=1.3, satici=3, en_dusuk_tl=1050),
    # (4) cemberli igne kece kiti benzeri: 3,80 -> 4,66 USD, 899 TL, carpan 1,74
    "kece": dict(ad="kece", model="ithalat", satis_tl=899, usd_maliyet=4.66, kur=KUR, beyanname_tl=0, **ODEME),
    # (5) yerli uretimli bosluk urunu: TR'de 4 satici, 949-3.370 TL, tedarik teklifi YOK
    "bosluk": dict(ad="bosluk", model="tr_bosluk", satis_tl=1000, satici=4, en_dusuk_tl=949),
    # (6) sentetik iyi urun
    "iyi": dict(ad="iyi", model="ithalat", satis_tl=1490, carpan=2.6, satici=3, en_dusuk_tl=1400, yorum=400, reklamveren=4,
                mevsim="yilboyu", risk="yok", ayni_urun="evet", teslim_gun=14, iade_kosulu="belli", gosterilebilir="evet",
                wow=3, sepet=2, icerik=3, hediye=2, risk_dusuk=3),
}


def kos(betik, adaylar, *ek):
    with tempfile.TemporaryDirectory() as d:
        g = os.path.join(d, "a.json")
        with open(g, "w", encoding="utf-8") as f:
            json.dump(adaylar, f)
        p = subprocess.run([sys.executable, str(betik), g, "--json", *ek], capture_output=True, text=True, cwd=d)
    try:
        return p.returncode, json.loads(p.stdout)["adaylar"] if p.returncode in (0, 2) else p.stdout + p.stderr
    except ValueError:
        return p.returncode, p.stdout + p.stderr


def tek(betik, aday):
    kod, sonuc = kos(betik, [aday])
    assert kod in (0, 2), sonuc
    return kod, sonuc[0]


def vaka_kontrolleri(betik):
    """Check the case expectations and return the broken ones as a list (the break test reuses this with a mutated script)."""
    hata = []

    def bekle(ad, ok):
        if not ok:
            hata.append(ad)

    _, r = tek(betik, VAKALAR["mat"])
    bekle("mat: K2+K6 engel, ELE", {"K2", "K6"} <= set(r["engeller"]) and r["karar"] == "ELE")
    _, r = tek(betik, VAKALAR["tunel"])
    bekle("tunel: K2 engel, ELE", r["engeller"] == ["K2"] and r["karar"] == "ELE")
    _, r = tek(betik, VAKALAR["tirmalama"])
    bekle("tirmalama: K1 engel, ELE", "K1" in r["engeller"] and r["karar"] == "ELE")
    _, r = tek(betik, VAKALAR["kece"])
    bekle("kece: carpan 1,74", r["carpan"] == 1.74)
    bekle("kece: K1 engel, ELE", "K1" in r["engeller"] and r["karar"] == "ELE")
    bekle("kece: 'marj %42,7: hedefe %7,3 puan eksik'", any("marj %42,7: hedefe %7,3 puan eksik" in u for u in r["esige_uzaklik"]))
    kod, r = tek(betik, VAKALAR["bosluk"])
    bekle("bosluk: engel yok", r["engeller"] == [])
    bekle("bosluk: K1+K6 dogrulanamadi", {"K1", "K6"} <= set(r["dogrulanamayanlar"]))
    bekle("bosluk: karar DOGRULA (ELE degil, SAT-KOSULLU degil)", r["karar"] == "DOĞRULA")
    bekle("bosluk: puan dusuk", r["puan"] < 50)
    bekle("bosluk: cikis 2 (SAT yok)", kod == 2)
    kod, r = tek(betik, VAKALAR["iyi"])
    bekle("iyi: SAT >= 65", r["karar"] == "SAT" and r["puan"] >= 65)
    bekle("iyi: cikis 0", kod == 0)
    return hata


def test_gercek_vakalar():
    assert vaka_kontrolleri(BETIK) == []


def sinir_kontrolleri(betik):
    """Check threshold boundary values and return the broken expectations as a list."""
    hata = []
    ok = dict(VAKALAR["iyi"])

    def kapi(aday, kod):
        return tek(betik, aday)[1]["kapilar"][kod]["sonuc"]

    for ad, aday, kod, beklenen in (
        ("carpan 2,0 gecer", dict(ok, carpan=2.0), "K1", "GEÇTİ"),
        ("carpan 1,99 engel", dict(ok, carpan=1.99), "K1", "KANITLI-ENGEL"),
        ("satici 5 gecer", dict(ok, satici=5), "K2", "GEÇTİ"),
        ("satici 6 engel", dict(ok, satici=6), "K2", "KANITLI-ENGEL"),
        ("fiyat orani %90 gecer", dict(ok, satis_tl=1000, en_dusuk_tl=900), "K2", "GEÇTİ"),
        ("fiyat orani %89,9 engel", dict(ok, satis_tl=1000, en_dusuk_tl=899), "K2", "KANITLI-ENGEL"),
        ("ithalat 900 TL gecer", dict(ok, satis_tl=900), "K7", "GEÇTİ"),
        ("ithalat 899 TL engel", dict(ok, satis_tl=899), "K7", "KANITLI-ENGEL"),
        ("ithalat 899 TL K1 engel", dict(ok, satis_tl=899), "K1", "KANITLI-ENGEL"),
        ("yerli 450 TL gecer", dict(ok, model="yerli", satis_tl=450, en_dusuk_tl=420), "K7", "GEÇTİ"),
        ("yerli 449 TL engel", dict(ok, model="yerli", satis_tl=449, en_dusuk_tl=420), "K7", "KANITLI-ENGEL"),
        ("3.000 TL gecer", dict(ok, model="yerli", satis_tl=3000, en_dusuk_tl=2800), "K7", "GEÇTİ"),
        ("3.001 TL engel", dict(ok, model="yerli", satis_tl=3001, en_dusuk_tl=2800), "K7", "KANITLI-ENGEL"),
        ("teslim 20 gun gecer", dict(ok, teslim_gun=20), "K6", "GEÇTİ"),
        ("teslim 21 gun engel", dict(ok, teslim_gun=21), "K6", "KANITLI-ENGEL"),
        ("mevsim 4 ay gecer", dict(ok, mevsim="mevsimsel", test_pencerede="evet", pencere_ay=4), "K4", "GEÇTİ"),
        ("mevsim 3 ay engel", dict(ok, mevsim="mevsimsel", test_pencerede="evet", pencere_ay=3), "K4", "KANITLI-ENGEL"),
        ("test pencere disinda engel", dict(ok, mevsim="mevsimsel", test_pencerede="hayir", pencere_ay=6), "K4", "KANITLI-ENGEL"),
        ("yorum 150 gecer", dict(ok, yorum=150, reklamveren=None), "K3", "GEÇTİ"),
        ("yorum 149 gecmez", dict(ok, yorum=149, reklamveren=None), "K3", "DOĞRULANAMADI"),
        ("favori 5000 gecer", dict(ok, yorum=None, favori=5000, reklamveren=None), "K3", "GEÇTİ"),
        ("3 reklamveren gecer", dict(ok, yorum=None, reklamveren=3), "K3", "GEÇTİ"),
        ("2 reklamveren gecmez", dict(ok, yorum=None, reklamveren=2), "K3", "DOĞRULANAMADI"),
    ):
        if kapi(aday, kod) != beklenen:
            hata.append(ad)
    return hata


def test_sinir_degerleri():
    assert sinir_kontrolleri(BETIK) == []


def test_talep_asla_engel_degil_ve_risk_engel():
    r = tek(BETIK, dict(VAKALAR["iyi"], yorum=10, reklamveren=None))[1]
    assert r["kapilar"]["K3"]["sonuc"] == "DOĞRULANAMADI" or r["kapilar"]["K3"]["sonuc"] == "GEÇTİ"
    r = tek(BETIK, dict(VAKALAR["iyi"], yorum=None, reklamveren=None))[1]
    assert r["kapilar"]["K3"]["sonuc"] == "DOĞRULANAMADI" and "K3" not in r["engeller"]
    r = tek(BETIK, dict(VAKALAR["iyi"], risk="pil,kirilgan"))[1]
    assert "K5" in r["engeller"] and r["karar"] == "ELE"


def test_dogrulanamayan_kapi_puani_dusurur():
    a = tek(BETIK, VAKALAR["iyi"])[1]
    b = tek(BETIK, dict(VAKALAR["iyi"], gosterilebilir=None))[1]
    assert b["kapilar"]["K8"]["sonuc"] == "DOĞRULANAMADI" and b["puan"] == a["puan"] - 5


def test_kosullu_bandi():
    a = dict(VAKALAR["iyi"], carpan=2.0, wow=3, sepet=2, icerik=0, hediye=0, risk_dusuk=1, reklamveren=None)
    r = tek(BETIK, a)[1]
    assert 50 <= r["puan"] < 65 and r["karar"] == "SAT-KOŞULLU", r


def test_girdi_hatasi_cikis_3():
    with tempfile.TemporaryDirectory() as d:
        for icerik in ('[{"ad":"x","model":"ithalat","satiss_tl":5}]', '[{"ad":"x"}]', '[{"ad":"x","model":"ithalat","satis_tl":"abc"}]', "[]"):
            g = os.path.join(d, "g.json")
            open(g, "w").write(icerik)
            p = subprocess.run([sys.executable, str(BETIK), g], capture_output=True, text=True)
            assert p.returncode == 3, (icerik, p.stdout)
        assert subprocess.run([sys.executable, str(BETIK), os.path.join(d, "yok.json")], capture_output=True).returncode == 3


def test_tsv_girdisi_ve_hepsi_ele_cikis_2():
    with tempfile.TemporaryDirectory() as d:
        g = os.path.join(d, "a.tsv")
        with open(g, "w", encoding="utf-8") as f:
            f.write("ad\tmodel\tsatis_tl\tcarpan\nkotu\tithalat\t1100\t1,3\n")
        p = subprocess.run([sys.executable, str(BETIK), g], capture_output=True, text=True)
    assert p.returncode == 2 and "ELE" in p.stdout and "marj %23,1" in p.stdout


def _marj_hesap(satir, d):
    g = os.path.join(d, "marj.csv")
    baslik = ["urun", "pazar", "para", "satis_fiyati", "urun_maliyeti", "kargo", "gumruk_orani_yuzde", "tarife_kalemi", "araci_sabit",
              "odeme_yuzde", "odeme_sabit", "iade_orani_yuzde", "iade_birim_maliyet", "teslim_gun", "kaynak_notu"]
    with open(g, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(baslik)
        w.writerow(satir)
    cikti = os.path.join(d, "sonuc.tsv")
    env = {**os.environ, "VUE_PROFIL": os.path.join(d, "yok-profil.tsv")}
    p = subprocess.run([sys.executable, str(MARJ), g, "--cikti", cikti, "--bugun", "2026-11-28"], capture_output=True, text=True, cwd=d, env=env)
    assert p.returncode == 0, p.stdout
    return cikti


def test_marj_hesap_ile_ayni_sayi():
    for ad, usd, satis, beyan in (("kece", 4.66, 899, 0), ("bes", 5, 1599, 150), ("uc", 3, 1099, 150), ("yedi", 7.45, 1999, 150)):
        with tempfile.TemporaryDirectory() as d:
            maliyet = round(usd * KUR, 2)
            sonuc = _marj_hesap([ad, "TR", "TRY", satis, maliyet, 0, 60, 1, beyan, 4.29, 0.25, 10, 150, 15, "test"], d)
            with open(sonuc, encoding="utf-8") as f:
                beklenen = float(list(csv.DictReader(f, delimiter="\t"))[0]["carpan"])
            aday = dict(ad=ad, model="ithalat", satis_tl=satis, usd_maliyet=maliyet / KUR, kur=KUR, beyanname_tl=beyan, **ODEME)
            ben = tek(BETIK, aday)[1]["carpan"]
            assert abs(ben - beklenen) <= 0.01, (ad, ben, beklenen)
    # the margin-result option matches by product name
    with tempfile.TemporaryDirectory() as d:
        sonuc = _marj_hesap(["esle", "TR", "TRY", 1599, 252, 0, 60, 1, 150, 4.29, 0.25, 10, 150, 15, "test"], d)
        g = os.path.join(d, "a.json")
        json.dump([dict(ad="esle", model="ithalat", satis_tl=1599)], open(g, "w"))
        p = subprocess.run([sys.executable, str(BETIK), g, "--json", "--marj-sonuc", sonuc], capture_output=True, text=True)
        beklenen = float(list(csv.DictReader(open(sonuc, encoding="utf-8"), delimiter="\t"))[0]["carpan"])
        assert abs(json.loads(p.stdout)["adaylar"][0]["carpan"] - beklenen) < 0.006 and beklenen > 0


def test_belge_ve_kod_ayni_esikleri_tasir():
    sys.path.insert(0, str(BETIK.parent))
    import urun_skor as u
    metin = BELGE.read_text(encoding="utf-8")
    tablo = dict(re.findall(r"^\| `([a-z_]+)` \| ([\d.,]+) \|$", metin, re.M))
    kod = {k: v for k, v in u.ESIKLER.items()}
    kod.update({"agirlik_" + k: v for k, v in u.AGIRLIK.items()})
    assert set(tablo) == set(kod), (set(tablo) ^ set(kod))
    for k, v in kod.items():
        assert float(tablo[k].replace(",", ".")) == float(v), (k, tablo[k], v)
    assert sum(u.AGIRLIK.values()) == 100
    # TR ithalat tablosu: belgedeki satirlar formulle tutar (%1 hoshgoru)
    satirlar = re.findall(r"^\| (\d+) \| ~([\d.]+) \|$", metin, re.M)
    assert len(satirlar) == 4
    for usd, en_az in satirlar:
        hedef = float(en_az.replace(".", ""))
        assert abs(u.esik_satis(float(usd), KUR) - hedef) / hedef < 0.01, (usd, en_az, u.esik_satis(float(usd), KUR))
        assert abs(216 * float(usd) + 442 - hedef) / hedef < 0.01
    # esik fiyatinda carpan 2,0
    s = u.esik_satis(5, KUR)
    r = tek(BETIK, dict(ad="e", model="ithalat", satis_tl=s, usd_maliyet=5, kur=KUR, **ODEME))[1]
    assert abs(r["carpan"] - 2.0) < 0.01


def test_esik_secenegi_formulle_tutar_ve_varsayilani_degistirmez():
    """--esik USD [KUR]: K1 formuluyle ayni asgari satis; taban 900 TL; hatali girdi cikis 3; esikler ve adaylar modu ayni."""
    sys.path.insert(0, str(BETIK.parent))
    import urun_skor as u
    for usd in ("1.5", "2.5", "5", "8"):
        p = subprocess.run([sys.executable, str(BETIK), "--esik", usd, str(KUR)], capture_output=True, text=True)
        assert p.returncode == 0, p.stdout
        beklenen = max(u.esik_satis(float(usd), KUR), u.ESIKLER["ithalat_fiyat_min"])
        assert f"{beklenen:.0f} TL" in p.stdout, (usd, p.stdout, beklenen)
    assert "900 TL" in subprocess.run([sys.executable, str(BETIK), "--esik", "0.5"], capture_output=True, text=True).stdout
    for kotu in (["--esik"], ["--esik", "abc"], ["--esik", "-3"]):
        assert subprocess.run([sys.executable, str(BETIK), *kotu], capture_output=True).returncode == 3
    # varsayilan davranis: esikler sabit, 900 TL altindaki ithalat adayi hala ELE
    assert u.ESIKLER["marj_carpan_min"] == 2.0 and u.ESIKLER["ithalat_fiyat_min"] == 900
    assert tek(BETIK, dict(ad="ucuz", model="ithalat", satis_tl=500, usd_maliyet=1.5, kur=KUR, **ODEME))[1]["karar"] == "ELE"


def test_kirma_testi_esik_gevsetilirse_test_kirilir():
    """Marj, satici, fiyat ya da puan esigi koddan gevsetilirse testler kirilmali (kirma testi tutmayan kapi olculmemis sayilir)."""
    assert vaka_kontrolleri(BETIK) == [] and sinir_kontrolleri(BETIK) == []
    kaynak = BETIK.read_text(encoding="utf-8")
    for aranan, yeni in (('"marj_carpan_min": 2.0', '"marj_carpan_min": 1.5'), ('"satici_max": 5', '"satici_max": 8'),
                         ('"ithalat_fiyat_min": 900', '"ithalat_fiyat_min": 800'), ('"fiyat_orani_min": 90', '"fiyat_orani_min": 70'),
                         ('"teslim_gun_max": 20', '"teslim_gun_max": 40'), ('"sat_puan": 65', '"sat_puan": 95'),
                         ('"yorum_min": 150', '"yorum_min": 50')):
        assert aranan in kaynak, aranan
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "urun_skor.py")
            with open(yol, "w", encoding="utf-8") as f:
                f.write(kaynak.replace(aranan, yeni))
            assert vaka_kontrolleri(yol) + sinir_kontrolleri(yol), f"gevsetilen esik fark edilmedi: {yeni}"


def main():
    hatalar = 0
    for ad, f in sorted(globals().items()):
        if ad.startswith("test_") and callable(f):
            try:
                f()
                print(f"GECTI | {ad}")
            except Exception as e:  # noqa: BLE001
                hatalar += 1
                print(f"KALDI | {ad} | {type(e).__name__}: {e}")
    print(f"TOPLAM: {hatalar} kaldi")
    return 1 if hatalar else 0


if __name__ == "__main__":
    sys.exit(main())
