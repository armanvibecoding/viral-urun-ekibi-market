#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kollar arası dosya alışverişi (arayüz sözleşmesi sürüm 1 ve 2). Yalnız standart kütüphane.

  ürün bulundu (SAT)  -> urun-yaz   -> is/NN-urun/magaza/urun-paketi.json   (mağaza kolunun girdisi)
  mağaza kuruldu      -> magaza-oku -> is/NN-urun/magaza/marka-kilidi.md    (video kolunun okuduğu özet)
                                       [--cikti-dizin is/NN-urun/kurgu: video-ayar.json + onayli-iddialar.txt]
  videolar teslim     -> video-yaz  -> is/NN-urun/magaza/video-paketi.json  (mağazaya geri dönüş)

Kullanım:
  bridge.py dogrula urun|magaza|video DOSYA [--tam]   bridge.py dogrula zincir URUN MAGAZA [VIDEO]
                                       (null + eksik[] dürüst "bilinmiyor"dur: geçer, "EKSİK:" basar; fiyat 0, yer tutucu, kaynaksız marka adı = HATA; --tam eksik de HATA)
  bridge.py urun-yaz --cikti F --ad "<tedarikçideki ad>" --foto <dosya|URL> (--ulke TR | --pazar ABD)
          [--dil tr] [--para TRY] [--nis nis-gadget | --nis-kodu evcil] [--tedarik "9.4 USD" | --marj-csv is/firsat/marj.csv]
          [--ozellik "ad|deger|birim|kaynak"]... [--varyant "Gri|var"]... [--rakip "marka|url|fiyat"]...
          [--kanit "kaynak|url|YYYY-AA-GG|ölçü"]... [--kanit-md is/firsat/kanit/NN.md] [--teklif-tsv is/NN/teklif/teklif.tsv]
  bridge.py fiyat [--teklif-tsv F] [--pazar US]      teklifin TEK kaynağı (bizim satırı > sabit kural 2'li %10, 3'lü %18)
  bridge.py magaza-oku MAGAZA-PAKETI.json [--cikti marka-kilidi.md] [--cikti-dizin is/NN/kurgu]
  bridge.py iddia-kontrol MAGAZA-PAKETI.json METIN_ya_da_AYAR.json [...]   listede olmayan uydurma veri (sayı, belge,
                                       otorite) = çıkış 1; sağlık/sonuç dili = uyarı + bilgi notu, çıkış değişmez
  bridge.py video-yaz TESLIM_KLASORU [--cikti is/NN/magaza/video-paketi.json] [--pdp V02]... [--hero V03]...
          [--dil tr|yok] [--olcum "V01.mp4=1080x1920:12.4"]... [--urun F] [--magaza F]
  bridge.py video-sec VIDEO-PAKETI.json              mağazaya yüklenecekler (yalnız pdp-galeri ve hero)
  bridge.py denetci-raporu probe-search|shopper-conversion RAPOR.md   denetçi raporu kapısı: 0 GEÇTİ · 1 KALDI · 3 olculemedi

