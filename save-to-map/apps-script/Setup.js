/**
 * Run `selfTest` from the editor after deploying: it checks every key and
 * pins one known post. Delete that test row afterwards if you like.
 */
function selfTest() {
  var missing = ['SHARED_SECRET', 'READ_TOKEN', 'ANTHROPIC_API_KEY', 'GOOGLE_MAPS_SERVER_KEY']
    .filter(function (k) { return !prop_(k); });
  if (missing.length) throw new Error('Missing Script Properties: ' + missing.join(', '));
  var r = handleSave({ url: 'https://www.instagram.com/p/B1-1anfoD2O/', place: 'Grand Hotel Tremezzo, Lake Como, Italy' });
  Logger.log(JSON.stringify(r, null, 2));
  return r;
}

/** Pins everything waiting in the Queue tab right now (the trigger does this every 5 minutes). */
function runQueueNow() {
  var r = processQueue();
  Logger.log(JSON.stringify(r));
  return r;
}

/** Lists which keys are present (never their values). */
function showProperties() {
  var all = PropertiesService.getScriptProperties().getProperties();
  Object.keys(all).sort().forEach(function (k) { Logger.log(k + ': ' + (all[k] ? 'set (' + all[k].length + ' chars)' : 'EMPTY')); });
}
