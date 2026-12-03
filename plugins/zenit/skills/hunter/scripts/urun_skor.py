#!/usr/bin/env python3
"""Urun skoru: 8 kapi + 0-100 puan + karar (yalniz Python 3 standart kutuphanesi).

Kullanim:
  urun_skor.py ADAYLAR.tsv|ADAYLAR.json [--json] [--marj-sonuc marj-sonuc.tsv]
  urun_skor.py --esik USD [KUR]   # taramadan ONCE: bu tedarik fiyatindaki ithalat urunu en az kac TL'ye satilmali (K1 formulu, esikleri degistirmez)

Tanim ve gerekce: core/knowledge/good-product.md (esik tablosu belgeyle AYNI sayilari tasir; testi var).
Girdi: aday basina olculen alanlar; bos / '-' / '?' / 'dogrulanamadi' = olculmedi.
Kapi sonucu: GECTI | KANITLI-ENGEL | DOGRULANAMADI. Kanitli engel varsa karar ELE; tahmin yok.
Karar: ELE (kanitli engel) | DOGRULA (K1 ya da K6 olculmedi: SAT verilmez) | SAT (>=65) | SAT-KOSULLU (50-64) | ELE (<50).
Alanlar:
  ad, model(ithalat|yerli|tr_bosluk), satis_tl, usd_maliyet, kur, maliyet_tl, kargo_tl, gumruk_orani, beyanname_tl, kdv,
  odeme_yuzde, odeme_sabit, iade_orani, iade_birim_tl, carpan (marj_hesap.py ciktisi),
  satici, en_dusuk_tl, yorum, favori, reklamveren, arama_ilgisi(yukselen|sabit_yuksek|dusuk),
  mevsim(yilboyu|mevsimsel), pencere_ay, test_pencerede(evet|hayir), risk(yok|saglik_kozmetik,gida,ilac,pil,cocuk,marka,ce,kimyasal,kirilgan),
  ayni_urun(evet|hayir), teslim_gun, teklif_var(evet|hayir), iade_kosulu(belli|belirsiz|yok), gosterilebilir(evet|hayir),
  wow, sepet, icerik, hediye, risk_dusuk (hepsi 0-3).
Cikis: 0 = en az bir SAT/SAT-KOSULLU, 2 = SAT yok (hepsi ELE/DOGRULA), 3 = girdi hatasi.
"""
import csv
import json
import os
import sys

# ESIK TABLOSU: core/knowledge/good-product.md "Esik sabitleri" tablosuyla ayni (test: urun_skor_test.py). Gevsetme yok.
ESIKLER = {
    "marj_carpan_min": 2.0,
    "satici_max": 5,
    "fiyat_orani_min": 90,
    "yorum_min": 150,
    "favori_min": 5000,
    "reklamveren_min": 3,
    "pencere_ay_min": 4,
    "teslim_gun_max": 20,
    "fiyat_min": 450,
    "fiyat_max": 3000,
    "ithalat_fiyat_min": 900,
    "sat_puan": 65,
    "kosullu_puan": 50,
    "ceza_dogrulanamadi": 5,
}
# Import landed-cost assumptions (marj-ivme-puan.md section 4; unverified until confirmed with an official source -> WARNING)
VARSAYILAN = {"gumruk_orani": 60.0, "beyanname_tl": 150.0, "kdv": 20.0}
# Puan agirliklari (toplam 100)
AGIRLIK = {"talep": 25, "marj": 20, "rekabet": 15, "wow": 15, "sepet": 10, "icerik": 5, "hediye": 5, "risk": 5}
REKABET = {0: 15, 1: 12, 2: 12, 3: 9, 4: 6, 5: 3}  # satici sayisi -> puan (>5 kapida elenir)
RISKLER = {"saglik_kozmetik", "gida", "ilac", "pil", "cocuk", "marka", "ce", "kimyasal", "kirilgan"}
GECTI, ENGEL, BILINMEZ = "GEÇTİ", "KANITLI-ENGEL", "DOĞRULANAMADI"
BOS = {"", "-", "?", "dogrulanamadi", "doğrulanamadı"}
ALANLAR = ["ad", "model", "satis_tl", "usd_maliyet", "kur", "maliyet_tl", "kargo_tl", "gumruk_orani", "beyanname_tl",
           "kdv", "odeme_yuzde", "odeme_sabit", "iade_orani", "iade_birim_tl", "carpan", "satici", "en_dusuk_tl",
           "yorum", "favori", "reklamveren", "arama_ilgisi", "mevsim", "pencere_ay", "test_pencerede", "risk",
           "ayni_urun", "teslim_gun", "teklif_var", "iade_kosulu", "gosterilebilir", "wow", "sepet", "icerik",
           "hediye", "risk_dusuk"]