Şema ve doğrulayıcı yanındaki ../contracts/ klasöründedir (tek kaynak; summary.json özetlerini
tests/repo/contracts_test.py denetler). Bilinmeyen alan YAZILMAZ: verilmeyen seçenek dosyaya girmez, uydurulmaz.
Teklif verilirse (--teklif-tsv) dosya sürüm 2 olur; verilmezse sürüm 1. Çıkış: 0 geçti, 1 hata, 2 kullanım.
"""
import argparse
import csv
import glob
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from urllib.parse import urlparse

BURASI = os.path.dirname(os.path.abspath(__file__))
NIS_ESLEME = os.path.join(BURASI, "..", "knowledge", "niche-map.tsv")
# Fixed pack rule (default of the store stage). NOT used when the offer has a `bizim` row.
SABIT_PAKETLER = [{"adet": 1, "indirim_yuzde": 0}, {"adet": 2, "indirim_yuzde": 10}, {"adet": 3, "indirim_yuzde": 18}]
PAZAR = {  # ISO-3166 country -> (language, currency)
    "US": ("en", "USD"), "TR": ("tr", "TRY"), "GB": ("en", "GBP"), "DE": ("de", "EUR"), "FR": ("fr", "EUR"),
    "ES": ("es", "EUR"), "IT": ("it", "EUR"), "NL": ("nl", "EUR"), "CA": ("en", "CAD"), "AU": ("en", "AUD"),
}
PAZAR_AD = {"ABD": "US", "USA": "US", "UK": "GB", "TÜRKİYE": "TR", "TURKIYE": "TR", "İNGİLTERE": "GB", "ALMANYA": "DE",
            "FRANSA": "FR", "İSPANYA": "ES", "KANADA": "CA"}
_PD = None


def dogrulayici():
    global _PD
    if _PD is None:
        yol = os.path.join(BURASI, "..", "contracts", "package_validate.py")
        if not os.path.exists(yol):
            raise SystemExit("HATA: doğrulayıcı yok: %s" % yol)
        spec = importlib.util.spec_from_file_location("paket_dogrula", yol)
        _PD = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_PD)
    return _PD


def sema_hatalari(tur, veri):
    """Error list only (empty = valid). For external users such as kurgu_kontrol.py."""
    return dogrulayici().dogrula(tur, veri)[0]


def oku_json(yol):
    try:
        return dogrulayici().yukle(yol)
    except OSError:
        raise SystemExit("HATA: dosya yok ya da okunamadı: %s" % yol)
    except ValueError as e:
        raise SystemExit("HATA: JSON bozuk: %s (%s)" % (yol, e))


def parcala(metin, n, ad):
    p = [x.strip() for x in metin.split("|")]
    if len(p) > n:
        raise SystemExit("HATA: --%s en çok %d parça alır (| ile ayrılır): %r" % (ad, n, metin))
    return p + [""] * (n - len(p))


def sayi_ya_da_metin(s):
    try:
        f = float(s.replace(",", "."))
    except ValueError:
        return s
    return int(f) if f == int(f) and "." not in s and "," not in s else f


def sayi(metin):
    """'39,99' / '$39.99' / '1.299,00' -> float; okunamazsa None."""
    t = re.sub(r"[^\d.,]", "", metin or "")
    if not t:
        return None
    if "," in t and "." in t:
        t = t.replace(".", "").replace(",", ".") if t.rfind(",") > t.rfind(".") else t.replace(",", "")
    elif "," in t:
        t = t.replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def yaz_json(yol, veri):
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    with open(yol, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(veri, ensure_ascii=False, indent=2) + "\n")


def rapor(hatalar, uyarilar, yol):
    for u in uyarilar:
        print("UYARI:", u)
    for h in hatalar:
        print("HATA:", h)
    print("SONUÇ: %s — %s" % ("GEÇTİ" if not hatalar else "KALDI (dosya yazılmadı ya da kullanılmaz)", yol))
    return 0 if not hatalar else 1


# ------------------------------------------------------------------ helpers (market, niche, offer, evidence)
def pazar_coz(kod):
    k = kod.strip().upper()
    k = PAZAR_AD.get(k, k)
    if k not in PAZAR:
        raise SystemExit("HATA: pazar tanınmadı: %s (ISO kodu ver: %s)" % (kod, ", ".join(sorted(PAZAR))))
    return k


def nis_coz(kod):
    """Team niche code (hunter/sources/spy/references/nisler.md) -> store niche suffix. (niche, warning|None)"""
    tablo = {}
    with open(NIS_ESLEME, encoding="utf-8") as f:
        for satir in f:
            if satir.startswith("#") or not satir.strip() or satir.startswith("kod\t"):
                continue
            a, b = satir.rstrip("\n").split("\t")
            tablo[a] = b
    if kod in tablo:
        return tablo[kod], None
    return "nis-gadget", "niş kodu '%s' eşleme tablosunda yok; nis-gadget yazıldı (core/knowledge/niche-map.tsv)" % kod


def teklif_satirlari(yol, pazar=None):
    with open(yol, encoding="utf-8", newline="") as f:
        satirlar = list(csv.DictReader(f, delimiter="\t"))
    if pazar:
        esdeger = {pazar, "UK" if pazar == "GB" else pazar}
        satirlar = [s for s in satirlar if (s.get("pazar") or "").strip().upper() in esdeger]
    return satirlar


def paket_coz(metin):
    """teklif.tsv `paket` column ('1x;2x:-15%;3x:-25%') -> [{adet, indirim_yuzde}]; unreadable parts are skipped."""
    out = []
    for parca in (metin or "").split(";"):
        m = re.match(r"^\s*(\d+)\s*x\s*(?::\s*-?\s*(\d+(?:[.,]\d+)?)\s*%)?\s*$", parca)
        if m:
            y = float((m.group(2) or "0").replace(",", "."))
            out.append({"adet": int(m.group(1)), "indirim_yuzde": int(y) if y == int(y) else y})
    return out


def teklif_kaynagi(teklif_tsv, pazar):
    """SINGLE price source. If teklif.tsv has a `bizim` row for this market, use it (last row wins); otherwise the fixed rule."""
    if teklif_tsv and os.path.exists(teklif_tsv):
        bizim = [s for s in teklif_satirlari(teklif_tsv, pazar) if (s.get("tur") or "").strip() == "bizim"]
        if bizim:
            b = bizim[-1]
            t = {"kaynak": "teklif.tsv"}
            f = sayi(b.get("fiyat"))
            if f:
                t["fiyat"] = f
                t["para"] = (b.get("para") or PAZAR.get(pazar, ("", ""))[1]).strip().upper()
            t["paketler"] = paket_coz(b.get("paket")) or [{"adet": 1, "indirim_yuzde": 0}]
            for alan in ("garanti", "kargo_vaadi"):
                if (b.get(alan) or "").strip() not in ("", "-", "yok", "gorulmedi"):
                    t[alan] = b[alan].strip()
            return t
    return {"kaynak": "sabit-kural", "paketler": [dict(p) for p in SABIT_PAKETLER]}


def alan_adi(url):
    h = urlparse(url).netloc.lower()
    return h[4:] if h.startswith("www.") else h


def kanit_coz(yol):
    """URL lines in the evidence file -> kanit[]. A date missing on the line falls back to the file's first date; if none, the field is not written.
    The measure is the line's text outside the URL; a line without text is skipped (no measure-less evidence is invented)."""
    with open(yol, encoding="utf-8") as f:
        metin = f.read()
    genel = re.search(r"\d{4}-\d{2}-\d{2}", metin)
    out, gorulen = [], set()
    for satir in metin.splitlines():
        for url in re.findall(r"https?://[^\s)|>\]]+", satir):
            url = url.rstrip(".,;")
            if url in gorulen:
                continue
            gorulen.add(url)
            olcu = re.sub(r"https?://[^\s)|>\]]+", "", satir)
            olcu = re.sub(r"[|*`#\[\]()]", " ", olcu)
            olcu = re.sub(r"\s+", " ", olcu).strip(" -:·")
            if not olcu:
                continue
            k = {"kaynak": alan_adi(url), "olcu": olcu[:160], "url": url}
            t = re.search(r"\d{4}-\d{2}-\d{2}", satir) or genel
            if t:
                k["tarih"] = t.group(0)
            out.append(k)
    return out


