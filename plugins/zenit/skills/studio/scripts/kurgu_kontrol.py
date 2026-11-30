#!/usr/bin/env python3
"""Kurgu ön-kontrol kapısı: hizli_kurgu ayar dosyasını (ve verilirse çıktı videoyu) eleştirmenden ÖNCE ölçer.

Kullanım:
  python3 kurgu_kontrol.py AYAR.json [AYAR2.json ...] [--video VIDEO.mp4] [--drop 3.429] [--etiket klip_etiket.json]
                           [--esik ad=deger ...] [--gevset KURAL ...] [--json]
                           [--magaza-paketi is/NN-urun/magaza/magaza-paketi.json [--yalniz-iddia]]
  python3 kurgu_kontrol.py [AYAR.json] --goruntu VIDEO.mp4 [--kesimler 4.0,8.0] [--yalniz-goruntu]   (teslim öncesi görüntü kapısı)
Çıkış: herhangi bir ayarda HATA varsa 1, yoksa 0. UYARI çıkışı değiştirmez. Görüntü kapısı HATA'sı → 3 (önceliklidir).

Görüntü kapısı (2026-11-18 eleştirmen KALICI reçetesi: render hatası — son 1 sn'de tam kare kırmızı-sarı gürültü —
eleştirmene kadar geldi): kareler 54×96'ya küçültülür, ardışık karelerin ortalama RGB farkı (kanal başına en büyük)
ölçülür. Kesim anları (±0,15 sn; flaş/punch geçişi dahil) dışında > 25 birim = HATA "sicrama". Kesim listesi
`--kesimler` ya da AYAR'ın planlarından (hizli_kurgu `{bas,bit,hiz}` ya da kurgu.py `[klip, bas, bit]`) gelir; liste
yoksa HER sıçrama HATA'dır (kesimleri bildir). Son 2 sn'nin gürültü vekili (216×384 gri karede 3×3 yüksek geçiren
artık) önceki 2 sn'nin 1,5 katını aşarsa HATA "gurultu". Kalibrasyon (2026-11-18): 5 teslim videosunda kesim dışı en
büyük sıçrama 23,4, son/önceki 2 sn gürültü oranı ≤ 1,13; bilinen hata 12/25/41 → 75/39/42 (+50 birim, tek kare); son 1 sn'ye
gürültü + renk kayması eklenmiş teslim: sıçrama 56,9, oran 1,87 → çıkış 3. Medyana oran ve 54×96 gradyan hatayı kaçırdı.

Klip etiketi: her klibin ekranda ne gösterdiği ayar dosyasından okunamaz; `klip_etiket.json`dan gelir. Varsayılan:
kullanılan kliplerin klasöründeki `klip_etiket.json` (birden fazla klasör varsa hepsi birleşir). Biçim dosyanın
`_bicim` alanında: klipler[ad] = {arac, rol, tur, icerik, plan, secim, secim_sn, arac_renk, kusur, kaynak}.
tur: urun · stok · arac_stok · urun_elde · sokum · telefon · bilinmiyor.  Etiketsiz klip = UYARI (ölçülemedi).

Kurallar (SKILL.md "Viral kurgu" + eleştiri turları; eşikler ESIK sözlüğünde, --esik ile değişir):
 stok      durağan stok rozet (tur=stok) toplamı; ilk ya da son plan stok olamaz. Ayarda "meme": true ise atlanır.
 urun      değişmiş ekran (tur=urun) ilk 0,9 sn içinde başlar. Ayarda "urun_tipi": "ekransiz" ise ekranlı plan aranmaz; `urun` planı yeterli.
 kanca     ilk yazı ≤ 2 satır (hizli_kurgu satır kırması + font ölçüsü); ilk 1,71 sn'de telefon/stok plan üstünde değil.
 yazi_yeri yakın planda (kirp ≥ 1,3) yazı konumu > 0,15 ise kırpılmış öznenin (rozet) bandıyla çakışma = HATA, yoksa UYARI.
 telefon   telefonda seçilen içerik aracın içeriklerinden olmalı; sonraki ilk ürün planı ve kapanış aynı içerik;
           araya başka ikon girmez (stok/geniş stok = UYARI).
 tekrar    aynı klipte ≥ %50 örtüşen aralık (UYARI); etiketteki kusur aralığı kullanılırsa HATA;
           araçla uyumsuz ortak klip ilk plan ya da > 0,9 sn ise HATA.
 okunma    yazı ekranda ≥ 0,5 + 0,25 × kelime sn (hizli_kurgu ile aynı hesap) — ihlal HATA.
 plan      plan ≥ 2 vuruş (0,857 sn − tolerans); toplam 10–15 sn.
 dongu     son planın ekran içeriği ilk planınkiyle aynı (son plan ilk kareye bağlanır).
 format=dongu (ayar "format": "dongu", tarif 01 döngü sürümü): toplam 6–10,5 sn · 3–6 plan · son plan = ilk plan (aynı klip ya da aynı etiketli içerik) ·
           "tatmin_ani" {bas,bit} ≥ 0,5 sn · ekranda CTA yazısı var ve kancayla aynı anda değil, kancadan sonra (kural dongu/tatmin/cta).
 ilk2sn    (--video) ilk 2 sn'de ≥ 3 belirgin kare değişimi (54×96 gri, 10 kare/sn, son olaydan fark > 15); durağan kanca = HATA.
 malzeme   etiketi urun/urun_elde/telefon/sokum olan klibin `kaynak` metni KAYNAK.tsv'de bir `dosya` satırına bağlanmalı (vaka
           eşleşir; `kullanma` işaretli satır sayılmaz). Bağlanamayan = HATA (stoktan sızan yanlış ürün). KAYNAK.tsv yoksa UYARI.
 ses       (--video) ses_olc.py: drop_artis ≥ 6 dB, ≥ 0,3 sn −28 dB altı delik yok, −14 ± 1 LUFS.
 iddia     (--magaza-paketi) ayardaki her ekran yazısı: uydurma veri sinyali (sayı, belge/otorite, ölçülebilir üstünlük)
           taşıyorsa mağazanın onaylı listesinde (onayli_metinler.iddialar/faydalar/başlık) olmalı; mağaza fiyatı birebir
           yazılabilir. Yoksa HATA. Sağlık/sonuç dili (tedavi eder, ağrıyı geçirir…) ENGEL DEĞİL: listede yoksa UYARI
           [saglik-sonuc] + "Bilgi notu (kullanıcının sorumluluğu)", çıkış değişmez.
           Kural ve sinyal listesi tek yerde: core/tools/bridge.py (iddia_siniflari). --yalniz-iddia öbür kuralları atlar.
Betik eleştirmenin yerini almaz: kanca gücü, gerçekçilik, ritim yargısı eleştirmende kalır.
"""
import argparse
import json
import os
import re
import subprocess
import sys
try:
    import numpy as np
