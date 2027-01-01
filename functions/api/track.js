// POST /api/track — counts anonymous interactions. No cookies, no stored IP address, no visitor profile.
// Needs a D1 database bound as DB. Without it, every call is quietly ignored so the site never breaks.
const KINDS = { seen: new Set(['market', 'news', 'cues', 'calendar', 'ipo', 'guide', '30s']), m: new Set(['in', 'us']) };
const BOT = /bot|crawl|spider|slurp|headless|preview|lighthouse|monitor|curl|wget|python|axios/i;
const LABEL = /^[\p{L}\p{N}][\p{L}\p{N}\p{M} .,&'’()+\/-]{0,59}$/u;
const REF = /^[a-z0-9][a-z0-9.-]{1,39}$/;
const MAX_LABELS = 80; // distinct clicked names kept per day

const done = () => new Response(null, { status: 204, headers: { 'cache-control': 'no-store' } });
const ist = (d = new Date()) => { const x = new Date(d.getTime() + 19800000).toISOString(); return { day: x.slice(0, 10), hour: x.slice(11, 13) }; };

export async function setup(DB) {
  await DB.batch([
    DB.prepare('CREATE TABLE IF NOT EXISTS counts (day TEXT NOT NULL, kind TEXT NOT NULL, label TEXT NOT NULL, n INTEGER NOT NULL, PRIMARY KEY (day, kind, label)) WITHOUT ROWID'),
    DB.prepare('CREATE TABLE IF NOT EXISTS today (day TEXT NOT NULL, code TEXT NOT NULL, PRIMARY KEY (day, code)) WITHOUT ROWID'),
  ]);
}

async function dayCode(req, day, key) { // one-way code that changes every day; only used to avoid counting one reader twice
  const raw = [day, req.headers.get('cf-connecting-ip') || '', req.headers.get('user-agent') || ''].join('|');
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(key), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const h = new Uint8Array(await crypto.subtle.sign('HMAC', k, new TextEncoder().encode(raw)));
  return [...h.slice(0, 10)].map(b => b.toString(16).padStart(2, '0')).join('');
}

async function record(ctx, e) {
  const { request: req, env } = ctx, DB = env.DB, { day, hour } = ist();
  const add = [], put = (kind, label, n = 1) => add.push([kind, label, n]);
  if (e.t === 'open') {
    put('view', 'all'); put('hour', hour);
    put('device', /mobi|android|iphone|ipad/i.test(req.headers.get('user-agent') || '') ? 'Phone or tablet' : 'Computer');
    put('country', /^[A-Z]{2}$/.test(req.cf?.country || '') ? req.cf.country : 'Unknown');
    put('ref', REF.test(e.ref || '') ? e.ref : 'direct');
    if (KINDS.m.has(e.m)) put('market', e.m);
    if (env.STATS_KEY) {
      const r = await DB.prepare('INSERT OR IGNORE INTO today (day, code) VALUES (?, ?)').bind(day, await dayCode(req, day, env.STATS_KEY)).run();
      if (r.meta.changes) {
        put('visitor', 'all');
        ctx.waitUntil(DB.prepare('DELETE FROM today WHERE day < ?').bind(day).run().catch(() => {}));
      }
    }
  } else if (e.t === 'more') {
    const s = Math.round(Number(e.sec)); if (s > 0) put('sec', 'all', Math.min(s, 900));
    for (const x of new Set((Array.isArray(e.seen) ? e.seen : []).slice(0, 10))) if (KINDS.seen.has(x)) put('seen', x);
    for (const x of new Set((Array.isArray(e.market) ? e.market : []).slice(0, 2))) if (KINDS.m.has(x)) put('market', x);
    const clicks = (Array.isArray(e.click) ? e.click : []).slice(0, 15).filter(x => typeof x === 'string' && LABEL.test(x));
    if (clicks.length) {
      const have = new Set((await DB.prepare("SELECT label FROM counts WHERE day = ? AND kind = 'click'").bind(day).all()).results.map(r => r.label));
      for (const c of clicks) { const l = have.has(c) || have.size < MAX_LABELS ? c : 'Other'; have.add(l); put('click', l); }
    }
  }
  if (add.length) await DB.batch(add.map(([k, l, n]) =>
    DB.prepare('INSERT INTO counts (day, kind, label, n) VALUES (?1, ?2, ?3, ?4) ON CONFLICT (day, kind, label) DO UPDATE SET n = n + ?4').bind(day, k, l, n)));
}

export async function onRequestPost(ctx) {
  const { request: req, env } = ctx;
  try {
    if (!env.DB || BOT.test(req.headers.get('user-agent') || 'bot')) return done();
    if (req.headers.get('origin') !== new URL(req.url).origin) return done();
    const body = await req.text(); if (body.length > 3000) return done();
    const e = JSON.parse(body); if (!e || typeof e !== 'object') return done();
    try { await record(ctx, e); }
    catch (x) { if (!/no such table/i.test(String(x))) throw x; await setup(env.DB); await record(ctx, e); }
  } catch { /* statistics must never cause an error for a reader */ }
  return done();
}
