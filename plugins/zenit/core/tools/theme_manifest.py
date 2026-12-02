#!/usr/bin/env python3
"""Tema bölüm bildirimi (manifest) üretir: eklenti haritayı temadan okur, elle harita tutulmaz.

  python3 theme_manifest.py <tema-klasörü | tema.zip> [--cikti .ekip/tema-manifest.json] [--sessiz] [--goster <şablon>]

--goster index: JSON'u okumak yerine tek şablonun bölümlerini ve yuvalarını kısa satırlarla basar (JSON büyüktür).

Girdi: çıkarılmış tema klasörü ya da zip (zip güvenli açılır: yol sızması, mutlak yol, bağlantı dosyası reddedilir;
geçici klasör iş bitince silinir). Çıktı JSON:
  sablonlar : şablon (templates/*.json, sections/*.json grupları) -> sıralı bölümler
              (kimlik, tip, düzenleyici adı, kapalı mı, yuvalar, bloklar). Yuva = danışanın/eklentinin dolduracağı ayar:
              görsel, metin, bağlantı, ürün/koleksiyon seçici, ikon.
  kutuphane : temada `presets`'i olan her bölüm tipi = danışanın editörden ekleyebileceği bölümler.
  ozet      : sayılar, `ai` etiketi olmayan görsel yuvaları, tema adı/sürümü, uyarılar.
Her yuvada `ai` alanı: ayar `info` metninin SONUNDAKİ etiketten okunur:
  [ai-gorsel: <rol> | <oran> | <px>]  ->  {"tur": "gorsel", "rol": .., "oran": .., "px": ..}
  [ai-metin: <rol>]                   ->  {"tur": "metin", "rol": ..}
  [kullanici-gorsel: <rol> | <oran> | <px>] -> {"tur": "kullanici-gorsel", ..}: müşterinin kendi gönderdiği fotoğraf
      (ör. yorum fotoğrafı). ai-gorsel ÜRETİLMEZ; yuva etiketsiz sayılmaz, ai_etiketli sayısına girmez.
Etiket yoksa `ai` = null.
Çıkış kodu: 0 tamam · 2 uyarılı (etiketsiz görsel yuvası ya da tanınmayan bölüm tipi) · 3 çalıştırılamadı.
"""
import glob
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile

SURUM = 1
ZIP_TAVAN_BAYT = 300 * 1024 * 1024

SLOT_TIPLERI = {
    "image_picker": "gorsel", "video": "video", "richtext": "metin-zengin", "inline_richtext": "metin-satir",
    "text": "metin", "textarea": "metin-uzun", "url": "baglanti", "product": "urun", "collection": "koleksiyon",
    "product_list": "urun-listesi", "collection_list": "koleksiyon-listesi", "page": "sayfa", "blog": "blog",
    "article": "makale", "html": "html", "liquid": "liquid", "video_url": "video-baglanti", "link_list": "menu",
}
IKON_KIMLIK = re.compile(r"(^|_)icon($|_)")
AI_ETIKET = re.compile(r"\s*\[(ai-gorsel|ai-metin|kullanici-gorsel)\s*:\s*([^\]]*)\]\s*$")


class ManifestHata(Exception):
    """The theme could not be read (exit 3)."""


def json_oku(yol):
    try:
        with open(yol, encoding="utf-8") as f:
            t = f.read()
    except OSError as e:
        raise ManifestHata("Dosya okunamadı: %s (%s)" % (yol, e.strerror or e))
    # Shopify JSON files may start with a /* ... */ comment; only leading comment blocks are stripped.
    while True:
        s = t.lstrip()
        if not s.startswith("/*"):
            break
        son = s.find("*/")
        if son < 0:
            raise ManifestHata("Kapanmamış yorum bloğu: %s" % yol)
        t = s[son + 2:]
    try:
        return json.loads(t)
    except ValueError as e:
        raise ManifestHata("Bozuk JSON: %s (%s)" % (yol, e))