SAYISAL = {"satis_tl", "usd_maliyet", "kur", "maliyet_tl", "kargo_tl", "gumruk_orani", "beyanname_tl", "kdv",
           "odeme_yuzde", "odeme_sabit", "iade_orani", "iade_birim_tl", "carpan", "satici", "en_dusuk_tl", "yorum",
           "favori", "reklamveren", "pencere_ay", "teslim_gun", "wow", "sepet", "icerik", "hediye", "risk_dusuk"}
SECENEK = {"model": {"ithalat", "yerli", "tr_bosluk"}, "arama_ilgisi": {"yukselen", "sabit_yuksek", "dusuk"},
           "mevsim": {"yilboyu", "mevsimsel"}, "test_pencerede": {"evet", "hayir"}, "ayni_urun": {"evet", "hayir"},
           "teklif_var": {"evet", "hayir"}, "iade_kosulu": {"belli", "belirsiz", "yok"},
           "gosterilebilir": {"evet", "hayir"}}


class GirdiHatasi(Exception):
    pass


def tr(x, ondalik=1):
    """Turkce sayi bicimi (virgul)."""
    return f"{x:.{ondalik}f}".replace(".", ",")


def temizle(ad, ham, etiket):
    if ham is None:
        return None
    if isinstance(ham, (int, float)) and not isinstance(ham, bool):
        return float(ham) if ad in SAYISAL else str(ham)
    m = str(ham).strip()
    if m.lower() in BOS:
        return None
    if ad in SAYISAL:
        try:
            return float(m.replace(",", "."))
        except ValueError:
            raise GirdiHatasi(f"{etiket}: {ad} sayi degil ('{m}'). Bilinmiyorsa bos birak")
    return m if ad == "ad" else m.lower().translate(str.maketrans("ıİşçğöü", "iiscgou"))


