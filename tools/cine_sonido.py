#!/usr/bin/env python3
"""Banda sonora de la película: música y efectos mezclados en juego/snd/m_intro.mp3. Los tiempos son los de tools/modelos/cine.py.
  python3 cine_sonido.py CANCION CARPETA_EFECTOS     (los originales no van en el repositorio; los efectos se nombran por el principio de su identificador de Epidemic Sound)"""
import sys, os, subprocess, numpy as np
from scipy.signal import butter, sosfilt, resample
SR = 44100; RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); SND = os.path.join(RAIZ, 'juego', 'snd'); LIB = os.path.join(RAIZ, 'tools', 'lib', 'sonidos'); CAN, FX = sys.argv[1:3]; INI, DUR = 189.2, 24.6; N = int(DUR * SR); mez = np.zeros((N, 2), np.float32); _c = {}
def lee(p, ss=0, d=None): a = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(d)] if d else []) + ['-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']; return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def filtro(a, tipo, f, o=2): return sosfilt(butter(o, f, tipo, fs=SR, output='sos'), a, axis=0).astype(np.float32)
def pon(n, t, v=1., ini=0., dur=None, r=1., pan=0., ent=.004, sal=.08, lp=None, hp=None, rev=False, eco=0.):
    """n: sonido del juego (e_...) o principio del identificador; t: cuándo; r: velocidad; pan: -1..1"""
    k = (n,)
    if k not in _c: _c[k] = lee(next(p for p in (os.path.join(d, n + '.mp3') for d in (SND, LIB, FX)) if os.path.exists(p)))
    a = _c[k][int(ini * SR):]; a = a[:int(dur * r * SR)] if dur else a
    if rev: a = a[::-1]
    if r != 1: m = int(len(a) / r); x = np.linspace(0, len(a) - 1.001, m); i = x.astype(int); f = (x - i)[:, None]; a = a[i] * (1 - f) + a[i + 1] * f
    a = a.copy(); a = filtro(a, 'low', lp) if lp else a; a = filtro(a, 'high', hp) if hp else a; e, s = max(1, int(ent * SR)), max(1, int(sal * SR)); e, s = min(e, len(a)), min(s, len(a)); a[:e] *= np.linspace(0, 1, e)[:, None]; a[-s:] *= np.linspace(1, 0, s)[:, None] ** 1.5
    if eco:
        L = int(1.4 * SR); g = np.random.default_rng(3).normal(0, 1, (L, 2)) * np.exp(-np.arange(L) / SR * 4.2)[:, None]; g = filtro(g, 'low', 4500) * .02; from scipy.signal import fftconvolve; w = np.stack([fftconvolve(a[:, c], g[:, c]) for c in (0, 1)], 1).astype(np.float32); w[:len(a)] += a / max(eco, 1e-3); a = w * eco
    a = a * v * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32); i0 = int(t * SR); j0 = max(0, -i0); a = a[j0:]; i0 = max(0, i0); a = a[:N - i0]; mez[i0:i0 + len(a)] += a