def yerel_sozlukler(kok):
    """Local schema files, tr first then the default, used to resolve t:... labels."""
    out = []
    for ad in ("locales/tr.schema.json", "locales/en.default.schema.json"):
        y = os.path.join(kok, ad)
        if os.path.exists(y):
            try:
                out.append(json_oku(y))
            except ManifestHata:
                pass        # if the local file is broken the label stays as the key; theme processing does not stop
    return out


def coz(deger, sozlukler):
    if not isinstance(deger, str) or not deger.startswith("t:"):
        return deger
    for sozluk in sozlukler:
        d = sozluk
        for p in deger[2:].split("."):
            d = d.get(p) if isinstance(d, dict) else None
            if d is None:
                break
        if isinstance(d, str):
            return d
    return deger[2:]


def ai_ayristir(info):
    """Parses the tag at the end of info; None if missing."""
    if not isinstance(info, str):
        return None
    m = AI_ETIKET.search(info)
    if not m:
        return None
    parcalar = [p.strip() for p in m.group(2).split("|")]
    if m.group(1) == "ai-metin":
        return {"tur": "metin", "rol": parcalar[0]} if parcalar[0] else None
    if len(parcalar) != 3 or not all(parcalar):
        return None
    px = int(parcalar[2]) if parcalar[2].isdigit() else parcalar[2]
    tur = "gorsel" if m.group(1) == "ai-gorsel" else "kullanici-gorsel"
    return {"tur": tur, "rol": parcalar[0], "oran": parcalar[1], "px": px}


