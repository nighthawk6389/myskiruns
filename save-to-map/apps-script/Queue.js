/**
 * The Queue tab: posts to pin later, worked through by a time-driven trigger.
 * Rows come from the import script (tools/import_instagram_export.mjs) or from
 * pasting URLs into the tab by hand. Columns:
 *   url | place_hint | note_hint | status | message | attempts | added | done
 * status: pending -> saved | duplicate | needs_place | error
 * A needs_place row is retried when you type a place_hint (set status back to
 * pending, or leave it: rows with a hint are picked up automatically).
 */
var QUEUE_COLUMNS = ['url', 'place_hint', 'note_hint', 'status', 'message', 'attempts', 'added', 'done'];
var QUEUE_BATCH_SECONDS = 270;   // stay well inside the 6-minute execution limit
var QUEUE_MAX_ATTEMPTS = 3;

/** POST {action:"enqueue", urls:[...]}: appends new, non-duplicate URLs. */
function enqueueUrls(urls, hint) {
  var sh = sheet_(QUEUE_SHEET, QUEUE_COLUMNS);
  var known = {};
  var key = function (u) { return instagramCode(u) || String(u || '').trim(); };
  readPins().forEach(function (p) { if (p.instagram_url) known[key(p.instagram_url)] = 1; });
  queueRows_(sh).forEach(function (r) { known[key(r.url)] = 1; });
  var rows = [];
  var skipped = 0;
  (urls || []).forEach(function (u) {
    var c = canonicalInstagramUrl(u) || String(u || '').trim();
    if (!c || known[key(c)]) { skipped++; return; }
    known[key(c)] = 1;
    rows.push([c, hint || '', '', 'pending', '', 0, new Date().toISOString(), '']);
  });
  if (rows.length) sh.getRange(sh.getLastRow() + 1, 1, rows.length, QUEUE_COLUMNS.length).setValues(rows);
  return { status: 'OK', message: 'Queued ' + rows.length + ' (skipped ' + skipped + ' already known)', queued: rows.length, skipped: skipped };
}

function queueRows_(sh) {
  var last = sh.getLastRow();
  if (last < 2) return [];
  return sh.getRange(2, 1, last - 1, QUEUE_COLUMNS.length).getValues().map(function (row, i) {
    var r = { row: i + 2 };
    QUEUE_COLUMNS.forEach(function (c, k) { r[c] = row[k]; });
    r.url = canonicalInstagramUrl(r.url) || String(r.url || '').trim();
    r.attempts = Number(r.attempts) || 0;
    return r;
  }).filter(function (r) { return r.url; });
}

function queueCounts() {
  var counts = { pending: 0, needs_place: 0, error: 0, saved: 0, duplicate: 0 };
  try {
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (!ss.getSheetByName(QUEUE_SHEET)) return counts;
    queueRows_(ss.getSheetByName(QUEUE_SHEET)).forEach(function (r) {
      var s = String(r.status || 'pending');
      if (counts[s] === undefined) counts[s] = 0;
      counts[s]++;
    });
  } catch (e) { /* counts are decoration */ }
  return counts;
}

/** Trigger target (every 5 minutes): pins queued rows until the time budget is spent. */
function processQueue() {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return { processed: 0, message: 'another run is active' };
  var started = Date.now();
  var processed = 0;
  try {
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var sh = ss.getSheetByName(QUEUE_SHEET);
    if (!sh) return { processed: 0 };
    var rows = queueRows_(sh).filter(function (r) {
      var s = String(r.status || 'pending');
      if (s === 'pending') return true;
      if (s === 'needs_place') return r.place_hint ? true : r.attempts < QUEUE_MAX_ATTEMPTS;
      return false;
    });
    for (var i = 0; i < rows.length; i++) {
      if ((Date.now() - started) / 1000 > QUEUE_BATCH_SECONDS) break;
      var r = rows[i];
      var result;
      try {
        result = handleSave({ url: r.url, place: r.place_hint, note: r.note_hint });
      } catch (e) {
        result = { status: 'ERROR', message: String(e.message || e) };
      }
      var status = String(result.status || 'ERROR').toLowerCase();
      var done = status === 'saved' || status === 'duplicate' ? new Date().toISOString() : '';
      sh.getRange(r.row, 4, 1, 5).setValues([[status, result.message || '', r.attempts + 1, r.added || '', done]]);
      processed++;
      SpreadsheetApp.flush();
    }
  } finally {
    lock.releaseLock();
  }
  return { processed: processed };
}

/** Installs the queue trigger once (run from the editor, or via installSecrets). */
function installTriggers() {
  var have = ScriptApp.getProjectTriggers().some(function (t) { return t.getHandlerFunction() === 'processQueue'; });
  if (!have) ScriptApp.newTrigger('processQueue').timeBased().everyMinutes(5).create();
  sheet_(QUEUE_SHEET, QUEUE_COLUMNS);
  Logger.log(have ? 'processQueue trigger already installed' : 'processQueue trigger installed (every 5 minutes)');
}
