// The Anthropic key from Vercel's settings, cleaned of what a phone paste tends to add (spaces, a line break, quotes).
export function apiKey() {
  return String(process.env.ANTHROPIC_API_KEY || '').replace(/[\s\u200b\ufeff]+/g, '').replace(/^["']+|["']+$/g, '');
}
/** A harmless description of the key for error messages: its length and its two ends, the way the Anthropic console shows a key. */
export function keyHint() {
  const raw = String(process.env.ANTHROPIC_API_KEY || ''), k = apiKey();
  if (!k) return 'kunci kosong';
  return `kunci ${k.length} huruf, ${k.slice(0, 13)}…${k.slice(-4)}${raw !== k ? ', ada spasi/kutip yang dibuang' : ''}${k.startsWith('sk-ant-') ? '' : ', TIDAK diawali sk-ant-'}`;
}

/**
 * Calls the Messages API. Standard keys (sk-ant-api…) go in the x-api-key header. If a different kind of
 * sk-ant- credential is rejected there, it is tried once more as a Bearer token before giving up.
 */
export async function claudeFetch(opts) {
  const url = 'https://api.anthropic.com/v1/messages';
  const r = await fetch(url, opts);
  if (r.status !== 401 || apiKey().startsWith('sk-ant-api')) return r;
  const headers = { ...opts.headers, Authorization: `Bearer ${apiKey()}` };
  delete headers['x-api-key'];
  const r2 = await fetch(url, { ...opts, headers });
  return r2.status === 401 ? r : r2;
}
