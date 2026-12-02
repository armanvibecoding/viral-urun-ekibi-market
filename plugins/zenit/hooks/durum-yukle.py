#!/usr/bin/env python3
"""Loads the working constitution and project memory into context at session start / after compaction.

Works the same on Windows, macOS and Linux (no shell script). The output is a single JSON object:
{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "<text>"}}
Without memory only the constitution and plugin lines are printed.
"""
import glob
import json
import os
import re
import sys

KOK = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJE = os.environ.get("CLAUDE_PROJECT_DIR") or "."
HAFIZA = os.path.join(PROJE, ".ekip")


def oku(yol):
    try:
        with open(yol, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def surum():
    metin = oku(os.path.join(KOK, ".claude-plugin", "plugin.json"))
    if metin:
        try:
            v = json.loads(metin).get("version")
            if v:
                return str(v)
        except ValueError:
            m = re.search(r'"version"\s*:\s*"([^"]*)"', metin)
            if m:
                return m.group(1)
    return "bilinmiyor"


def uret():
    s = []
    anayasa = oku(os.path.join(KOK, "core", "rules", "constitution.md"))
    if anayasa:
        s.append(anayasa.rstrip())
    else:
        s.append("UYARI: çalışma anayasası okunamadı (core/rules/constitution.md); eklenti kurulumu eksik olabilir.")
    karakter = oku(os.path.join(KOK, "core", "rules", "character.md"))
    if karakter:
        s.append(karakter.rstrip())
    bilgi = "/".join([KOK.replace("\\", "/"), "core", "knowledge"])
    s.append("Zenit eklentisi yüklü. Bilgi bankası dizini: %s/README.md · viral DNA: %s/viral-dna.md · marka skoru: %s/brand-score.md" % (bilgi, bilgi, bilgi))
    s.append("Ürün/viral/video sorularında önce bu dosyalara bak; diski tarama. İş başlatmak için captain becerisini çağır.")
    s.append("Eklenti sürümü: %s (ilk mesajda bir kez söyle; güncel sürüm: /plugin listesi ya da README \"Güncel sürüm\". ChatGPT zip'i otomatik güncellenmez, elle yenilenir.)" % surum())
    durum = oku(os.path.join(HAFIZA, "DURUM.md"))
    if durum is None:
        return "\n".join(s)
    s.append("=== EKİP HAFIZASI (.ekip/) — bağlam sıfırlandıysa buradan devam et ===")
    s.append(durum.rstrip("\n"))
    kararlar = oku(os.path.join(HAFIZA, "KARARLAR.md"))
    if kararlar is not None:
        s.append("")
        s.append("--- Son kullanıcı kararları (KARARLAR.md, son 25) ---")
        s.extend(kararlar.splitlines()[-25:])
    dersler = oku(os.path.join(HAFIZA, "DERSLER.md"))
    if dersler is not None:
        s.append("")
        s.append("--- Dersler: başlıklar (tamamı .ekip/DERSLER.md) ---")
        s.extend([x for x in dersler.splitlines() if x.startswith("- ")][-15:])
    geri = oku(os.path.join(HAFIZA, "GERI-BILDIRIM.md"))
    if geri is not None:
        acik = [x for x in geri.splitlines() if re.search(r"\|\s*(açık|AÇIK|acik|ACIK)\s*\|", x, re.I)]
        if acik:
            s.append("")
            s.append("--- GERİ BİLDİRİM: %d AÇIK satır (.ekip/GERI-BILDIRIM.md) — teslimden önce eklentiye işle (captain §5b) ---" % len(acik))
            s.extend(acik)
    for k in sorted(glob.glob(os.path.join(PROJE, "is", "*", "magaza", "devam-karti.md"))):
        s.append("--- Mağaza DEVAM KARTI var: %s (mağaza işine dönmeden önce oku; onaylı değerler değişmez) ---" % k)
    s.append("=== Hafıza sonu. İşe devam etmeden önce DURUM.md'deki 'Sıradaki adım'ı oku. ===")
    return "\n".join(s)


def main():
    cikti = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": uret()}}
    veri = json.dumps(cikti, ensure_ascii=False)
    sys.stdout.buffer.write(veri.encode("utf-8"))
    sys.stdout.buffer.write(b"\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