# ------------------------------------------------------------------ urun-yaz
def urun_yaz(a):
    pd = dogrulayici()
    uyarilar = []
    if bool(a.ulke) == bool(a.pazar):
        raise SystemExit("HATA: --ulke ya da --pazar (yalnız biri) verilmeli")
    if a.nis and a.nis_kodu:
        raise SystemExit("HATA: --nis ya da --nis-kodu (yalnız biri)")
    if a.tedarik and a.marj_csv:
        raise SystemExit("HATA: --tedarik ya da --marj-csv (yalnız biri)")
    if a.pazar:
        ulke = pazar_coz(a.pazar)
        dil, para = a.dil or PAZAR[ulke][0], a.para or PAZAR[ulke][1]
    else:
        ulke, dil, para = a.ulke, a.dil, a.para
    urun = {"ad": a.ad, "fotograflar": a.foto}
    if a.nis:
        urun["nis"] = a.nis
    elif a.nis_kodu:
        urun["nis"], u = nis_coz(a.nis_kodu)
        if u:
            uyarilar.append(u)
    if a.ozellik:
        urun["ozellikler"] = []
        for o in a.ozellik:
            ad, deger, birim, kaynak = parcala(o, 4, "ozellik")
            satir = {"ad": ad, "deger": sayi_ya_da_metin(deger)}
            if birim:
                satir["birim"] = birim
            if kaynak:
                satir["kaynak"] = kaynak
            urun["ozellikler"].append(satir)
    if a.varyant:
        urun["varyantlar"] = []
        for v in a.varyant:
            ad, stok = parcala(v, 2, "varyant")
            satir = {"ad": ad}
            if stok:
                if stok.lower() not in ("var", "yok"):
                    raise SystemExit("HATA: --varyant stok değeri var | yok olmalı: %r" % v)
                satir["stok"] = stok.lower() == "var"
            urun["varyantlar"].append(satir)
    if a.tedarik:
        m = re.fullmatch(r"\s*([0-9]+(?:[.,][0-9]+)?)\s+([A-Z]{3})\s*", a.tedarik)
        if not m:
            raise SystemExit('HATA: --tedarik "9.4 USD" biçiminde olmalı: %r' % a.tedarik)
        urun["tedarik_fiyati"] = {"tutar": float(m.group(1).replace(",", ".")), "para": m.group(2)}
    elif a.marj_csv:
        if not os.path.exists(a.marj_csv):
            raise SystemExit("HATA: marj dosyası yok: %s" % a.marj_csv)
        with open(a.marj_csv, encoding="utf-8", newline="") as f:
            satirlar = [s for s in csv.DictReader(f) if (s.get("urun") or "").strip().lower() == a.ad.strip().lower()]
        tutar = sayi(satirlar[-1].get("urun_maliyeti")) if satirlar else None
        if tutar:
            urun["tedarik_fiyati"] = {"tutar": tutar, "para": (satirlar[-1].get("para") or para or "").strip().upper()}
        else:
            uyarilar.append("marj.csv'de '%s' satırı (urun_maliyeti) yok: tedarik_fiyati yazılmadı" % a.ad)
    pazar = {"ulke": ulke}
    if dil:
        pazar["dil"] = dil
    if para:
        pazar["para"] = para
    veri = {"surum": "1", "urun": urun, "pazar": pazar}
    rakipler = []
    for r in a.rakip or []:
        marka, url, fiyat = parcala(r, 3, "rakip")
        satir = {"marka": marka}
        if url:
            satir["url"] = url
        if fiyat:
            satir["fiyat"] = sayi_ya_da_metin(fiyat)
        rakipler.append(satir)
    if a.teklif_tsv and os.path.exists(a.teklif_tsv):
        for s in teklif_satirlari(a.teklif_tsv, ulke):
            url = (s.get("kaynak_url") or "").strip()
            if (s.get("tur") or "").strip() == "rakip" and url.startswith("http"):
                satir = {"marka": alan_adi(url), "url": url}
                f = sayi(s.get("fiyat"))
                if f:
                    satir["fiyat"] = f
                rakipler.append(satir)
    if rakipler:
        veri["rakipler"] = rakipler
    kanit = []
    for k in a.kanit or []:
        kaynak, url, tarih, olcu = parcala(k, 4, "kanit")
        satir = {"kaynak": kaynak, "olcu": olcu}
        if url:
            satir["url"] = url
        if tarih:
            satir["tarih"] = tarih
        kanit.append(satir)
    if a.kanit_md:
        if not os.path.exists(a.kanit_md):
            raise SystemExit("HATA: kanıt dosyası yok: %s" % a.kanit_md)
        bulunan = kanit_coz(a.kanit_md)
        if not bulunan:
            uyarilar.append("kanıt dosyasında ölçülü URL satırı bulunamadı: %s" % a.kanit_md)
        kanit += bulunan
    if kanit:
        veri["kanit"] = kanit
    if a.teklif_tsv:
        if not os.path.exists(a.teklif_tsv):
            uyarilar.append("teklif dosyası yok (%s): sabit kural yazıldı" % a.teklif_tsv)
        veri["teklif"] = teklif_kaynagi(a.teklif_tsv, ulke)
        veri["surum"] = "2"
    hatalar, u2 = pd.dogrula("urun", veri)
    uyarilar += u2
    if not veri.get("kanit"):
        uyarilar.append("kanit boş: SAT kararının kanıtı (reklam/satış ölçümü) dosyaya girmedi")
    if not hatalar:
        yaz_json(a.cikti, veri)
        print("yazıldı: sürüm %s · teklif kaynağı: %s · rakip %d · kanıt %s" % (
            veri["surum"], veri.get("teklif", {}).get("kaynak", "yok"), len(veri.get("rakipler", [])),
            len(veri["kanit"]) if veri.get("kanit") else "yok (kanıtsız paket: mağaza kolu başlamamalı)"))
    return rapor(hatalar, uyarilar, a.cikti)


