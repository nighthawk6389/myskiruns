/**
 * Claude turns the caption into a strict JSON place record.
 * Raw HTTP on purpose: Apps Script has no Anthropic SDK.
 */
var CLAUDE_MODEL = 'claude-opus-5-5';
var CATEGORIES = ['hotel', 'restaurant', 'cafe', 'kids activity', 'nature', 'beach', 'city sight', 'museum', 'shop', 'other'];

var PLACE_SCHEMA = {
  type: 'object',
  properties: {
    found: { type: 'boolean', description: 'false when the text names no specific real-world place' },
    place: { type: 'string', description: 'Name of the specific place (hotel, restaurant, park, beach, sight). Empty when found is false.' },
    city: { type: 'string', description: 'City or town, or the nearest one; empty if unknown' },
    country: { type: 'string', description: 'Country in English; empty if unknown' },
    category: { type: 'string', enum: CATEGORIES },
    kid_friendly: { type: 'boolean', description: 'true when the post suggests this suits children' },
    note: { type: 'string', description: 'One short sentence on why it is worth visiting, from the caption; no hashtags' },
    geocode_query: { type: 'string', description: 'The best one-line query to locate it on a map, e.g. "Grand Hotel Tremezzo, Tremezzina, Italy"' }
  },
  required: ['found', 'place', 'city', 'country', 'category', 'kid_friendly', 'note', 'geocode_query'],
  additionalProperties: false
};

var EXTRACT_SYSTEM =
  'You extract travel places from Instagram captions for a family travel map. ' +
  'Pick the single main place the post is about (the one a traveler would pin). ' +
  'Hashtags and @mentions often carry the venue or city name. ' +
  'If the text only mentions a region or country with no specific place, use that region as the place and category "nature" or "city sight" as fits. ' +
  'If nothing locatable is named, set found=false. Answer with the JSON object only.';

function extractPlace(text) {
  var key = prop_('ANTHROPIC_API_KEY');
  if (!key) throw new Error('ANTHROPIC_API_KEY is not set in Script Properties');
  var payload = {
    model: CLAUDE_MODEL,
    max_tokens: 1024,
    output_config: { effort: 'low', format: { type: 'json_schema', schema: PLACE_SCHEMA } },
    fallbacks: 'default',
    system: EXTRACT_SYSTEM,
    messages: [{ role: 'user', content: text.slice(0, 6000) }]
  };
  var res = UrlFetchApp.fetch('https://api.anthropic.com/v1/messages', {
    method: 'post',
    contentType: 'application/json',
    headers: {
      'x-api-key': key,
      'anthropic-version': '2023-06-01',
      'anthropic-beta': 'server-side-fallback-2026-07-01'
    },
    payload: JSON.stringify(payload),
    muteHttpExceptions: true
  });
  if (res.getResponseCode() !== 200) {
    throw new Error('Claude HTTP ' + res.getResponseCode() + ': ' + res.getContentText().slice(0, 300));
  }
  var msg = JSON.parse(res.getContentText());
  if (msg.stop_reason === 'refusal') throw new Error('Claude declined the request');
  var textBlock = (msg.content || []).filter(function (b) { return b.type === 'text'; })[0];
  if (!textBlock) throw new Error('Claude returned no text');
  var info = JSON.parse(textBlock.text);
  if (!info.found || !info.place) return null;
  if (CATEGORIES.indexOf(info.category) < 0) info.category = 'other';
  return info;
}
