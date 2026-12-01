// Extract the top ads from one Meta Ad Library page view, in the format data/save.py
// and collect/import_bundle.py expect. Paste into the browser console (or a browser
// automation tool) on a page view sorted by total impressions, e.g.
//   https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=GB
//     &search_type=page&view_all_page_id=<PAGE_ID>
//     &sort_data[mode]=total_impressions&sort_data[direction]=desc
// then call adsagentExtract({...}). Each call is also kept in the tab's window.name,
// so a whole collection session downloads as one file with adsagentDownload().
// window.name, not localStorage: the Ad Library cleared localStorage between page
// loads during the 2026-12-01 collection, and window.name survives same-site
// navigation in one tab. Written 2026-12-01; the 2026-11-23 collection used an
// earlier, unrecorded extraction (see collect/README.md for the differences).
function adsagentExtract({ brand, market, page, pageId, n, promptKeys = ['prompt'] }) {
  const CTAS = ['learn more', 'sign up', 'install now', 'see details', 'download', 'shop now',
    'get started', 'subscribe', 'contact us', 'apply now', 'get quote', 'book now', 'watch more'];
  const MAX = 300; // characters of ad text kept; the CTA button is always kept
  const clean = (s) => s.replace(/\u200b/g, '').trim();
  const cnt = (document.body.innerText.match(/~?[\d,.]+K? results?/) || ['0 results'])[0];
  const leaves = [...document.querySelectorAll('div,span')].filter(
    (e) => e.children.length === 0 && /^Library ID: \d+$/.test(clean(e.innerText || '')));
  const ads = [];
  for (const leaf of leaves) {
    // The card is the largest ancestor that still holds exactly one Library ID.
    let c = leaf;
    while (c.parentElement && (c.parentElement.innerText.match(/Library ID:/g) || []).length === 1) c = c.parentElement;
    let lines = c.innerText.split('\n').map(clean).filter(Boolean);
    // On a page with one card, the card's outermost ancestor also holds the page footer.
    const footer = lines.indexOf('System status');
    if (footer > -1) lines = lines.slice(0, footer);
    const id = clean(leaf.innerText).replace('Library ID: ', '');
    const started = lines.find((l) => l.startsWith('Started running on'));
    const nadsLine = lines.map((l) => l.match(/^(\d+) ads use this creative and text$/)).find(Boolean);
    const si = lines.findIndex((l) => l.startsWith('Sponsored'));
    let video = null;
    const parts = [];
    for (const l of lines.slice(si + 1)) {
      const v = l.match(/^\d+:\d{2} \/ (\d+:\d{2})$/); // video player "0:00 / 0:15"
      if (v) { video = v[1]; continue; }
      parts.push(l);
    }
    let text = parts.join(' | ');
    let truncated = false;
    if (text.length > MAX) {
      const last = parts[parts.length - 1] || '';
      const keep = CTAS.includes(last.toLowerCase()) ? ' | ' + last : '';
      text = text.slice(0, MAX - keep.length).trimEnd() + keep;
      truncated = true;
    }
    // Destination: the first outbound link that isn't a social profile (creator ads also
    // link the creator's Instagram).
    const SOCIAL = /(^|\.)(instagram\.com|facebook\.com|threads\.net|tiktok\.com|x\.com|twitter\.com)$/;
    const outbound = [...c.querySelectorAll('a[href]')].map((a) => {
      try { const u = new URL(a.href); return u.hostname === 'l.facebook.com' ? u.searchParams.get('u') : null; } catch (e) { return null; }
    }).filter(Boolean);
    const dest = outbound.find((h) => { try { return !SOCIAL.test(new URL(h).hostname); } catch (e) { return false; } }) || outbound[0];
    let link = null;
    try {
      const d = dest ? new URL(dest) : null;
      if (d) {
        const prompt = promptKeys.map((k) => d.searchParams.get(k)).find((v) => v);
        link = {
          host: d.hostname.replace(/^www\./, ''), path: d.pathname,
          camp: d.searchParams.get('utm_campaign'), cont: d.searchParams.get('utm_content'),
          prompt: prompt ? prompt.slice(0, 100) : null,
          keys: [...d.searchParams.keys()].join(','),
        };
      }
    } catch (e) { /* destination is not a URL */ }
    ads.push({
      id, start: started ? started.replace('Started running on ', '') : null,
      multi: lines.includes('This ad has multiple versions'), nads: nadsLine ? +nadsLine[1] : null,
      adv: si > 0 ? lines[si - 1] : null, video, imgs: c.querySelectorAll('img').length,
      text, text_truncated: truncated, link,
    });
  }
  const out = {
    brand, market, page, page_id: pageId, collected: new Date().toLocaleDateString('en-CA'),
    sort: 'total_impressions desc', cnt, url: location.href, loaded: ads.length, ads: ads.slice(0, n),
  };
  const key = `${brand}/${market}/${page}`;
  const state = adsagentState();
  state.bundle = state.bundle || {};
  state.bundle[key] = out;
  window.name = JSON.stringify(state);
  return { key, cnt, loaded: ads.length, kept: out.ads.length,
    warn: out.ads.length < n && ads.length < parseInt(cnt.replace(/\D/g, '') || '0') ? 'scroll to load more cards, then rerun' : null,
    first: out.ads.slice(0, 3).map((a) => [a.id, a.adv, a.text.slice(0, 40)]) };
}

function adsagentState() {
  try { return JSON.parse(window.name || '{}'); } catch (e) { return {}; }
}

function adsagentDownload() {
  const data = JSON.stringify(adsagentState().bundle || {});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([data], { type: 'application/json' }));
  a.download = `adsagent-bundle-${new Date().toLocaleDateString('en-CA')}.json`;
  a.click();
  return { keys: Object.keys(JSON.parse(data)), bytes: data.length };
}

// Keep the source in window.name too, so after each navigation one line reloads it:
//   (0, eval)(JSON.parse(window.name).src)
(() => {
  const state = adsagentState();
  state.src = [adsagentExtract, adsagentState, adsagentDownload].map(String).join('\n\n');
  window.name = JSON.stringify(state);
})();
