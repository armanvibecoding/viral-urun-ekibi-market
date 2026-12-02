#!/usr/bin/env python3
"""File/schema test of the agent/mode fixtures (runs no agent, spends no credits).

Layout: roles/<agent>/<mode>.json (3 agents, one file per mode: one fixed input + one "missing input" case).
Checks: every agent file (agents/*.md) has a fixture folder; fixture modes equal the mode table in the agent definition;
every mode has one fixed input and one "missing input" case; the first line of the brief is `mod: <name>`; the missing-input case
expects `dur` (stop); the shared contract says to stop on missing input.
Exit: 0 all fine, 1 error.
"""
import json, re, sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[3] / "plugins" / "zenit"          # plugin root
ROLLER = Path(__file__).resolve().parent
hatalar = []

def hata(m):
    hatalar.append(m)

ajanlar = sorted(p.stem for p in (KOK / "agents").glob("*.md"))
klasorler = sorted(p.name for p in ROLLER.iterdir() if p.is_dir() and not p.name.startswith("__"))
if ajanlar != klasorler:
    hata(f"ajan/klasör farkı: yalnız ajanda {sorted(set(ajanlar)-set(klasorler))} · yalnız klasörde {sorted(set(klasorler)-set(ajanlar))}")

def ajan_modlari(ajan):
    govde = (KOK / "agents" / f"{ajan}.md").read_text(encoding="utf-8")
    return set(re.findall(r"^\| ([a-z]+(?:-[a-z]+)*) \| `[^`]*core/modes/" + re.escape(ajan) + r"/", govde, flags=re.M))

sabit_say = eksik_say = mod_say = 0
for ajan in klasorler:
    dosyalar = sorted((ROLLER / ajan).glob("*.json"))
    bulunan = {f.stem for f in dosyalar}
    beklenen = ajan_modlari(ajan) if ajan in ajanlar else set()
    if not beklenen:
        hata(f"{ajan}: ajan tanımında mod tablosu yok")
    if bulunan != beklenen:
        hata(f"{ajan}: fikstür modları {sorted(bulunan)} ≠ ajan tanımı {sorted(beklenen)}")
    for f in dosyalar:
        ad = f"{ajan}/{f.stem}"
        ham = f.read_text(encoding="utf-8")
        if re.search("/" + "Users/|/" + "home/", ham):
            hata(f"{ad}: mutlak ev yolu")
        try:
            d = json.loads(ham)
        except Exception as e:
            hata(f"{ad}: JSON bozuk ({e})"); continue
        if d.get("ajan") != ajan or d.get("mod") != f.stem:
            hata(f"{ad}: ajan/mod alanı dosya yoluyla uyuşmuyor")
        if not {"vaka", "urun", "pazar"} <= set(d.get("sabit_urun", {})):
            hata(f"{ad}: sabit_urun eksik")
        s = d.get("sabit_girdi") or {}
        b = s.get("beklenen", {})
        if not s.get("brief") or not b.get("cikti_dosyasi") or not b.get("zorunlu_bolumler"):
            hata(f"{ad}: sabit girdi brief/çıktı/zorunlu bölüm eksik")
        e = d.get("eksik_girdi") or {}
        if e.get("beklenen") != "dur" or "dur" not in (e.get("ilk_satir_icerir") or []):
            hata(f"{ad}: eksik girdi vakası `dur` beklemiyor")
        if not e.get("yasak"):
            hata(f"{ad}: yasak (uydurma) listesi boş")
        for ad2, v in (("sabit girdi", s), ("eksik girdi", e)):
            if v.get("mod") != f.stem:
                hata(f"{ad}: {ad2} modu {v.get('mod')} ≠ {f.stem}")
            if not str(v.get("brief", "")).startswith(f"mod: {f.stem}"):
                hata(f"{ad}: {ad2} brief'i `mod: {f.stem}` ile başlamıyor")
        sabit_say += 1 if s else 0
        eksik_say += 1 if e else 0
        mod_say += 1

sozlesme = (KOK / "core" / "rules" / "role-contract.md").read_text(encoding="utf-8")
if "Girdi eksikse dur" not in sozlesme:
    hata("core/rules/role-contract.md: 'Girdi eksikse dur' kuralı yok")

if hatalar:
    print("KALDI")
    for h in hatalar:
        print(" -", h)
    sys.exit(1)
print(f"GEÇTİ: {len(klasorler)} ajan · {mod_say} mod · {sabit_say} sabit girdi · {eksik_say} eksik girdi vakası")
