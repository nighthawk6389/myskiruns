// The home page's pictures and run lines (src/components/HomePage/), cut from the maps the app shows:
//   public/home/hero-wide.webp, hero-phone.webp   Jackson Hole's map, for wide and narrow screens
//   public/home/<id>.webp                         a piece of each well-known mountain's map
//   src/components/HomePage/home.json             where each picture sits on its map, the day's runs drawn on the hero
//                                                 (their own overlays), each mountain's number of runs, and the SHA-256
//                                                 of each source map
// Rerun after changing one of these maps, its trails, or the choices below (tests/home.test.ts says when):
//
//   node tools/make_home_assets.cjs [--sheet work/home_sheet.jpg]
const sharp = require('sharp');
const fs = require('node:fs');
const path = require('node:path');
const { createHash } = require('node:crypto');

const root = path.resolve(__dirname, '..');
const at = (...p) => path.join(root, ...p);
const sheet = process.argv.indexOf('--sheet') > 0 ? process.argv[process.argv.indexOf('--sheet') + 1] : null;

// boxes are percent of the map: [left, top, width, height]
const HERO = {
  id: 'jackson-hole', map: 'jackson-hole',
  wide: { box: [0, 0, 100, 80], width: 2000, quality: 66 },
  phone: { box: [1, 0, 50, 80], width: 1000, quality: 62 },
  // a day there: three ways down, each of runs that follow on from one another. tag: the run's name as the map prints it,
  // and the point beside its line where it ends ('left' of the line) or starts ('right' of it)
  day: [
    [{ id: 'rendezvous-trail', tag: ['Rendezvous Trail', 12, 32, 'right'] }, { id: 'lower-sublette-ridge', tag: ['Lower Sublette Ridge', 22.2, 60, 'left'] }],
    [{ id: 'gros-ventre-upper', tag: ['Gros Ventre', 43, 40, 'left'] }, { id: 'gros-ventre-lower' }],
    [{ id: 'werner-upper' }, { id: 'werner-middle', tag: ['Werner', 74, 59, 'right'] }, { id: 'werner' }],
  ],
};
const MOUNTAINS = [
  { id: 'vail', map: 'vail-front-side', box: [9, 11, 52, 56] },
  { id: 'park-city', map: 'park-city', box: [2, 2, 50, 68] },
  { id: 'whistler-blackcomb', map: 'whistler-blackcomb-main', box: [44, 2, 40, 64] },
  { id: 'breckenridge', map: 'breckenridge', box: [13, 8, 54, 62] },
  { id: 'mammoth', map: 'mammoth-main', box: [23, 11, 60, 66] },
  { id: 'killington', map: 'killington', box: [14, 4, 66, 74] },
  { id: 'palisades-tahoe', map: 'palisades-tahoe-palisades', box: [28, 0, 56, 84] },
  { id: 'stowe', map: 'stowe', box: [20, 10, 62, 62] },
];
const TILE = { width: 620, height: 465, quality: 60 };