def liquid_schema(yol):
    try:
        with open(yol, encoding="utf-8") as f:
            t = f.read()
    except OSError as e:
        raise ManifestHata("Dosya okunamadı: %s (%s)" % (yol, e.strerror or e))
    m = re.search(r"\{%-?\s*schema\s*-?%\}(.*?)\{%-?\s*endschema\s*-?%\}", t, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except ValueError as e:
        raise ManifestHata("Bozuk schema JSON: %s (%s)" % (yol, e))


class Tema:
    def __init__(self, kok):
        self.kok = kok
        self.soz = yerel_sozlukler(kok)
        self._bolum, self._blok = {}, {}
        self.uyari = []

    def bolum_schema(self, tip):
        if tip not in self._bolum:
            y = os.path.join(self.kok, "sections", "%s.liquid" % tip)
            self._bolum[tip] = liquid_schema(y) if os.path.exists(y) else None
        return self._bolum[tip]

    def blok_schema(self, tip, bolum_sch):
        for b in (bolum_sch or {}).get("blocks") or []:
            if isinstance(b, dict) and b.get("type") == tip and "settings" in b:
                return b       # block defined inside the section itself
        if tip not in self._blok:
            y = os.path.join(self.kok, "blocks", "%s.liquid" % tip)
            self._blok[tip] = liquid_schema(y) if os.path.exists(y) else None
        return self._blok[tip]

    def yuvalar(self, ayarlar, yol_oneki, mevcut, kaynak, yama_oneki=None):
        out = []
        for a in ayarlar or []:
            if not isinstance(a, dict) or not a.get("id"):
                continue
            tip = SLOT_TIPLERI.get(a.get("type"))
            if tip is None and a.get("type") == "select" and IKON_KIMLIK.search(a["id"]):
                tip = "ikon"
            if tip is None:
                continue
            info = coz(a.get("info"), self.soz)
            y = {"ayar": a["id"], "tip": tip, "etiket": coz(a.get("label"), self.soz), "info": info, "ai": ai_ayristir(info),
                 "kaynak": kaynak}
            if yol_oneki is not None:
                y["yol"] = yol_oneki + a["id"]
                y["yama_yolu"] = "%s.%s" % (yama_oneki, a["id"])   # t4_yama.py path format: section/block/subblock.setting
            if tip == "ikon":
                y["secenekler"] = [o.get("value") for o in a.get("options", []) if isinstance(o, dict)]
            if mevcut is not None:
                v = mevcut.get(a["id"])
                y["dolu"] = bool(v) and v != []
            out.append(y)
        return out

    def bloklar(self, bloklar, sira, ust_yol, bolum_sch, sonuc, ust_yama):
        """Flattens the (nested) block tree of a template into a list; only blocks with slots are recorded."""
        anahtarlar = [k for k in (sira or list((bloklar or {}).keys())) if k in (bloklar or {})]
        anahtarlar += [k for k in (bloklar or {}) if k not in anahtarlar]
        for bid in anahtarlar:
            blok = bloklar[bid]
            tip = blok.get("type", "")
            sch = self.blok_schema(tip, bolum_sch)
            yol = "%s.blocks.%s" % (ust_yol, bid)
            yama = "%s/%s" % (ust_yama, bid)
            yuv = self.yuvalar((sch or {}).get("settings"), yol + ".settings.", blok.get("settings") or {},
                               "blocks/%s" % tip, yama)
            if yuv:
                sonuc.append({"kimlik": bid, "yol": yol, "tip": tip, "ad": blok.get("name") or coz((sch or {}).get("name"), self.soz),
                              "kapali": bool(blok.get("disabled")), "yuvalar": yuv})
            self.bloklar(blok.get("blocks"), blok.get("block_order"), yol, bolum_sch, sonuc, yama)

    def bolum(self, kimlik, b, sablon):
        tip = b.get("type")
        sch = self.bolum_schema(tip) if tip else None
        if sch is None:
            self.uyari.append("Tanınmayan bölüm tipi: '%s' (%s, bölüm '%s'); sections/%s.liquid yok ya da schema'sı yok" % (tip, sablon, kimlik, tip))
        yol = "sections.%s" % kimlik
        kayit = {"kimlik": kimlik, "tip": tip, "ad": coz((sch or {}).get("name"), self.soz), "ozel_ad": b.get("name"),
                 "kapali": bool(b.get("disabled")),
                 "yuvalar": self.yuvalar((sch or {}).get("settings"), yol + ".settings.", b.get("settings") or {}, "sections/%s" % tip, kimlik),
                 "bloklar": []}
        self.bloklar(b.get("blocks"), b.get("block_order"), yol, sch, kayit["bloklar"], kimlik)
        return kayit

    def sablon(self, yol, ad):
        sab = json_oku(yol)
        if not isinstance(sab, dict):
            raise ManifestHata("Şablon sözlük değil: %s" % yol)
        bolumler = sab.get("sections") or {}
        sirali = [k for k in sab.get("order", list(bolumler)) if k in bolumler]
        sirali += [k for k in bolumler if k not in sirali]
        return [self.bolum(k, bolumler[k], ad) for k in sirali]

    def kutuphane(self):
        out = []
        for y in sorted(glob.glob(os.path.join(self.kok, "sections", "*.liquid"))):
            tip = os.path.basename(y)[:-7]
            sch = self.bolum_schema(tip)
            presets = (sch or {}).get("presets") or []
            if not presets:
                continue
            blok_tipleri = []
            for b in sch.get("blocks") or []:
                if isinstance(b, dict) and b.get("type") and not str(b["type"]).startswith("@"):
                    blok_tipleri.append(b["type"])
            out.append({"tip": tip, "ad": coz(sch.get("name"), self.soz),
                        "presetler": [coz(p.get("name"), self.soz) for p in presets if isinstance(p, dict)],
                        "yuvalar": self.yuvalar(sch.get("settings"), None, None, "sections/%s" % tip),
                        "blok_tipleri": blok_tipleri})
        return out


def uret(kok):
    if not os.path.isdir(os.path.join(kok, "templates")):
        raise ManifestHata("Bu klasör bir tema değil (templates/ yok): %s" % kok)
    t = Tema(kok)
    sablonlar = {}
    for y in sorted(glob.glob(os.path.join(kok, "templates", "*.json"))):
        ad = os.path.basename(y)[:-5]
        sablonlar[ad] = t.sablon(y, ad)
    for y in sorted(glob.glob(os.path.join(kok, "sections", "*.json"))):
        ad = "sections/" + os.path.basename(y)[:-5]
        sablonlar[ad] = t.sablon(y, ad)
    kutuphane = t.kutuphane()

    tema_adi, surum = None, None
    try:
        for e in json_oku(os.path.join(kok, "config", "settings_schema.json")):
            if isinstance(e, dict) and e.get("name") == "theme_info":
                tema_adi, surum = e.get("theme_name"), e.get("theme_version")
    except ManifestHata:
        t.uyari.append("config/settings_schema.json okunamadı: tema adı ve sürümü bilinmiyor")

    tum = []
    for bolumler in sablonlar.values():
        for b in bolumler:
            tum += list(b["yuvalar"])
            for bl in b["bloklar"]:
                tum += list(bl["yuvalar"])
    gorseller = [y for y in tum if y["tip"] == "gorsel"]
    ai_gorsel = [y for y in gorseller if y["ai"] and y["ai"]["tur"] == "gorsel"]
    ai_metin = [y for y in tum if y["ai"] and y["ai"]["tur"] == "metin"]
    # Untagged image slots are listed once at schema level (source + setting); the placed count is given separately.
    etiketsiz = {}
    for y in gorseller:
        if not (y["ai"] and y["ai"]["tur"] in ("gorsel", "kullanici-gorsel")):
            etiketsiz.setdefault((y["kaynak"], y["ayar"]), 0)
            etiketsiz[(y["kaynak"], y["ayar"])] += 1
    for k in kutuphane:
        for y in k["yuvalar"]:
            if y["tip"] == "gorsel" and not (y["ai"] and y["ai"]["tur"] in ("gorsel", "kullanici-gorsel")):
                etiketsiz.setdefault(("sections/%s" % k["tip"], y["ayar"]), 0)
    etiketsiz_liste = [{"kaynak": k, "ayar": a, "yerlestirilmis": n} for (k, a), n in sorted(etiketsiz.items())]
    uyari = list(t.uyari)
    if etiketsiz_liste:
        uyari.append("%d etiketsiz görsel yuvası (ai-gorsel etiketi yok): görsel yuva listesi bu yuvalar için elle çıkarılır"
                     % len(etiketsiz_liste))
    ozet = {
        "tema_adi": tema_adi, "horizon_surumu": surum,
        "sablon_sayisi": len(sablonlar),
        "bolum_sayisi": {ad: len(b) for ad, b in sablonlar.items()},
        "kutuphane_tipi": len(kutuphane),
        "gorsel_yuvasi": {"toplam": len(gorseller), "bos": sum(1 for y in gorseller if not y.get("dolu")),
                          "ai_etiketli": len(ai_gorsel)},
        "metin_ai_yuvasi": len(ai_metin),
        "etiketsiz_gorsel_yuvalari": etiketsiz_liste,
        "uyari": uyari,
    }
    return {"surum": SURUM, "ozet": ozet, "sablonlar": sablonlar, "kutuphane": kutuphane}


def guvenli_ac(zip_yolu, hedef):
    """Extracts the zip to the target folder; path escape, absolute path, links and excessive size are rejected."""
    try:
        z = zipfile.ZipFile(zip_yolu)
    except (zipfile.BadZipFile, OSError) as e:
        raise ManifestHata("Zip açılamadı: %s (%s)" % (zip_yolu, e))
    with z:
        toplam = 0
        hedef_kok = os.path.realpath(hedef)
        for i in z.infolist():
            ad = i.filename.replace("\\", "/")
            if ad.startswith("/") or re.match(r"^[A-Za-z]:", ad) or ".." in ad.split("/"):
                raise ManifestHata("Zip reddedildi: güvensiz yol '%s'" % i.filename)
            if (i.external_attr >> 16) & 0o170000 == 0o120000:
                raise ManifestHata("Zip reddedildi: bağlantı dosyası '%s'" % i.filename)
            toplam += i.file_size
            if toplam > ZIP_TAVAN_BAYT:
                raise ManifestHata("Zip reddedildi: açılmış boyut %d MB tavanını aşıyor" % (ZIP_TAVAN_BAYT // 1048576))
            if not os.path.realpath(os.path.join(hedef_kok, ad)).startswith(hedef_kok + os.sep):
                raise ManifestHata("Zip reddedildi: güvensiz yol '%s'" % i.filename)
        z.extractall(hedef_kok)
    # Unwrap a zip wrapped in one top folder: find the directory containing templates/.
    for ust, dizinler, _ in os.walk(hedef_kok):
        if "templates" in dizinler and "sections" in dizinler:
            return ust
    raise ManifestHata("Zip bir tema içermiyor (templates/ ve sections/ yok)")


def calistir(girdi, cikti=None):
    """Builds the manifest; returns (manifest, code). The JSON is written if cikti is given."""
    gecici = None
    try:
        if os.path.isfile(girdi) and girdi.lower().endswith(".zip"):
            gecici = tempfile.mkdtemp(prefix="tema_manifest_")
            kok = guvenli_ac(girdi, gecici)
        elif os.path.isdir(girdi):
            kok = girdi
        else:
            raise ManifestHata("Tema bulunamadı (klasör ya da .zip bekleniyor): %s" % girdi)
        m = uret(kok)
    finally:
        if gecici:
            shutil.rmtree(gecici, ignore_errors=True)
    if cikti:
        os.makedirs(os.path.dirname(os.path.abspath(cikti)), exist_ok=True)
        with open(cikti, "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False, separators=(",", ":"))
    return m, (2 if m["ozet"]["uyari"] else 0)


def yazdir(m, cikti):
    o = m["ozet"]
    print("Tema: %s %s · %d şablon · kütüphane %d bölüm tipi" % (o["tema_adi"], o["horizon_surumu"], o["sablon_sayisi"], o["kutuphane_tipi"]))
    g = o["gorsel_yuvasi"]
    print("Görsel yuvası: %d (boş %d, ai-gorsel etiketli %d) · ai-metin yuvası %d" % (g["toplam"], g["bos"], g["ai_etiketli"], o["metin_ai_yuvasi"]))
    for ad in ("index", "product.nis-ev"):
        if ad in o["bolum_sayisi"]:
            print("  %s: %d bölüm" % (ad, o["bolum_sayisi"][ad]))
    for u in o["uyari"]:
        print("UYARI: " + u)
    for e in o["etiketsiz_gorsel_yuvalari"][:10]:
        print("  etiketsiz: %s :: %s (yerleştirilmiş %d)" % (e["kaynak"], e["ayar"], e["yerlestirilmis"]))
    if len(o["etiketsiz_gorsel_yuvalari"]) > 10:
        print("  … %d etiketsiz yuva daha (tamamı JSON'da)" % (len(o["etiketsiz_gorsel_yuvalari"]) - 10))
    if cikti:
        print("Yazıldı: %s (%d KB)" % (cikti, os.path.getsize(cikti) // 1024))


def goster(m, ad):
    for b in m["sablonlar"][ad]:
        print("%s · %s · %s%s" % (b["kimlik"], b["tip"], b["ad"], " · KAPALI" if b["kapali"] else ""))
        for y in b["yuvalar"] + [z for bl in b["bloklar"] for z in bl["yuvalar"]]:
            ai = y["ai"]
            etiket = "" if not ai else "  [%s]" % " | ".join(str(v) for k, v in ai.items() if k != "tur")
            print("    %s %s%s%s" % (y["yama_yolu"], y["tip"], "" if y.get("dolu") else " (boş)", etiket))


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    cikti = ".ekip/tema-manifest.json"
    if "--goster" in argv and argv.index("--goster") + 1 < len(argv):
        args = [a for a in args if a != argv[argv.index("--goster") + 1]]
    if "--cikti" in argv:
        i = argv.index("--cikti")
        if i + 1 >= len(argv):
            print("HATA: --cikti bir dosya yolu ister")
            return 3
        cikti = argv[i + 1]
        args = [a for a in args if a != cikti]
    if len(args) != 1:
        print(__doc__)
        return 3
    try:
        m, kod = calistir(args[0], cikti)
    except ManifestHata as e:
        print("HATA: %s" % e)
        return 3
    if "--goster" in argv:
        i = argv.index("--goster")
        ad = argv[i + 1] if i + 1 < len(argv) else ""
        if ad not in m["sablonlar"]:
            print("HATA: şablon yok: '%s' (var olanlar: %s)" % (ad, ", ".join(sorted(m["sablonlar"]))))
            return 3
        goster(m, ad)
    elif "--sessiz" not in argv:
        yazdir(m, cikti)
    return kod


if __name__ == "__main__":
    sys.exit(main(sys.argv))
