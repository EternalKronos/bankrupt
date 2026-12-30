/* Reglas puras de cada juego, sin gráficos: se pueden simular fuera de la página */
const Rules = (() => {
  /* DOMINÓ: árbol de 14 timbres (1-2, 3-6, 7-14). A cada uno se llega por un puente con su probabilidad; pagan según lo difícil que es llegar. */
  const D = {
    MODES: { calma: [.62, .82], viva: [.42, .66], loca: [.20, .48] }, up: i => (i - 1) >> 1, kids: i => i < 7 ? [2 * i + 1, 2 * i + 2] : [], level: i => i < 1 ? 0 : i < 3 ? 1 : i < 7 ? 2 : 3,
    route(i) { const r = []; while (i > 0) { r.unshift(i); i = D.up(i); } return r; },
    make(mode, rnd = Math.random) { const [a, b] = D.MODES[mode], p = [1], q = [1], pay = [0]; for (let i = 1; i < 15; i++) { p[i] = Math.round((a + rnd() * (b - a)) * 100) / 100; q[i] = q[D.up(i)] * p[i]; const x = .89 / q[i]; pay[i] = x < 3 ? Math.round(x * 20) / 20 : x < 10 ? Math.round(x * 10) / 10 : Math.round(x); } return { mode, p, q, pay }; },
    /* premio sorpresa del timbre: x5 en 1 de cada 200, x2 en 1 de cada 20 */
    bonus: (rnd = Math.random) => { const x = rnd(); return x < .005 ? 5 : x < .055 ? 2 : 1; },
    under: (i, a) => { while (i > a) i = D.up(i); return i == a; },
    /* lo que vale ahora mismo lo que queda vivo, si se vende */
    sell(t, bets, alive) { let v = 0; for (const k in bets) { const a = alive.find(n => n != +k && D.under(+k, n)); if (a !== undefined) v += bets[k] * t.pay[k] * t.q[k] / t.q[a]; } return v * .97; },
    odds(t, bets, n = 1500) { const S = Object.values(bets).reduce((a, b) => a + b, 0); if (!S) return { win: 0, max: 0, some: 0 }; let w = 0, s = 0; for (let i = 0; i < n; i++) { const on = [true]; let g = 0; for (let k = 1; k < 15; k++) { on[k] = on[D.up(k)] && Math.random() < t.p[k]; if (on[k] && bets[k]) g += bets[k] * t.pay[k]; } if (g > S) w++; if (g > 0) s++; } return { win: w / n, some: s / n, max: Object.entries(bets).reduce((a, [k, v]) => a + v * t.pay[k], 0) }; }
  };
  /* PARARRAYOS: 5x5 tejados. El rayo salta entre vecinos; en tus antenas suma cada vez más; si se apaga, se lo lleva. */
  const P = {
    N: 5, MAX: 6, die: n => Math.min(.4, .06 + .02 * (n - 1)), PAY: [1.2, 2.1, 3.3, 5, 7.5, 10], W: 3,
    near: c => { const x = c % 5, y = c / 5 | 0, o = []; for (let i = -1; i < 2; i++)for (let j = -1; j < 2; j++)if ((i || j) && x + i >= 0 && x + i < 5 && y + j >= 0 && y + j < 5) o.push((y + j) * 5 + x + i); return o; },
    cloud: (rnd = Math.random) => (1 + (rnd() * 3 | 0)) * 5 + 1 + (rnd() * 3 | 0),
    under: c => [c, ...P.near(c)],
    pick(list, rods, rnd = Math.random) { const w = list.map(c => rods.has(c) ? P.W : 1); let x = rnd() * w.reduce((a, b) => a + b, 0); for (let i = 0; i < list.length; i++)if ((x -= w[i]) <= 0) return list[i]; return list[list.length - 1]; },
    /* probabilidad de que el siguiente salto apague el rayo, dé en antena o en tejado vacío */
    ahead(cur, seen, n, rods) { const o = P.near(cur).filter(c => !seen.has(c)); if (!o.length) return null; const d = P.die(n), w = o.map(c => rods.has(c) ? P.W : 1), s = w.reduce((a, b) => a + b, 0), r = o.reduce((a, c, i) => a + (rods.has(c) ? w[i] : 0), 0); return { die: d, rod: (1 - d) * r / s, empty: (1 - d) * (1 - r / s) }; },
    /* de cada 100 rayos, cuántos tocan al menos una antena */
    touch(cl, rods, t = 1500) { let h = 0; for (let i = 0; i < t; i++) { let c = P.pick(P.under(cl), rods), seen = new Set([c]), n = 1; for (;;) { if (rods.has(c)) { h++; break; } const x = P.next(c, seen, n, rods); if (x === null || x < 0) break; c = x; seen.add(c); n++; } } return h / t; },
    /* siguiente salto: casilla, -1 si se apaga, null si no queda a dónde ir */
    next(cur, seen, n, rods, rnd = Math.random) { const o = P.near(cur).filter(c => !seen.has(c)); if (!o.length) return null; return rnd() < P.die(n) ? -1 : P.pick(o, rods, rnd); }
  };
  return { D, P };
})();
if (typeof module != 'undefined') module.exports = Rules;
