/**
 * Save to Map — Apps Script backend.
 *
 * POST  {url, sharedText?, place?, secret}      -> saves a pin (see handleSave)
 * GET   ?token=READ_TOKEN[&format=json|kml]     -> all pins
 *
 * Every key lives in Script Properties (installed once by setup/deploy_apps_script.sh):
 *   SHARED_SECRET     the Shortcut's write secret
 *   READ_TOKEN        the map's read token
 *   ANTHROPIC_API_KEY Claude
 *   GOOGLE_MAPS_SERVER_KEY  Geocoding + Places (server key, no referrer restriction)
 *   META_OEMBED_TOKEN optional: a Meta app token for the Instagram oEmbed endpoint
 */

var PINS_SHEET = 'Pins';
var LOG_SHEET = 'Log';

function doPost(e) {
  var body = {};
  try {
    body = JSON.parse((e && e.postData && e.postData.contents) || '{}');
  } catch (err) {
    return jsonOut_({ status: 'ERROR', message: 'Body is not JSON' });
  }
  if (!body.secret || body.secret !== prop_('SHARED_SECRET')) {
    return jsonOut_({ status: 'ERROR', message: 'Bad secret' });
  }
  try {
    return jsonOut_(handleSave(body));
  } catch (err) {
    log_('error', String(err && err.stack || err), body.url);
    return jsonOut_({ status: 'ERROR', message: 'Save failed: ' + (err.message || err) });
  }
}

function doGet(e) {
  var p = (e && e.parameter) || {};
  if (p.ping === '1') return jsonOut_({ status: 'OK', message: 'alive' });
  if (!p.token || p.token !== prop_('READ_TOKEN')) {
    return jsonOut_({ status: 'ERROR', message: 'Bad token' });
  }
  var pins = readPins();
  if (p.format === 'kml') {
    return ContentService.createTextOutput(pinsToKml(pins))
      .setMimeType(ContentService.MimeType.XML)
      .downloadAsFile('save-to-map.kml');
  }
  return jsonOut_({ status: 'OK', count: pins.length, pins: pins });
}

/**
 * The save pipeline. Returns the response object for the Shortcut.
 *   SAVED       pinned
 *   DUPLICATE   already pinned (returns the existing pin)
 *   NEEDS_PLACE no caption could be read and no `place` was given: ask the user
 *   ERROR
 */
function handleSave(body) {
  var url = canonicalInstagramUrl(body.url || extractUrl_(body.sharedText || ''));
  if (!url) return { status: 'ERROR', message: 'No Instagram URL in what was shared' };

  var existing = findPinByUrl(url);
  if (existing) {
    return { status: 'DUPLICATE', message: 'Already saved: ' + pinLabel_(existing), pin: existing };
  }

  var post = fetchInstagramPost(url); // {caption, thumbnail, source} or null
  var userPlace = String(body.place || '').trim();
  var caption = post && post.caption ? post.caption : '';
  var sharedText = String(body.sharedText || '').replace(url, '').trim();

  if (!caption && !userPlace && !sharedText) {
    return { status: 'NEEDS_PLACE', message: "I couldn't read that post. Where is this?" };
  }

  var text = [
    userPlace ? 'The user says the place is: ' + userPlace : '',
    sharedText ? 'Text shared with the post: ' + sharedText : '',
    caption ? 'Instagram caption:\n' + caption : ''
  ].filter(Boolean).join('\n\n');

  var info = extractPlace(text);
  if (!info || !info.place) {
    if (userPlace) {
      info = { place: userPlace, city: '', country: '', category: 'other', kid_friendly: null, note: '' };
    } else {
      return { status: 'NEEDS_PLACE', message: "I couldn't tell which place this is. Where is this?" };
    }
  }

  var geo = geocodePlace(info);
  if (!geo) {
    if (!userPlace) {
      return { status: 'NEEDS_PLACE', message: "Couldn't locate \"" + info.place + "\". Where is this?" };
    }
    return { status: 'ERROR', message: 'Could not locate "' + userPlace + '"' };
  }

  var pin = {
    timestamp: new Date().toISOString(),
    place: geo.name || info.place,
    city: info.city || geo.city || '',
    country: info.country || geo.country || '',
    category: info.category || 'other',
    kid_friendly: info.kid_friendly === true ? 'yes' : info.kid_friendly === false ? 'no' : '',
    note: info.note || '',
    lat: geo.lat,
    lng: geo.lng,
    instagram_url: url,
    thumbnail_url: (post && post.thumbnail) || '',
    caption_source: (post && post.source) || (userPlace ? 'user' : 'shared_text'),
    caption: caption.slice(0, 1000)
  };
  appendPin(pin);
  log_('saved', pinLabel_(pin), url);
  return { status: 'SAVED', message: 'Saved: ' + pinLabel_(pin), pin: pin };
}

function pinLabel_(pin) {
  return [pin.place, pin.city || pin.country].filter(Boolean).join(', ');
}

function extractUrl_(text) {
  var m = String(text).match(/https?:\/\/[^\s"'<>]+/);
  return m ? m[0] : '';
}

/** instagram.com/p/<code>/ or /reel/<code>/ or /tv/<code>/, query stripped. */
function canonicalInstagramUrl(url) {
  var m = String(url || '').match(/https?:\/\/(?:www\.)?instagram\.com\/(?:[A-Za-z0-9_.]+\/)?(p|reel|reels|tv)\/([A-Za-z0-9_-]+)/);
  if (!m) return '';
  var kind = m[1] === 'reels' ? 'reel' : m[1];
  return 'https://www.instagram.com/' + kind + '/' + m[2] + '/';
}

function jsonOut_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function prop_(name) {
  return PropertiesService.getScriptProperties().getProperty(name) || '';
}

function log_(kind, message, url) {
  try {
    var sh = sheet_(LOG_SHEET, ['timestamp', 'kind', 'message', 'url']);
    sh.appendRow([new Date().toISOString(), kind, String(message).slice(0, 2000), url || '']);
  } catch (e) { /* logging must never break a save */ }
}