except ImportError as _hata:  # clear message instead of a raw ImportError, exit 3 (missing install)
    print("kurulum eksik: '%s' paketi bulunamadı. Kur: python3 -m pip install --user numpy (Windows: py -3 -m pip install --user numpy)" % (_hata.name or "numpy"), file=sys.stderr)
    sys.exit(3)

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import malzeme_kaynak  # noqa: E402
from hizli_kurgu import font_yukle, okunma_gerek, satirlara_bol, H  # noqa: E402

ESIK = {
    "stok_uyari_sn": 0.86,  # SKILL: static stock plan <= 0.86 s
    "stok_hata_sn": 1.75,  # in the first round 09/12 had a stock total of 1.71 s -> the ERROR limit is 2 beats (see report)
    "urun_ilk_sn": 0.9,
    "kanca_sn": 1.714,
    "kanca_satir": 2,
    "yakin_kirp": 1.3,
    "yazi_ust_konum": 0.15,
    "ozne_bant": 0.12,  # +/- this ratio (of frame height) around the cropped subject's center = badge/plate band
    "ortak_uyumsuz_sn": 0.9,
    "tekrar_orani": 0.5,
    "min_plan_sn": 0.80,  # 2 beats = 0.857 s; the 0.83 grid shift is tolerated
    "toplam_min": 10.0,
    "toplam_max": 15.0,
    "dongu_min": 6.0,          # format=dongu: 6–10,5 sn (4/4 hit 6–10 sn)
    "dongu_max": 10.5,
    "drop_db": 6.0,
    "delik_db": -28.0,
    "delik_sn": 0.3,
    "lufs": -14.0,
    "lufs_tol": 1.0,
    "ilk2_sn": 2.0,  # frame difference in the first 2 s: 54x96 gray, 10 fps
    "ilk2_fark": 15.0,  # a "distinct change" = mean absolute gray difference > 15 (from the previous event or the first frame)
    "ilk2_min_olay": 3,  # at least 3 events: measured on 9 exam videos, good ones 6-8, static/single-cut bad ones 1-2
}
STOKLU = ("stok", "arac_stok")


def etiketleri_yukle(ayar_yol, a, ek):
    kok = os.path.dirname(ayar_yol)
    yollar = list(ek or [])
    for p in a["planlar"]:
        y = os.path.join(os.path.dirname(os.path.join(kok, p["klip"])), "klip_etiket.json")
        if os.path.exists(y) and os.path.abspath(y) not in map(os.path.abspath, yollar):
            yollar.append(y)
    klipler, araclar = {}, {}
    for y in yollar:
        d = json.load(open(y, encoding="utf-8"))
        klipler.update(d.get("klipler", {}))
        araclar.update(d.get("araclar", {}))
    return klipler, araclar, yollar


def zaman_cizelgesi(a, klipler):
    t, planlar = 0.0, []
    for i, p in enumerate(a["planlar"]):
        sure = (p["bit"] - p["bas"]) / p.get("hiz", 1.0)
        ad = os.path.splitext(os.path.basename(p["klip"]))[0]
        planlar.append({"i": i, "t0": t, "t1": t + sure, "sure": sure, "ad": ad, "p": p, "e": klipler.get(ad)})
        t += sure
    return planlar


def ekran(pl):
    """Content shown on the tool's screen in the plan (the tool's content if the tool is visible in a phone plan)."""
    e = pl["e"] or {}
    if e.get("tur") == "telefon":
        return e.get("arac_icerik")
    return e.get("icerik")