def oku_girdi(yol):
    with open(yol, encoding="utf-8-sig", newline="") as f:
        metin = f.read()
    if yol.lower().endswith(".json") or metin.lstrip().startswith(("[", "{")):
        try:
            veri = json.loads(metin)
        except ValueError as e:
            raise GirdiHatasi(f"{yol}: JSON okunamadi ({e})")
        if isinstance(veri, dict):
            veri = veri.get("adaylar", [])
        if not isinstance(veri, list):
            raise GirdiHatasi(f"{yol}: JSON aday listesi olmali")
        satirlar = veri
    else:
        okuyucu = csv.DictReader(metin.splitlines(), delimiter="\t")
        satirlar = list(okuyucu)
    if not satirlar:
        raise GirdiHatasi(f"{yol}: aday satiri yok")
    adaylar = []
    for i, s in enumerate(satirlar, 1):
        if not isinstance(s, dict):
            raise GirdiHatasi(f"aday {i}: nesne olmali")
        bilinmeyen = [k for k in s if k not in ALANLAR]
        if bilinmeyen:
            raise GirdiHatasi(f"aday {i}: bilinmeyen alan {', '.join(bilinmeyen)} (yazim hatasi sessizce 'olculmedi' olmasin)")
        etiket = f"aday {i} ({s.get('ad') or '?'})"
        a = {k: temizle(k, s.get(k), etiket) for k in ALANLAR}
        if not a["ad"]:
            raise GirdiHatasi(f"aday {i}: ad bos")
        if a["model"] not in SECENEK["model"]:
            raise GirdiHatasi(f"{etiket}: model ithalat|yerli|tr_bosluk olmali (kaynak modeli yazilir)")
        for k, izinli in SECENEK.items():
            if a[k] is not None and a[k] not in izinli:
                raise GirdiHatasi(f"{etiket}: {k} '{a[k]}' gecersiz ({'|'.join(sorted(izinli))})")
        for k in ("wow", "sepet", "icerik", "hediye", "risk_dusuk"):
            if a[k] is not None and not 0 <= a[k] <= 3:
                raise GirdiHatasi(f"{etiket}: {k} 0-3 olmali")
        if a["risk"]:
            kodlar = {x.strip() for x in a["risk"].replace(";", ",").split(",") if x.strip()}
            if kodlar != {"yok"} and not kodlar <= RISKLER:
                raise GirdiHatasi(f"{etiket}: risk kodu gecersiz ({', '.join(sorted(kodlar - RISKLER - {'yok'}))})")
            a["risk"] = ",".join(sorted(kodlar))
        adaylar.append(a)
    return adaylar


def marj_sonuc_oku(yol):
    """Read the TSV written by marj_hesap.py: product -> multiplier."""
    with open(yol, encoding="utf-8", newline="") as f:
        okuyucu = csv.DictReader(f, delimiter="\t")
        if not {"urun", "carpan"} <= set(okuyucu.fieldnames or []):
            raise GirdiHatasi(f"{yol}: marj_hesap.py ciktisi degil (urun, carpan sutunu yok)")
        return {s["urun"].strip(): float(s["carpan"]) for s in okuyucu}


def esik_satis(usd, kur, a=None):
    """Minimum sale price (TL) for an imported product to exceed a 50% margin (multiplier 2.0); same formula as marj_hesap.py."""
    a = a or {}
    g = a.get("gumruk_orani", VARSAYILAN["gumruk_orani"]) / 100
    beyan = a.get("beyanname_tl", VARSAYILAN["beyanname_tl"])
    kdv = a.get("kdv", VARSAYILAN["kdv"]) / 100
    oy, os_, ior, ib = a.get("odeme_yuzde", 4.29) / 100, a.get("odeme_sabit", 0.25), a.get("iade_orani", 10) / 100, a.get("iade_birim_tl", 150)
    c = usd * kur
    sabit = c * (1 + g) + beyan + os_ + ior * ib
    return (ESIKLER["marj_carpan_min"] * sabit) / (1 / (1 + kdv) - ESIKLER["marj_carpan_min"] * oy)


