#!/usr/bin/env python3
"""theme_manifest.py test: the test itself builds a synthetic mini theme (no theme enters the repo).
Parsing, exit codes (0 / 2 / 3), safe zip extraction, library filter; break test: the test breaks if the label parser is broken."""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ARAC = pathlib.Path(__file__).resolve().parents[4] / "plugins" / "zenit" / "core" / "tools" / "theme_manifest.py"

DEMO = """<div>{{ section.settings.heading }}</div>
{% schema %}
{
  "name": "t:sections.demo.name",
  "settings": [
    {"type": "image_picker", "id": "image_main", "label": "Ana görsel",
     "info": "Bölümün ana görseli. [ai-gorsel: ana-gorsel | 16:9 | 1920]"},
    {"type": "text", "id": "heading", "label": "t:sections.demo.heading", "info": "Başlık. [ai-metin: baslik]"},
    {"type": "select", "id": "icon", "label": "İkon", "options": [{"value": "truck", "label": "Kamyon"}, {"value": "lock", "label": "Kilit"}]},
    {"type": "range", "id": "padding", "label": "Dolgu", "min": 0, "max": 10, "step": 1, "default": 2}
  ],
  "blocks": [{"type": "card"}, {"type": "@app"}],
  "presets": [{"name": "Demo bölüm"}, {"name": "Demo koyu"}]
}
{% endschema %}
"""
PLAIN = """{% schema %}
{"name": "Düz bölüm", "settings": [{"type": "text", "id": "label", "label": "Etiket"}]}
{% endschema %}
"""
BARE = """{% schema %}
{"name": "Etiketsiz", "settings": [{"type": "image_picker", "id": "pic", "label": "Görsel", "info": "Etiket yok."}],
 "presets": [{"name": "Etiketsiz"}]}
{% endschema %}
"""
UYORUM = """{% schema %}
{"name": "Yorum", "settings": [
  {"type": "image_picker", "id": "foto", "label": "Fotoğraf", "info": "Müşterinin kendi gönderdiği fotoğraf (1:1). [kullanici-gorsel: yorum-foto | 1:1 | 800]"}],
 "presets": [{"name": "Yorum"}]}
{% endschema %}
"""
CARD = """{% schema %}
{"name": "Kart", "settings": [
  {"type": "image_picker", "id": "image", "label": "Görsel", "info": "Kart görseli. [ai-gorsel: kart-gorseli | 1:1 | 800]"},
  {"type": "richtext", "id": "text", "label": "Metin"}]}
{% endschema %}
"""
TEMPLATE = """/*
 * Üretilmiş şablon (Shopify yorumla başlatır).
 */
{
  "sections": {
    "a1": {"type": "demo", "settings": {"image_main": "shopify://shop_images/x.jpg", "heading": ""},
           "blocks": {"k1": {"type": "card", "settings": {"text": "<p>Merhaba</p>"},
                              "blocks": {"k2": {"type": "card", "settings": {}}}}},
           "block_order": ["k1"]},
    "a2": {"type": "plain", "disabled": true, "settings": {"label": "x"}}
  },
  "order": ["a2", "a1"]
}
"""


def tema_yaz(kok, ekstra_bolum=None, sablon=TEMPLATE, bozuk=False):
    dosyalar = {
        "config/settings_schema.json": json.dumps([{"name": "theme_info", "theme_name": "Deneme", "theme_version": "1.2.3"}]),
        "locales/tr.schema.json": json.dumps({"sections": {"demo": {"name": "Demo bölüm adı", "heading": "Başlık etiketi"}}}),
        "sections/demo.liquid": DEMO, "sections/plain.liquid": PLAIN, "blocks/card.liquid": CARD,
        "templates/index.json": "{ bozuk" if bozuk else sablon,
        "layout/theme.liquid": "<html></html>", "snippets/a.liquid": "", "assets/a.css": "", "config/settings_data.json": "{}",
        "locales/en.default.json": "{}", "templates/404.json": json.dumps({"sections": {}, "order": []}),
    }
    if ekstra_bolum:
        dosyalar.update(ekstra_bolum)
    for ad, icerik in dosyalar.items():
        y = os.path.join(kok, ad)
        os.makedirs(os.path.dirname(y), exist_ok=True)
        with open(y, "w", encoding="utf-8") as f:
            f.write(icerik)