def yazi_listesi(a, planlar):
    """(bas, bit, text dict, source) - timeline texts + plan texts + CTA."""
    out = [(y["bas"], y["bit"], y, "yazilar") for y in a.get("yazilar", [])]
    for pl in planlar:
        p = pl["p"]
        if p.get("yazi"):
            out.append((pl["t0"], pl["t1"], {"yazi": p["yazi"], "boyut": p.get("boyut", 112), "konum": p.get("konum", 0.16)}, "plan"))
    cta = a.get("cta")
    if cta:
        for pl in planlar[cta["plan"]:]:
            out.append((pl["t0"], pl["t1"], {"yazi": cta["satir1"], "boyut": 100, "satir2": cta["satir2"], "boyut2": 58,
                                             "konum": cta.get("konum", 0.16)}, "cta"))
    return out


def satir_sayisi(y, font_yol, agirlik):
    from PIL import Image, ImageDraw
    d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    n = len(satirlara_bol(d, y["yazi"], font_yukle(font_yol, y.get("boyut", 96), agirlik)))
    n2 = len(satirlara_bol(d, y["satir2"], font_yukle(font_yol, y.get("boyut2", 60), agirlik))) if y.get("satir2") else 0
    return n, n2


def ortusme(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def ilk2_olay_say(video, esik):
    """First 2 s: (distinct change count, detail). Distance from the last event is counted, not consecutive frames (hand shake is not an event)."""
    from ffaraclar import ffmpeg_bul
    W, Hh = 54, 96
    try:
        r = subprocess.run([ffmpeg_bul(), "-v", "error", "-t", str(esik["ilk2_sn"]), "-i", video, "-vf",
                            f"fps=10,scale={W}:{Hh}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True)
    except (OSError, SystemExit) as ex:
        return None, str(ex)
    f = np.frombuffer(r.stdout, np.uint8)
    n = len(f) // (W * Hh)
    if n < 5:
        return None, f"{n} kare okunabildi"
    f = f[: n * W * Hh].reshape(n, Hh, W).astype(np.float64)
    ref, olay = f[0], 0
    for x in f[1:]:
        if np.abs(x - ref).mean() > esik["ilk2_fark"]:
            olay += 1
            ref = x
    return olay, f"{n} kare"


def kontrol(ayar_yol, args, esik):
    a = json.load(open(ayar_yol, encoding="utf-8"))
    kok = os.path.dirname(os.path.abspath(ayar_yol))
    font = a.get("font", "")
    font = font if os.path.isabs(font) else os.path.join(kok, font)
    klipler, araclar, etiket_yollari = etiketleri_yukle(ayar_yol, a, args.etiket)
    planlar = zaman_cizelgesi(a, klipler)
    hata, uyari = [], []

    def H_(k, m):  # the same message is not written again when the same plan is used twice
        if {"kural": k, "mesaj": m} not in hata:
            hata.append({"kural": k, "mesaj": m})

    def U_(k, m):
        if {"kural": k, "mesaj": m} not in uyari:
            uyari.append({"kural": k, "mesaj": m})
    f2 = lambda x: f"{x:.2f}"

    for pl in planlar:
        if pl["e"] is None:
            U_("etiket", f"plan {pl['i']} ({pl['ad']}) etiketsiz — içerik kuralları bu planda ölçülemedi")
    sayac = {}
    for pl in planlar:
        c = (pl["e"] or {}).get("arac")
        if c:
            sayac[c] = sayac.get(c, 0) + pl["sure"]
    arac_kod = max(sayac, key=sayac.get) if sayac else None
    arac = araclar.get(arac_kod, {})
    icerikler = set(arac.get("icerikler", []))
    tur = lambda pl: (pl["e"] or {}).get("tur", "bilinmiyor")

    # 1 — stok
    if not a.get("meme"):
        stok = [pl for pl in planlar if tur(pl) == "stok"]
        top = sum(pl["sure"] for pl in stok)
        if top > esik["stok_hata_sn"]:
            H_("stok", f"durağan stok toplamı {f2(top)} sn > {esik['stok_hata_sn']} sn (planlar {[pl['i'] for pl in stok]})")
        elif top > esik["stok_uyari_sn"] + 0.01:
            U_("stok", f"durağan stok toplamı {f2(top)} sn > {esik['stok_uyari_sn']} sn (SKILL hedefi)")
        for pl in stok:
            if pl["sure"] > esik["stok_uyari_sn"] + 0.05:
                U_("stok", f"plan {pl['i']} ({pl['ad']}) tek stok plan {f2(pl['sure'])} sn > {esik['stok_uyari_sn']}")
        if planlar and tur(planlar[0]) == "stok":
            H_("stok", f"ilk plan durağan stok ({planlar[0]['ad']})")
        if planlar and tur(planlar[-1]) in STOKLU:
            H_("stok", f"video stok rozetle bitiyor ({planlar[-1]['ad']})")

    # 2 - product within the first 0.9 s
    ekransiz = a.get("urun_tipi") == "ekransiz"  # screenless product (band, accessory...): no screen plan required, a `urun` plan is enough
    if ekransiz:
        ilk_urun = next((pl for pl in planlar if tur(pl) in ("urun", "urun_elde")), None)
    else:
        ilk_urun = next((pl for pl in planlar if tur(pl) == "urun" or (tur(pl) == "telefon" and ekran(pl) and not str(ekran(pl)).startswith("stok"))), None)
    if ilk_urun is None:
        H_("urun", "videoda ürün planı yok (tur=urun)" if ekransiz else "videoda değişmiş ekranlı plan yok")
    elif ilk_urun["t0"] >= esik["urun_ilk_sn"]:
        once = [pl["ad"] for pl in planlar if pl["t0"] < ilk_urun["t0"]]
        bilinmez = any(tur(pl) == "bilinmiyor" for pl in planlar if pl["t0"] < ilk_urun["t0"])
        (U_ if bilinmez else H_)("urun", f"{'ürün planı' if ekransiz else 'değişmiş ekran'} ilk kez {f2(ilk_urun['t0'])} sn'de (≥ {esik['urun_ilk_sn']}); önce: {once}")

    # 3 — kanca
    ylist = yazi_listesi(a, planlar)
    kanca = next(((b, e, y) for b, e, y, _ in sorted(ylist, key=lambda x: x[0]) if b < 0.05), None)
    if kanca is None:
        H_("kanca", "ilk karede kanca yazısı yok")
    else:
        b, e, y = kanca
        try:
            n, n2 = satir_sayisi(y, font, a.get("font_agirlik"))
            if n + n2 > esik["kanca_satir"]:
                H_("kanca", f"kanca '{y['yazi']}' {n + n2} satır (≤ {esik['kanca_satir']})")
        except OSError as ex:
            U_("kanca", f"font açılamadı, satır sayısı ölçülmedi: {ex}")
        if e - b > esik["kanca_sn"] + 0.01:
            U_("kanca", f"kanca yazısı {f2(e - b)} sn ekranda (> {esik['kanca_sn']}; ilk turda geçen 09/12'de 2,14 sn)")
        for pl in planlar:
            o = ortusme(b, min(e, esik["kanca_sn"]), pl["t0"], pl["t1"])
            if o > 0.05:
                if tur(pl) in ("telefon", "stok"):
                    H_("kanca", f"kanca '{y['yazi']}' {f2(pl['t0'])}–{f2(pl['t1'])} sn'de {tur(pl)} planı üstünde ({pl['ad']}); kanca ürünlü planda olmalı")
                elif tur(pl) in ("arac_stok", "bilinmiyor"):
                    U_("kanca", f"kanca {f2(pl['t0'])}–{f2(pl['t1'])} sn'de {tur(pl)} planı üstünde ({pl['ad']})")

    # 4 - text position (badge/plate band in close-up)
    for b, e, y, kaynak in ylist:
        konum = y.get("konum", 0.16)
        if konum <= esik["yazi_ust_konum"]:
            continue
        try:
            n, n2 = satir_sayisi(y, font, a.get("font_agirlik"))
        except OSError:
            n, n2 = 1, 1 if y.get("satir2") else 0
        yuk = (n * y.get("boyut", 96) * 1.12 + n2 * y.get("boyut2", 60) * 1.12) / H
        for pl in planlar:
            k = pl["p"].get("kirp") or 1.0
            if ortusme(b, e, pl["t0"], pl["t1"]) < 0.05 or k < esik["yakin_kirp"]:
                continue
            fy = pl["p"].get("kirp_merkez", [0.5, 0.5])[1]
            ch = 1.0 / k
            ust = min(max(0.0, fy - ch / 2), 1 - ch)
            ozne = (fy - ust) / ch
            if ortusme(konum, konum + yuk, ozne - esik["ozne_bant"], ozne + esik["ozne_bant"]) > 0:
                H_("yazi_yeri", f"'{y['yazi']}' (konum {konum}) plan {pl['i']} {pl['ad']} kirp {k}: öznenin bandında ({f2(ozne)}±{esik['ozne_bant']}) — rozet/plaka üstünde")
            else:
                U_("yazi_yeri", f"'{y['yazi']}' (konum {konum}) yakın plan {pl['i']} {pl['ad']} kirp {k}: konum > {esik['yazi_ust_konum']}, panoda plaka/ürün çakışmasına bak")

    # 5 - phone tile = tool screen
    for pl in planlar:
        e = pl["e"] or {}
        if e.get("tur") != "telefon":
            continue
        secim, ssn = e.get("secim"), e.get("secim_sn")
        if secim is None or ssn is None:
            U_("telefon", f"plan {pl['i']} {pl['ad']}: etikette seçim/secim_sn yok")
            continue
        if pl["p"]["bit"] <= ssn:
            U_("telefon", f"plan {pl['i']} {pl['ad']}: kullanılan aralık seçim anından ({ssn} sn) önce bitiyor — seçim görünmüyor")
            continue
        if icerikler and secim not in icerikler:
            H_("telefon", f"plan {pl['i']} {pl['ad']}: telefonda '{secim}' seçiliyor ama {arac.get('ad', arac_kod)} içerikleri {sorted(icerikler)}")
        if e.get("arac_icerik") and e["arac_icerik"] != secim:
            H_("telefon", f"plan {pl['i']} {pl['ad']}: telefonda '{secim}', aynı karede araçta '{e['arac_icerik']}'")
        sonra = [q for q in planlar[pl["i"] + 1:] if tur(q) in ("urun",) + STOKLU or (tur(q) == "telefon" and ekran(q))]
        ilk_urun_sonra = next((q for q in sonra if tur(q) == "urun"), None)
        if ilk_urun_sonra and ekran(ilk_urun_sonra) != secim:
            H_("telefon", f"telefonda '{secim}' seçildi, sonraki ilk ürün planı {ilk_urun_sonra['i']} ({ilk_urun_sonra['ad']}) '{ekran(ilk_urun_sonra)}' gösteriyor")
        for q in sonra:
            if q is ilk_urun_sonra:
                continue
            if tur(q) in STOKLU:
                U_("telefon", f"telefonda '{secim}' seçildikten sonra plan {q['i']} ({q['ad']}) fabrika logosu gösteriyor")
            elif ekran(q) != secim:
                H_("telefon", f"telefonda '{secim}' seçildikten sonra plan {q['i']} ({q['ad']}, {f2(q['t0'])} sn) '{ekran(q)}' gösteriyor")
        if planlar[-1]["i"] > pl["i"] and ekran(planlar[-1]) != secim and tur(planlar[-1]) not in STOKLU:
            H_("telefon", f"telefonda '{secim}' seçildi, video '{ekran(planlar[-1])}' ile bitiyor")

    # 6 - repeat, defect range, incompatible shared clip
    for i, p1 in enumerate(planlar):
        for p2 in planlar[i + 1:]:
            if p1["p"]["klip"] != p2["p"]["klip"]:
                continue
            o = ortusme(p1["p"]["bas"], p1["p"]["bit"], p2["p"]["bas"], p2["p"]["bit"])
            kisa = min(p1["p"]["bit"] - p1["p"]["bas"], p2["p"]["bit"] - p2["p"]["bas"])
            if kisa > 0 and o / kisa >= esik["tekrar_orani"]:
                U_("tekrar", f"{p1['ad']} aynı aralık iki kez: plan {p1['i']} [{p1['p']['bas']}–{p1['p']['bit']}] ve plan {p2['i']} [{p2['p']['bas']}–{p2['p']['bit']}] (%{100 * o / kisa:.0f})")
    for pl in planlar:
        for k in (pl["e"] or {}).get("kusur", []):
            if ortusme(pl["p"]["bas"], pl["p"]["bit"], k["bas"], k["bit"]) > 0.02:
                H_("tekrar", f"plan {pl['i']} {pl['ad']} [{pl['p']['bas']}–{pl['p']['bit']}] etiketteki kusur aralığını [{k['bas']}–{k['bit']}] kullanıyor: {k['neden']}")
        e = pl["e"] or {}
        if e and e.get("arac") is None and e.get("tur") in ("urun_elde", "telefon", "sokum"):
            neden = []
            ic = e.get("secim") if e.get("tur") == "telefon" else e.get("icerik")
            if icerikler and ic and not ic.startswith("stok") and ic not in icerikler:
                neden.append(f"ikon '{ic}' bu aracın içeriği değil")
            if e.get("arac_renk") and arac.get("renk") and e["arac_renk"] not in arac["renk"]:
                neden.append(f"araç rengi {e['arac_renk']} ≠ {arac['renk']}")
            yer = "ilk plan" if pl["i"] == 0 else f2(pl["sure"]) + " sn"
            if neden and (pl["i"] == 0 or pl["sure"] > esik["ortak_uyumsuz_sn"]):
                H_("tekrar", f"uyumsuz ortak klip {pl['ad']} ({'; '.join(neden)}) {yer}")
            elif neden:
                U_("tekrar", f"uyumsuz ortak klip {pl['ad']} ({'; '.join(neden)}) {f2(pl['sure'])} sn")

    # 7 - readability (same calc as the hizli_kurgu WARNING)
    for y in a.get("yazilar", []):
        gerek = okunma_gerek(y)
        if y["bit"] - y["bas"] < gerek - 1e-6:
            H_("okunma", f"'{y['yazi']}' {f2(y['bit'] - y['bas'])} sn ekranda, en az {f2(gerek)} sn gerekir")

    # plan duration and total
    for pl in planlar:
        if pl["sure"] < esik["min_plan_sn"]:
            H_("plan", f"plan {pl['i']} {pl['ad']} {f2(pl['sure'])} sn < 2 vuruş ({esik['min_plan_sn']})")
    toplam = planlar[-1]["t1"] if planlar else 0
    dongu_fmt = a.get("format") == "dongu"  # recipe 01 loop version: 6-10.5 s, wraps to the start (field data: 4/4 hits were 6-10 s loops)
    tmin, tmax = (esik["dongu_min"], esik["dongu_max"]) if dongu_fmt else (esik["toplam_min"], esik["toplam_max"])
    if not tmin <= toplam <= tmax:
        H_("plan", f"toplam {f2(toplam)} sn ({tmin}–{tmax} dışında{'; döngü formatı' if dongu_fmt else ''})")
    if dongu_fmt and planlar:
        ilk, son = planlar[0], planlar[-1]
        if len(planlar) < 3 or len(planlar) > 6:
            H_("dongu", f"döngü formatı 3–6 plan ister, {len(planlar)} plan var")
        if ilk["p"]["klip"] != son["p"]["klip"] and not (ekran(ilk) and ekran(ilk) == ekran(son)):
            H_("dongu", f"son plan ({son['ad']}) ilk plana ({ilk['ad']}) bağlanmıyor: aynı klip ya da aynı etiketli içerik olmalı (döngü kapanışı)")
        ta = a.get("tatmin_ani")
        if not ta or not (0 <= ta.get("bas", -1) < ta.get("bit", -1) <= toplam + 0.01) or ta["bit"] - ta["bas"] < 0.5:
            H_("tatmin", "döngü formatında tek tatmin/kanıt anı zorunlu: ayarda \"tatmin_ani\": {\"bas\":…, \"bit\":…} (≥ 0,5 sn, video içinde)")
        yl = yazi_listesi(a, planlar)
        ctaler = [(b, e, y) for b, e, y, k in yl if k == "cta" or re.search(r"comment|link in bio|bio'|yorum|\bDM\b", y["yazi"] + " " + y.get("satir2", ""), re.I)]
        kancalar = [(b, e, y) for b, e, y, k in sorted(yl, key=lambda x: x[0]) if (b, e, y) not in ctaler and b < 0.05]
        if not ctaler:
            H_("cta", "döngü formatında ekranda CTA yazısı yok (Comment \"KELİME\" / LINK IN BIO)")
        elif kancalar and any(ortusme(kb, ke, cb, ce) > 0.05 for kb, ke, _ in kancalar for cb, ce, _ in ctaler):
            H_("cta", "kanca yazısı ile CTA yazısı aynı anda ekranda; dönüşümlü olmalı (saha S24: ayrı bitiş kartı yok, yazılar sırayla değişir)")
        elif kancalar and min(c[0] for c in ctaler) <= kancalar[0][0]:
            H_("cta", "CTA yazısı kancadan önce başlıyor; kanca ilk karede, CTA sonra gelir")

    # loop
    if len(planlar) > 1:
        ilk, son = planlar[0], planlar[-1]
        ik = "telefon" if tur(ilk) == "telefon" else ekran(ilk)
        sk = "telefon" if tur(son) == "telefon" else ekran(son)
        if ik is None or sk is None or "bilinmiyor" in (ik, sk):
            U_("dongu", f"ilk/son plan içeriği bilinmiyor ({ilk['ad']} / {son['ad']})")
        elif ik != sk:
            H_("dongu", f"son plan '{sk}' ({son['ad']}) ilk plana '{ik}' ({ilk['ad']}) bağlanmıyor — döngüde içerik değişiyor")

    # 8 — ses
    ses = None
    if args.video:
        drop = args.drop if args.drop is not None else a.get("drop_sn", 3.429)
        r = subprocess.run([sys.executable, os.path.join(BURASI, "ses_olc.py"), args.video, "--drop", str(drop),
                            "--delik_db", str(esik["delik_db"]), "--delik_sn", str(esik["delik_sn"])], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            H_("ses", f"ses_olc.py çalışmadı: {r.stderr.strip()[-200:]}")
        else:
            ses = json.loads(r.stdout)
            da = ses.get("drop_artis_db")
            if da is None or da < esik["drop_db"]:
                H_("ses", f"drop artışı {da} dB < {esik['drop_db']} dB ({drop} sn)")
            if ses["delikler"]:
                H_("ses", f"{esik['delik_db']} dB altı ≥ {esik['delik_sn']} sn delik: {ses['delikler']}")
            if abs(ses["I_lufs"] - esik["lufs"]) > esik["lufs_tol"]:
                H_("ses", f"ses {ses['I_lufs']} LUFS (hedef {esik['lufs']} ± {esik['lufs_tol']})")

    # 9 - first 2 s frame difference (if a video is given): hook seconds must not be static
    if args.video:
        olay, ayrinti = ilk2_olay_say(args.video, esik)
        if olay is None:
            U_("ilk2sn", "ilk 2 sn ölçülemedi: " + ayrinti)
        elif olay < esik["ilk2_min_olay"]:
            H_("ilk2sn", f"ilk {esik['ilk2_sn']:g} sn'de yalnız {olay} belirgin kare değişimi (en az {int(esik['ilk2_min_olay'])}; fark > {esik['ilk2_fark']:g}): kanca durağan geçiyor")

    # 10 - clip <-> material (KAYNAK.tsv): a product-labeled clip must come from a registered source (no wrong-product clip leaking from stock)
    kyol = malzeme_kaynak.bul(ayar_yol, getattr(args, "kaynak", None))
    if kyol is None:
        (H_ if getattr(args, "malzeme_zorunlu", False) else U_)("malzeme", "KAYNAK.tsv bulunamadı: ürün kliplerinin kaynağı ölçülemedi (--kaynak ya da tedarikci/KAYNAK.tsv)")
    else:
        satirlar = malzeme_kaynak.oku(kyol)
        vaka = os.path.basename(kok)
        for ad, turu, metin, eslesen in malzeme_kaynak.klip_kaynaklari(a, klipler, vaka, satirlar):
            if not metin:
                H_("malzeme", f"klip {ad} '{turu}' etiketli ama etikette kaynak yok (KAYNAK.tsv dosyasına bağlanamaz)")
            elif not eslesen:
                H_("malzeme", f"klip {ad} '{turu}' etiketli ama kaynağı KAYNAK.tsv'de yok (etiket: \"{metin[:70]}\"): ürün klibi kayıtlı malzemeden gelmeli")
            elif not any(malzeme_kaynak.kullanilabilir(r) for r in eslesen):
                H_("malzeme", f"klip {ad}: eşleşen kaynak '{eslesen[0].get('dosya')}' KAYNAK.tsv'de 'kullanma' işaretli")

    for g in args.gevset or []:  # profile: ERRORs of this rule drop to WARNING (other product type / deliberate exception)
        uyari += [dict(h, mesaj="(gevşetildi) " + h["mesaj"]) for h in hata if h["kural"] == g]
        hata = [h for h in hata if h["kural"] != g]
    return {"ayar": ayar_yol, "arac": arac.get("ad", arac_kod), "sure_sn": round(toplam, 2), "etiket": etiket_yollari,
            "hatalar": hata, "uyarilar": uyari, "ses": ses, "gecti": not hata}


GORUNTU_ESIK = {"sicrama": 25.0, "kesim_tol_sn": 0.15, "gurultu_oran": 1.5, "son_sn": 2.0}


def ayar_kesimleri(ayar_yol):
    a = json.load(open(ayar_yol, encoding="utf-8"))
    t, kes = 0.0, []
    for p in a.get("planlar", []):
        if isinstance(p, dict):
            sure = (p["bit"] - p["bas"]) / p.get("hiz", 1.0)
        else:
            sure = (p[2] - p[1]) / (p[3] if len(p) > 3 and isinstance(p[3], (int, float)) else 1.0)
        t += sure
        kes.append(round(t, 3))
    return kes[:-1]


def goruntu_kontrol(video, kesimler, esik=GORUNTU_ESIK):
    from ffaraclar import ffmpeg_bul
    W, Hh = 54, 96
    ff = ffmpeg_bul()
    r = subprocess.run([ff, "-v", "error", "-i", video, "-vf", f"scale={W}:{Hh}:flags=area", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True)
    f = np.frombuffer(r.stdout, np.uint8)
    n = len(f) // (W * Hh * 3)
    if n < 10:
        return {"hatalar": [f"görüntü okunamadı ({n} kare)"], "sicramalar": [], "gurultu_oran": None}
    f = f[: n * W * Hh * 3].reshape(n, Hh, W, 3).astype(np.float64)
    info = subprocess.run([ff, "-i", video], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    try:
        fps = float(info.split(" fps")[0].split(",")[-1])
    except ValueError:
        fps = 30.0
    m = f.mean((1, 2))
    d = np.abs(np.diff(m, axis=0)).max(1)
    hatalar, sic = [], []
    for i, v in enumerate(d):
        t = (i + 1) / fps
        if v > esik["sicrama"] and not any(abs(t - k) <= esik["kesim_tol_sn"] for k in kesimler):
            sic.append({"sn": round(t, 2), "fark": round(float(v), 1)})
    if sic:
        en = max(sic, key=lambda x: x["fark"])
        hatalar.append(f"kesim dışı RGB sıçraması {len(sic)} karede (en büyük {en['fark']} birim, {en['sn']} sn; eşik "
                       f"{esik['sicrama']}) — render hatası ya da bildirilmemiş kesim (--kesimler)")
    # noise proxy on a 216x384 gray frame (a 54x96 area mean erases noise - measured: the ratio did not change on a broken video)
    r2 = subprocess.run([ff, "-v", "error", "-i", video, "-vf", "scale=216:384:flags=area", "-f", "rawvideo",
                         "-pix_fmt", "gray", "-"], capture_output=True)
    g = np.frombuffer(r2.stdout, np.uint8)
    g = g[: (len(g) // (216 * 384)) * 216 * 384].reshape(-1, 384, 216).astype(np.float64)
    bl = sum(g[:, 1 + dy:g.shape[1] - 1 + dy, 1 + dx:g.shape[2] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
    hf = np.abs(g[:, 1:-1, 1:-1] - bl).mean((1, 2))  # 3x3 high-pass residual = noise/grain
    k = int(esik["son_sn"] * fps)
    oran = float(hf[-k:].mean() / (hf[-2 * k:-k].mean() + 1e-9)) if len(hf) > 2 * k else None
    if oran is not None and oran > esik["gurultu_oran"]:
        hatalar.append(f"son {esik['son_sn']:.0f} sn'de gürültü artışı: oran {oran:.2f} > {esik['gurultu_oran']}")
    return {"hatalar": hatalar, "sicramalar": sic[:20], "gurultu_oran": None if oran is None else round(oran, 2),
            "kesimler": kesimler, "fps": fps}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ayar", nargs="*")
    ap.add_argument("--video", help="çıktı video (ses kuralları için; tek ayarla)")
    ap.add_argument("--drop", type=float, help="drop'un videodaki sn'si (varsayılan ayar 'drop_sn' ya da 3.429)")
    ap.add_argument("--etiket", action="append", help="ek klip_etiket.json (birden fazla verilebilir)")
    ap.add_argument("--esik", action="append", default=[], help="eşik değiştir: ad=deger (ör. stok_hata_sn=0.86)")
    ap.add_argument("--gevset", action="append", help="bu kuralın HATA'larını UYARI yap (ör. --gevset dongu); raporda yazılır")
    ap.add_argument("--kaynak", help="KAYNAK.tsv (yoksa ayar klasöründen yukarı aranır: KAYNAK.tsv · tedarikci/ · malzeme/)")
    ap.add_argument("--malzeme-zorunlu", action="store_true", help="KAYNAK.tsv yoksa `malzeme` kuralı HATA olur (varsayılan UYARI: ölçülemedi)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--goruntu", help="teslim videosu: kesim dışı RGB sıçraması + son 2 sn gürültü kapısı (HATA → çıkış 3)")
    ap.add_argument("--kesimler", help="kesim saniyeleri virgüllü (yoksa AYAR planlarından)")
    ap.add_argument("--yalniz-goruntu", action="store_true",
                    help="AYAR yalnız kesim listesi için okunur; plan kuralları koşmaz (kurgu.py biçimli ayarda şart; kapi.py kullanır)")
    ap.add_argument("--magaza-paketi", help="magaza-paketi.json: listede olmayan uydurma veri = HATA [iddia]; sağlık/sonuç dili = UYARI + bilgi notu")
    ap.add_argument("--yalniz-iddia", action="store_true", help="yalnız iddia kapısı (klip etiketi gerektirmez)")
    args = ap.parse_args()
    if args.goruntu:
        if args.kesimler:
            kes = [float(v) for v in args.kesimler.split(",") if v.strip()]
        elif len(args.ayar) == 1:
            kes = ayar_kesimleri(args.ayar[0])
        else:
            kes = []
        g = goruntu_kontrol(args.goruntu, kes)
        print(json.dumps({"goruntu": args.goruntu, **g}, ensure_ascii=False) if args.json else
              f"== görüntü {args.goruntu}  (kesim {len(kes)}, son 2 sn gürültü oranı {g['gurultu_oran']})")
        for h in g["hatalar"]:
            print(f"HATA  [goruntu] {h}")
        if not kes:
            print("UYARI [goruntu] kesim listesi yok — her sıçrama HATA sayıldı")
        if g["hatalar"]:
            sys.exit(3)
        if not args.ayar or args.kesimler or args.yalniz_goruntu:
            print("özet: görüntü kapısı GEÇTİ")
            sys.exit(0)
    if not args.ayar:
        ap.error("AYAR.json ya da --goruntu gerekli")
    if args.video and len(args.ayar) > 1:
        sys.exit("--video tek ayar dosyasıyla kullanılır")
    esik = dict(ESIK)
    for s in args.esik:
        ad, _, v = s.partition("=")
        if ad not in esik:
            sys.exit(f"bilinmeyen eşik: {ad} (seçenekler: {', '.join(esik)})")
        esik[ad] = float(v)
    if args.yalniz_iddia and not args.magaza_paketi:
        ap.error("--yalniz-iddia için --magaza-paketi gerekli")
    sonuclar = ([{"ayar": y, "arac": "-", "sure_sn": 0, "etiket": [], "hatalar": [], "uyarilar": [], "ses": None, "gecti": True}
                 for y in args.ayar] if args.yalniz_iddia else [kontrol(y, args, esik) for y in args.ayar])
    if args.magaza_paketi:
        # In the plugin ../../../core/tools; in the ChatGPT package ../../ekip-bilgi/references/tools (the package converter puts it there)
        for aday in (os.path.join(BURASI, "..", "..", "..", "core", "tools"), os.path.join(BURASI, "..", "..", "ekip-bilgi", "references", "tools")):
            if os.path.exists(os.path.join(aday, "bridge.py")):
                sys.path.insert(0, aday)
                break
        import bridge as kopru
        mp = kopru.oku_json(args.magaza_paketi)
        sema_hata = kopru.sema_hatalari("magaza", mp)
        for s in sonuclar:
            s["hatalar"] += [{"kural": "iddia", "mesaj": "magaza-paketi geçersiz: " + h} for h in sema_hata]
            if not sema_hata:
                ihlal, notlar = kopru.iddia_siniflari(mp, kopru.metin_satirlari(s["ayar"]))
                s["hatalar"] += [{"kural": "iddia", "mesaj": f"{k}: \"{m}\" onaylı listede yok (magaza-paketi onayli_metinler)"}
                                 for k, m in ihlal]
                s["uyarilar"] += [{"kural": "saglik-sonuc", "mesaj": f"{k}: \"{m}\" onaylı listede yok; metin kalır, "
                                   f"yumuşatılmaz. {kopru.BILGI_NOTU} sağlık/sonuç dili; mevzuat ve platform reklam kuralı "
                                   "kullanıcının işidir."} for k, m in notlar]
            s["gecti"] = not s["hatalar"]
    if args.json:
        print(json.dumps(sonuclar if len(sonuclar) > 1 else sonuclar[0], ensure_ascii=False, indent=1))
    else:
        for s in sonuclar:
            print(f"== {s['ayar']}  ({s['arac']}, {s['sure_sn']} sn)")
            for h in s["hatalar"]:
                print(f"HATA  [{h['kural']}] {h['mesaj']}")
            for u in s["uyarilar"]:
                print(f"UYARI [{u['kural']}] {u['mesaj']}")
            print(f"özet: {len(s['hatalar'])} hata, {len(s['uyarilar'])} uyarı → {'GEÇTİ' if s['gecti'] else 'KALDI'}")
    sys.exit(0 if all(s["gecti"] for s in sonuclar) else 1)


if __name__ == "__main__":
    main()