def carpan_hesapla(a, uyarilar):
    """Return (multiplier | None, reason). Missing input gives None (no guessing)."""
    if a["carpan"] is not None:
        return a["carpan"], "marj_hesap carpani"
    satis = a["satis_tl"]
    ithalat = a["model"] == "ithalat"
    maliyet = a["maliyet_tl"]
    if maliyet is None and a["usd_maliyet"] is not None and a["kur"] is not None:
        maliyet = a["usd_maliyet"] * a["kur"]
    gerekli = {"satis_tl": satis, "maliyet (maliyet_tl ya da usd_maliyet+kur)": maliyet, "odeme_yuzde": a["odeme_yuzde"],
               "odeme_sabit": a["odeme_sabit"], "iade_orani": a["iade_orani"], "iade_birim_tl": a["iade_birim_tl"]}
    eksik = [k for k, v in gerekli.items() if v is None]
    if eksik:
        return None, "iniş maliyeti için eksik: " + ", ".join(eksik)
    kargo = a["kargo_tl"] or 0.0
    if ithalat:
        varsayilan_kullanildi = [k for k in VARSAYILAN if a[k] is None]
        if varsayilan_kullanildi:
            uyarilar.append(f"{a['ad']}: {', '.join(varsayilan_kullanildi)} varsayım (marj-ivme-puan.md §4, doğrulanmadı)")
        g = (a["gumruk_orani"] if a["gumruk_orani"] is not None else VARSAYILAN["gumruk_orani"]) / 100
        beyan = a["beyanname_tl"] if a["beyanname_tl"] is not None else VARSAYILAN["beyanname_tl"]
        gumruk = (maliyet + kargo) * g  # marj_hesap.py: TR pazarinda matrah kargo dahil
    else:
        gumruk, beyan = 0.0, 0.0
    kdv = a["kdv"] if a["kdv"] is not None else VARSAYILAN["kdv"]
    inis = maliyet + kargo + gumruk + beyan + satis * a["odeme_yuzde"] / 100 + a["odeme_sabit"] + a["iade_orani"] / 100 * a["iade_birim_tl"]
    net = satis / (1 + kdv / 100)
    return net / inis, "iniş maliyetinden hesaplandı"


