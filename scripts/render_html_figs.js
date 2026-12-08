// HTML の図を1枚ずつ PNG にする。使い方: node render.js <figs.html> <出力フォルダ>
// <section id="..."> ごとに <id>.png を書き出す（幅は section の幅、倍率2）。
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [src, out] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 2 });
  await page.goto('file://' + path.resolve(src));
  await page.evaluate(() => document.fonts.ready);
  const ids = await page.$$eval('body > section[id]', els => els.map(e => e.id));
  for (const id of ids) {
    const el = await page.$('#' + id);
    // はみ出しの検査：section の中で、枠からはみ出した要素
    const over = await el.evaluate(sec => {
      const r = sec.getBoundingClientRect(); const bad = [];
      sec.querySelectorAll('*').forEach(c => { const b = c.getBoundingClientRect();
        if (b.width && (b.right > r.right + 1 || b.bottom > r.bottom + 1 || b.left < r.left - 1)) bad.push(c.tagName + '.' + c.className.baseVal ?? c.className); });
      return bad.slice(0, 5);
    });
    await el.screenshot({ path: path.join(out, id + '.png') });
    console.log(id, over.length ? 'はみ出し: ' + over.join(', ') : 'ok');
  }
  await browser.close();
})();
