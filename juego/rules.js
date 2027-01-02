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
  /* ---------------- La gota ----------------
     Quince copas en piramide: 0 arriba, luego 1-2, 3-5, 6-9 y 10-14. La jarra trae una cantidad al azar; lo que rebosa de una copa cae a las dos de debajo. */
  const G = {
    ROWS: 5, row: i => Math.floor((Math.sqrt(8 * i + 1) - 1) / 2), at: (r, c) => r * (r + 1) / 2 + c, kids: i => { const r = G.row(i); return r > 3 ? [] : [i + r + 1, i + r + 2]; },
    /* cantidad de la jarra (en copas) para un numero al azar entre 0 y 1; de vez en cuando viene casi vacía. n = 0 es la primera; las siguientes traen menos */
    jarra(u, n = 0) { if (!n) { if (u < .06) return .25 + u * 11; u = (u - .06) / .94; } const z = G.normal(Math.min(.9995, Math.max(.0005, u))); return Math.min(46, Math.max(n ? .3 : .55, (n ? 2.3 : 5.2) * Math.exp(z * (n ? .75 : .74)))); },
    normal(p) { const t = Math.sqrt(-2 * Math.log(p < .5 ? p : 1 - p)), z = t - (2.515517 + .802853 * t + .010328 * t * t) / (1 + 1.432788 * t + .189269 * t * t + .001308 * t * t * t); return p < .5 ? -z : z; },
    /* copas torcidas: de -1 (se vence a la izquierda) a 1 (a la derecha) */
    mesa(rnd = Math.random) { return Array.from({ length: 10 }, () => rnd() < .45 ? 0 : (rnd() < .5 ? -1 : 1) * (.45 + rnd() * .55)); },
    split: (t, rnd = Math.random) => t.map(q => Math.min(.86, Math.max(.14, .5 + q * .2 + (rnd() - .5) * .14))),
    /* reparte v copas de liquido sobre lo que ya habia. Devuelve lo que ha pasado por cada copa (1 = llena) */
    echa(v, sp, was) { const a = new Array(15).fill(0); let o = 0; a[0] = v; const f = new Array(15); for (let i = 0; i < 15; i++) { const w = was ? was[i] : 0, t = w + a[i]; f[i] = Math.min(1, t); const x = Math.max(0, t - 1); if (i < 10) { const k = G.kids(i); a[k[0]] += x * (1 - sp[i]); a[k[1]] += x * sp[i]; } else o += x; } f.spill = o; return f; },
    /* lo que ha rebosado ya de cada copa */
    over(v, sp, was) { const a = new Array(15).fill(0), x = new Array(15).fill(0); a[0] = v; for (let i = 0; i < 15; i++) { x[i] = Math.max(0, (was ? was[i] : 0) + a[i] - 1); if (i < 10) { const k = G.kids(i); a[k[0]] += x[i] * (1 - sp[i]); a[k[1]] += x[i] * sp[i]; } } return x; },
    /* de cada cien veces, cuántas acaba llena cada copa */
    odds(t, was, n = 0, N = 6000, rnd = Math.random) { const p = new Array(15).fill(0); for (let i = 0; i < N; i++) { const f = G.echa(G.jarra((i + rnd()) / N, n), G.split(t, rnd), was); for (let k = 0; k < 15; k++) if (f[k] >= 1) p[k]++; } return p.map(x => x / N); },
    pay: p => { const m = .95 / Math.max(p, .0012); return m < 1.02 ? 1 : m < 1.05 ? 1.02 : m < 10 ? Math.floor(m * 20) / 20 : m < 20 ? Math.floor(m * 5) / 5 : m < 40 ? Math.floor(m * 2) / 2 : m < 200 ? Math.floor(m) : Math.floor(m / 5) * 5; },
    CAE: [0, .1, .2],
    /* otra jarra: cuanto cuesta y con que riesgo se viene abajo la torre. null si no compensa */
    otra(t, was, bets, pays, n, rnd = Math.random) { const q = G.CAE[n]; if (!q) return null; const now = Object.keys(bets).reduce((a, k) => a + (was[k] >= 1 ? bets[k] * pays[k] : 0), 0), o = G.odds(t, was, n, 4000, rnd), then = Object.keys(bets).reduce((a, k) => a + bets[k] * pays[k] * o[k], 0), g = (1 - q) * then - now, cost = Math.ceil(g / .95), hit = Object.keys(bets).reduce((a, k) => a * (was[k] >= 1 ? 1 : 1 - o[k]), 1); return g > 0 && cost >= 1 && 1 - hit > .03 ? { cost, q, p: (1 - hit) * (1 - q), max: Object.keys(bets).reduce((a, k) => a + bets[k] * pays[k], 0) } : null; }
  };
  /* ---------------- Al filo ----------------
     Cinco juguetes de cuerda corren hacia el borde de una mesa de 100 cm. Tres cuerdas; gana el que acabe más cerca del borde sin caerse.
     Todo va en casillas de medio centímetro, y las probabilidades son exactas: lo que falta por correr es la suma de lo que puede dar cada cuerda. */
  const A = {
    L: 200, MAX: 330, M: .945, LLAVE: 1.3, ID: ['robot', 'pato', 'coche', 'rana', 'raton'], NOM: ['Robot', 'Pato', 'Coche', 'Rana', 'Ratón'],
    /* lo que anda cada uno en una cuerda, en centímetros: [peso, media, desvío] */
    AIRE: [[[1, 29.4, 4.4]], [[1, 30, 6.4]], [[.86, 34.5, 9.5], [.14, 9, 4]], [[.45, 21, 4.5], [.4, 34, 4.5], [.15, 47, 4.5]], [[.24, 10, 4], [.52, 30, 6], [.24, 48, 6]]],
    /* reparto de una cuerda con la fuerza f */
    una(i, f = 1) { const p = new Float64Array(A.MAX); let s = 0; for (let k = 2; k < A.MAX; k++) { for (const [w, m, d] of A.AIRE[i]) p[k] += w / d * Math.exp(-.5 * ((k / 2 - m * f) / (d * Math.sqrt(f))) ** 2); s += p[k]; } for (let k = 0; k < A.MAX; k++) { p[k] /= s; if (p[k] < 1e-9) p[k] = 0; } return p; },
    suma(a, b) { const o = new Float64Array(A.L + 2); for (let i = 0; i < a.length; i++) { if (!a[i]) continue; for (let j = 0; j < b.length; j++) if (b[j]) o[Math.min(A.L + 1, i + j)] += a[i] * b[j]; } return o; },
    saca(p, rnd = Math.random) { let x = rnd(); for (let k = 0; k < p.length; k++) if ((x -= p[k]) <= 0) return k; return p.length - 1; },
    /* carrera nueva: pos en casillas (más un pico para desempatar), n = cuerdas dadas, f = fuerza de cada uno hoy, extra = a quién se le ha dado otra vuelta */
    nueva(rnd = Math.random) { const f = A.AIRE.map(() => .9 + rnd() * .2), u = f.map((x, i) => A.una(i, x)); return { f, u, d: u.map(p => A.suma(p, p)), pos: [0, 0, 0, 0, 0], cae: [0, 0, 0, 0, 0], n: 0, extra: -1 }; },
    /* reparto de dónde acabará el juguete i; la última casilla es el suelo */
    fin(c, i, extra = c.extra) { const o = new Float64Array(A.L + 2), p = Math.floor(c.pos[i]); if (c.cae[i]) { o[A.L + 1] = 1; return o; } const q = 3 - c.n; if (q <= 0) { o[p] = 1; return o; } const u = extra == i ? A.una(i, c.f[i] * A.LLAVE) : c.u[i], r = q == 1 ? u : q == 2 ? c.d[i] : A.suma(c.d[i], c.u[i]); for (let k = 0; k < r.length; k++) o[Math.min(A.L + 1, p + k)] += r[k]; return o; },
    /* probabilidades de las once apuestas: 0–4 gana, 5–9 se cae, 10 se caen todos */
    prob(c, extra = c.extra) { const F = c.pos.map((_, i) => A.fin(c, i, extra)), S = A.L + 1, ac = F.map(f => f[S]), o = new Array(11).fill(0); o[10] = 1; for (let i = 0; i < 5; i++) { o[5 + i] = F[i][S]; o[10] *= F[i][S]; } for (let k = 0; k < S; k++) { for (let i = 0; i < 5; i++) { if (!F[i][k]) continue; if (c.n > 2) { let g = 1; for (let j = 0; j < 5; j++) if (j != i && !c.cae[j] && c.pos[j] > c.pos[i]) g = 0; o[i] += g * F[i][k]; continue; } /* empates a casilla: se reparten a partes iguales */ const t = [1, 0, 0, 0, 0]; for (let j = 0; j < 5; j++) if (j != i) for (let n = 4; n >= 0; n--) t[n] = t[n] * ac[j] + (n ? t[n - 1] * F[j][k] : 0); o[i] += F[i][k] * (t[0] + t[1] / 2 + t[2] / 3 + t[3] / 4 + t[4] / 5); } for (let i = 0; i < 5; i++) ac[i] += F[i][k]; } return o; },
    pay(p) { if (p < 4e-5 || p > .91) return 0; const m = A.M / p; return m < 3 ? Math.floor(m * 50 + 1e-9) / 50 : m < 10 ? Math.floor(m * 10) / 10 : m < 20 ? Math.floor(m * 5) / 5 : m < 40 ? Math.floor(m * 2) / 2 : m < 200 ? Math.floor(m) : m < 1000 ? Math.floor(m / 5) * 5 : Math.floor(m / 50) * 50; },
    /* corre una cuerda: devuelve cuánto anda cada uno (0 si ya se cayó) y lo apunta */
    corre(c, rnd = Math.random) { const o = c.pos.map((p, i) => { if (c.cae[i]) return 0; const u = c.n == 2 && c.extra == i ? A.una(i, c.f[i] * A.LLAVE) : c.u[i], d = A.saca(u, rnd), a = Math.floor(p) + d + rnd() * .999; if (a >= A.L + 1) c.cae[i] = c.n + 1; const m = a - p; c.pos[i] = a; return m; }); c.n++; return o; },
    gana(c) { let g = -1; c.pos.forEach((p, i) => { if (!c.cae[i] && (g < 0 || p > c.pos[g])) g = i; }); return g; },
    acierta(c, k) { return k < 5 ? A.gana(c) == k : k < 10 ? !!c.cae[k - 5] : c.cae.every(Boolean); },
    /* lo que valen ahora las apuestas hechas; b = [{ k, n, x }] */
    vale: (b, p) => b.reduce((a, q) => a + q.n * q.x * p[q.k], 0),
    /* precio de darle otra vuelta de llave a i antes de la última cuerda: lo que mejora tus apuestas, con su comisión */
    llave(c, b, now, i) { if (c.n != 2 || c.extra >= 0 || c.cae[i]) return null; const s = b.reduce((a, q) => a + q.n, 0), p = A.prob(c, i), g = A.vale(b, p) - A.vale(b, now); return { cost: Math.max(1, Math.ceil(s * .03), Math.ceil(g / .94)), p, g }; }
  };
  /* ---------------- Sin dueño ----------------
     Subasta de maletas perdidas. Cada maleta lleva tres bultos y el escáner no sabe si cada uno es una cosa (lo barato, b) o la otra (lo bueno, a); q es la probabilidad de lo bueno.
     Todo va en veces la salida (1 = lo que se puja al abrir). Entrar deja una señal; si te retiras, se pierde. Los rivales tienen un tope alrededor de lo que vale de media la maleta. */
  const U = {
    SENAL: .1, PASO: .06, ORO: .01, XORO: 6, CL: ['cil', 'disco', 'caja', 'frasco', 'bolo', 'huevo'], TOPE: [.9, 1.22],
    /* q y cuántas veces vale lo bueno lo que lo barato, para el bulto gordo y los otros dos */
    TIPO: { calma: [[.45, .68, 3, 4.5], [.4, .65, 2.5, 4], [.34, .33, .33]], viva: [[.16, .3, 9, 14], [.35, .6, 3, 5], [.5, .25, .25]], loca: [[.03, .08, 45, 70], [.3, .55, 3, 6], [.56, .22, .22]] },
    lote(tipo, rnd = Math.random) { const [g, c, s] = U.TIPO[tipo], e = 1.06 + rnd() * .34, l = U.CL.slice(), E = e / (1 + U.ORO * (U.XORO - 1)), o = s.map((w, i) => { const [q0, q1, k0, k1] = i ? c : g, q = Math.round((q0 + rnd() * (q1 - q0)) * 100) / 100, k = k0 + rnd() * (k1 - k0), m = E * w * (i ? .85 + rnd() * .3 : 1), b = m / (1 + q * (k - 1)); return { c: l.splice(Math.floor(rnd() * l.length), 1)[0], q, b, a: b * k }; }); for (let i = 2; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } return { tipo, o }; },
    tanda(rnd = Math.random) { const t = ['calma', 'viva', 'loca']; for (let i = 2; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [t[i], t[j]] = [t[j], t[i]]; } return t.map(k => U.lote(k, rnd)); },
    media: l => l.o.reduce((a, o) => a + (o.v != null ? o.v : U.una(o)), 0), una: o => (o.q * o.a + (1 - o.q) * o.b) * (1 + U.ORO * (U.XORO - 1)),
    /* topes de los tres rivales */
    sala(l, rnd = Math.random) { const t = U.media(l) * (U.TOPE[0] + rnd() * (U.TOPE[1] - U.TOPE[0])), r = [t, t * (.78 + rnd() * .22), t * (.68 + rnd() * .3)]; for (let i = 2; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [r[i], r[j]] = [r[j], r[i]]; } return r; },
    /* quién sube a este precio (-1 nadie) y si duda: casi siempre que duda es que no puede más */
    sube(r, p, ult, rnd = Math.random) { const s = [0, 1, 2].filter(i => r[i] >= p); if (!s.length) return null; const l = s.length > 1 ? s.filter(i => i != ult) : s, i = l[Math.floor(rnd() * l.length)]; return { i, duda: rnd() < (r[i] < p + 2 * U.PASO ? .8 : .12) }; },
    /* lo que da un rival por un bulto sin abrir: el que más mueve la cuenta */
    oferta(l, rnd = Math.random) { const d = l.o.map(o => Math.sqrt(o.q * (1 - o.q)) * (o.a - o.b)), i = d.indexOf(Math.max(...d)); return { i, x: U.una(l.o[i]) * (.88 + rnd() * .17) }; },
    /* lo que sale de verdad: 0 lo barato, 1 lo bueno; oro, de oro macizo */
    abre(o, rnd = Math.random) { const s = rnd() < o.q ? 1 : 0, oro = rnd() < U.ORO; return { s, oro, v: (s ? o.a : o.b) * (oro ? U.XORO : 1) }; },
    /* probabilidad de sacar más de lo que cuesta; los bultos vendidos llevan v */
    gana(l, coste) { let r = [[1, 0]]; for (const o of l.o) { const n = []; for (const [p, x] of r) { if (o.v != null) { n.push([p, x + o.v]); continue; } for (const [q, v] of [[o.q, o.a], [1 - o.q, o.b]]) n.push([p * q * (1 - U.ORO), x + v], [p * q * U.ORO, x + v * U.XORO]); } r = n; } return r.reduce((a, [p, x]) => a + (x > coste + 1e-9 ? p : 0), 0); }
  };
  /* RACHA: un día por cada día con alguna partida acabada. Si se salta uno, vuelve a cero. Los cofres sin abrir no se pierden.
     r = { n: días, d: último día, ini: primer día de esta racha, max: récord, v: último día que se ha visto encender, pend: [{ n, m }] } */
  const F = {
    TONOS: [[1, 'rojo', '#7a0d08', '#ff3b1f', '#ffbf6e'], [3, 'naranja', '#a32a05', '#ff7a1a', '#ffe6a0'], [7, 'dorado', '#a85a00', '#ffb81f', '#fff6c8'], [14, 'verde', '#0b5a2a', '#35d66b', '#e6ffc9'], [30, 'azul', '#0d2a9a', '#2f8bff', '#d5f4ff'], [60, 'violeta', '#3d0f8f', '#9a4dff', '#f0dcff'], [100, 'rosa', '#8f0d55', '#ff4fa3', '#ffe0ee'], [200, 'blanco', '#4d628a', '#c4daff', '#ffffff'], [365, 'de todos los colores', '#7a1fd0', '#ff5a8a', '#fff6d8']].map(([d, n, a, b, c], i) => ({ i, d, n, a, b, c })),
    COFRES: [[3, 150], [5, 250], [7, 500], [10, 750], [14, 1000], [21, 2000], [30, 3000], [45, 4000], [60, 5000], [80, 7500], [100, 10000], [150, 15000], [200, 20000], [300, 30000], [365, 50000]],
    tono: n => [...F.TONOS].reverse().find(t => n >= t.d) || F.TONOS[0], premio: n => { const c = F.COFRES.find(q => q[0] == n); return c ? c[1] : n > 365 && n % 100 == 0 ? 25000 : 0; }, clase: m => m < 1000 ? 'bronce' : m < 10000 ? 'plata' : 'oro',
    dist: (a, b) => { const f = s => { const [y, m, d] = s.split('-').map(Number); return Date.UTC(y, m - 1, d) / 864e5; }; return Math.round(f(b) - f(a)); },
    /* hay = 'hoy' ya encendida, 'ascuas' falta jugar hoy, 'nada' apagada */
    ver: (r, hoy) => { const k = r.d ? F.dist(r.d, hoy) : 9; return k <= 0 ? { hay: 'hoy', n: r.n } : k == 1 ? { hay: 'ascuas', n: r.n } : { hay: 'nada', n: 0 }; },
    /* apunta un día jugado; devuelve true si es nuevo */
    suma(r, dia) { const k = r.d ? F.dist(r.d, dia) : 9; if (k <= 0) return false; if (k > 1) { r.n = 0; r.ini = dia; } r.n++; r.d = dia; r.max = Math.max(r.max || 0, r.n); const m = F.premio(r.n); if (m) r.pend.push({ n: r.n, m }); return true; },
    nueva: () => ({ n: 0, d: '', ini: '', max: 0, v: '', pend: [] })
  };
  /* SOBRE: uno al día. Cada toque puede no hacer nada, subirlo de nivel o abrirlo. El primero nunca lo abre.
     o = { n: nivel (0–5), t: toques, a: abierto, k: qué ha tocado, m: cuánto }. Para añadir otros premios: una línea en PREMIOS con su k, y su efecto en main.js (premios) y su dibujo en sobre.js (vale). */
  const O = {
    NIVEL: ['Papel', 'Esmeralda', 'Zafiro', 'Amatista', 'Rubí', 'Oro'],
    /* por nivel: probabilidad de subir y de abrirse con cada toque; lo que falta es que aguante */
    TOQUE: [[.38, .18], [.34, .22], [.30, .28], [.25, .34], [.18, .42], [0, .6]],
    /* p: peso dentro de su nivel; de, a: mínimo y máximo; r: a qué se redondea */
    PREMIOS: [[{ k: 'monedas', p: 1, de: 60, a: 120, r: 10 }], [{ k: 'monedas', p: 1, de: 150, a: 250, r: 10 }], [{ k: 'monedas', p: 1, de: 300, a: 500, r: 25 }], [{ k: 'monedas', p: 1, de: 700, a: 1200, r: 50 }], [{ k: 'monedas', p: 1, de: 1500, a: 2500, r: 100 }], [{ k: 'monedas', p: 1, de: 5000, a: 8000, r: 250 }]],
    nuevo: () => ({ n: 0, t: 0, a: false, k: '', m: 0 }),
    saca(n, rnd = Math.random) { const l = O.PREMIOS[n]; let x = rnd() * l.reduce((s, q) => s + q.p, 0); const q = l.find(z => (x -= z.p) < 0) || l[l.length - 1]; return { k: q.k, m: Math.round((q.de + rnd() * (q.a - q.de)) / q.r) * q.r }; },
    /* un toque; cambia o y dice qué ha pasado */
    toca(o, rnd = Math.random) { if (o.a) return 'ya'; o.t++; const [s, c] = O.TOQUE[o.n], x = rnd(); if (x < s) { o.n++; return 'sube'; } if (x > 1 - c && o.t > 1) { o.a = true; Object.assign(o, O.saca(o.n, rnd)); return 'abre'; } return 'aguanta'; }
  };
  /* CUCÚ: cinco puertas y siete figuras; la última (6) es el cuco, que vale por cualquiera. Cobra el grupo de tres o más iguales que más pague.
     q = [probabilidad de cada figura], pay[figura] = [con tres, con cuatro, con cinco], en veces lo apostado. Cada hora se reparte otra vez: cambia quién abunda y quién casi no sale.
     Una mano es la cuenta de cada figura: [2, 0, 1, 0, 0, 1, 1]. Volver a llamar cuesta lo que se gana de media con ello y un poco más, así que da igual cuándo y a cuántas: el margen es el mismo. */
  const C = {
    N: 7, CUCO: .033, META: .948, MAS: 1.06, VUELTAS: 4,
    BONITO: [1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100, 120, 150, 200, 250, 300, 400, 500, 600, 800, 1000, 1200, 1500, 2000, 2500],
    /* repartos de partida: de casi iguales a muy desparejos */
    TIPOS: [[19, 18, 17, 16, 15, 15], [24, 21, 18, 15, 12, 10], [25, 22, 20, 17, 10, 6], [26, 25, 23, 14, 8, 4], [25, 25, 19, 19, 6, 6], [24, 23, 22, 21, 7, 3]],
    manos: [0, 1, 2, 3, 4, 5].map(k => { const o = [], r = (i, l, c) => { if (i == 6) { o.push([...c, l]); return; } for (let n = 0; n <= l; n++) r(i + 1, l - n, [...c, n]); }; r(0, k, []); return o; }),
    prob(c, q) { let p = 1, n = 0; for (let i = 0; i < 7; i++) for (let j = 1; j <= c[i]; j++) p *= q[i] * ++n / j; return p; },
    /* lo que cobra una mano y por qué figura: { x, f, n } */
    cobra(c, pay) { let b = { x: 0, f: -1, n: 0 }; for (let f = 0; f < 6; f++) { const n = c[f] + c[6]; if (n >= 3 && pay[f][n - 3] > b.x) b = { x: pay[f][n - 3], f, n }; } return b; },
    media(q, pay, g = [0, 0, 0, 0, 0, 0, 0]) { const k = 5 - g.reduce((a, b) => a + b, 0); return C.manos[k].reduce((a, c) => a + C.prob(c, q) * C.cobra(c.map((n, i) => n + g[i]), pay).x, 0); },
    nueva(rnd = Math.random) {
      for (;;) {
        const t = C.TIPOS[Math.floor(rnd() * C.TIPOS.length)].map(x => x * (.88 + rnd() * .24)), s = t.reduce((a, b) => a + b, 0); for (let i = 5; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [t[i], t[j]] = [t[j], t[i]]; } const q = [...t.map(x => x / s * (1 - C.CUCO)), C.CUCO];
        /* cada premio se lleva una parte de lo que se reparte, según lo difícil que sea */
        const bruto = q.slice(0, 6).map(x => { const a = x + C.CUCO, p = [10 * a ** 3 * (1 - a) ** 2, 5 * a ** 4 * (1 - a), a ** 5]; return [.108 * (p[0] / .05) ** .33 / p[0], .034 * (p[1] / .006) ** .28 / p[1], .016 * (p[2] / .0003) ** .06 / p[2]]; });
        for (let k = .7; k < 1.5; k += .01) { const pay = bruto.map(r => r.map(x => C.BONITO.reduce((a, b) => Math.abs(Math.log(b / (x * k))) < Math.abs(Math.log(a / (x * k))) ? b : a))), m = C.media(q, pay); if (Math.abs(m - C.META) < .006 && pay.every(r => r[0] < r[1] && r[1] < r[2])) return { q, pay }; if (m > C.META + .05) break; }
      }
    },
    saca(q, rnd = Math.random) { let u = rnd(); for (let i = 0; i < 7; i++) if ((u -= q[i]) < 0) return i; return 0; },
    cuenta: l => { const c = [0, 0, 0, 0, 0, 0, 0]; l.forEach(f => c[f]++); return c; },
    /* volver a llamar: l son las cinco figuras y van las que se cambian. x: precio en veces lo apostado; p: probabilidad de acabar cobrando más que ahora */
    precio(m, l, van) { const g = C.cuenta(l.filter((_, i) => !van[i])), a = C.cobra(C.cuenta(l), m.pay).x, k = van.filter(Boolean).length; let e = 0, p = 0; for (const c of C.manos[k]) { const w = C.prob(c, m.q), v = C.cobra(c.map((n, i) => n + g[i]), m.pay).x; e += w * v; if (v > a + 1e-9) p += w; } return { x: Math.max(.05, (e - a) * C.MAS), p }; },
    /* las que mandaría volver cualquiera: todas menos las del mejor grupo y los cucos */
    sobran(l, pay) { const c = C.cuenta(l), b = C.cobra(c, pay); let f = b.f; if (f < 0) { let m = -1; for (let i = 0; i < 6; i++) { const v = c[i] * 1000 + pay[i][2]; if (c[i] && v > m) { m = v; f = i; } } } return l.map(x => x != f && x != 6); }
  };
  return { D, P, G, A, U, C, F, O };
})();
if (typeof module != 'undefined') module.exports = Rules;