def kos(arac, girdi, cikti, *ek):
    r = subprocess.run([sys.executable, str(arac), str(girdi), "--cikti", str(cikti)] + list(ek), capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def yukle(cikti):
    with open(cikti, encoding="utf-8") as f:
        return json.load(f)


def zip_yaz(yol, dosyalar):
    with zipfile.ZipFile(yol, "w") as z:
        for ad, icerik in dosyalar:
            z.writestr(ad, icerik)


def temp_kalinti():
    return {d for d in os.listdir(tempfile.gettempdir()) if d.startswith("tema_manifest_")}


def kontrol(arac):
    """Tries the tool; returns a list of (name, passed)."""
    sonuc = []

    def t(ad, ok):
        sonuc.append((ad, bool(ok)))

    k = tempfile.mkdtemp(prefix="tm_test_")
    try:
        tema = os.path.join(k, "tema")
        tema_yaz(tema)
        c = os.path.join(k, "m.json")
        rc, o = kos(arac, tema, c)
        t("temiz tema -> çıkış 0", rc == 0)
        m = yukle(c)

        def ayristirma():
            ozet = m["ozet"]
            t("tema adı ve sürümü okunur", ozet["tema_adi"] == "Deneme" and ozet["horizon_surumu"] == "1.2.3")
            bol = m["sablonlar"]["index"]
            t("bölüm sırası şablondaki order'a uyar (a2, a1)", [b["kimlik"] for b in bol] == ["a2", "a1"])
            t("kapalı bölüm işaretlenir", bol[0]["kapali"] is True and bol[1]["kapali"] is False)
            a1 = bol[1]
            t("t: etiketi yerelden çözülür (bölüm adı)", a1["ad"] == "Demo bölüm adı")
            yuva = {y["ayar"]: y for y in a1["yuvalar"]}
            t("t: etiketi yerelden çözülür (yuva etiketi)", yuva["heading"]["etiket"] == "Başlık etiketi")
            t("tasarım ayarı (range) yuva sayılmaz", "padding" not in yuva)
            t("ikon seçimi yuva olur, seçenekleri listelenir", yuva["icon"]["tip"] == "ikon" and yuva["icon"]["secenekler"] == ["truck", "lock"])
            g = yuva["image_main"]
            t("ai-gorsel etiketi ayrışır", g["ai"] == {"tur": "gorsel", "rol": "ana-gorsel", "oran": "16:9", "px": 1920})
            t("ai-metin etiketi ayrışır", yuva["heading"]["ai"] == {"tur": "metin", "rol": "baslik"})
            t("yuva yolu tam JSON yoludur", g["yol"] == "sections.a1.settings.image_main")
            t("yama yolu t4_yama biçimindedir (bölüm.ayar, bölüm/blok/altblok.ayar)", g["yama_yolu"] == "a1.image_main"
              and a1["bloklar"][1]["yuvalar"][0]["yama_yolu"] == "a1/k1/k2.image")
            t("dolu/boş doğru (dolu görsel, boş başlık)", g["dolu"] is True and yuva["heading"]["dolu"] is False)
            t("iç içe bloklar düz listeye açılır (k1 ve k2)", [b["kimlik"] for b in a1["bloklar"]] == ["k1", "k2"])
            k2 = a1["bloklar"][1]
            t("iç içe blok yolu ve görsel etiketi", k2["yol"] == "sections.a1.blocks.k1.blocks.k2"
              and k2["yuvalar"][0]["ai"]["rol"] == "kart-gorseli" and k2["yuvalar"][0]["dolu"] is False)
            t("özet: görsel yuvası toplam 3 (1 dolu, 2 boş)", ozet["gorsel_yuvasi"]["toplam"] == 3 and ozet["gorsel_yuvasi"]["bos"] == 2)
            t("kütüphane yalnız presetli tipleri listeler", [x["tip"] for x in m["kutuphane"]] == ["demo"])
            lib = m["kutuphane"][0]
            t("kütüphane: preset adları ve blok tipleri (@app hariç)", lib["presetler"] == ["Demo bölüm", "Demo koyu"] and lib["blok_tipleri"] == ["card"])
            t("özet kütüphane sayısı 1", ozet["kutuphane_tipi"] == 1)


        try:
            ayristirma()
        except (KeyError, IndexError, TypeError) as e:
            t("ayrıştırma testleri istisna vermeden bitti (%s)" % type(e).__name__, False)

        # unlabeled image slot -> 2
        t2 = os.path.join(k, "tema2")
        tema_yaz(t2, {"sections/bare.liquid": BARE}, TEMPLATE.replace('"a2": {', '"a3": {"type": "bare", "settings": {}},\n    "a2": {').replace('"order": ["a2", "a1"]', '"order": ["a2", "a1", "a3"]'))
        rc, o = kos(arac, t2, os.path.join(k, "m2.json"))
        m2 = yukle(os.path.join(k, "m2.json"))
        t("etiketsiz görsel yuvası -> çıkış 2", rc == 2)
        t("etiketsiz yuva listelenir (kaynak + ayar)", any(e["kaynak"] == "sections/bare" and e["ayar"] == "pic" for e in m2["ozet"]["etiketsiz_gorsel_yuvalari"]))
        t("uyarı Türkçe 'etiketsiz' içerir", any("etiketsiz" in u for u in m2["ozet"]["uyari"]))

        # user photo label: not counted as unlabeled (exit 0), not counted in the ai-gorsel production count
        tk = os.path.join(k, "temak")
        tema_yaz(tk, {"sections/yorum.liquid": UYORUM}, TEMPLATE.replace('"a2": {', '"a3": {"type": "yorum", "settings": {}},\n    "a2": {').replace('"order": ["a2", "a1"]', '"order": ["a2", "a1", "a3"]'))
        rc, o = kos(arac, tk, os.path.join(k, "mk2.json"))
        mk = yukle(os.path.join(k, "mk2.json"))
        yk = [y for b in mk["sablonlar"]["index"] if b["tip"] == "yorum" for y in b["yuvalar"]][0]
        t("kullanici-gorsel etiketi ayrışır", yk["ai"] == {"tur": "kullanici-gorsel", "rol": "yorum-foto", "oran": "1:1", "px": 800})
        t("kullanici-gorsel yuvası etiketsiz sayılmaz -> çıkış 0", rc == 0 and not any(e["kaynak"] == "sections/yorum" for e in mk["ozet"]["etiketsiz_gorsel_yuvalari"]))
        t("kullanici-gorsel ai_etiketli sayısına girmez (3 görsel: 1 ai etiketli)", mk["ozet"]["gorsel_yuvasi"]["toplam"] == 4 and mk["ozet"]["gorsel_yuvasi"]["ai_etiketli"] == 3)

        # unrecognized section type -> 2
        t3 = os.path.join(k, "tema3")
        tema_yaz(t3, None, TEMPLATE.replace('"type": "plain"', '"type": "yok-boyle-bolum"'))
        rc, o = kos(arac, t3, os.path.join(k, "m3.json"))
        t("tanınmayan bölüm tipi -> çıkış 2", rc == 2 and any("Tanınmayan" in u for u in yukle(os.path.join(k, "m3.json"))["ozet"]["uyari"]))

        # bozuk JSON -> 3
        t4 = os.path.join(k, "tema4")
        tema_yaz(t4, bozuk=True)
        rc, o = kos(arac, t4, os.path.join(k, "m4.json"))
        t("bozuk şablon JSON -> çıkış 3 ve Türkçe hata mesajı", rc == 3 and "Bozuk JSON" in o and "index.json" in o)
        t("bozuk tema için çıktı dosyası yazılmaz", not os.path.exists(os.path.join(k, "m4.json")))
        rc, o = kos(arac, os.path.join(k, "yok"), os.path.join(k, "m5.json"))
        t("olmayan girdi -> çıkış 3", rc == 3 and "bulunamadı" in o)

        # zip: safe extraction
        once = temp_kalinti()
        zk = os.path.join(k, "tema.zip")
        zip_yaz(zk, [("Tema-Paketi/" + os.path.relpath(os.path.join(a, f), tema).replace(os.sep, "/"), open(os.path.join(a, f), encoding="utf-8").read())
                     for a, _, fs in os.walk(tema) for f in fs])
        rc, o = kos(arac, zk, os.path.join(k, "mz.json"))
        t("zip (tek üst klasörlü) açılır ve klasörle aynı sonucu verir", rc == 0 and yukle(os.path.join(k, "mz.json")) == m)
        t("zip için geçici klasör silinir", temp_kalinti() == once)
        kotu = os.path.join(k, "kotu.zip")
        zip_yaz(kotu, [("templates/index.json", "{}"), ("../kacak.txt", "x")])
        rc, o = kos(arac, kotu, os.path.join(k, "mk.json"))
        t("zip içinde '..' yolu reddedilir (çıkış 3)", rc == 3 and "güvensiz yol" in o)
        t("reddedilen zip dosya sızdırmaz, geçici klasör kalmaz", not os.path.exists(os.path.join(k, "kacak.txt")) and temp_kalinti() == once)
        mut = os.path.join(k, "mutlak.zip")
        zip_yaz(mut, [("/etc/kacak.txt", "x")])
        rc, o = kos(arac, mut, os.path.join(k, "mm.json"))
        t("zip içinde mutlak yol reddedilir (çıkış 3)", rc == 3 and "güvensiz yol" in o)
        bostema = os.path.join(k, "bos.zip")
        zip_yaz(bostema, [("readme.txt", "x")])
        rc, o = kos(arac, bostema, os.path.join(k, "mb.json"))
        t("tema olmayan zip -> çıkış 3", rc == 3 and "tema içermiyor" in o)
    finally:
        shutil.rmtree(k, ignore_errors=True)
    return sonuc


def kirma_testi():
    """If the label parser is broken, kontrol() must break; if it does not, the test measures nothing."""
    k = tempfile.mkdtemp(prefix="tm_kirma_")
    try:
        bozuk = os.path.join(k, "theme_manifest.py")
        kaynak = ARAC.read_text(encoding="utf-8")
        yeni = kaynak.replace('\\[(ai-gorsel|ai-metin|kullanici-gorsel)', '\\[(xx-gorsel|xx-metin|xx-kullanici)')
        if yeni == kaynak:
            return [("kırma: ayrıştırıcı deseni bulunamadı (test eskidi)", False)]
        with open(bozuk, "w", encoding="utf-8") as f:
            f.write(yeni)
        kalan = [ad for ad, ok in kontrol(bozuk) if not ok]
        return [("kırma: ayrıştırıcı bozulunca test kırılır (%d test kırıldı)" % len(kalan), len(kalan) >= 3)]
    finally:
        shutil.rmtree(k, ignore_errors=True)


def main():
    sonuc = kontrol(ARAC) + kirma_testi()
    for ad, ok in sonuc:
        print(("GEÇTİ " if ok else "KALDI ") + ad)
    kalan = sum(1 for _, ok in sonuc if not ok)
    print("TOPLAM: %d test, %d kaldı" % (len(sonuc), kalan))
    return 1 if kalan else 0


if __name__ == "__main__":
    sys.exit(main())
