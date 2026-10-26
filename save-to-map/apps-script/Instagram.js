/**
 * Reading an Instagram post's caption and thumbnail, in order of reliability:
 *   1. Meta's oEmbed endpoint (needs META_OEMBED_TOKEN: an app access token)
 *   2. The public embed page  instagram.com/p/<code>/embed/captioned/  (no login)
 *   3. The post page's og:title / og:description (often redirects to a login page)
 * Returns {caption, thumbnail, source} or null when nothing could be read.
 */
function fetchInstagramPost(url) {
  var readers = [fetchViaOembed_, fetchViaEmbedPage_, fetchViaOgTags_];
  for (var i = 0; i < readers.length; i++) {
    try {
      var r = readers[i](url);
      if (r && (r.caption || r.thumbnail)) return r;
    } catch (e) {
      log_('fetch', readers[i].name + ': ' + e, url);
    }
  }
  return null;
}

function fetchViaOembed_(url) {
  var token = prop_('META_OEMBED_TOKEN');
  if (!token) return null;
  var res = UrlFetchApp.fetch(
    'https://graph.facebook.com/v21.0/instagram_oembed?fields=title,thumbnail_url,author_name&url=' +
      encodeURIComponent(url) + '&access_token=' + encodeURIComponent(token),
    { muteHttpExceptions: true, followRedirects: true }
  );
  if (res.getResponseCode() !== 200) return null;
  var j = JSON.parse(res.getContentText());
  return { caption: j.title || '', thumbnail: j.thumbnail_url || '', source: 'oembed' };
}

function fetchViaEmbedPage_(url) {
  var res = UrlFetchApp.fetch(url.replace(/\/$/, '') + '/embed/captioned/', {
    muteHttpExceptions: true,
    followRedirects: true,
    headers: {
      'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
      'Accept-Language': 'en-US,en;q=0.9'
    }
  });
  if (res.getResponseCode() !== 200) return null;
  var html = res.getContentText();
  var caption = '';
  var m = html.match(/<div class="Caption">([\s\S]*?)<div class="CaptionComments">/) ||
          html.match(/<div class="Caption">([\s\S]*?)<\/div>/);
  if (m) {
    caption = m[1]
      .replace(/<a class="CaptionUsername"[^>]*>[\s\S]*?<\/a>/, '')
      .replace(/<br\s*\/?>/gi, '\n')
      .replace(/<[^>]+>/g, '');
    caption = decodeEntities_(caption).trim();
  }
  if (!caption) {
    // Some embeds carry the caption in a JSON blob instead of markup.
    var j = html.match(/"caption"\s*:\s*"((?:[^"\\]|\\.)*)"/);
    if (j) {
      try { caption = JSON.parse('"' + j[1] + '"'); } catch (e) { /* ignore */ }
    }
  }
  var img = html.match(/class="EmbeddedMediaImage"[^>]*\ssrc="([^"]+)"/);
  var thumb = img ? decodeEntities_(img[1]) : '';
  if (!thumb) {
    var og = html.match(/<meta property="og:image" content="([^"]+)"/);
    thumb = og ? decodeEntities_(og[1]) : '';
  }
  return { caption: caption, thumbnail: thumb, source: 'embed' };
}

function fetchViaOgTags_(url) {
  var res = UrlFetchApp.fetch(url, {
    muteHttpExceptions: true,
    followRedirects: true,
    headers: { 'User-Agent': 'facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)' }
  });
  if (res.getResponseCode() !== 200) return null;
  var html = res.getContentText();
  if (/accounts\/login/.test(html.slice(0, 4000)) && !/og:description/.test(html)) return null;
  var desc = meta_(html, 'og:description') || meta_(html, 'description');
  var title = meta_(html, 'og:title');
  var img = meta_(html, 'og:image');
  // og:description looks like: 82 likes, 8 comments - user on September 4, 2019: "caption"
  var caption = desc;
  var q = desc.match(/:\s*"([\s\S]*)"\s*$/) || desc.match(/:\s*"([\s\S]*)$/);
  if (q) caption = q[1];
  else if (title) {
    var t = title.match(/on Instagram:\s*"?([\s\S]*?)"?\s*$/);
    if (t) caption = t[1];
  }
  return { caption: (caption || '').trim(), thumbnail: img, source: 'og' };
}

function meta_(html, name) {
  var re = new RegExp('<meta (?:property|name)="' + name + '" content="([^"]*)"');
  var m = html.match(re);
  return m ? decodeEntities_(m[1]) : '';
}

function decodeEntities_(s) {
  return String(s)
    .replace(/&#x([0-9a-f]+);/gi, function (_, h) { return String.fromCodePoint(parseInt(h, 16)); })
    .replace(/&#(\d+);/g, function (_, d) { return String.fromCodePoint(parseInt(d, 10)); })
    .replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&#39;/g, "'")
    .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&');
}
