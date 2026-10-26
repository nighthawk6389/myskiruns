/**
 * Locating the place: Places Text Search (New) for businesses, Geocoding for
 * everything else, each falling back to the other.
 * Returns {lat, lng, name, city, country, formatted} or null.
 */
var BUSINESS_CATEGORIES = ['hotel', 'restaurant', 'cafe', 'kids activity', 'museum', 'shop'];

function geocodePlace(info) {
  var query = info.geocode_query || [info.place, info.city, info.country].filter(Boolean).join(', ');
  var isBusiness = BUSINESS_CATEGORIES.indexOf(info.category) >= 0;
  var order = isBusiness ? [placesTextSearch_, geocodeAddress_] : [geocodeAddress_, placesTextSearch_];
  for (var i = 0; i < order.length; i++) {
    try {
      var r = order[i](query);
      if (r) return r;
    } catch (e) {
      log_('geocode', order[i].name + ': ' + e, query);
    }
  }
  // Last resort: just the city/country, so the pin lands in the right town.
  var fallback = [info.city, info.country].filter(Boolean).join(', ');
  if (fallback && fallback !== query) {
    try {
      var r2 = geocodeAddress_(fallback);
      if (r2) { r2.name = info.place; r2.approximate = true; return r2; }
    } catch (e) { /* give up below */ }
  }
  return null;
}

function geocodeAddress_(query) {
  var key = mapsKey_();
  var res = UrlFetchApp.fetch(
    'https://maps.googleapis.com/maps/api/geocode/json?address=' + encodeURIComponent(query) + '&key=' + key,
    { muteHttpExceptions: true }
  );
  var j = JSON.parse(res.getContentText());
  if (j.status !== 'OK' || !j.results.length) {
    if (j.status !== 'ZERO_RESULTS') throw new Error('Geocoding ' + j.status + ' ' + (j.error_message || ''));
    return null;
  }
  var r = j.results[0];
  return {
    lat: r.geometry.location.lat,
    lng: r.geometry.location.lng,
    name: '',
    city: component_(r.address_components, ['locality', 'postal_town', 'administrative_area_level_3', 'administrative_area_level_2']),
    country: component_(r.address_components, ['country']),
    formatted: r.formatted_address
  };
}

function placesTextSearch_(query) {
  var key = mapsKey_();
  var res = UrlFetchApp.fetch('https://places.googleapis.com/v1/places:searchText', {
    method: 'post',
    contentType: 'application/json',
    headers: {
      'X-Goog-Api-Key': key,
      'X-Goog-FieldMask': 'places.displayName,places.formattedAddress,places.location,places.addressComponents'
    },
    payload: JSON.stringify({ textQuery: query, pageSize: 1 }),
    muteHttpExceptions: true
  });
  if (res.getResponseCode() !== 200) throw new Error('Places HTTP ' + res.getResponseCode() + ': ' + res.getContentText().slice(0, 200));
  var j = JSON.parse(res.getContentText());
  var p = j.places && j.places[0];
  if (!p || !p.location) return null;
  var comps = (p.addressComponents || []).map(function (c) {
    return { long_name: c.longText, types: c.types || [] };
  });
  return {
    lat: p.location.latitude,
    lng: p.location.longitude,
    name: p.displayName ? p.displayName.text : '',
    city: component_(comps, ['locality', 'postal_town', 'administrative_area_level_3', 'administrative_area_level_2']),
    country: component_(comps, ['country']),
    formatted: p.formattedAddress || ''
  };
}

function component_(components, types) {
  for (var t = 0; t < types.length; t++) {
    for (var i = 0; i < components.length; i++) {
      if (components[i].types.indexOf(types[t]) >= 0) return components[i].long_name;
    }
  }
  return '';
}

function mapsKey_() {
  var key = prop_('GOOGLE_MAPS_SERVER_KEY');
  if (!key) throw new Error('GOOGLE_MAPS_SERVER_KEY is not set in Script Properties');
  return key;
}