def fiyat(a):
    print(json.dumps(teklif_kaynagi(a.teklif_tsv, pazar_coz(a.pazar)), ensure_ascii=False))
    return 0


# ------------------------------------------------------------------ magaza-oku
def magaza_oku(a):
    pd = dogrulayici()
    try:
        m = pd.yukle(a.dosya)
    except (OSError, ValueError) as e:
        print("HATA: dosya okunamadı ya da geçerli JSON değil: %s" % e)
        return 2
    hatalar, uyarilar = pd.dogrula("magaza", m)
    cikti = a.cikti or os.path.join(os.path.dirname(os.path.abspath(a.dosya)), "marka-kilidi.md")
    if hatalar:
        return rapor(hatalar, uyarilar, a.dosya)
    marka, renk, tip, urun, om, mag = m["marka"], m["renkler"], m["tipografi"], m["urun"], m["onayli_metinler"], m["magaza"]
    ses = marka.get("ses", {})
    eksik = m.get("eksik", [])
    BILINMIYOR = "BİLİNMİYOR (eksik[]: üretme, kullanıcıdan iste)"
    link = mag.get("pdp_url") or BILINMIYOR
    if mag.get("pdp_url") and mag.get("utm"):
        link += ("&" if "?" in link else "?") + mag["utm"]
    b = tip["baslik"]
    s = ["# Marka kilidi — %s" % (marka["ad"] or "BİLİNMİYOR"), "",
         "Kaynak: `%s` (mağaza kolu, sözleşme sürüm %s). Bu dosya betikle üretilir; elle düzenleme, paketi yeniden oku."
         % (os.path.basename(a.dosya), m["surum"]), "",
         "## Ses (seslendirme, altyazı, caption tonu)"]
    if eksik:
        s[2:2] = ["**EKSİK (paket dürüstçe bilinmiyor dedi; üretme, kurucudan iste):** %s" % ", ".join(eksik), ""]
    if marka.get("slogan"):
        s.append("- Slogan: %s" % marka["slogan"])
    if ses.get("sifatlar"):
        s.append("- Böyle: %s" % ", ".join(ses["sifatlar"]))
    if ses.get("degil"):
        s.append("- Böyle değil: %s" % ", ".join(ses["degil"]))
    s += ["", "## Renk (altyazı kutusu, kapak, son kare — HEX birebir)", "| Rol | HEX |", "|---|---|"]
    s += ["| %s | `%s` |" % (k, renk[k]) for k in ("zemin", "metin", "ikincil", "kart", "vurgu")]
    s += ["", "## Yazı (mağazayla aynı aile; Google Fonts'ta aynı adla)",
          "- Başlık: %s%s%s" % (b["aile"], " %s" % b["agirlik"] if b.get("agirlik") else "",
                               ", BÜYÜK HARF" if b.get("buyuk_harf") else ""),
          "- Gövde: %s" % tip["govde"]["aile"],
          "", "## Ürün ve link",
          "- Ürün başlığı: %s" % (urun["baslik"] or BILINMIYOR),
          "- Fiyat: %s (organik videoda ekrana yazılmaz; caption/bio/ürün sayfası)"
          % (BILINMIYOR if urun["fiyat"] is None else "%s %s" % (urun["fiyat"], urun["para"]))]
    if urun.get("varyantlar"):
        s.append("- Varyantlar: %s" % ", ".join(v if isinstance(v, str) else str(v.get("ad", v)) for v in urun["varyantlar"]))
    s += ["- Link (CTA, bio, DM): %s" % link,
          "  - `utm_source=` değeri yayın kanalına göre yazılır (instagram, tiktok, meta-reklam).",
          "", "## Söylenebilecekler (YALNIZ bunlar; listede olmayan iddia senaryoya, ekran yazısına, caption'a girmez)"]
    s += ["- Fayda: %s" % f for f in om["faydalar"]]
    for d in om["iddialar"]:
        s.append("- İddia: %s%s%s" % (d["metin"], " (kaynak: %s)" % d["kaynak"] if d.get("kaynak") else "",
                                     " — bilgi notuyla birlikte kullanılır" if d["bilgi_notu"] else ""))
    if om.get("g1_baslik"):
        s.append("- Onaylı başlık satırları: %s" % " / ".join(om["g1_baslik"]))
    g0 = [g for g in (m["gorseller"] or []) if g["kod"] == "G0"]
    s += ["", "## Ürün referansı (başlangıç kareleri için)"]
    if g0:
        s.append("- G0 temiz ürün karesi: `%s`%s → `is/NN/referans/` içine kopyalanır; ürün bu kareye göre kilitlenir."
                 % (g0[0]["dosya"], " (%s)" % g0[0]["olcu"] if g0[0].get("olcu") else ""))
    else:
        s.append("- G0 yok: ürün fotoğrafı kullanıcıdan istenir.")
    if m.get("logo", {}).get("dosya"):
        s.append("- Logo (yalnız son kare): `%s`%s" % (m["logo"]["dosya"], " (%s)" % m["logo"]["tur"] if m["logo"].get("tur") else ""))
    if mag.get("tema_modu"):
        s.append("- Tema modu: %s" % mag["tema_modu"])
    os.makedirs(os.path.dirname(os.path.abspath(cikti)), exist_ok=True)
    with open(cikti, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s) + "\n")
    if a.cikti_dizin:
        ayar = {
            "kaynak": os.path.abspath(a.dosya),
            "marka": marka["ad"],
            "eksik": eksik,
            "yazi": {"baslik_aile": b["aile"], "baslik_agirlik": b.get("agirlik"),
                     "buyuk_harf": b.get("buyuk_harf", False), "govde_aile": tip["govde"]["aile"]},
            "renkler": renk,
            "urun_referansi": g0[0]["dosya"] if g0 else None,
            "logo": m.get("logo", {}).get("dosya"),
            "link": link,
            "iddialar": [i["metin"] for i in om["iddialar"]],
            "faydalar": om.get("faydalar", []),
        }
        yaz_json(os.path.join(a.cikti_dizin, "video-ayar.json"), ayar)
        with open(os.path.join(a.cikti_dizin, "onayli-iddialar.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write("# Videoda YALNIZ bu iddialar söylenir/yazılır. Kaynak: magaza-paketi.json onayli_metinler.iddialar\n")
            f.write("\n".join(ayar["iddialar"]) + ("\n" if ayar["iddialar"] else ""))
        print("yazıldı: %s/video-ayar.json, onayli-iddialar.txt" % a.cikti_dizin)
    return rapor(hatalar, uyarilar, cikti)


# ------------------------------------------------------------------ claim gate (also used by kurgu_kontrol.py)
def norm(metin):
    t = unicodedata.normalize("NFKC", metin).replace("İ", "i").replace("I", "ı").lower()
    t = re.sub(r"[^\w%]+", " ", t, flags=re.UNICODE)
    return re.sub(r"\s+", " ", t).strip()


# Claim signals come in two classes. A line with no signal (e.g. "watch this") is not a claim.
#  FABRICATED-DATA signal (BLOCKS): number/percent/unit, document and authority words (approved, clinical, certificate, doctor, patent),
#    measurable superiority (best, number one, only product) and product features (waterproof). ERROR if not in the approved list.
#  HEALTH/RESULT-LANGUAGE signal (does NOT block): cures, heals, relieves pain, prevents, guarantee... The text is not filtered or
#    softened; if not in the list, a WARNING + "info note (user's responsibility)" line is printed, exit unchanged.
UYDURMA_SINYAL = re.compile(
    r"\d|%|\b(kanıtl\w*|kanitl\w*|klinik\w*|onayl\w*|sertifika\w*|tescil\w*|patent\w*|en iyi|en hızlı|en hizli|"
    r"en güçlü|en guclu|tek ürün|tek urun|ilk ve tek|doktor\w*|uzman\w* öner\w*|"
    r"su geçirmez|su gecirmez|waterproof|proven|clinically|certified|"
    r"best|fastest|strongest|doctor\w*|#1|no\.? ?1)\b", re.I)
SAGLIK_SONUC_SINYAL = re.compile(
    r"\b(garanti\w*|tedavi\w*|iyileştir\w*|iyilestir\w*|geçir\w*|gecir\w*|gider\w*|önle\w*|onle\w*|rahatlat\w*|"
    r"zayıflat\w*|zayiflat\w*|guarantee\w*|cures?|heals?|prevents?|relieves?)\b", re.I)
IDDIA_SINYAL = re.compile(UYDURMA_SINYAL.pattern + "|" + SAGLIK_SONUC_SINYAL.pattern, re.I)  # old name (combined)
BILGI_NOTU = "Bilgi notu (kullanıcının sorumluluğu):"


def onayli_liste(paket):
    om = paket.get("onayli_metinler", {})
    liste = [i["metin"] for i in om.get("iddialar", [])]
    liste += om.get("faydalar", []) + om.get("g1_baslik", [])
    for v in (om.get("b2") or {}).values():
        if isinstance(v, str):
            liste.append(v)
    if paket.get("marka", {}).get("slogan"):
        liste.append(paket["marka"]["slogan"])
    return [norm(x) for x in liste if isinstance(x, str) and x.strip()]


def iddia_ihlalleri(paket, satirlar):
    """lines: [(source, text)]. Lines with a FABRICATED-DATA signal that has no counterpart in the approved list (blocking)."""
    return iddia_siniflari(paket, satirlar)[0]


def iddia_siniflari(paket, satirlar):
    """(violation, info_note): violation = fabricated-data signal not in the list (blocking); info_note = health/result language
    not in the list (non-blocking, warning + info note). A line carrying both counts as a violation."""
    onayli = onayli_liste(paket)
    u = paket.get("urun", {})
    serbest = [norm(v) for v in (u.get("baslik"), paket.get("marka", {}).get("ad")) if v]  # product/brand name is not a claim
    ihlal, notlar = [], []
    fiyat_ = sayi(str(u.get("fiyat"))) if u.get("fiyat") is not None else None
    for kaynak, metin in satirlar:
        n = norm(metin)
        if not n or n in serbest:
            continue
        sinyal = metin
        if fiyat_:  # writing the store price verbatim is not a claim (money is carried from the file)
            sinyal = "".join(p for p in re.split(r"(\d+(?:[.,]\d+)?)", metin)
                             if not (re.fullmatch(r"\d+(?:[.,]\d+)?", p) and sayi(p) == fiyat_))
        uydurma, saglik = UYDURMA_SINYAL.search(sinyal), SAGLIK_SONUC_SINYAL.search(sinyal)
        if not uydurma and not saglik:
            continue
        if any(n == o or n in o or o in n for o in onayli):
            continue
        (ihlal if uydurma else notlar).append((kaynak, metin.strip()))
    return ihlal, notlar


YAZI_ANAHTAR = {"yazi", "satir1", "satir2", "altyazi", "metin", "baslik", "cta"}


def ayar_yazilari(veri, yol=""):
    """On-screen texts in the editing settings JSON (by key name, nested)."""
    out = []
    if isinstance(veri, dict):
        for k, v in veri.items():
            if isinstance(v, str) and k in YAZI_ANAHTAR:
                out.append(("%s.%s" % (yol, k) if yol else k, v))
            else:
                out += ayar_yazilari(v, "%s.%s" % (yol, k) if yol else k)
    elif isinstance(veri, list):
        for i, v in enumerate(veri):
            out += ayar_yazilari(v, "%s[%d]" % (yol, i))
    return out


def metin_satirlari(yol):
    if yol.endswith(".json"):
        return [("%s:%s" % (os.path.basename(yol), k), v) for k, v in ayar_yazilari(oku_json(yol))]
    with open(yol, encoding="utf-8") as f:
        return [("%s:%d" % (os.path.basename(yol), i), s) for i, s in enumerate(f.read().splitlines(), 1)
                if s.strip() and not s.lstrip().startswith("#")]


def iddia_kontrol(a):
    paket = oku_json(a.paket)
    hatalar = sema_hatalari("magaza", paket)
    if hatalar:
        return rapor(hatalar, [], a.paket)
    satirlar = []
    for y in a.metin:
        if not os.path.exists(y):
            raise SystemExit("HATA: dosya yok: %s" % y)
        satirlar += metin_satirlari(y)
    ihlal, notlar = iddia_siniflari(paket, satirlar)
    for kaynak, metin in ihlal:
        print("HATA: [iddia] %s: \"%s\" onaylı listede yok (onayli_metinler.iddialar)" % (kaynak, metin))
    for kaynak, metin in notlar:
        print("UYARI: [saglik-sonuc] %s: \"%s\" onaylı listede yok. Metin kalır, yumuşatılmaz. %s sağlık/sonuç dili; "
              "mevzuat ve platform reklam kuralı kullanıcının işidir." % (kaynak, metin, BILGI_NOTU))
    print("iddia kontrolü: %d satır okundu, %d ihlal, %d bilgi notu → %s"
          % (len(satirlar), len(ihlal), len(notlar), "KALDI" if ihlal else "GEÇTİ"))
    return 1 if ihlal else 0


# ------------------------------------------------------------------ video-yaz / video-sec
def olc(yol):
    """(width, height, duration s) or None. ffprobe; falls back to ffmpeg -i output."""
    fp = shutil.which("ffprobe")
    if fp:
        r = subprocess.run([fp, "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height:format=duration", "-of", "json", yol], capture_output=True, text=True, encoding="utf-8", errors="replace")
        try:
            j = json.loads(r.stdout)
            return int(j["streams"][0]["width"]), int(j["streams"][0]["height"]), float(j["format"]["duration"])
        except (ValueError, KeyError, IndexError):
            return None
    ff = shutil.which("ffmpeg")
    if not ff:
        try:
            import imageio_ffmpeg
            ff = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:  # noqa: BLE001
            return None
    cikti = subprocess.run([ff, "-hide_banner", "-i", yol], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    sure = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", cikti)
    boyut = re.search(r"Video:.*?\b(\d{3,5})x(\d{3,5})\b", cikti)
    if not (sure and boyut):
        return None
    return int(boyut.group(1)), int(boyut.group(2)), int(sure.group(1)) * 3600 + int(sure.group(2)) * 60 + float(sure.group(3))


def _ilk_var(*yollar):
    return next((y for y in yollar if y and os.path.exists(y)), None)


def video_yaz(a):
    pd = dogrulayici()
    elle = {}
    for o in a.olcum or []:
        m = re.fullmatch(r"(.+)=(\d+x\d+):(\d+(?:\.\d+)?)", o.strip())
        if not m:
            raise SystemExit('HATA: --olcum "V01.mp4=1080x1920:12.4" biçiminde olmalı: %r' % o)
        elle[m.group(1)] = (m.group(2), float(m.group(3)))
    dosyalar = sorted(set([os.path.basename(p) for p in glob.glob(os.path.join(a.klasor, "*.mp4"))] + list(elle)))
    if not dosyalar:
        print("HATA: %s içinde .mp4 yok (ve --olcum verilmedi)" % a.klasor)
        return 1
    govdeler = {os.path.splitext(d)[0] for d in dosyalar}
    for ad in (a.pdp or []) + (a.hero or []):
        if os.path.splitext(ad)[0] not in govdeler:
            raise SystemExit("HATA: --pdp/--hero ile verilen video klasörde yok: %s" % ad)
    pdp = {os.path.splitext(x)[0] for x in a.pdp or []}
    hero = {os.path.splitext(x)[0] for x in a.hero or []}
    liste, hatalar = [], []
    for d in dosyalar:
        if d in elle:
            olcu, sure = elle[d]
        else:
            o = olc(os.path.join(a.klasor, d))
            if o is None:
                hatalar.append('%s ölçülemedi (ffmpeg/ffprobe yok ya da dosya bozuk); --olcum "%s=GxY:sn" ver' % (d, d))
                continue
            olcu, sure = "%dx%d" % (o[0], o[1]), round(o[2], 2)
        g = os.path.splitext(d)[0]
        satir = {"dosya": d, "olcu": olcu, "sure_sn": sure,
                 "kullanim": "hero" if g in hero else ("pdp-galeri" if g in pdp else "reklam")}
        if a.dil:
            satir["altyazi_dili"] = None if a.dil == "yok" else a.dil
        liste.append(satir)
    cikti = a.cikti or os.path.join(a.klasor, "video-paketi.json")
    uyarilar = []
    if not hatalar:
        ust = os.path.dirname(os.path.abspath(a.klasor))
        hedef = os.path.dirname(os.path.abspath(cikti))
        urun_yol = a.urun or _ilk_var(*[os.path.join(k, "urun-paketi.json") for k in (hedef, ust, os.path.join(ust, "magaza"))])
        magaza_yol = a.magaza or _ilk_var(*[os.path.join(k, "magaza-paketi.json") for k in (hedef, ust, os.path.join(ust, "magaza"))])
        if urun_yol and magaza_yol and os.path.exists(urun_yol) and os.path.exists(magaza_yol):
            hatalar, uyarilar = pd.zincir(pd.yukle(urun_yol), pd.yukle(magaza_yol), liste)
        else:
            hatalar, uyarilar = pd.dogrula("video", liste)
            uyarilar.append("zincir kontrolü yapılmadı (urun-paketi.json ve magaza-paketi.json birlikte bulunamadı)")
    if not hatalar:
        yaz_json(cikti, liste)
        print("yazıldı: %s (%d video; mağazaya yüklenecek: %d)" % (
            cikti, len(liste), sum(1 for k in liste if k["kullanim"] in pd.YUKLENEN)))
    return rapor(hatalar, uyarilar, cikti)


def video_sec(a):
    pd = dogrulayici()
    liste = oku_json(a.paket)
    hatalar = sema_hatalari("video", liste)
    if hatalar:
        return rapor(hatalar, [], a.paket)
    sec = [k for k in liste if k["kullanim"] in pd.YUKLENEN]
    for k in sec:
        print("%s\t%s\t%s\t%s sn" % (k["kullanim"], k["dosya"], k["olcu"], k["sure_sn"]))
    print("mağazaya yüklenecek: %d / %d (reklam videoları yüklenmez; galeride G0'ın yerini almaz)" % (len(sec), len(liste)))
    return 0


def dogrula_komut(a):
    pd = dogrulayici()
    return pd.main(["package_validate.py", a.tur] + a.dosya + (["--tam"] if a.tam else []))


# ------------------------------------------------------------------ auditor report gate (auditor probe-search / shopper-conversion)
# Reads the REPORT file produced by agent judgment and is closed to fake passes. `bridge.py denetci-raporu probe-search|shopper-conversion REPORT.md`
# Exit: 0 pass · 1 KALDI · 3 olculemedi (not counted as pass). Format: "Gate report" in modes/auditor/probe-search.md and shopper-conversion.md.
# Decision order: no file -> olculemedi · "who audited" missing/self-audit/producer role -> olculemedi · no verdict -> olculemedi ·
# verdict KALDI or open critical -> KALDI · if pass, evidence threshold (probe-search: LIVE PAGE + >=1 evidenced finding in each of 6 fields;
# shopper-conversion: >=5 evidenced findings, each with `konum:` or a quoted excerpt; evidence >=12 chars, `<…>` placeholders and repeats do not count)
# and the absence of an OLCULEMEDI field is checked; if not provided -> olculemedi. Thresholds are here; never loosened.
R_GECTI, R_KALDI, R_OLCULEMEDI = "GEÇTİ", "KALDI", "olculemedi"
R_KOD = {R_GECTI: 0, R_KALDI: 1, R_OLCULEMEDI: 3}
R_ON = r"^[\s>*_`#-]*"
R_KIM = re.compile(R_ON + r"K[İIi]M\s+DENETLED[İIi][\s*_`]*[:：]\s*(.*?)\s*$", re.I | re.M)
R_URETEN = re.compile(R_ON + r"(?:ÜRETEN|R_URETEN)[\s*_`]*[:：]\s*(.*?)\s*$", re.I | re.M)
R_HUKUM = re.compile(R_ON + r"H[ÜU]K[ÜU]M[\s*_`]*[:：]\s*[\s*_`]*(.*?)\s*$", re.I | re.M)
R_CANLI = re.compile(R_ON + r"CANLI\s+SAYFA[\s*_`]*[:：]\s*[\s*_`<]*(https?://\S+)", re.I | re.M)
R_KRITIK = re.compile(R_ON + r"KR[İIi]T[İIi]K[\s*_`]*[:：]\s*(.*?)\s*$", re.I | re.M)
R_BULGU = re.compile(R_ON + r"BULGU\s+([^\s:：]+)\s*[:：]\s*(.+?)\s*$", re.I | re.M)
R_URETICI_ROLLER = ("MAKER", "BUILDER", "STUDIO", "HUNTER", "ATLAS", "MUSE", "FORGE", "ARCHITECT", "MIXER", "SCOUT")
R_MIN_KANIT = 12
R_ALANLAR = {"probe-search": ("1", "2", "3", "4", "5", "6")}
R_MIN_SHOPPER = 5


def rapor_buyuk(x):
    return (x.replace("i", "İ").replace("ı", "I").upper()
            .replace("Ö", "O").replace("İ", "I").replace("Ü", "U").replace("Ş", "S").replace("Ğ", "G").replace("Ç", "C"))


def rapor_bulgular(metin):
    """-> [(field, status, weight, evidence)] ; status: G (✅) · K (❌) · O (olculemedi) · ? (unrecognized)"""
    out = []
    for m in R_BULGU.finditer(metin):
        parca = [p.strip() for p in m.group(2).split("|")]
        if len(parca) < 3:
            continue
        d = rapor_buyuk(parca[0])
        durum = "G" if "✅" in parca[0] else "K" if ("❌" in parca[0] or "KALDI" in d) else "O" if "OLCULEMEDI" in d else "?"
        out.append((m.group(1), durum, rapor_buyuk(parca[1]), " | ".join(parca[2:]).strip()))
    return out


def rapor_kanitli(kanit, mod):
    if len(kanit) < R_MIN_KANIT or re.search(r"<[^<>]*>", kanit):
        return False
    if mod == "shopper-conversion":
        return bool(re.search(r"konum\s*[:：]\s*\S|[\"“”'‘’«»][^\"“”'‘’«»]{3,}[\"“”'‘’«»]", kanit, re.I))
    return True


def rapor_denetle(mod, metin):
    """-> (durum, ayrinti)"""
    m = R_KIM.search(metin)
    kim = m.group(1).strip() if m else ""
    if not kim:
        return R_OLCULEMEDI, "KİM DENETLEDİ satırı yok"
    u = R_URETEN.search(metin)
    bk = rapor_buyuk(kim)
    if re.search(r"OZ[- ]?DENETIM", bk) or (u and rapor_buyuk(u.group(1)).strip() == bk.strip()):
        return R_OLCULEMEDI, "ÖZ-DENETİM (üreten = denetleyen)"
    if any(r in re.split(r"[^A-Z]+", bk) for r in R_URETICI_ROLLER):
        return R_OLCULEMEDI, "denetleyen üretici rol (%s)" % kim[:30]
    h = R_HUKUM.search(metin)
    hv = rapor_buyuk(h.group(1)) if h else ""
    hv = re.sub(r"[^A-Z]", "", hv)
    if hv not in ("GECTI", "KALDI"):
        return R_OLCULEMEDI, "HÜKÜM: GEÇTİ|R_KALDI satırı yok"
    bl = rapor_bulgular(metin)
    acik = [v.group(1) for v in R_KRITIK.finditer(metin) if rapor_buyuk(v.group(1)).strip(" .-*_`") not in ("", "YOK", "0", "NONE", "YOK (0)")]
    acik += [b[3][:60] for b in bl if b[2].startswith("KRITIK") and b[1] != "G"]
    if hv == "KALDI":
        return R_KALDI, "HÜKÜM: R_KALDI"
    if acik:
        return R_KALDI, "HÜKÜM GEÇTİ ama açık kritik bulgu var: %s" % acik[0][:60]
    if mod == "probe-search" and not R_CANLI.search(metin):
        return R_OLCULEMEDI, "CANLI SAYFA: https://… satırı yok (canlı sayfa kanıtı)"
    gorulen, iyi = set(), []
    for alan, durum, _, kanit in bl:
        if kanit in gorulen or not rapor_kanitli(kanit, mod):
            continue
        gorulen.add(kanit)
        iyi.append((alan, durum))
    if mod == "probe-search":
        eksik = [a for a in R_ALANLAR[mod] if not any(x[0] == a for x in iyi)]
        if eksik:
            return R_OLCULEMEDI, "kanıtsız GEÇTİ: alan %s için kanıtlı R_BULGU yok" % ",".join(eksik)
    elif len(iyi) < R_MIN_SHOPPER:
        return R_OLCULEMEDI, "kanıtsız GEÇTİ: kanıtlı R_BULGU %d < %d (konum/alıntı şart)" % (len(iyi), R_MIN_SHOPPER)
    if any(x[1] in ("O", "?") for x in iyi):
        return R_OLCULEMEDI, "ölçülemeyen/tanınmayan durumlu R_BULGU var (GEÇTİ sayılmaz)"
    return R_GECTI, "bağımsız denetleyen %s; %d kanıtlı bulgu; açık kritik yok" % (kim[:30], len(iyi))


def rapor_dosya_denetle(mod, yol):
    try:
        with open(yol, encoding="utf-8", errors="replace") as f:
            metin = f.read()
    except OSError:
        return R_OLCULEMEDI, "rapor dosyası yok: %s" % yol
    return rapor_denetle(mod, metin)


def denetci_raporu_komut(a):
    durum, ayrinti = rapor_dosya_denetle(a.mod, a.dosya)
    print("%s %s: %s" % (a.mod, durum, ayrinti))
    return R_KOD[durum]


def main():
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = ap.add_subparsers(dest="komut", required=True)
    d = alt.add_parser("dogrula")
    d.add_argument("tur", choices=["urun", "magaza", "video", "zincir"])
    d.add_argument("dosya", nargs="+")
    d.add_argument("--tam", action="store_true", help="eksik[] dolu paket de HATA (yayın/teslim geçişi); dürüst eksik taslakta geçer")
    d.set_defaults(is_=dogrula_komut)
    u = alt.add_parser("urun-yaz")
    u.add_argument("--cikti", required=True)
    u.add_argument("--ad", required=True)
    u.add_argument("--foto", action="append", required=True)
    for ad in ("ulke", "pazar", "dil", "para", "nis", "nis-kodu", "tedarik", "marj-csv", "kanit-md", "teklif-tsv"):
        u.add_argument("--" + ad)
    for ad in ("ozellik", "varyant", "rakip", "kanit"):
        u.add_argument("--" + ad, action="append")
    u.set_defaults(is_=urun_yaz)
    f = alt.add_parser("fiyat")
    f.add_argument("--teklif-tsv")
    f.add_argument("--pazar", default="US")
    f.set_defaults(is_=fiyat)
    m = alt.add_parser("magaza-oku")
    m.add_argument("dosya")
    m.add_argument("--cikti")
    m.add_argument("--cikti-dizin")
    m.set_defaults(is_=magaza_oku)
    i = alt.add_parser("iddia-kontrol")
    i.add_argument("paket")
    i.add_argument("metin", nargs="+")
    i.set_defaults(is_=iddia_kontrol)
    v = alt.add_parser("video-yaz")
    v.add_argument("klasor")
    for ad in ("pdp", "hero", "olcum"):
        v.add_argument("--" + ad, action="append")
    for ad in ("dil", "urun", "magaza", "cikti"):
        v.add_argument("--" + ad)
    v.set_defaults(is_=video_yaz)
    r = alt.add_parser("denetci-raporu")
    r.add_argument("mod", choices=["probe-search", "shopper-conversion"])
    r.add_argument("dosya")
    r.set_defaults(is_=denetci_raporu_komut)
    s = alt.add_parser("video-sec")
    s.add_argument("paket")
    s.set_defaults(is_=video_sec)
    a = ap.parse_args()
    return a.is_(a)


if __name__ == "__main__":
    sys.exit(main())
