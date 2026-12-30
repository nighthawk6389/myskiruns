/* A map image from a painting and the vector layers an interactive map lays over it (Sugar Bowl: its page draws a
 * 1190 px painting under two SVGs; the resort's PDF has the same painting twice as sharp).
 *
 *   PLAYWRIGHT_PATH=$(npm root -g)/playwright node tools/trailmap/compose_layers.cjs --base painting.png \
 *     --layers labels.svg,runs.svg --units 1190,835 --view 0,95,1190,815 --scale 3 --out map.png
 *
 * --units: the page's size in its own units (each file is stretched over all of it); --view: the part to keep;
 * --scale: image px per unit. Scripts are off and every request but the files' own data is refused: a downloaded
 * SVG draws, and does nothing else. */
const fs = require('fs');
const path = require('path');
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');

const arg = (k) => process.argv[process.argv.indexOf(`--${k}`) + 1];
const TYPES = { '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml' };
const uri = (f) => `data:${TYPES[path.extname(f)]};base64,${fs.readFileSync(f).toString('base64')}`;

(async () => {
  const [w, h] = arg('units').split(',').map(Number);
  const [x0, y0, x1, y1] = arg('view').split(',').map(Number);
  const scale = Number(arg('scale'));
  const files = [arg('base'), ...arg('layers').split(',')];
  const browser = await chromium.launch();
  const page = await browser.newPage({
    viewport: { width: Math.ceil(x1 - x0), height: Math.ceil(y1 - y0) }, deviceScaleFactor: scale, javaScriptEnabled: false,
  });
  await page.route('**/*', (r) => (r.request().url().startsWith('data:') ? r.continue() : r.abort()));
  await page.setContent(`<style>body{margin:0;overflow:hidden}img{position:absolute;left:${-x0}px;top:${-y0}px;width:${w}px;`
    + `height:${h}px}</style>${files.map((f) => `<img src="${uri(f)}">`).join('')}`, { waitUntil: 'load' });
  await page.screenshot({ path: arg('out') });
  await browser.close();
  console.log(`  wrote ${path.basename(arg('out'))}: ${Math.ceil(x1 - x0) * scale}x${Math.ceil(y1 - y0) * scale}`);
})();
