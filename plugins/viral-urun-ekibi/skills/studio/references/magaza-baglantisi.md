# Mağaza bağlantısı (Aşama 0–5; SKILL.md'den taşındı, içerik aynı)

**Mağaza kurulduysa** (`is/NN/magaza/magaza-paketi.json` var, Aşama 0): önce `python3 "${CLAUDE_PLUGIN_ROOT}/core/tools/bridge.py" magaza-oku
is/NN/magaza/magaza-paketi.json --cikti-dizin is/NN/kurgu` → `is/NN/magaza/marka-kilidi.md` + `video-ayar.json` + `onayli-iddialar.txt`
(çıkış 0 değilse dosya kullanılmaz; ayrıntı `asamalar.md` Aşama 0). Ürün referansı mağazanın yazısız G0 karesidir (`kilit.txt` ondan ve
mağazanın ürün kilidinden yazılır, ikinci bir kilit tanımı yapılmaz); senaryoda söylenen her sayı ve sonuç cümlesi
`onayli-iddialar.txt`'de olmalı (brief'e ekle); kapak ve son karede mağazanın renkleri ve başlık ailesi kullanılır.
