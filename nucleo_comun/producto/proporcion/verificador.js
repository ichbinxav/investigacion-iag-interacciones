// Segundo verificador, escrito aparte del de Python: monta la matriz por columnas y usa BigInt.
// uso: node verificador.js problema.json certificado.json   |   node verificador.js --lote pares.jsonl
const fs = require('fs'), H = require('crypto');
const sha = b => H.createHash('sha256').update(b).digest();
const no = m => { throw new Error(m) };
const I = (v, lo = -Number.MAX_SAFE_INTEGER, hi = Number.MAX_SAFE_INTEGER) => Number.isSafeInteger(v) && v >= lo && v <= hi ? v : no('entero');
const L_ = v => Array.isArray(v) ? v : no('lista');
function expande(p, r) {                      // -> [{terminos: [[i, peso]], minimo}] con todas las obligaciones como suma >= minimo
  const signo = (t, u, ch) => ch === '1' ? { t, m: BigInt(u) } : ch === '0' ? { t: t.map(([i, w]) => [i, -w]), m: 1n - BigInt(u) } : no('respuesta');
  if (p.tipo === 'ventanas') {
    I(p.ancho, 1, p.n); I(p.k); const m = p.n - p.ancho + 1; if (typeof r !== 'string' || r.length !== m) no('respuesta');
    return Array.from({ length: m }, (_, s) => signo(Array.from({ length: p.ancho }, (_, d) => [s + d, 1n]), p.k, r[s]));
  }
  if (p.tipo === 'umbrales') {
    if (typeof r !== 'string' || r.length !== L_(p.filas).length) no('respuesta');
    return p.filas.map((f, j) => { if (f.i.length !== f.w.length || new Set(f.i).size !== f.i.length) no('fila'); return signo(f.i.map((i, k) => [I(i, 0, p.n - 1), BigInt(I(f.w[k]))]), I(f.t), r[j]) });
  }
  if (p.tipo === 'argmax') {
    const K = L_(p.W).length; I(r, 0, K - 1); if (p.b.length !== K) no('modelo'); p.b.forEach(v => I(v));
    for (const f of p.W) { if (f.length !== p.n) no('modelo'); f.forEach(v => I(v)) }
    return p.W.map((f, q) => q === r ? null : { t: f.map((v, i) => [i, BigInt(p.W[r][i]) - BigInt(v)]), m: BigInt(p.b[q]) - BigInt(p.b[r]) + (q < r ? 1n : 0n) }).filter(Boolean);
  }
  no('tipo');
}
function lineal(p, c) {
  const n = I(p.n, 1, 1e7), uno = typeof p.dominio[0] === 'number', lo = i => (uno ? p.dominio : p.dominio[i])[0], hi = i => (uno ? p.dominio : p.dominio[i])[1];
  const co = typeof p.costes === 'number' ? Array(n).fill(p.costes) : p.costes; if (co.length !== n || (!uno && p.dominio.length !== n)) no('problema');
  for (let i = 0; i < n; i++) { I(co[i], 1); if (I(lo(i)) > I(hi(i))) no('dominio') }
  const x = Array(n).fill(null); let Q = 0;
  L_(c.leido).forEach((q, k) => {
    if (L_(q).length !== 2) no('lectura'); const i = I(q[0], 0, n - 1); if (x[i] !== null) no('repetida'); x[i] = BigInt(I(q[1], lo(i), hi(i))); Q += co[i];
    if ('raiz' in p) {
      if (c.ancla.length !== c.leido.length) no('ancla'); const [sal, cam] = c.ancla[k]; let prof = 0; while (2 ** prof < n) prof++; if (cam.length !== prof) no('camino');
      let h = sha(`h${i}|${q[1]}|${sal}`), j = i;
      for (const s of cam) { const b = Buffer.from(s, 'hex'); if (b.length !== 32) no('camino'); h = sha(Buffer.concat(j % 2 ? [Buffer.from('n'), b, h] : [Buffer.from('n'), h, b])); j = Math.floor(j / 2) }
      if (h.toString('hex') !== p.raiz) no('origen');
    }
  });
  const F = expande(p, c.respuesta), D = BigInt(I(c.suelo.den, 1)), S = BigInt(I(c.suelo.L, 0)), y = new Map();
  for (const q of L_(c.suelo.y)) { if (y.has(I(q[0], 0, F.length - 1))) no('peso repetido'); y.set(q[0], BigInt(I(q[1], 0))) }
  const col = Array(n).fill(0n); let valor = 0n;
  F.forEach((f, j) => {
    let peor = 0n, minNada = 0n; const yj = y.get(j) || 0n;
    for (const [i, w] of f.t) {
      const A = w * BigInt(lo(i)), B = w * BigInt(hi(i)), menor = A < B ? A : B, mayor = A < B ? B : A; minNada += menor;
      peor += x[i] === null ? menor : w * x[i]; col[i] += yj * ((x[i] === null ? mayor : w * x[i]) - menor);
    }
    if (peor < f.m) no('NO BASTA'); valor += yj * (f.m - minNada);
  });
  for (let i = 0; i < n; i++) { const e = col[i] - D * BigInt(co[i]); if (e > 0n) valor -= e }
  if (S > 0n && valor <= (S - 1n) * D) no('SUELO FALSO');
  return { basta: true, coste_leido: Q, suelo: Number(S) };
}
function riesgo(p, c) {
  const N = I(p.N, 1), n = I(p.n, 1, 1e6), [a, b] = p.riesgo.map(v => I(v, 0)), [da, db] = p.delta.map(v => I(v, 1)); if (a >= b || da >= db) no('problema');
  if (L_(c.registro).length !== n) no('tamaño'); let f = 0;
  c.registro.forEach((q, k) => { if (q.length !== 2 || BigInt(I(q[0])) !== BigInt('0x' + sha(`${p.semilla}|${k}`).toString('hex')) % BigInt(N)) no('sorteo'); f += I(q[1], 0, 1) });
  const m = BigInt(a) * BigInt(N) / BigInt(b) + 1n, B = BigInt(N), z = B - m; if (z < 0n) no('trivial');
  let s = 0n, comb = 1n; for (let k = 0; k <= f; k++) { s += comb * m ** BigInt(k) * z ** BigInt(n - k); comb = comb * BigInt(n - k) / BigInt(k + 1) }
  if (s * BigInt(db) > BigInt(da) * B ** BigInt(n)) no('NO BASTA');
  let u = 1n, v = 1n, k = 0; do { u *= z; v *= B; k++ } while (u * BigInt(db) > v * BigInt(da));
  return { basta: true, muestra: n, fallos: f, suelo_muestra: k };
}
function verifica(pb, cb) {
  try {
    const p = JSON.parse(pb), c = JSON.parse(cb); if (p.formato !== 'basta-problema/1' || c.formato !== 'basta-certificado/1') no('formato');
    if (c.problema_sha256 !== sha(pb).toString('hex')) no('otro problema'); return [true, (p.tipo === 'riesgo' ? riesgo : lineal)(p, c)];
  } catch (e) { return [false, e.message] }
}
const [a, b] = process.argv.slice(2);
if (a === '--lote') { const out = []; for (const l of fs.readFileSync(b, 'utf8').split('\n')) if (l) { const [p, c] = JSON.parse(l), t = process.hrtime.bigint(), r = verifica(p, c); out.push(JSON.stringify([...r, Number(process.hrtime.bigint() - t) / 1e6])) } console.log(out.join('\n')) }
else { const [ok, r] = verifica(fs.readFileSync(a), fs.readFileSync(b)); console.log(ok ? 'ACEPTADO' : 'RECHAZADO', JSON.stringify(r)); process.exit(ok ? 0 : 1) }
