#!/usr/bin/env node
/**
 * Queues the posts from an Instagram data export (or any file of URLs) for pinning.
 *
 *   node tools/import_instagram_export.mjs <export.zip | export-folder | urls.txt> [--hint "Lake Como"] [--dry-run]
 *
 * Get the export: Instagram → Settings → Accounts Center → Your information and permissions →
 * Download your information → Some of your information → "Saved" (and "Likes" if you want them) → JSON.
 * The backend URL and secret are read from secrets.env (PINS_URL, SHARED_SECRET), or from the
 * environment. The queue is pinned by the Apps Script trigger a few at a time (about 10 per 5 minutes);
 * the map and the Sheet's Queue tab show progress.
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const dry = args.includes('--dry-run');
const hintIx = args.indexOf('--hint');
const hint = hintIx >= 0 ? args[hintIx + 1] : '';
const target = args.filter((a, i) => !a.startsWith('--') && (hintIx < 0 || i !== hintIx + 1))[0];
if (!target) { console.error('usage: import_instagram_export.mjs <export.zip|folder|urls.txt> [--hint TEXT] [--dry-run]'); process.exit(2); }

// secrets.env is optional when PINS_URL / SHARED_SECRET are in the environment
const envFile = path.join(here, '..', 'secrets.env');
if (fs.existsSync(envFile)) {
  for (const line of fs.readFileSync(envFile, 'utf8').split('\n')) {
    const m = line.match(/^([A-Z_]+)=(.*)$/);
    if (m && !process.env[m[1]]) process.env[m[1]] = m[2].trim();
  }
}

const URL_RE = /https?:\/\/(?:www\.)?instagram\.com\/(?:[A-Za-z0-9_.]+\/)?(?:p|reel|reels|tv)\/[A-Za-z0-9_-]+\/?/g;

function collectFiles(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) collectFiles(p, out);
    else if (/\.(json|html?|txt)$/i.test(e.name)) out.push(p);
  }
  return out;
}

let root = target;
let tmp = null;
if (/\.zip$/i.test(target)) {
  tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'ig-export-'));
  execFileSync('unzip', ['-o', '-q', target, '-d', tmp]);
  root = tmp;
}
const files = fs.statSync(root).isDirectory() ? collectFiles(root) : [root];
// Prefer the "saved" part of an export; fall back to everything (a plain URL list, a liked_posts.json, …)
const savedFiles = files.filter((f) => /[\\/]saved[\\/]|saved_posts|saved_collections/i.test(f));
const scan = savedFiles.length ? savedFiles : files;
const seen = new Map(); // canonical url -> first file
for (const f of scan) {
  const text = fs.readFileSync(f, 'utf8');
  for (const m of text.match(URL_RE) || []) {
    const code = m.match(/\/(p|reel|reels|tv)\/([A-Za-z0-9_-]+)/);
    const canon = `https://www.instagram.com/${code[1] === 'reels' ? 'reel' : code[1]}/${code[2]}/`;
    if (!seen.has(canon)) seen.set(canon, path.relative(root, f));
  }
}
if (tmp) fs.rmSync(tmp, { recursive: true, force: true });

const urls = [...seen.keys()];
console.log(`${urls.length} unique posts found in ${scan.length} file(s)${savedFiles.length ? ' under "saved"' : ''}`);
if (!urls.length) process.exit(1);
if (dry) { urls.slice(0, 20).forEach((u) => console.log('  ' + u)); if (urls.length > 20) console.log('  …'); process.exit(0); }

const { PINS_URL, SHARED_SECRET } = process.env;
if (!PINS_URL || !SHARED_SECRET) { console.error('PINS_URL and SHARED_SECRET are needed (secrets.env or environment)'); process.exit(2); }

let queued = 0, skipped = 0;
for (let i = 0; i < urls.length; i += 100) {
  const batch = urls.slice(i, i + 100);
  const res = await fetch(PINS_URL, { method: 'POST', redirect: 'follow', headers: { 'content-type': 'text/plain' },
    body: JSON.stringify({ action: 'enqueue', urls: batch, hint, secret: SHARED_SECRET }) });
  const j = await res.json();
  if (j.status !== 'OK') { console.error('backend said:', j); process.exit(1); }
  queued += j.queued; skipped += j.skipped;
  console.log(`batch ${i / 100 + 1}: ${j.message}`);
}
console.log(`\nQueued ${queued} posts (${skipped} already pinned or queued).`);
console.log('They are pinned by the backend about ten per five minutes; watch the Queue tab of the Sheet.');
console.log('Rows that end up "needs_place": type where it is in place_hint and they are retried.');
