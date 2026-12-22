// The Anthropic key from Vercel's settings. The app's variable is ANTHROPIC_API_KEY; newer keys were also saved in
// Vercel under the names "bandiecoot" and "Anthropic", so those are read too and the first one Anthropic accepts is used.
const clean = (v) => String(v || '').replace(/[\s\u200b\ufeff]+/g, '').replace(/^["']+|["']+$/g, '');
const NAMES = ['ANTHROPIC_API_KEY', 'bandiecoot', 'BANDIECOOT', 'Anthropic', 'ANTHROPIC'];
const keys = () => NAMES.map((n) => ({ n, k: clean(process.env[n]) })).filter((x) => x.k.startsWith('sk-ant-'));
let good = null;   // the name that worked last time, remembered while this server instance lives

export function apiKey() {
  const all = keys();
  return (all.find((x) => x.n === good) || all[0] || { k: '' }).k;
}
/** A harmless description of the keys for error messages: which variable, its length and its two ends. */
export function keyHint() {
  const all = keys();
  return all.length ? all.map((x) => `${x.n}: ${x.k.length} huruf, ${x.k.slice(0, 13)}…${x.k.slice(-4)}`).join(' | ') : 'tidak ada kunci sk-ant- di Vercel';
}
/** Calls the Messages API, trying each stored key (as x-api-key, then as a Bearer token) until one is accepted. */
export async function claudeFetch(opts) {
  const url = 'https://api.anthropic.com/v1/messages', all = keys();
  all.sort((a, b) => (b.n === good) - (a.n === good));
  let last = null;
  for (const { n, k } of all) {
    const base = { ...opts.headers }; delete base['x-api-key'];
    for (const auth of [{ 'x-api-key': k }, { Authorization: `Bearer ${k}` }]) {
      if (auth.Authorization && k.startsWith('sk-ant-api')) continue;
      const r = await fetch(url, { ...opts, headers: { ...base, ...auth } });
      if (r.status !== 401) { good = n; return r; }
      last = r;
    }
  }
  return last || new Response(JSON.stringify({ error: { message: 'no API key set' } }), { status: 401 });
}
