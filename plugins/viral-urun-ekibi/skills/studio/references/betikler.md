# Betikler (studio; SKILL.md'den taşındı, içerik aynı) — `${CLAUDE_SKILL_DIR}/scripts/`

## Senaryo, prompt ve kare (aşama 3–6)
- `senaryo_kontrol.py is/NN/senaryolar.json` — sebep→sonuç, tekrar, benzerlik (difflib > 0,8), dağılım, TR kanca kuralları,
  giriş/ortam/özne çeşitliliği; tablo yazar.
- `prompt_uret.py is/NN/senaryolar.json is/NN/kilit.txt --video 1 2 3` — görsel + Flow promptları; kilit sayımı ve
  AUDIO ⊆ ACTION kapısı. Tek promptu panoya: `--kopyala 1 2 flow`.
- `kare_hazirla.py <indirilen.png> is/NN/kareler/V01_S1.png --referans <orijinal>` — 9:16 kırp, 1080×1920, md5 kontrolü.
  `--yan-yana orijinal uretilen pano.jpg --bolge x0,y0,x1,y1` — aynı ürün mü panosu.
- `ekran_tasi.py k2.png k3.png CX CY R k3_hizali.png` — "sonra" karesinin ekran bölgesini "önce" karesine taşır (kadraj sabit).
- `chatgpt_indir.js`, `flow_yukle.js` — Claude in Chrome `javascript_tool` için (kullanım: `references/flow-ve-chatgpt.md`).

## Klip kontrolü, kurgu, ses ve teslim (aşama 7–9; adım adım akış: `kurgu-akisi.md`)
- `klip_qc.py is/NN/klipler/V01_S*.mp4 --pano` — klip kalite kapısı (sıçrama, 720p altı); `_qc.jpg` panosu saniyede 4 kare. Çıkış 1 = kurguya geçme.
- `kurgu.py is/NN/kurgu/VNN.json --proje .` — tek video kurgusu (N plan → 1080×1920, 30 fps, H.264 + AAC); kapıları kendisi uygular.
- `hizli_kurgu.py ayar.json [--katı]` — viral (hızlı) kurgu: kısa planlar, geçiş, plan başına yazı; `--katı` okunma UYARI'sını hataya çevirir. Kutulu stil ön-üretim kartı ister.
- `kurgu_kontrol.py ayar.json --video V.mp4` / `--goruntu V.mp4 --kesimler ...` — ön-kontrol ve görüntü kapısı (kesim dışı sıçrama, son 2 sn gürültü).
- `yazi_tasma.py is/NN/kurgu/VNN.json` — ekran yazısı taşma ölçümü (1 = taşan yazı, 3 = ölçülemedi).
- `ekran_bindir.py` — istisna aracı: karede üretilemeyen hareketli ekran içeriğini bindirir (`references/ekran-bindirme.md`).
- `ses_tasarla.py`, `ses_olc.py`, `ses_plan.py` — ses tasarımı (efekt, müzik, riser), ölçüm (LUFS, true peak, drop, delik) ve TASLAK efekt planı (`references/ses-tasarimi.md`).
- `juri.py` — kör video jürisi: pano, 3 kopyanın birleşimi, gerçek performansa karşı kalibrasyon (`captain` hüküm hattı).
- `kanca_varyasyon.py` — aynı çekimden ≥10 kanca sürümü + ölçüm kaydı (tarif 10).
- `malzeme_kaynak.py` — malzeme ve lisans kaydı (`KAYNAK.tsv`); `ffaraclar.py` — ortak ffmpeg/font/yazı katmanı yardımcıları.
- `hikaye/` — organik 25 sn hikâye hattı (`hikaye/uret.py ayar.json`; tarif 02; ayrıntı `scripts/hikaye/README.md`). Şablon paketi: `hf-templates/README.md`.
