"""mesaj_kontrol kırma testi: kötü taslak yakalanmalı, iyi taslak geçmeli (kapı önce kırılır)."""
import os, subprocess, sys, tempfile
import pathlib
BURA = str(pathlib.Path(__file__).resolve().parents[4] / "plugins" / "viral-urun-ekibi" / "core" / "tools")
KON = os.path.join(BURA, "message_check.py")
SONUC = []

def kos(metin):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(metin)
    p = subprocess.run([sys.executable, KON, f.name], capture_output=True, text=True)
    os.remove(f.name)
    return p.returncode, p.stdout

def bekle(ad, metin, cikis, parca=None):
    rc, o = kos(metin)
    ok = rc == cikis and (parca is None or parca in o)
    SONUC.append((ad, ok))
    print(("GEÇTİ " if ok else "KALDI ") + ad + ("" if ok else " | %s %s" % (rc, o)))

bekle("iyi taslak geçer", "5 aday arasından 2 ürün öne çıktı.\nNeden güçlü: kışın kedi ve küçük köpeği sıcak tutar.\nDURUM: Hunter (scout çalıştı) 3/5\n", 0)
bekle("SAT etiketi yakalanır", "SAT 2/5 bulundu\n", 1, "etiket")
bekle("KALDI yakalanır", "Video KALDI, jüri puanı düşük\n", 1, "kapı sonucu")
bekle("olculemedi yakalanır", "Marj olculemedi\n", 1, "iç durum")
bekle("iç yol yakalanır", "Dosya: is/01-kupa/magaza/STIL-KARTI.md\n", 1, "iç dosya yolu")
bekle("rol kod adı cümlede yakalanır", "skeptic ürünü çürütemedi\n", 1, "rol kod adı")
bekle("DURUM satırındaki kod adı serbest", "DURUM: scout 2/5\n", 0)
bekle("çıkış kodu yakalanır", "betik çıkış 1 verdi\n", 1, "iç kontrol terimi")
kalan = sum(1 for _, ok in SONUC if not ok)
print("TOPLAM: %d test, %d kaldı" % (len(SONUC), kalan))
sys.exit(1 if kalan else 0)