const mapFile = (m) => at('public/maps', `${m}.jpg`);
const sha = (f) => createHash('sha256').update(fs.readFileSync(f)).digest('hex');
/** A resort's trails [{ id, name }], from its trails.ts. */
const trailsOf = (id) =>
  [...fs.readFileSync(at('src/data/resorts', id, 'trails.ts'), 'utf8').split('export const trails')[1].matchAll(/\{ id: '([^']+)', name: (?:'((?:[^'\\]|\\.)*)'|"([^"]*)")/g)]
    .map((m) => ({ id: m[1], name: (m[2] ?? m[3]).replace(/\\'/g, "'") }));

/** A line as a smooth SVG path: drawn this bold, the app's own shows every small step of the print it was traced on.
 * It stays within 0.2% of the map's width of it. */
function smooth(line) {
  const far = (p, a, b) => {
    const [dx, dy] = [b[0] - a[0], b[1] - a[1]];
    const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1)));
    return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy);
  };
  const thin = (ps) => {
    if (ps.length < 3) return ps;
    const d = ps.slice(1, -1).map((p) => far(p, ps[0], ps.at(-1)));
    const i = d.indexOf(Math.max(...d)) + 1;
    return d[i - 1] < 0.2 ? [ps[0], ps.at(-1)] : [...thin(ps.slice(0, i + 1)).slice(0, -1), ...thin(ps.slice(i))];
  };
  const p = thin(line);
  const n = (v) => +v.toFixed(2);
  const at = (i) => p[Math.max(0, Math.min(p.length - 1, i))];
  // through every point that is left (Catmull-Rom, as cubic curves)
  return `M${n(p[0][0])} ${n(p[0][1])}` + p.slice(1).map((b, i) => {
    const [o, a, c] = [at(i - 1), p[i], at(i + 2)];
    return `C${[a[0] + (b[0] - o[0]) / 6, a[1] + (b[1] - o[1]) / 6, b[0] - (c[0] - a[0]) / 6, b[1] - (c[1] - a[1]) / 6, b[0], b[1]].map(n).join(' ')}`;
  }).join('');
}

/** The largest `aspect` rectangle in the middle of a box, in pixels. */
function crop([l, t, w, h], W, H, aspect) {
  let [x, y, cw, ch] = [(l / 100) * W, (t / 100) * H, (w / 100) * W, (h / 100) * H];
  if (aspect) {
    if (cw / ch > aspect) { x += (cw - ch * aspect) / 2; cw = ch * aspect; } else { y += (ch - cw / aspect) / 2; ch = cw / aspect; }
  }
  return { left: Math.round(x), top: Math.round(y), width: Math.round(cw), height: Math.round(ch) };
}

(async () => {
  const out = at('public/home');
  fs.mkdirSync(out, { recursive: true });
  const kb = (f) => `${path.relative(root, f)}: ${Math.round(fs.statSync(f).size / 1024)} KB`;

  const heroMap = mapFile(HERO.map);
  const { width: W, height: H } = await sharp(heroMap).metadata();
  for (const k of ['wide', 'phone']) {
    const f = path.join(out, `hero-${k}.webp`);
    await sharp(heroMap).extract(crop(HERO[k].box, W, H)).resize(HERO[k].width).webp({ quality: HERO[k].quality, effort: 6 }).toFile(f);
    console.log(kb(f));
  }
  const paths = JSON.parse(fs.readFileSync(at('src/data/resorts', HERO.id, 'trailPaths.json'), 'utf8')).trails;
  const names = Object.fromEntries(trailsOf(HERO.id).map((t) => [t.id, t.name]));
  const day = HERO.day.map((runs) => runs.map(({ id, tag }) => {
    if (!names[id] || !paths[id]?.segments.length) throw new Error(`${HERO.id} has no line for ${id}`);
    return { id, name: names[id], ...(tag && { tag }), lines: paths[id].segments.map((s) => smooth(s.map(([x, y]) => [x, (y * H) / W]))) };
  }));

  const mountains = [];
  for (const m of MOUNTAINS) {
    const f = path.join(out, `${m.id}.webp`);
    const s = await sharp(mapFile(m.map)).metadata();
    await sharp(mapFile(m.map)).extract(crop(m.box, s.width, s.height, TILE.width / TILE.height)).resize(TILE.width, TILE.height)
      .webp({ quality: TILE.quality, effort: 6 }).toFile(f);
    console.log(kb(f));
    mountains.push({ id: m.id, runs: trailsOf(m.id).length, map: m.map, sha256: sha(mapFile(m.map)) });
  }
  const hero = {
    id: HERO.id, map: HERO.map, sha256: sha(heroMap), runs: Object.keys(names).length,
    // the height of the map for a width of 100: the lines' own units (tags are percent of each side)
    height: +((H / W) * 100).toFixed(3), wide: HERO.wide.box, phone: HERO.phone.box, day,
  };
  fs.writeFileSync(at('src/components/HomePage/home.json'), `${JSON.stringify({ _generated: 'by tools/make_home_assets.cjs: do not edit', hero, mountains }, null, 1)}\n`);
  if (sheet) {
    const tiles = await Promise.all(MOUNTAINS.map(async (m, i) => ({ input: await sharp(path.join(out, `${m.id}.webp`)).toBuffer(), left: (i % 4) * (TILE.width + 10), top: Math.floor(i / 4) * (TILE.height + 10) })));
    await sharp({ create: { width: 4 * (TILE.width + 10), height: 2 * (TILE.height + 10), channels: 3, background: '#fff' } }).composite(tiles).jpeg({ quality: 80 }).toFile(sheet);
  }
})();
