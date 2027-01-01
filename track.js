/* Anonymous counts for the owner's stats page: no cookies, no identifier, nothing typed or personal is sent. */
(() => {
  const ok = /^(thebelljournal\.pages\.dev|localhost|127\.0\.0\.1)$/.test(location.hostname);
  let off = navigator.webdriver || navigator.doNotTrack === '1' || navigator.globalPrivacyControl;
  try { off = off || localStorage.getItem('bj-nocount') === '1'; } catch {}
  if (!ok || off) return;
  const send = o => { try { const b = JSON.stringify(o); if (!(navigator.sendBeacon && navigator.sendBeacon('/api/track', b))) fetch('/api/track', { method: 'POST', body: b, keepalive: true }); } catch {} };
  const market = () => document.querySelector('.tab[aria-selected="true"]')?.dataset.m;
  const from = () => {
    const s = (new URLSearchParams(location.search).get('s') || '').toLowerCase();
    if (/^[a-z]{2,15}$/.test(s)) return s;
    try { const h = new URL(document.referrer).hostname.replace(/^(www|m|l|lm)\./, ''); return h === location.hostname ? 'direct' : h; } catch { return 'direct'; }
  };
  const first = market(), markets = new Set([first]), seen = new Set();
  let q = { seen: [], market: [], click: [] }, total = 0, sent = 0, since = document.hidden ? 0 : Date.now(), last = Date.now();
  send({ t: 'open', m: first, ref: from() });

  const mark = x => { if (!seen.has(x)) { seen.add(x); q.seen.push(x); } };
  // reading time: only while the page is visible and the reader has touched, scrolled or moved in the last minute
  const tick = () => { const now = Date.now(); if (since) { total += Math.max(0, Math.min(now, last + 60000) - since) / 1000; since = now; } if (total >= 30) mark('30s'); };
  for (const ev of ['scroll', 'pointerdown', 'pointermove', 'keydown', 'touchstart']) addEventListener(ev, () => { const now = Date.now(); if (now - last > 60000) { tick(); since = document.hidden ? 0 : now; } last = now; }, { passive: true });
  setInterval(tick, 5000);

  const names = { 'h-open': 'market', 'h-sx': 'news', 'h-cues': 'cues', 'h-tl': 'calendar', 'h-ipo': 'ipo', 'h-use': 'guide' };
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) mark(names[e.target.id]); }));
    for (const id in names) { const h = document.getElementById(id); if (h) io.observe(h); }
  }
  document.addEventListener('click', e => {
    const a = e.target.closest?.('a[href^="https://"]'), tab = e.target.closest?.('.tab');
    if (tab && !markets.has(tab.dataset.m)) { markets.add(tab.dataset.m); q.market.push(tab.dataset.m); }
    if (!a) return;
    const nm = a.closest('.stk li')?.querySelector('.nm')?.firstChild?.textContent || a.closest('.ipoc')?.querySelector('h3')?.textContent;
    q.click.push((nm ? nm.trim() : 'Source list').slice(0, 60));
  }, true);

  const flush = () => {
    tick(); const sec = Math.round(total - sent);
    if (sec < 1 && !q.seen.length && !q.market.length && !q.click.length) return;
    sent += sec; send({ t: 'more', sec, ...q }); q = { seen: [], market: [], click: [] };
  };
  setInterval(() => { if (!document.hidden) flush(); }, 15000); // in case the browser drops the last message on exit
  document.addEventListener('visibilitychange', () => { if (document.hidden) { flush(); since = 0; } else { last = Date.now(); since = last; } });
  addEventListener('pagehide', flush);
})();