def kapilar(a, carpan, carpan_not):
    """Return ({gate code: (result, reason)}, distances list)."""
    k, uz = {}, []
    ithalat = a["model"] == "ithalat"
    satis = a["satis_tl"]
    # K1 marj (ithalatta satis < 900 TL de kanitli engel; marj bilinirse ikisi birlikte yazilir)
    nedenler = []
    if ithalat and satis is not None and satis < ESIKLER["ithalat_fiyat_min"]:
        nedenler.append(f"ithalat ürünü satış {tr(satis, 0)} TL < {ESIKLER['ithalat_fiyat_min']} TL")
        uz.append(f"K1: satış {tr(satis, 0)} TL, ithalat tabanına {tr(ESIKLER['ithalat_fiyat_min'] - satis, 0)} TL eksik")
    if carpan is not None:
        marj = (1 - 1 / carpan) * 100
        hedef = (1 - 1 / ESIKLER["marj_carpan_min"]) * 100
        if carpan + 1e-9 < ESIKLER["marj_carpan_min"]:
            nedenler.append(f"çarpan {tr(carpan, 2)} < {tr(ESIKLER['marj_carpan_min'], 1)}")
            uz.append(f"K1: marj %{tr(marj)}: hedefe %{tr(hedef - marj)} puan eksik")
    if nedenler:
        k["K1"] = (ENGEL, "; ".join(nedenler))
    elif carpan is None:
        k["K1"] = (BILINMEZ, carpan_not)
    else:
        k["K1"] = (GECTI, f"çarpan {tr(carpan, 2)} (marj %{tr(marj)})")
    # K2 rekabet
    s, d = a["satici"], a["en_dusuk_tl"]
    engel = []
    if s is not None and s > ESIKLER["satici_max"]:
        engel.append(f"{tr(s, 0)} satıcı > {ESIKLER['satici_max']}")
        uz.append(f"K2: {tr(s - ESIKLER['satici_max'], 0)} satıcı fazla")
    if d is not None and satis is not None and d < satis * ESIKLER["fiyat_orani_min"] / 100:
        engel.append(f"en düşük TR fiyat {tr(d, 0)} TL < satışın %{ESIKLER['fiyat_orani_min']}'ı ({tr(satis * ESIKLER['fiyat_orani_min'] / 100, 0)} TL)")
        uz.append(f"K2: en düşük fiyat eşiğin {tr(satis * ESIKLER['fiyat_orani_min'] / 100 - d, 0)} TL altında")
    if engel:
        k["K2"] = (ENGEL, "; ".join(engel))
    elif s is None or d is None or satis is None:
        k["K2"] = (BILINMEZ, "satıcı sayısı / en düşük TR fiyat / satış fiyatı eksik")
    else:
        k["K2"] = (GECTI, f"{tr(s, 0)} satıcı, en düşük {tr(d, 0)} TL")
    # K3 demand (never blocks)
    kaynaklar = talep_kaynaklari(a)
    if kaynaklar:
        k["K3"] = (GECTI, "kanıt: " + ", ".join(kaynaklar))
    else:
        olculdu = any(a[x] is not None for x in ("yorum", "favori", "reklamveren", "arama_ilgisi"))
        k["K3"] = (BILINMEZ, "ölçüldü ama eşik altı (engel değil)" if olculdu else "talep kanıtı yok (engel değil)")
    # K4 mevsim
    if a["mevsim"] == "yilboyu":
        k["K4"] = (GECTI, "yıl boyu")
    elif a["mevsim"] == "mevsimsel":
        if a["pencere_ay"] is None or a["test_pencerede"] is None:
            k["K4"] = (BILINMEZ, "mevsim penceresi / test tarihi eksik")
        elif a["pencere_ay"] < ESIKLER["pencere_ay_min"] or a["test_pencerede"] == "hayir":
            k["K4"] = (ENGEL, f"mevsim penceresi {tr(a['pencere_ay'], 0)} ay, test pencerede: {a['test_pencerede']}")
            uz.append("K4: pencere ≥ %d ay ve test tarihi pencerede olmalı" % ESIKLER["pencere_ay_min"])
        else:
            k["K4"] = (GECTI, f"pencere {tr(a['pencere_ay'], 0)} ay, test pencerede")
    else:
        k["K4"] = (BILINMEZ, "mevsim ölçülmedi")
    # K5 risk
    if a["risk"] is None:
        k["K5"] = (BILINMEZ, "risk taraması yapılmadı")
    elif a["risk"] == "yok":
        k["K5"] = (GECTI, "risk yok")
    else:
        k["K5"] = (ENGEL, "risk: " + a["risk"])
        uz.append("K5: riskli kategori (" + a["risk"] + ")")
    # K6 tedarik
    teklif = a["teklif_var"] == "evet"
    td = a["teslim_gun"]
    if a["ayni_urun"] == "hayir" and not teklif:
        k["K6"] = (ENGEL, "aynı ürün tedarikçide doğrulanmadı (benzer ürün sayılmaz)")
        uz.append("K6: aynı ürün bulunmalı (yalnız benzeri var)")
    elif td is not None and td > ESIKLER["teslim_gun_max"] and not teklif:
        k["K6"] = (ENGEL, f"teslim {tr(td, 0)} gün > {ESIKLER['teslim_gun_max']}")
        uz.append(f"K6: teslim {tr(td - ESIKLER['teslim_gun_max'], 0)} gün fazla")
    elif a["iade_kosulu"] == "yok":
        k["K6"] = (ENGEL, "iade/değişim koşulu yok")
        uz.append("K6: iade/değişim koşulu belli olmalı")
    else:
        ayni = a["ayni_urun"] == "evet" or teklif
        gonderim = teklif or (td is not None and td <= ESIKLER["teslim_gun_max"])
        if ayni and gonderim and a["iade_kosulu"] == "belli":
            k["K6"] = (GECTI, "aynı ürün doğrulandı, gönderim/teklif var, iade koşulu belli")
        else:
            eksik = [n for n, ok in (("aynı ürün/teklif", ayni), ("gönderim süresi/teklif", gonderim), ("iade koşulu", a["iade_kosulu"] == "belli")) if not ok]
            k["K6"] = (BILINMEZ, "eksik: " + ", ".join(eksik))
    # K7 fiyat bandi
    if satis is None:
        k["K7"] = (BILINMEZ, "satış fiyatı eksik")
    else:
        alt = ESIKLER["ithalat_fiyat_min"] if ithalat else ESIKLER["fiyat_min"]
        if satis < alt or satis > ESIKLER["fiyat_max"]:
            k["K7"] = (ENGEL, f"satış {tr(satis, 0)} TL bant dışı ({alt}-{ESIKLER['fiyat_max']})")
            uz.append(f"K7: satış {tr(satis, 0)} TL, bant {alt}-{ESIKLER['fiyat_max']} TL")
        else:
            k["K7"] = (GECTI, f"satış {tr(satis, 0)} TL")
    # K8 gosterilebilirlik
    if a["gosterilebilir"] == "evet":
        k["K8"] = (GECTI, "ilk 3 sn tek planda gösterilir")
    elif a["gosterilebilir"] == "hayir":
        k["K8"] = (ENGEL, "ilk 3 sn tek planda gösterilemiyor")
        uz.append("K8: kanıt anı tarif edilemiyor")
    else:
        k["K8"] = (BILINMEZ, "gösterilebilirlik ölçülmedi")
    return k, uz


