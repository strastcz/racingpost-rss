// Racing Post News – RSS se skutečnými nadpisy (jen dostihy).
// Google Apps Script web app: při každém dotazu Feederu stáhne jednou
// veřejnou news sitemapu Racing Post a vrátí RSS. Výsledek drží 10 min v cache.

var SITEMAP = 'https://www.racingpost.com/sitemaps/news-sitemap.xml';
var ALLOW = ['news/', 'bloodstock/', 'horse-racing-tips/premium-tips/',
             'horse-racing-tips/free-tips/', 'horse-racing-tips/play-of-the-day/'];
var BLOCK = ['news/betting-offers/', 'news/industry/betting-industry/'];
var BLOCK_WORDS = ['free bet', 'betting offer', 'bookmaker promotion', 'sign-up offer',
                   'bet builder', 'football', 'premier league'];

function doGet() {
  var cache = CacheService.getScriptCache();
  var rss = cache.get('rss');
  if (!rss) {
    rss = buildRss_();
    try { cache.put('rss', rss, 600); } catch (e) {}
  }
  return ContentService.createTextOutput(rss).setMimeType(ContentService.MimeType.RSS);
}

function wanted_(link, title) {
  var path = link.split('racingpost.com/')[1] || '';
  var ok = ALLOW.some(function (p) { return path.indexOf(p) === 0; }) &&
           !BLOCK.some(function (p) { return path.indexOf(p) === 0; });
  var t = title.toLowerCase();
  return ok && !BLOCK_WORDS.some(function (w) { return t.indexOf(w) >= 0; });
}

function esc_(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
                  .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function buildRss_() {
  var xml = UrlFetchApp.fetch(SITEMAP, {
    headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36' }
  }).getContentText();
  var root = XmlService.parse(xml).getRootElement();
  var sm = XmlService.getNamespace('http://www.sitemaps.org/schemas/sitemap/0.9');
  var nn = XmlService.getNamespace('http://www.google.com/schemas/sitemap-news/0.9');
  var im = XmlService.getNamespace('http://www.google.com/schemas/sitemap-image/1.1');

  var items = [];
  root.getChildren('url', sm).forEach(function (u) {
    var link = (u.getChildText('loc', sm) || '').trim();
    var news = u.getChild('news', nn);
    var title = news ? (news.getChildText('title', nn) || '').trim() : '';
    var date = news ? news.getChildText('publication_date', nn) : '';
    var imgEl = u.getChild('image', im);
    var img = imgEl ? (imgEl.getChildText('loc', im) || '').trim() : '';
    if (!link || !wanted_(link, title || link)) return;
    items.push({ link: link, title: title || link, date: new Date(date || Date.now()), img: img });
  });
  items.sort(function (a, b) { return b.date - a.date; });

  var out = ['<?xml version="1.0" encoding="UTF-8"?>',
    '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>',
    '<title>Racing Post News</title>',
    '<link>https://www.racingpost.com/news/</link>',
    '<description>Racing Post news with real headlines</description>',
    '<language>en</language><ttl>30</ttl>'];
  items.forEach(function (it) {
    var desc = (it.img ? '<p><img src="' + esc_(it.img) + '" /></p>' : '') +
               '<p><a href="' + esc_(it.link) + '">' + esc_(it.title) + '</a></p>';
    out.push('<item><title>' + esc_(it.title) + '</title><link>' + esc_(it.link) + '</link>' +
      '<guid isPermaLink="true">' + esc_(it.link) + '</guid>' +
      '<pubDate>' + it.date.toUTCString() + '</pubDate>' +
      '<description>' + esc_(desc) + '</description>' +
      (it.img ? '<media:content url="' + esc_(it.img) + '" medium="image" />' : '') +
      '</item>');
  });
  out.push('</channel></rss>');
  return out.join('\n');
}

// Ruční test v editoru: Spustit → testFeed
function testFeed() {
  var rss = buildRss_();
  Logger.log(rss.split('<item>').length - 1 + ' položek');
  Logger.log(rss.substring(0, 800));
}
