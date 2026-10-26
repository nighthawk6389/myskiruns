/**
 * Save to Map — Apps Script backend.
 *
 * POST  {url, sharedText?, place?, secret}      -> saves a pin from an Instagram post (see handleSave)
 * POST  {place, note?, category?, kid_friendly?, url?, secret}   -> saves a pin you typed (no Instagram)
 * POST  {action: "enqueue", urls: [...], secret} -> queues posts for processQueue (Queue.js)
 * GET   ?token=READ_TOKEN[&format=json|kml]     -> all pins (+ queue counts)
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
var QUEUE_SHEET = 'Queue';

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
    if (body.action === 'enqueue') return jsonOut_(enqueueUrls(body.urls || [], body.hint || ''));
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
  return jsonOut_({ status: 'OK', count: pins.length, pins: pins, queue: queueCounts() });
}

/**
 * The save pipeline. Returns the response object for the Shortcut / the map.
 *   SAVED       pinned
 *   DUPLICATE   already pinned (returns the existing pin)
 *   NEEDS_PLACE no caption could be read and no `place` was given: ask the user
 *   ERROR
 * With an Instagram URL the caption is read and interpreted. Without one (a place
 * typed into the map or the "Add Place" shortcut) `place` is required and any
 * other link given is kept as the pin's link.
 */
function handleSave(body) {
  var rawUrl = String(body.url || '').trim() || extractUrl_(body.sharedText || '');
  var igUrl = canonicalInstagramUrl(rawUrl);
  var userPlace = String(body.place || '').trim();
  var userNote = String(body.note || '').trim();

  if (!igUrl && !userPlace) {
    return { status: 'ERROR', message: rawUrl ? 'Not an Instagram post: add a place name' : 'Nothing to save: no Instagram URL and no place' };
  }

  var existing = igUrl ? findPinByUrl(igUrl) : (rawUrl ? findPinByUrl(rawUrl) : findPinByPlace(userPlace));
  if (existing) {
    return { status: 'DUPLICATE', message: 'Already saved: ' + pinLabel_(existing), pin: existing };
  }

  var post = igUrl ? fetchInstagramPost(igUrl) : null; // {caption, thumbnail, source} or null
  var caption = post && post.caption ? post.caption : '';
  var sharedText = String(body.sharedText || '').replace(rawUrl, '').trim();

  if (!caption && !userPlace && !sharedText) {
    return { status: 'NEEDS_PLACE', message: "I couldn't read that post. Where is this?" };
  }

  var text = [
    userPlace ? 'The user says the place is: ' + userPlace : '',
    userNote ? 'The user\'s note: ' + userNote : '',
    sharedText ? 'Text shared with the post: ' + sharedText : '',
    caption ? 'Instagram caption:\n' + caption : ''
  ].filter(Boolean).join('\n\n');

  var info = extractPlace(text);
  if (!info || !info.place) {
    if (userPlace) {
      info = { place: userPlace, city: '', country: '', category: 'other', kid_friendly: null, note: userNote };
    } else {
      return { status: 'NEEDS_PLACE', message: "I couldn't tell which place this is. Where is this?" };
    }
  }
  // What the user typed outranks what Claude inferred.
  if (body.category && CATEGORIES.indexOf(body.category) >= 0) info.category = body.category;
  if (body.kid_friendly === true || body.kid_friendly === 'yes') info.kid_friendly = true;
  if (body.kid_friendly === false || body.kid_friendly === 'no') info.kid_friendly = false;
  if (userNote) info.note = userNote;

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
    instagram_url: igUrl || rawUrl || '',
    thumbnail_url: (post && post.thumbnail) || '',
    caption_source: (post && post.source) || (userPlace ? 'user' : 'shared_text'),
    caption: caption.slice(0, 1000)
  };
  appendPin(pin);
  log_('saved', pinLabel_(pin), pin.instagram_url);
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

/** The shortcode that identifies a post whatever the path kind (/p/, /reel/, /tv/); '' for other links. */
function instagramCode(url) {
  var c = canonicalInstagramUrl(url);
  return c ? c.replace(/\/$/, '').split('/').pop() : '';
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
