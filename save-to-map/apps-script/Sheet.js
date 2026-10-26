/** The Pins tab: one row per saved post. */
var PIN_COLUMNS = ['timestamp', 'place', 'city', 'country', 'category', 'kid_friendly', 'note',
  'lat', 'lng', 'instagram_url', 'thumbnail_url', 'caption_source', 'caption'];

function sheet_(name, header) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(name);
  if (!sh) {
    sh = ss.insertSheet(name);
    sh.appendRow(header);
    sh.setFrozenRows(1);
  } else if (sh.getLastRow() === 0) {
    sh.appendRow(header);
    sh.setFrozenRows(1);
  }
  return sh;
}

function readPins() {
  var sh = sheet_(PINS_SHEET, PIN_COLUMNS);
  var last = sh.getLastRow();
  if (last < 2) return [];
  var values = sh.getRange(2, 1, last - 1, PIN_COLUMNS.length).getValues();
  var pins = [];
  for (var i = 0; i < values.length; i++) {
    var row = values[i];
    if (!row[1] && !row[9]) continue; // neither a place nor a URL: blank row
    var pin = {};
    for (var c = 0; c < PIN_COLUMNS.length; c++) {
      var v = row[c];
      if (v instanceof Date) v = v.toISOString();
      pin[PIN_COLUMNS[c]] = v;
    }
    pin.lat = Number(pin.lat);
    pin.lng = Number(pin.lng);
    pin.row = i + 2;
    delete pin.caption; // the map never needs the full caption
    pins.push(pin);
  }
  return pins;
}

function findPinByUrl(url) {
  var code = instagramCode(url);
  var pins = readPins();
  for (var i = 0; i < pins.length; i++) {
    var u = String(pins[i].instagram_url || '');
    if (!u) continue;
    if (code ? instagramCode(u) === code : u === url) return pins[i];
  }
  return null;
}

/** A typed place is a duplicate when the same name is already pinned (case-insensitive). */
function findPinByPlace(place) {
  var want = norm_(place);
  if (!want) return null;
  var pins = readPins();
  for (var i = 0; i < pins.length; i++) {
    var have = norm_(pins[i].place);
    if (have && (have === want || want.indexOf(have + ' ') === 0)) return pins[i]; // "tivoli gardens copenhagen" matches "Tivoli Gardens"
  }
  return null;
}

function norm_(s) {
  return String(s || '').toLowerCase().replace(/[^a-z0-9\u00c0-\u024f]+/g, ' ').trim();
}

function appendPin(pin) {
  var sh = sheet_(PINS_SHEET, PIN_COLUMNS);
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    sh.appendRow(PIN_COLUMNS.map(function (c) { return pin[c] === undefined ? '' : pin[c]; }));
  } finally {
    lock.releaseLock();
  }
}
