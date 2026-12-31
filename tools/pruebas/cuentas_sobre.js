// Qué toca en el sobre diario: cuántas veces sale cada nivel, cuántos toques dura y cuánto da de media.  node tools/pruebas/cuentas_sobre.js
const { O } = require('../../juego/rules.js'), N = 400000, n = [0, 0, 0, 0, 0, 0], t = {}, m = []; let T = 0;
for (let i = 0; i < N; i++) { const o = O.nuevo(); while (!o.a) O.toca(o); n[o.n]++; t[o.t] = (t[o.t] || 0) + 1; T += o.m; m.push(o.m); if (o.t < 2 || !o.m) throw 'mal'; }
m.sort((a, b) => a - b); console.log(O.NIVEL.map((x, i) => `${x} ${(n[i] / N * 100).toFixed(1)} %`).join(' · ')); console.log('toques', Object.entries(t).filter(x => x[1] > N / 500).map(([k, v]) => `${k}: ${(v / N * 100).toFixed(0)} %`).join('  ')); console.log('media', Math.round(T / N), 'mediana', m[N / 2]);
