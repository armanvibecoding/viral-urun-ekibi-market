// Downloads the LAST generated image in a ChatGPT chat (Claude in Chrome: paste into javascript_tool).
// Replace __AD__ with the file name (e.g. V01_S1.png). Do not run it before image generation FINISHES: the previous frame would download.
// Return value: [image count, bytes]. The file lands in the browser's Downloads folder;
// then: python3 kare_hazirla.py <downloaded> is/NN-urun/kareler/V01_S1.png --referans <original product photo>
const AD = '__AD__';
const imgs = [...document.querySelectorAll('main img')].filter(i =>
  /^(Oluşturulan görsel|Generated image)/i.test(i.alt || '') && i.naturalWidth >= 900);
if (!imgs.length) throw new Error('Üretilmiş görsel bulunamadı (alt metni farklı olabilir)');
const b = await (await fetch(imgs[imgs.length - 1].src)).blob();
const a = document.createElement('a');
a.href = URL.createObjectURL(b); a.download = AD; document.body.appendChild(a); a.click();
[imgs.length, b.size];
