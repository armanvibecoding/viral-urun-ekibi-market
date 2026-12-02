#!/usr/bin/env python3
"""Kanıt dosyasının kullanıcıya giden iki satırı (kurucu kararı 2026-11-26): ürün neden güçlü + Google'da daha önce viral oldu mu.

Kanıt dosyasında (is/firsat/kanit/NN-urun.md) başlığın hemen altında, her biri tek satır:
  Neden güçlü: <ürüne özgü tek cümle; kullanıcıya aynen gider>
  Karar ELE ise ek satır: Neden elendi: <ürüne özgü tek cümle; "Kalanlar şu yüzden elendi" cümlesinde aynen çıkar>
  Google viral: <yok|aile|var> · arama: "<sorgu>" · kanıt: <URL|yok> · YYYY-AA-GG
    yok  = aynı ürünün daha önce viral olduğuna dair iz bulunmadı
    aile = benzer ürün viral olmuş (talep işareti; ürün yine gösterilir)
    var  = AYNI ürün bu pazarda daha önce viral olmuş → kanıtlı "zaten viral" → ELE
Google araması yapılamadıysa (dogrulanamadi) ya da satır yoksa ürün kullanıcıya gitmez: KANIT-BEKLIYOR.

  python3 evidence_card.py <kanit.md>   → satırları ve durumu basar (çıkış 0 tam · 1 eksik/geçersiz)
"""
import re
import sys

GUCLU_RE = re.compile(r"^\s*(?:[-*]\s*)?\**Neden güçlü:?\**:?\s*(.+?)\s*$", re.I | re.M)
ELENDI_RE = re.compile(r"^\s*(?:[-*]\s*)?\**Neden elendi:?\**:?\s*(.+?)\s*$", re.I | re.M)
GOOGLE_RE = re.compile(r"^\s*(?:[-*]\s*)?\**Google viral:?\**:?\s*(.+?)\s*$", re.I | re.M)
DURUMLAR = ("yok", "aile", "var")


def oku(yol):
    """Returns {guclu, google_durum, arama, link, tarih, eksik:[...]}. If the file cannot be read, eksik is filled."""
    try:
        with open(yol, encoding="utf-8") as f:
            t = f.read()
    except OSError:
        return {"eksik": ["kanıt dosyası okunamadı"]}
    k = {"eksik": []}
    m = GUCLU_RE.search(t)
    guclu = (m.group(1).strip() if m else "")
    if len(guclu) < 15 or re.fullmatch(r"[<\[].*[>\]]", guclu):
        k["eksik"].append("'Neden güçlü:' satırı yok ya da boş")
    k["guclu"] = guclu
    m = ELENDI_RE.search(t)
    if m and len(m.group(1).strip()) >= 10:
        ilk = re.split(r"\s\|\s|(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ])", m.group(1).strip())[0]   # only the first sentence in the summary (at most 160 chars)
        k["elenme"] = (ilk if len(ilk) <= 160 else ilk[:157].rstrip() + "…").rstrip(".")
    m = GOOGLE_RE.search(t)
    if not m:
        k["eksik"].append("'Google viral:' satırı yok (Google'da daha önce viral olmuş mu bakılmadı)")
        return k
    parca = [p.strip() for p in m.group(1).split("·")]
    durum = parca[0].lower().split()[0] if parca and parca[0] else ""
    k["google_durum"] = durum
    for p in parca[1:]:
        if p.lower().startswith("arama:"):
            k["arama"] = p.split(":", 1)[1].strip().strip('"“”')
        elif p.lower().startswith("kanıt:") or p.lower().startswith("kanit:"):
            k["link"] = p.split(":", 1)[1].strip()
        elif re.fullmatch(r"\d{4}-\d{2}-\d{2}", p):
            k["tarih"] = p
    if durum not in DURUMLAR:
        k["eksik"].append("Google viral durumu '%s' geçersiz (yok|aile|var; aranamadıysa ürün gösterilmez)" % (durum or "boş"))
    elif not k.get("arama"):
        k["eksik"].append("Google viral satırında arama sorgusu yok")
    elif durum in ("aile", "var") and not (k.get("link") or "").startswith("http"):
        k["eksik"].append("Google viral '%s' ama kanıt linki yok" % durum)
    return k


def google_cumle(k):
    d, arama, tarih = k.get("google_durum"), k.get("arama", ""), k.get("tarih", "")
    ek = ' (Google: "%s"%s)' % (arama, ", " + tarih if tarih else "")
    if d == "yok":
        return "Daha önce viral olduğuna dair iz bulamadım" + ek
    if d == "aile":
        return "Benzer bir ürün daha önce viral olmuş, talep var; bu model henüz patlamamış" + ek
    return "Bu ürün daha önce viral olmuş" + ek


SEBEP_DILI = (
    ("puan", "puanı düşük"), ("yorum", "yeterli talep yok"), ("satici", "çok satıcı var"), ("veto", "lisans, marka ya da kargo riski"),
    ("kat", "kâr payı yetmiyor"), ("marj", "kâr payı yetmiyor"), ("hedef satış", "satış fiyatı düşük"), ("viral", "zaten viral olmuş"),
    ("doygun", "pazar doymuş"), ("meta", "çok reklam veren var"), ("sıra", "sıra puanı düşük"), ("dna", "viral özellikleri zayıf"),
    ("mekanizma", "ürün sözünü tutmuyor"), ("yazılı karar", "kontrolde elendi"))


def sebep_dili(anahtar):
    """Turns an ELE reason key into a user sentence ("puan" -> "score too low"). An unknown key is returned as is."""
    a = (anahtar or "").lower()
    for k, v in SEBEP_DILI:
        if k in a:
            return v
    return anahtar


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    k = oku(sys.argv[1])
    for e in k["eksik"]:
        print("EKSİK: " + e)
    if not k["eksik"]:
        print("Neden güçlü: " + k["guclu"])
        print(google_cumle(k))
    return 1 if k["eksik"] else 0


if __name__ == "__main__":
    sys.exit(main())