def talep_kaynaklari(a):
    r = []
    if (a["yorum"] or 0) >= ESIKLER["yorum_min"]:
        r.append(f"yorum {tr(a['yorum'], 0)}")
    elif (a["favori"] or 0) >= ESIKLER["favori_min"]:
        r.append(f"favori {tr(a['favori'], 0)}")
    if (a["reklamveren"] or 0) >= ESIKLER["reklamveren_min"]:
        r.append(f"{tr(a['reklamveren'], 0)} reklamveren")
    if a["arama_ilgisi"] in ("yukselen", "sabit_yuksek"):
        r.append("arama ilgisi " + a["arama_ilgisi"])
    return r


def puanla(a, carpan, gk):
    p = {}
    p["talep"] = {0: 0, 1: 15, 2: 22}.get(len(talep_kaynaklari(a)), 25)
    p["marj"] = 0.0 if carpan is None else max(0.0, min(AGIRLIK["marj"], 10 * (carpan - 1)))
    if gk["K1"][0] != GECTI:
        p["marj"] = 0.0
    s = a["satici"]
    p["rekabet"] = REKABET.get(int(s), 0) if s is not None and gk["K2"][0] != ENGEL else 0
    for alan, anahtar in (("wow", "wow"), ("sepet", "sepet"), ("icerik", "icerik"), ("hediye", "hediye"), ("risk_dusuk", "risk")):
        p[anahtar] = AGIRLIK[anahtar] * (a[alan] or 0) / 3
    ceza = ESIKLER["ceza_dogrulanamadi"] * sum(1 for v in gk.values() if v[0] == BILINMEZ)
    toplam = max(0.0, sum(p.values()) - ceza)
    return p, ceza, toplam


def degerlendir(a, carpan_ek=None, uyarilar=None):
    uyarilar = uyarilar if uyarilar is not None else []
    if a["carpan"] is None and carpan_ek is not None:
        a = dict(a, carpan=carpan_ek)
    carpan, carpan_not = carpan_hesapla(a, uyarilar)
    gk, uz = kapilar(a, carpan, carpan_not)
    p, ceza, toplam = puanla(a, carpan, gk)
    engeller = [kod for kod, v in gk.items() if v[0] == ENGEL]
    bilinmez = [kod for kod, v in gk.items() if v[0] == BILINMEZ]
    if engeller:
        karar = "ELE"
    elif gk["K1"][0] != GECTI or gk["K6"][0] != GECTI:
        karar = "DOĞRULA"  # no SAT before margin or supply is measured; there is no proven blocker either, so not ELE
    elif toplam >= ESIKLER["sat_puan"]:
        karar = "SAT"
    elif toplam >= ESIKLER["kosullu_puan"]:
        karar = "SAT-KOŞULLU"
    else:
        karar = "ELE"
        uz.append(f"puan {tr(toplam)}: SAT-KOŞULLU için {tr(ESIKLER['kosullu_puan'] - toplam)} puan eksik")
    if karar == "SAT-KOŞULLU":
        uz.append(f"puan {tr(toplam)}: SAT için {tr(ESIKLER['sat_puan'] - toplam)} puan eksik")
    return {"ad": a["ad"], "model": a["model"], "karar": karar, "puan": round(toplam, 1),
            "puan_kirilim": {k: round(v, 1) for k, v in p.items()}, "ceza": ceza, "carpan": None if carpan is None else round(carpan, 2),
            "kapilar": {kod: {"sonuc": v[0], "neden": v[1]} for kod, v in gk.items()},
            "engeller": engeller, "dogrulanamayanlar": bilinmez, "esige_uzaklik": uz,
            "ilk_testte_dogrula": [f"{kod}: {gk[kod][1]}" for kod in bilinmez]}


