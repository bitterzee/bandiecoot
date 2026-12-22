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
