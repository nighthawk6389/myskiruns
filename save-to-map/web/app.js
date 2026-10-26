/* Save to Map: the map, the list, filters, search and KML export. */
(function () {
  const CFG = window.SAVE_TO_MAP_CONFIG || {};
  const CATEGORY_COLORS = {
    hotel: '#7c3aed', restaurant: '#dc2626', cafe: '#b45309', 'kids activity': '#f59e0b', nature: '#16a34a',
    beach: '#0891b2', 'city sight': '#2563eb', museum: '#db2777', shop: '#4b5563', other: '#6b7280'
  };
  const CATEGORY_ICONS = {
    hotel: '🏨', restaurant: '🍽️', cafe: '☕', 'kids activity': '🎠', nature: '🌲', beach: '🏖️',
    'city sight': '🏛️', museum: '🖼️', shop: '🛍️', other: '📍'
  };

  const state = { pins: [], markers: [], cluster: null, map: null, infoWindow: null,
    filters: { categories: new Set(), kids: false, q: '' }, view: 'map' };
  const $ = (id) => document.getElementById(id);

  function colorOf(cat) { return CATEGORY_COLORS[cat] || CATEGORY_COLORS.other; }
  function iconOf(cat) { return CATEGORY_ICONS[cat] || CATEGORY_ICONS.other; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }

  function linkHtml(p) {
    if (!p.instagram_url) return '';
    const ig = /instagram\.com/.test(p.instagram_url);
    return '<a href="' + esc(p.instagram_url) + '" target="_blank" rel="noopener">' + (ig ? 'Open on Instagram ↗' : 'Open link ↗') + '</a>';
  }

  function status(msg, ms) {
    const el = $('status');
    el.textContent = msg; el.hidden = false;
    clearTimeout(status.t);
    if (ms) status.t = setTimeout(() => { el.hidden = true; }, ms);
  }

  // ---------- data ----------
  async function loadPins() {
    if (!CFG.PINS_URL || !CFG.READ_TOKEN) { status('config.js is missing PINS_URL / READ_TOKEN'); return; }
    status('Loading pins…');
    const url = CFG.PINS_URL + (CFG.PINS_URL.includes('?') ? '&' : '?') + 'token=' + encodeURIComponent(CFG.READ_TOKEN) + '&t=' + Date.now();
    try {
      const res = await fetch(url, { redirect: 'follow' });
      const data = await res.json();
      if (data.status !== 'OK') throw new Error(data.message || 'bad response');
      state.pins = data.pins.filter((p) => Number.isFinite(p.lat) && Number.isFinite(p.lng));
      try { localStorage.setItem('pins', JSON.stringify(state.pins)); } catch (e) { /* private mode */ }
      const q = data.queue || {};
      const waiting = (q.pending || 0) + (q.needs_place || 0);
      status(state.pins.length + ' pins' + (waiting ? ' · ' + (q.pending || 0) + ' queued, ' + (q.needs_place || 0) + ' need a place (see the Sheet\'s Queue tab)' : ''), waiting ? 5000 : 1500);
    } catch (err) {
      try { state.pins = JSON.parse(localStorage.getItem('pins') || '[]'); } catch (e) { state.pins = []; }
      status('Offline or backend error: showing ' + state.pins.length + ' cached pins (' + err.message + ')', 5000);
    }
    render();
  }

  function visiblePins() {
    const f = state.filters;
    const q = f.q.trim().toLowerCase();
    return state.pins.filter((p) =>
      (f.categories.size === 0 || f.categories.has(p.category || 'other')) &&
      (!f.kids || p.kid_friendly === 'yes') &&
      (!q || [p.place, p.city, p.country, p.note, p.category].join(' ').toLowerCase().includes(q)));
  }

  // ---------- map ----------
  function initMap() {
    state.map = new google.maps.Map($('map'), {
      center: { lat: 30, lng: 10 }, zoom: 2, mapId: CFG.MAP_ID || 'DEMO_MAP_ID',
      gestureHandling: 'greedy', mapTypeControl: false, streetViewControl: false, fullscreenControl: false
    });
    state.infoWindow = new google.maps.InfoWindow();
    loadPins();
  }
  window.initMap = initMap;

  function renderMarkers() {
    if (!state.map) return;
    if (state.cluster) state.cluster.clearMarkers();
    state.markers = visiblePins().map((p) => {
      const pin = new google.maps.marker.PinElement({
        background: colorOf(p.category), borderColor: '#fff', glyphColor: '#fff', glyph: iconOf(p.category), scale: 1.05
      });
      const m = new google.maps.marker.AdvancedMarkerElement({ position: { lat: p.lat, lng: p.lng }, content: pin.element, title: p.place });
      m.pin = p;
      m.addListener('click', () => openInfo(p, m));
      return m;
    });
    const Clusterer = window.markerClusterer && window.markerClusterer.MarkerClusterer;
    if (Clusterer) {
      if (!state.cluster) state.cluster = new Clusterer({ map: state.map, markers: state.markers });
      else state.cluster.addMarkers(state.markers);
    } else {
      state.markers.forEach((m) => { m.map = state.map; });
    }
    if (state.markers.length && !renderMarkers.fitted) {
      renderMarkers.fitted = true;
      const b = new google.maps.LatLngBounds();
      state.markers.forEach((m) => b.extend(m.position));
      state.map.fitBounds(b, 40);
      if (state.markers.length === 1) state.map.setZoom(12);
    }
  }

  function openInfo(p, marker) {
    const html = '<div class="iw">' +
      (p.thumbnail_url ? '<img src="' + esc(p.thumbnail_url) + '" alt="" onerror="this.remove()" referrerpolicy="no-referrer" />' : '') +
      '<h3>' + esc(p.place) + '</h3>' +
      '<p class="meta">' + esc([p.city, p.country].filter(Boolean).join(', ')) + ' · ' + iconOf(p.category) + ' ' + esc(p.category) +
      (p.kid_friendly === 'yes' ? ' · 👧 kid-friendly' : '') + '</p>' +
      (p.note ? '<p>' + esc(p.note) + '</p>' : '') +
      '<p class="links">' + linkHtml(p) +
      '<a href="https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(p.lat + ',' + p.lng) + '" target="_blank" rel="noopener">Directions ↗</a></p>' +
      '</div>';
    state.infoWindow.setContent(html);
    state.infoWindow.open({ map: state.map, anchor: marker });
  }

  function showOnMap(p) {
    setView('map');
    state.map.panTo({ lat: p.lat, lng: p.lng });
    state.map.setZoom(Math.max(state.map.getZoom(), 13));
    const m = state.markers.find((mk) => mk.pin && mk.pin.instagram_url === p.instagram_url);
    if (m) openInfo(p, m);
  }

  // ---------- list ----------
  function renderList() {
    const list = $('list');
    list.innerHTML = '';
    const pins = visiblePins().slice().sort((a, b) =>
      (a.country || '').localeCompare(b.country || '') || (a.city || '').localeCompare(b.city || '') || (a.place || '').localeCompare(b.place || ''));
    if (!pins.length) { list.innerHTML = '<p class="empty">No pins match.</p>'; return; }
    const tpl = $('cardTpl');
    let country = null;
    pins.forEach((p) => {
      if (p.country !== country) {
        country = p.country;
        const h = document.createElement('h2'); h.textContent = country || 'Unknown country'; list.appendChild(h);
      }
      const card = tpl.content.firstElementChild.cloneNode(true);
      const img = card.querySelector('.thumb');
      if (p.thumbnail_url) { img.src = p.thumbnail_url; img.referrerPolicy = 'no-referrer'; img.onerror = () => { img.hidden = true; }; } else img.hidden = true;
      card.querySelector('.card-title').textContent = iconOf(p.category) + ' ' + p.place;
      card.querySelector('.card-meta').textContent = [p.city, p.category, p.kid_friendly === 'yes' ? 'kid-friendly' : ''].filter(Boolean).join(' · ');
      card.querySelector('.card-note').textContent = p.note || '';
      const ig = card.querySelector('.ig');
      if (p.instagram_url) { ig.href = p.instagram_url; ig.textContent = /instagram\.com/.test(p.instagram_url) ? 'Open on Instagram' : 'Open link'; }
      else ig.remove();
      card.querySelector('.show').addEventListener('click', () => showOnMap(p));
      list.appendChild(card);
    });
  }

  // ---------- chips ----------
  function renderChips() {
    const el = $('chips');
    el.innerHTML = '';
    const counts = {};
    state.pins.forEach((p) => { const c = p.category || 'other'; counts[c] = (counts[c] || 0) + 1; });
    const kids = document.createElement('button');
    kids.className = 'chip'; kids.textContent = '👧 Kid-friendly'; kids.setAttribute('aria-pressed', String(state.filters.kids));
    kids.addEventListener('click', () => { state.filters.kids = !state.filters.kids; render(); });
    el.appendChild(kids);
    Object.keys(counts).sort((a, b) => counts[b] - counts[a]).forEach((cat) => {
      const b = document.createElement('button');
      b.className = 'chip'; b.setAttribute('aria-pressed', String(state.filters.categories.has(cat)));
      b.innerHTML = '<span class="dot" style="background:' + colorOf(cat) + '"></span>' + esc(cat) + ' <span style="opacity:.7">' + counts[cat] + '</span>';
      b.addEventListener('click', () => {
        if (state.filters.categories.has(cat)) state.filters.categories.delete(cat); else state.filters.categories.add(cat);
        render();
      });
      el.appendChild(b);
    });
  }

  function render() { renderChips(); renderMarkers(); renderList(); }

  function setView(v) {
    state.view = v;
    $('list').hidden = v !== 'list';
    $('map').style.visibility = v === 'map' ? 'visible' : 'hidden';
    $('toggleView').setAttribute('aria-pressed', String(v === 'list'));
    $('toggleView').textContent = v === 'list' ? 'Map' : 'List';
  }

  // ---------- KML ----------
  function exportKml() {
    const pins = visiblePins();
    const x = (s) => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    const byCat = {};
    pins.forEach((p) => { (byCat[p.category || 'other'] = byCat[p.category || 'other'] || []).push(p); });
    const folders = Object.keys(byCat).sort().map((cat) => '<Folder><name>' + x(cat) + '</name>' + byCat[cat].map((p) =>
      '<Placemark><name>' + x(p.place) + '</name><description><![CDATA[' + x(p.note) + '<br/><a href="' + x(p.instagram_url) + '">Open on Instagram</a>]]></description>' +
      '<ExtendedData><Data name="city"><value>' + x(p.city) + '</value></Data><Data name="country"><value>' + x(p.country) + '</value></Data>' +
      '<Data name="kid_friendly"><value>' + x(p.kid_friendly) + '</value></Data><Data name="instagram_url"><value>' + x(p.instagram_url) + '</value></Data></ExtendedData>' +
      '<Point><coordinates>' + p.lng + ',' + p.lat + ',0</coordinates></Point></Placemark>').join('') + '</Folder>').join('');
    const kml = '<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>Save to Map</name>' + folders + '</Document></kml>';
    const blob = new Blob([kml], { type: 'application/vnd.google-earth.kml+xml' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = 'save-to-map.kml';
    document.body.appendChild(a); a.click(); a.remove();
    status('KML saved: import it at mymaps.google.com', 4000);
  }

  // ---------- adding a place from here ----------
  function getSecret() { try { return localStorage.getItem('secret') || ''; } catch (e) { return ''; } }
  function askSecret() {
    const v = prompt('Paste the shortcut secret (SHARED_SECRET from setup). It stays in this browser only.', getSecret());
    if (v === null) return getSecret();
    try { localStorage.setItem('secret', v.trim()); } catch (e) { /* private mode */ }
    return v.trim();
  }
  async function submitAdd(form) {
    const secret = getSecret() || askSecret();
    if (!secret) { $('addHint').textContent = 'A secret is needed to add places.'; return; }
    const f = new FormData(form);
    const body = { secret, place: f.get('place').trim(), note: f.get('note').trim(), url: f.get('url').trim(),
      category: f.get('category') || undefined, kid_friendly: f.get('kid_friendly') ? 'yes' : undefined };
    $('addHint').textContent = 'Saving…';
    form.querySelector('[type=submit]').disabled = true;
    try {
      // text/plain keeps the browser from sending a preflight, which Apps Script cannot answer
      const res = await fetch(CFG.PINS_URL, { method: 'POST', redirect: 'follow', headers: { 'content-type': 'text/plain' }, body: JSON.stringify(body) });
      const r = await res.json();
      $('addHint').textContent = r.message || r.status;
      if (r.status === 'SAVED') { form.reset(); form.hidden = true; status(r.message, 3000); loadPins(); }
      if (r.status === 'ERROR' && /secret/i.test(r.message || '')) { try { localStorage.removeItem('secret'); } catch (e) { /* ignore */ } }
    } catch (err) {
      $('addHint').textContent = 'Could not reach the backend: ' + err.message;
    } finally {
      form.querySelector('[type=submit]').disabled = false;
    }
  }

  // ---------- wiring ----------
  document.addEventListener('DOMContentLoaded', () => {
    $('search').addEventListener('input', (e) => { state.filters.q = e.target.value; render(); });
    $('toggleView').addEventListener('click', () => setView(state.view === 'map' ? 'list' : 'map'));
    $('menuBtn').addEventListener('click', () => { $('menu').hidden = false; });
    $('closeMenu').addEventListener('click', () => { $('menu').hidden = true; });
    $('refreshBtn').addEventListener('click', () => { $('menu').hidden = true; loadPins(); });
    $('secretBtn').addEventListener('click', () => { $('menu').hidden = true; askSecret(); });
    $('addBtn').addEventListener('click', () => { $('menu').hidden = true; $('addForm').hidden = false; $('addHint').textContent = ''; $('addForm').place.focus(); });
    $('cancelAdd').addEventListener('click', () => { $('addForm').hidden = true; });
    $('addForm').addEventListener('submit', (e) => { e.preventDefault(); submitAdd(e.target); });
    $('kmlBtn').addEventListener('click', () => { $('menu').hidden = true; exportKml(); });
    if (CFG.SHEET_URL) $('sheetLink').href = CFG.SHEET_URL; else $('sheetLink').hidden = true;
    document.addEventListener('visibilitychange', () => { if (!document.hidden && state.map) loadPins(); });

    if (!CFG.MAPS_API_KEY) { status('config.js is missing MAPS_API_KEY'); return; }
    const s = document.createElement('script');
    s.src = 'https://maps.googleapis.com/maps/api/js?key=' + encodeURIComponent(CFG.MAPS_API_KEY) + '&libraries=marker&callback=initMap&loading=async&v=weekly';
    s.async = true;
    s.onerror = () => status('Google Maps failed to load: check the key and its referrer restriction');
    document.head.appendChild(s);
    if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
  });
})();
