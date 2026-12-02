#!/usr/bin/env python3
"""Kullanıcıya gidecek taslakta iç terim kalmış mı? (kurucu kararı 2026-11-26; kurallar: core/rules/user-language.md)

  python3 message_check.py taslak.txt        (ya da stdin: ... | python3 message_check.py -)
Çıkış 0 temiz · 1 iç terim bulundu (satır numarası ve terimle) · 2 kullanım hatası.
`DURUM:` ile başlayan satır (durum satırı) rol kod adı içerebilir; kontrol edilmez.
"""
import re
import sys

KURALLAR = (
    (r"\b(SAT|SAT-ADAYI|SAT-KOŞULLU|İZLE|ELE|YEDEK)\b", "etiket (açıklama yaz: neden öne çıktı / neden elendi)"),
    (r"\b(KALDI|GEÇTİ)\b", "kapı sonucu (ne olduğunu ve neden olduğunu cümleyle yaz)"),
    (r"\b(olculemedi|ölçülemedi|dogrulanamadi|doğrulanamadı|dogrulanamadi-giris)\b", "iç durum (\"ölçemedim, çünkü …\" yaz)"),
    (r"\b(kapı|kapısı|kırma testi|KONTRAT|çıkış [0-3])\b", "iç kontrol terimi"),
    (r"\b(is/\d{2}-[\w-]+|is/firsat|\.ekip/|core/|skills/)\S*", "iç dosya yolu (yalnız kullanıcının açacağı dosyanın yolu yazılır)"),
    (r"\b(scout|skeptic|decoder|jury|fixer|mixer|atlas|muse|panel|probe|sentinel|forge|director|architect|shopper|maker|auditor)\b", "rol kod adı (yalnız DURUM satırında)"),
    (r"\b(kör jüri|jüri medyanı|ÖZ-DENETİM|KİM DENETLEDİ)\b", "iç süreç terimi"),
)


def tara(metin):
    bulgular = []
    for n, satir in enumerate(metin.splitlines(), 1):
        if satir.lstrip().upper().startswith("DURUM:"):
            continue
        for desen, aciklama in KURALLAR:
            m = re.search(desen, satir, re.I if desen.startswith(r"\b(scout") else 0)
            if m:
                bulgular.append((n, m.group(0), aciklama))
    return bulgular


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    try:
        metin = sys.stdin.read() if sys.argv[1] == "-" else open(sys.argv[1], encoding="utf-8").read()
    except OSError as e:
        print("HATA: %s" % e)
        return 2
    b = tara(metin)
    for n, terim, ac in b:
        print("satır %d: '%s' → %s" % (n, terim, ac))
    print("mesaj kontrolü: %s" % ("temiz" if not b else "%d iç terim kaldı" % len(b)))
    return 1 if b else 0


if __name__ == "__main__":
    sys.exit(main())
