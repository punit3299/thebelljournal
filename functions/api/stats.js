// GET /api/stats?days=30 — private numbers for the owner. Needs the passphrase saved as STATS_KEY.
import { setup } from './track.js';
const out = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } });
const hash = async s => new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)));
async function same(a, b) { const [x, y] = [await hash(a), await hash(b)]; let d = 0; for (let i = 0; i < x.length; i++) d |= x[i] ^ y[i]; return d === 0; }

export async function onRequestGet({ request: req, env }) {
  const missing = [!env.DB && 'database', !env.STATS_KEY && 'passphrase'].filter(Boolean);
  if (missing.length) return out({ error: 'setup', missing }, 503);
  if (env.STATS_KEY.length < 12) return out({ error: 'setup', missing: ['longer passphrase'] }, 503);
  if (!await same((req.headers.get('authorization') || '').replace(/^Bearer /, ''), env.STATS_KEY)) return out({ error: 'key' }, 401);
  const n = [7, 30, 90].includes(+new URL(req.url).searchParams.get('days')) ? +new URL(req.url).searchParams.get('days') : 30;
  const day = k => new Date(Date.now() + 19800000 - k * 86400000).toISOString().slice(0, 10);
  const read = () => env.DB.batch([
    env.DB.prepare("SELECT day, kind, n FROM counts WHERE day >= ? AND kind IN ('view','visitor','sec') ORDER BY day").bind(day(2 * n - 1)),
    env.DB.prepare("SELECT kind, label, SUM(n) AS n FROM counts WHERE day >= ? AND kind NOT IN ('view','visitor','sec') GROUP BY kind, label ORDER BY n DESC").bind(day(n - 1)),
    env.DB.prepare("SELECT SUM(n) AS n FROM counts WHERE kind = 'click' AND day >= ? AND day < ?").bind(day(2 * n - 1), day(n - 1)),
    env.DB.prepare("SELECT MIN(day) AS d FROM counts"),
  ]);
  let r; try { r = await read(); } catch (x) { if (!/no such table/i.test(String(x))) return out({ error: 'database' }, 500); await setup(env.DB); r = await read(); }
  return out({ days: n, from: day(n - 1), to: day(0), daily: r[0].results, groups: r[1].results, prevClicks: r[2].results[0]?.n || 0, since: r[3].results[0]?.d || null });
}
