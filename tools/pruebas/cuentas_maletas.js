// Cuentas de Sin dueño: lo que vuelve de cada moneda puesta según cómo se juegue.  node tools/pruebas/cuentas_maletas.js 300000
const fs = require('fs'), U = new Function(fs.readFileSync(__dirname + '/../../juego/rules.js', 'utf8') + ';return Rules.U')(), N = +process.argv[2] || 200000, rnd = Math.random;
/* c: hasta qué parte del valor medio se sigue pujando; duda: cuánto más se aguanta si el rival ha dudado; of: qué se hace con la oferta */
function juega(tipo, c, duda, of) {
  const l = U.lote(tipo), E = U.media(l), r = U.sala(l); let p = 1, ult = -1;
  for (;;) { const s = U.sube(r, p + U.PASO, ult); if (!s) break; ult = s.i; p += U.PASO; if (p + U.PASO > E * (c + (s.duda ? duda : 0))) return [0, U.SENAL, 0, 0]; p += U.PASO; }
  const o = U.oferta(l), v = of == 'si' || of == 'lista' && o.x > U.una(l.o[o.i]); let w = 0; l.o.forEach((b, i) => w += i == o.i && v ? o.x : U.abre(b).v); return [w, p, 1, w > p ? 1 : 0];
}
for (const tipo of ['calma', 'viva', 'loca']) for (const [c, d, of] of [[9, 0, 'no'], [9, 0, 'si'], [9, 0, 'lista'], [.8, 0, 'no'], [.95, 0, 'lista'], [1, 0, 'lista'], [1.05, 0, 'lista'], [1.1, 0, 'lista'], [1.15, 0, 'lista'], [1, .1, 'lista'], [1.05, .1, 'lista'], [1.1, .1, 'lista']]) {
  let W = 0, S = 0, g = 0, k = 0, W2 = 0, mx = 0; for (let i = 0; i < N; i++) { const [w, s, q, z] = juega(tipo, c, d, of); W += w; S += s; g += q; k += z; W2 += (w - s) ** 2; mx = Math.max(mx, w / s); }
  console.log(tipo.padEnd(6), `aguanta ${c}+${d}`.padEnd(16), of.padEnd(6), 'vuelve', (W / S * 100).toFixed(2), '±', (Math.sqrt(W2 / N) / (S / N) / Math.sqrt(N) * 100).toFixed(2), 'por partida', ((W - S) / N * 100).toFixed(2), 'se la lleva', (g / N * 100).toFixed(0), 'gana dinero', (k / g * 100).toFixed(0), 'puesto', (S / N).toFixed(2), 'máx ×' + mx.toFixed(0));
}
/* lo mismo con fichas enteras, tal como lo juega la mesa: con salidas pequeñas el redondeo cuenta */
for (const n of [10, 13, 17, 50]) for (const c of [9, 1.1]) { let W = 0, S = 0; for (let i = 0; i < N * 2; i++) { const l = U.lote(['calma', 'viva', 'loca'][i % 3]), E = U.media(l), r = U.sala(l), st = Math.max(1, Math.round(n * U.PASO)); let p = n, ult = -1, out = 0; for (;;) { const s = U.sube(r, (p + st) / n, ult); if (!s) break; ult = s.i; p += st; if ((p + st) / n > E * c) { out = 1; break; } p += st; } if (out) { S += Math.max(1, Math.round(n * U.SENAL)); continue; } let w = 0; l.o.forEach(b => w += n * U.abre(b).v); W += Math.round(w); S += p; } console.log('salida', n, 'aguanta', c, 'vuelve', (W / S * 100).toFixed(2)); }
