// spy · meta_aktar.js
// Converts the accumulation in localStorage into plain text readable via get_page_text (run in a 2nd tab on the same origin).
// REPLACES the page body with a <pre> - run it in a separate tab, not the collection tab.
// Settings - one line on top in the same call:
//   window.__REKLAMAVI_PARCA = 1;          // which part (1..N); each part <= 40,000 characters
//   window.__REKLAMAVI_KAYNAK = 'magaza';  // for the magaza_oku.js accumulation (default: reklam)
//   window.__REKLAMAVI_INDIR = true;       // save as a single file to Downloads (the cleanest path if permitted)
// The output format is checked by meta_kayit.py / magaza_gecis.py: the script rejects it if the card count or a part is missing.
(() => {
  const PARCA_BOYU = 40000;
  const kaynak = window.__REKLAMAVI_KAYNAK === 'magaza' ? 'magaza' : 'reklam';
  const anahtar = kaynak === 'magaza' ? '__reklamavi_magaza' : '__reklamavi';
  let k;
  try { k = JSON.parse(localStorage.getItem(anahtar) || 'null'); } catch (e) { return 'HATA: birikim bozuk JSON'; }
  if (!k) return `HATA: bu origin'de ${anahtar} yok (toplama başka alan adında mı yapıldı?)`;
  const temiz = s => String(s == null ? '' : s).replace(/[\t\r\n]+/g, ' ').trim();
  let baslikTaban, satirlar;
  if (kaynak === 'reklam') {
    const m = k.meta;
    satirlar = k.sira.map(kod => k.kartlar[kod].map(temiz).join('\t'));
    baslikTaban = ['#REKLAMAVI v1', 'ulke=' + m.ulke, 'sorgu=' + temiz(m.sorgu), 'nis=' + temiz(m.nis), 'aile=' + m.aile,
      'siralama=' + m.siralama, 'baslangic=' + m.baslangic, 'kart=' + satirlar.length];
  } else {
    satirlar = k.sira.map(alan => k.sonuc[alan].map(temiz).join('\t'));
    baslikTaban = ['#REKLAMAVI-MAGAZA v1', 'okuma=' + k.okuma, 'adet=' + satirlar.length];
  }
  const parcalar = [[]];
  let boy = 0;
  for (const s of satirlar) {
    if (boy + s.length + 1 > PARCA_BOYU && parcalar[parcalar.length - 1].length) { parcalar.push([]); boy = 0; }
    parcalar[parcalar.length - 1].push(s);
    boy += s.length + 1;
  }
  const n = parcalar.length;
  const metin = i => [baslikTaban.concat('parca=' + i + '/' + n).join('\t')].concat(parcalar[i - 1]).join('\n');
  if (window.__REKLAMAVI_INDIR) {
    const tum = parcalar.map((_, i) => metin(i + 1)).join('\n');
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([tum], { type: 'text/plain;charset=utf-8' }));
    a.download = `reklamavi-${kaynak}-${Date.now()}.txt`;
    document.body.appendChild(a); a.click(); a.remove();
    return `indirildi: ${a.download} · ${satirlar.length} satır, ${n} parça (tek dosyada)`;
  }
  const i = Math.min(Math.max(parseInt(window.__REKLAMAVI_PARCA || 1, 10), 1), n);
  const pre = document.createElement('pre');
  pre.id = 'reklamavi';
  pre.textContent = metin(i);
  document.body.replaceChildren(pre);
  return `parça ${i}/${n} gösteriliyor (${satirlar.length} satır toplam) — şimdi get_page_text`;
})();
