if (!Element.prototype.replaceChildren) Element.prototype.replaceChildren = function (...n) { while (this.firstChild) this.removeChild(this.firstChild); this.append(...n); };
/* Lo común a todos los juegos: render, tiempo, sonido, chispas y botones.
   Un juego es { id, name, line, rules, mood, load(), enter(), leave(), tick(dt,t), down(e), move(e), up(e) } y se apunta en Core.games. */
const Core = (() => {
  const T = THREE, $ = i => document.getElementById(i), calm = matchMedia('(prefers-reduced-motion:reduce)').matches, canvas = $('gl');
  const R = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); R.outputEncoding = T.sRGBEncoding; R.toneMapping = T.LinearToneMapping; R.autoClear = true; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(30, 1, .1, 300), TAN = Math.tan(Math.PI / 12), lerp = (a, b, t) => a + (b - a) * t, lin = c => new T.Color(c).convertSRGBToLinear();
  const E = { out: t => 1 - (1 - t) ** 3, inn: t => t * t * t, io: t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2, lin: t => t, back: t => 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2 };
  const run = new Set(), tw = (ms, f, e = E.out) => new Promise(ok => run.add({ t: 0, ms: calm ? Math.min(ms, 200) : ms, f, e, ok })), wait = ms => new Promise(ok => run.add({ t: 0, ms, f() { }, e: E.lin, ok }));
  const S = { W: 1, H: 1, shake: 0, off: 0, free: 1, fw: 1, dpr: 1, ms: 16, inset: () => ({ top: 0, bottom: 0 }), game: null, ptr: new T.Vector2(), sp: new T.Vector2() };
  /* reflejos para los metales */
  { const s = new T.Scene(), b = (x, y, z, w, h, c, i) => { const m = new T.Mesh(new T.BoxGeometry(w, h, .1), new T.MeshBasicMaterial({ color: lin(c).multiplyScalar(i) })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); }; s.background = lin('#1a1013'); b(0, 6, 2, 8, 3, '#ffe6c0', 7); b(-6, 1, 3, 1.5, 6, '#ff8a4a', 6); b(6, 2, 2, 1.5, 6, '#cfe4ff', 5); b(1, -5, 4, 7, 1.5, '#ff6a2a', 3); const g = new T.PMREMGenerator(R); scene.environment = g.fromScene(s, .03).texture; g.dispose(); }
  const gold = new T.MeshStandardMaterial({ color: lin('#ffdc94'), metalness: .9, roughness: .26 });
  const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const glowT = (() => { const c = cv(128, 128), x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, '#fff'); g.addColorStop(.22, 'rgba(255,255,255,.42)'); g.addColorStop(.55, 'rgba(255,255,255,.08)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new T.CanvasTexture(c); })();
  const glow = (col, s, op = 1) => { const m = new T.Sprite(new T.SpriteMaterial({ map: glowT, color: col, blending: T.AdditiveBlending, transparent: true, depthWrite: false, opacity: op, toneMapped: false })); m.scale.setScalar(s); return m; };
  /* chispas */
  const N = 420, q = { p: new Float32Array(N * 3).fill(999), v: new Float32Array(N * 3), c: new Float32Array(N * 3), l: new Float32Array(N), g: new Float32Array(N), i: 0 }, sg = new T.BufferGeometry(); sg.setAttribute('position', new T.BufferAttribute(q.p, 3)); sg.setAttribute('color', new T.BufferAttribute(q.c, 3));
  const sm = new T.Points(sg, new T.PointsMaterial({ size: .26, map: glowT, vertexColors: true, blending: T.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false })); sm.frustumCulled = false; sm.renderOrder = 40; scene.add(sm);
  const spark = (p, n, col, pow = 3, o = {}) => { const c = new T.Color(col); for (let k = 0; k < (calm ? n / 4 : n); k++) { const i = q.i = (q.i + 1) % N, a = Math.random() * 6.283, u = Math.random() * 2 - 1, r = Math.sqrt(1 - u * u), w = Math.cbrt(Math.random()) * pow, d = o.dir; q.p.set([p.x, p.y, p.z], i * 3); q.v.set([Math.cos(a) * r * w + (d ? d.x : 0), u * w + (d ? d.y : 0), Math.sin(a) * r * w + (d ? d.z : 0)], i * 3); q.l[i] = o.life || 1; q.g[i] = o.g ?? 0; const z = Math.random() * .6; q.c.set([lerp(c.r, 1, z), lerp(c.g, 1, z), lerp(c.b, 1, z)], i * 3); } };
  const clearSparks = () => { q.p.fill(999); q.l.fill(0); };
  /* ---- sonido: muestras de Epidemic Sound ---- */
  const files = ['trueno', 'trueno2', 'zap1', 'zap2', 'zap3', 'golpe', 'caida', 'monedas', 'moneda', 'lluvia', 'antena', 'apagon', 'paso', 'campo', 'tic1', 'tic2', 'tic3', 'caen', 'timbre', 'cierre', 'pestillo', 'ficha', 'fichas', 'toque'], buf = {}, loops = {};
  let ac, out, mute = false, started = false;
  const wake = () => { try { if (!ac) { ac = new (window.AudioContext || webkitAudioContext)(); out = ac.createDynamicsCompressor(); const g = ac.createGain(); out.master = g; g.gain.value = mute ? 0 : .9; out.connect(g).connect(ac.destination); } if (ac.state == 'suspended') ac.resume().catch(() => { }); if (!started) { started = true; files.forEach(f => fetch(`snd/${f}.mp3`).then(r => r.arrayBuffer()).then(b => ac.decodeAudioData(b)).then(b => { buf[f] = b; if (loops[f]) startLoop(f); }).catch(() => { })); } } catch { } };
  const play = (f, v = 1, rate = 1, at = 0) => { if (!ac || !buf[f] || mute) return; const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = buf[f]; s.playbackRate.value = rate; g.gain.value = v; s.connect(g).connect(out); s.start(ac.currentTime + at); };
  const startLoop = f => { const L = loops[f]; if (L.s || !buf[f]) return; const s = ac.createBufferSource(), g = ac.createGain(), k = ac.createBiquadFilter(); k.type = 'lowpass'; k.frequency.value = L.f || 18000; s.buffer = buf[f]; s.loop = true; s.loopEnd = buf[f].duration - .05; g.gain.value = 0; s.connect(k).connect(g).connect(out); s.start(); Object.assign(L, { s, g, k }); g.gain.setTargetAtTime(L.v, ac.currentTime, .5); };
  /* bucle con volumen, tono y filtro que se pueden mover en directo; volumen 0 lo apaga */
  const loop = (f, v, rate = 1, freq = 18000) => { const L = loops[f] || (loops[f] = { v: 0 }); L.v = v; L.f = freq; if (!ac) return; if (!L.s) { if (v > 0) startLoop(f); return; } const t = ac.currentTime; L.g.gain.setTargetAtTime(v, t, .12); L.s.playbackRate.setTargetAtTime(rate, t, .15); L.k.frequency.setTargetAtTime(freq, t, .12); };
  const setMute = m => { mute = m; if (out) out.master.gain.setTargetAtTime(m ? 0 : .9, ac.currentTime, .05); };
  const tone = (f, d = .3, v = .06, t = 0) => { if (!ac || mute) return; const o = ac.createOscillator(), g = ac.createGain(), a = ac.currentTime + t; o.frequency.value = f; g.gain.setValueAtTime(.0001, a); g.gain.exponentialRampToValueAtTime(v, a + .008); g.gain.exponentialRampToValueAtTime(.0001, a + d); o.connect(g).connect(out); o.start(a); o.stop(a + d + .05); };
  const win = big => { play('monedas', .9); (big ? [523, 659, 784, 1047, 1319] : [659, 988]).forEach((f, i) => { tone(f, 1.1, .06, i * .09); tone(f * 2.76, .4, .02, i * .09); }); };
  document.addEventListener('visibilitychange', () => { if (ac) document.hidden ? ac.suspend() : ac.resume().catch(() => { }); });
  /* ---- interfaz ---- */
  const fmt = n => String(Math.floor(n + 1e-6)).replace(/\B(?=(\d{3})+$)/g, '.'), el = h => { const t = document.createElement('template'); t.innerHTML = h.trim(); return t.content.firstChild; };
  const btn = (h, f, c = 'go', d) => { const b = el(`<button type="button" class="${c}">${h}</button>`); b.disabled = !!d; b.onclick = f; return b; }, act = (...n) => $('act').replaceChildren(...n.filter(Boolean)), say = (t = '') => { $('say').textContent = t; }, info = n => { $('info').replaceChildren(...(n ? [n] : [])); $('info').hidden = !n; };
  const val = (n, dead) => { const v = $('val'); v.hidden = n == null; if (n != null) { v.textContent = fmt(n); v.className = dead ? 'dead' : ''; } };
  const big = t => { const b = $('big'); b.textContent = t; b.classList.remove('on'); void b.offsetWidth; b.classList.add('on'); };
  const mood = c => document.documentElement.style.setProperty('--mood', c);
  /* ---- bucle ---- */
  const measure = () => { const r = canvas.parentElement.getBoundingClientRect(); S.W = Math.max(1, r.width); S.H = Math.max(1, r.height); S.dpr = Math.min(devicePixelRatio || 1, matchMedia('(pointer:coarse)').matches ? 1.75 : 2); R.setPixelRatio(S.dpr); R.setSize(S.W, S.H, false); cam.aspect = S.W / S.H; S.game?.size?.(); };
  new ResizeObserver(measure).observe(canvas.parentElement);
  let last = performance.now(), time = 0, first = true;
  const frame = now => {
    requestAnimationFrame(frame); const raw = Math.min(.25, (now - last) / 1e3), dt = Math.min(.05, raw); last = now; if (document.hidden) return; S.ms = lerp(S.ms, raw * 1e3, .05); time += dt;
    for (const a of [...run]) { a.t += raw * 1e3; const t = Math.min(1, a.t / a.ms); a.f(a.e(t)); if (t >= 1) { run.delete(a); a.ok(); } }
    S.sp.lerp(S.ptr, 1 - Math.exp(-dt * 5)); const I = S.inset(), k = first ? 1 : 1 - Math.exp(-dt * 4); first = false;
    S.free = lerp(S.free, Math.max(.3, (S.H - I.top - I.bottom) / S.H), k); S.off = lerp(S.off, (I.bottom - I.top) / 2, k); S.ox = lerp(S.ox || 0, I.x || 0, k); S.fw = lerp(S.fw || 1, I.fw || 1, k); S.hub = lerp(S.hub ?? 1, I.hub ? 1 : 0, 1 - Math.exp(-dt * 2.6)); S.shake *= Math.exp(-dt * 5); const sh = calm ? 0 : S.shake * 26; cam.setViewOffset(S.W, S.H, S.ox + (Math.random() - .5) * sh, S.off + (Math.random() - .5) * sh, S.W, S.H);
    for (let i = 0; i < N; i++) if (q.l[i] > 0) { q.l[i] -= dt; for (let j = 0; j < 3; j++) { q.p[i * 3 + j] += q.v[i * 3 + j] * dt; q.v[i * 3 + j] *= 1 - dt * 1.4; q.c[i * 3 + j] *= 1 - dt * 1.9; } q.v[i * 3 + 1] -= q.g[i] * dt; if (q.l[i] <= 0) q.p[i * 3 + 1] = 999; } sg.attributes.position.needsUpdate = sg.attributes.color.needsUpdate = true;
    if (S.game && !S.still) { S.game.tick(dt, time); S.game.draw ? S.game.draw() : R.render(scene, cam); }
  };
  const ndc = e => { const r = canvas.getBoundingClientRect(); return new T.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2); };
  addEventListener('pointermove', e => S.ptr.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2), { passive: true });
  const start = () => { measure(); requestAnimationFrame(frame); };
  const games = [], open = async g => { if (S.game == g) return; S.game?.leave(); S.game = null; clearSparks(); if (!g.ready) { await g.load(); g.ready = true; } S.game = g; mood(g.mood); measure(); g.enter(); }; const near = (o, y = 0) => { const v = o.clone(); v.y += y; v.project(cam); return [(v.x + 1) / 2 * S.W, (1 - v.y) / 2 * S.H]; };
  return { T, $, R, scene, cam, TAN, S, E, lerp, lin, tw, wait, glow, glowT, gold, cv, spark, wake, play, loop, setMute, tone, win, fmt, el, btn, act, say, info, val, clearSparks, big, ndc, near, start, games, open, calm };
})();
