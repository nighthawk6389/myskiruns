/** KML of every pin, importable into Google My Maps (one folder per category). */
function pinsToKml(pins) {
  var byCat = {};
  pins.forEach(function (p) { (byCat[p.category || 'other'] = byCat[p.category || 'other'] || []).push(p); });
  var folders = Object.keys(byCat).sort().map(function (cat) {
    var marks = byCat[cat].map(function (p) {
      var desc = [
        p.note ? xml_(p.note) : '',
        p.kid_friendly ? 'Kid-friendly: ' + xml_(p.kid_friendly) : '',
        '<a href="' + xml_(p.instagram_url) + '">Open on Instagram</a>'
      ].filter(Boolean).join('<br/>');
      return '<Placemark><name>' + xml_(p.place) + '</name>' +
        '<description><![CDATA[' + desc + ']]></description>' +
        '<ExtendedData>' +
        data_('city', p.city) + data_('country', p.country) + data_('category', p.category) +
        data_('kid_friendly', p.kid_friendly) + data_('instagram_url', p.instagram_url) +
        '</ExtendedData>' +
        '<Point><coordinates>' + p.lng + ',' + p.lat + ',0</coordinates></Point></Placemark>';
    }).join('');
    return '<Folder><name>' + xml_(cat) + '</name>' + marks + '</Folder>';
  }).join('');
  return '<?xml version="1.0" encoding="UTF-8"?>' +
    '<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>Save to Map</name>' + folders + '</Document></kml>';
}

function data_(name, value) {
  return '<Data name="' + name + '"><value>' + xml_(value == null ? '' : value) + '</value></Data>';
}

function xml_(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
