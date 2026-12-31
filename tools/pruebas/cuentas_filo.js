/* Al filo: reparto de premios y margen de la mesa jugando de muchas maneras.  node tools/pruebas/cuentas_filo.js [carreras] */
const A = require('../../juego/rules.js').A, N = +process.argv[2] || 20000, r = Math.random, est = {}, f2 = x => (x * 100).toFixed(1);
const mete = (e, a, w) => { const q = est[e] || (est[e] = { a: 0, w: 0, w2: 0, n: 0 }); q.a += a; q.w += w; q.w2 += (w - a) ** 2; q.n++; };
const ini = Array(11).fill(0), hit = Array(11).fill(0), lo = Array(11).fill(9e9), hi = Array(11).fill(0); let m2 = [0, 0, 0], peor = 1, mejor = 0;
for (let t = 0; t < N; t++) {
  const c = A.nueva(); let p = A.prob(c), P = [p]; p.forEach((x, k) => { ini[k] += x; const y = A.pay(x); if (y) { lo[k] = Math.min(lo[k], y); hi[k] = Math.max(hi[k], y); const e = x * y; peor = Math.min(peor, e); mejor = Math.max(mejor, e); } });
  const todas = [], ll = []; /* todas: cada apuesta posible en cada parada */
  for (let n = 0; n < 3; n++) { if (n) { p = A.prob(c); P.push(p); } p.forEach((x, k) => { const y = A.pay(x); if (y) { todas.push({ e: 'parada ' + n + (k < 5 ? ' gana' : k < 10 ? ' cae' : ' todos'), k, x: y, n: 1 }); mejor = Math.max(mejor, x * y); peor = Math.min(peor, x * y); } });
    if (n == 2 && t % 2) { /* con llave: la mejor vuelta para una apuesta hecha en la primera parada */ const k = r() * 10 | 0, y = A.pay(P[0][k]); if (y) { const b = [{ k, n: 100, x: y }], o = [0, 1, 2, 3, 4].map(i => A.llave(c, b, p, i)).map((q, i) => q && { ...q, i }).filter(Boolean).sort((a, b) => b.g - a.g)[0]; if (o && o.g > 0) { c.extra = o.i; ll.push({ k, x: y, cost: o.cost, now: A.vale(b, p) }); todas.length = 0; } } }
    A.corre(c); }
  const w = A.gana(c); for (let k = 0; k < 11; k++) if (A.acierta(c, k)) { if (t % 2 == 0) hit[k] += 2; }
  for (const q of todas) mete(q.e, 1, A.acierta(c, q.k) ? q.x : 0); for (const q of ll) mete('llave (por lo que añade)', q.cost, (A.acierta(c, q.k) ? 100 * q.x : 0) - q.now);
}
const N0 = i => i < 5 ? A.NOM[i] + ' gana' : i < 10 ? A.NOM[i - 5] + ' cae' : 'todos'; ini.forEach((x, k) => console.log(N0(k).padEnd(14), 'calculado', f2(x / N), 'salido', f2(hit[k] / N), 'paga de', lo[k], 'a', hi[k]));
console.log('devuelve por apuesta entre', f2(peor), 'y', f2(mejor)); for (const e in est) { const q = est[e]; console.log(e.padEnd(26), 'devuelve', f2(q.w / q.a), '±', f2(Math.sqrt(q.w2) / q.a * 2)); }