# ---- música: entra poco a poco y se ahoga en la cámara lenta
mu = lee(CAN, INI, DUR + .2)[:N]; t = np.arange(len(mu)) / SR; sorda = filtro(mu, 'low', 420, 3) * 1.5; k = np.interp(t, [0, 8.84, 8.98, 10.7, 11.35, 15.72, 15.76, 17.2, 17.3], [0, 0, .93, .9, 0, 0, .55, .55, 0])[:, None]; vol = np.interp(t, [0, .9, 2.8, 8.84, 9.0, 10.8, 11.3, 24., 24.6], [0, .55, .8, .9, .62, .62, .95, .95, 0])[:, None]; mez[:len(mu)] += (mu * (1 - k) + sorda * k) * vol * .82
# ---- la moneda en el aire y contra el mármol
pon('97af19db', -.1, .30, sal=.8, dur=3.); pon('f551d27c', .05, .55, dur=1.5, r=.42, ent=.3, sal=.5, lp=5000); pon('558b9994', 1.12, 1.5, dur=1.75, sal=.1); pon('f551d27c', 1.5, .5, dur=1.3, r=1.5, ent=.6, sal=.05)
pon('e_cae', 2.83, 1.5, eco=.6); pon('5cce791b', 2.82, .55, ini=.74, dur=.5); pon('f7f74cf9', 2.8, .22, dur=1.6, sal=1.); pon('e_cae', 3.50, .95, r=1.08); pon('e_cae', 3.743, .55, r=1.15); pon('e_cae', 3.83, .28, r=1.2); pon('f551d27c', 3.5, 1.5, dur=1.5, sal=.7); pon('d2ce5740', 2.3, .30, dur=3.2, sal=.6)
pon('e_rueda', 4.2, 1.1, dur=1.0, ent=.4, sal=.2)
# ---- las puertas y la sala: la moneda da en la junta y se abren
pon('e_cae', 4.825, .9, r=.92); pon('f7a272a6', 4.12, .85); pon('f7f74cf9', 4.8, .62, sal=.6); pon('98b16f1d', 4.8, .30, ini=1.84, dur=.8, sal=.4); pon('e_puertas', 4.83, .9); pon('5ee53a73', 4.62, .42)
for i, x in enumerate((4.83, 5.83, 6.83, 7.83)): pon('e_luz', x, .8, r=.94 + .05 * i, eco=.5, pan=(-.3, .3, -.2, .2)[i])
pon('e_rueda', 5.2, .8, dur=2.6, lp=1500, ent=.2, sal=.3, r=1.1); pon('ef3da4c3', 6.1, .34); pon('7e390403', 6.72, 1.6, ini=.32, dur=1.2, ent=.12, sal=.3, pan=.25); pon('21135a67', 7.1, .5, rev=True, dur=1.72, ini=.3, ent=.9, sal=.03)
# ---- el castillo: golpe, cámara lenta y vuelta
pon('6972a620', 8.53, 1.1, eco=.7); pon('8d9dd150', 8.8, .9); pon('5189480e', 8.5, 1.5, sal=1.5, dur=4.); pon('97af19db', 8.75, .42, dur=2.6, ent=.2, sal=.8); pon('8b3a9f7c', 8.98, .75, ini=.2, dur=1.95, r=.36, lp=3200, sal=.4); pon('3b973bf5', 9.1, .4, r=.3, dur=1.6, lp=2500, pan=-.4); pon('21135a67', 9.75, .75, dur=2.4, sal=.9); pon('8b3a9f7c', 11.0, .8, ini=.25, dur=1.1, sal=.4); pon('23807ea6', 11.55, .5, ini=.4); pon('e_cartas', 11.1, .5)
pon('e_rueda', 11.3, .9, dur=2.5, lp=1700, ent=.2, sal=.05, r=1.15); pon('d2ce5740', 11.05, .55, dur=3., sal=.8)
# ---- el salto y la ranura
pon('e_cae', 13.82, 1.1, r=.86); pon('ef3da4c3', 13.1, .55); pon('f551d27c', 13.95, .95, dur=1.5, r=.8, ent=.1, sal=.4)
for i in range(5): pon('31d73167', 14.86 + .09 * i, .5, ini=.23, dur=.09, r=1.3 + .08 * i)
pon('e_cae', 15.45, .45, r=1.3); pon('e_ranura', 15.62, 1.5, eco=.5)
# ---- dentro
pon('e_cae', 15.89, .7, r=1.2); pon('9a8d1526', 15.9, .75, ini=.4, dur=.62, r=1.7, hp=250, sal=.06); pon('964d0c51', 16.02, .35, ini=3., dur=.5, r=1.2); pon('e_cae', 16.48, .6, r=1.22); pon('e_cae', 16.665, .9, r=.9); pon('e_palanca', 16.66, .9); pon('f7f74cf9', 16.66, .2, dur=.8, sal=.6); pon('6ae60844', 16.6, .8, ini=.1, dur=.8); pon('fdcb1260', 16.72, .85, ini=2.3, dur=.62, r=1.25, ent=.05); pon('89d213be', 16.8, .8, ini=3.3, dur=.5)
pon('31d73167', 17.13, 1.6, ini=1.09, dur=.2); pon('967b7e34', 17.14, 1.5, ini=.15, dur=.42, sal=.2); pon('1f10453e', 17.12, .4, dur=.4)
p = np.abs(mez).max(1); from scipy.ndimage import maximum_filter1d, uniform_filter1d; g = np.minimum(1, .94 / np.maximum(maximum_filter1d(p, 441), 1e-6)); g = uniform_filter1d(g, 441); mez *= g[:, None]; print('limitado', round(float(g.min()), 2), 'media', round(float(np.sqrt((mez ** 2).mean())), 3)); f = int(.25 * SR); mez[-f:] *= np.linspace(1, 0, f)[:, None]
o = os.path.join(SND, 'm_intro.mp3'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-b:a', '128k', o], input=np.clip(mez, -1, 1).astype(np.float32).tobytes(), check=True); print(os.path.getsize(o) // 1024, 'KB')
