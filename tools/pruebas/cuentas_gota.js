// Ejemplo de cuentas: cuánto devuelve La gota apostando al azar, con una jarra y pidiendo siempre otra. Da la media y su margen de error.
// node tools/pruebas/cuentas_gota.js [mesas]     Con premios de x100 hacen falta muchas mesas para fiarse: mira el margen antes de sacar conclusiones
const { G } = require('../../juego/rules.js'), M = +process.argv[2] || 3000, A = [[], []];
for (let r = 0; r < M; r++) {
  const t = G.mesa(), pay = G.odds(t).map(G.pay), sp = G.split(t); let a = [0, 0], b = [0, 0];
  for (let k = 0; k < 60; k++) {
    const bets = {}, n = 1 + Math.floor(Math.random() * 4); for (let j = 0; j < n; j++) { const i = Math.floor(Math.random() * 15); bets[i] = (bets[i] || 0) + 100; }
    const s = n * 100, val = f => Object.keys(bets).reduce((x, i) => x + (f[i] >= 1 ? bets[i] * pay[i] : 0), 0); let f = G.echa(G.jarra(Math.random()), sp); a[0] += s; a[1] += val(f);
    if (k < 8) { let st = s, vivo = true; for (let q = 1; q < 3; q++) { const o = G.otra(t, f, bets, pay, q); if (!o) break; st += o.cost; if (Math.random() < o.q) { vivo = false; break; } f = G.echa(G.jarra(Math.random(), q), sp, f); } b[0] += st; b[1] += vivo ? val(f) : 0; }
  }
  A[0].push(a); A[1].push(b);
}
A.forEach((l, i) => { const S = l.reduce((x, q) => x + q[0], 0), W = l.reduce((x, q) => x + q[1], 0), m = W / S, e = Math.sqrt(l.reduce((x, q) => x + (q[1] - m * q[0]) ** 2, 0)) / S; console.log(['una jarra', 'siempre otra'][i], (m * 100).toFixed(1) + ' % ±', (2 * e * 100).toFixed(1)); });