SIRA = {"SAT": 0, "SAT-KOŞULLU": 1, "DOĞRULA": 2, "ELE": 3}


def calistir(adaylar, marj_sonuc=None):
    uyarilar, sonuc = [], []
    for a in adaylar:
        sonuc.append(degerlendir(a, (marj_sonuc or {}).get(a["ad"]), uyarilar))
    sonuc.sort(key=lambda r: (SIRA[r["karar"]], -r["puan"], r["ad"]))
    return sonuc, list(dict.fromkeys(uyarilar))


def main(argv):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 3
    if argv[1] == "--esik":
        try:
            usd = float(argv[2].replace(",", "."))
            kur = float(argv[3].replace(",", ".")) if len(argv) > 3 else 50.0
            if usd <= 0 or kur <= 0:
                raise ValueError
        except (IndexError, ValueError):
            print("HATA: --esik USD [KUR] (pozitif sayi; KUR verilmezse 50)")
            return 3
        en_az = max(esik_satis(usd, kur), ESIKLER["ithalat_fiyat_min"])
        print(f"{tr(usd, 2)} $ x {tr(kur, 2)} kur: ithalat urunu en az {tr(en_az, 0)} TL'ye satilmali "
              f"(marj >= %50 ve taban {ESIKLER['ithalat_fiyat_min']} TL); altindaki satis fiyati K1'de ELE olur. Gumruk/beyanname varsayim: marj-ivme-puan.md §4.")
        return 0
    json_cikti = "--json" in argv
    try:
        marj = marj_sonuc_oku(argv[argv.index("--marj-sonuc") + 1]) if "--marj-sonuc" in argv else None
        adaylar = oku_girdi(argv[1])
    except (OSError, GirdiHatasi, IndexError, ValueError) as e:
        print(f"HATA: {e}")
        return 3
    sonuc, uyarilar = calistir(adaylar, marj)
    if json_cikti:
        print(json.dumps({"adaylar": sonuc, "uyarilar": uyarilar}, ensure_ascii=False, indent=2))
    else:
        for i, r in enumerate(sonuc, 1):
            print(f"{i}. {r['ad']} [{r['model']}] — {r['karar']} · puan {tr(r['puan'])}/100" + (f" · çarpan {tr(r['carpan'], 2)}" if r["carpan"] else ""))
            for kod, v in r["kapilar"].items():
                if v["sonuc"] != GECTI:
                    print(f"   {kod} {v['sonuc']}: {v['neden']}")
            for u in r["esige_uzaklik"]:
                print(f"   eşiğe uzaklık: {u}")
            if r["karar"] in ("SAT", "SAT-KOŞULLU", "DOĞRULA") and r["ilk_testte_dogrula"]:
                print("   ilk testte doğrula: " + " | ".join(r["ilk_testte_dogrula"]))
        for u in uyarilar:
            print(f"UYARI {u}")
        n = {k: sum(1 for r in sonuc if r["karar"] == k) for k in SIRA}
        print("TOPLAM: " + ", ".join(f"{v} {k}" for k, v in n.items()))
    return 0 if any(r["karar"] in ("SAT", "SAT-KOŞULLU") for r in sonuc) else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
