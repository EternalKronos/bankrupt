#!/usr/bin/env python3
"""Saca de una canción un trozo que se repite sin que se note.  python3 bucle.py entrada.mp3 salida.mp3 [segundos 40] [desde 0] [hasta fin] [bpm]
Busca dos sitios que suenen igual (mismo acorde, mismo golpe) separados por esos segundos y los funde. Imprime el largo exacto: es el `bucle` de Core.musica (el archivo lleva .1 s de más delante y otro poco detrás)."""
import subprocess, sys
import numpy as np
SR = 44100
def lee(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def rasgos(x, hop=882):
    """energía en 60 bandas cada 20 ms"""
    n = 4096; m = x.mean(1); w = np.hanning(n); F = np.abs(np.fft.rfft(np.stack([m[i:i + n] * w for i in range(0, len(m) - n, hop)]), axis=1)); f = np.fft.rfftfreq(n, 1 / SR); b = np.geomspace(60, 9000, 61); E = np.stack([F[:, (f >= a) & (f < max(c, a + 12))].sum(1) for a, c in zip(b[:-1], b[1:])], 1); E = np.log1p(E); return (E - E.mean(0)) / (E.std(0) + 1e-3)
def busca(x, seg=40, desde=0, hasta=None, bpm=0):
    """con bpm solo valen los largos de compases enteros de cuatro en cuatro"""
    hop = 882; R = rasgos(x); N = len(R); W = 150   # se comparan tres segundos
    a0, a1 = int(desde * SR / hop), int((hasta or len(x) / SR) * SR / hop); mejor = []
    for L in range(int(seg * .72 * SR / hop), int(seg * 1.3 * SR / hop)):
        if a0 + L + W >= min(a1, N): break
        if bpm and abs((L * hop / SR) / (960 / bpm) - round((L * hop / SR) / (960 / bpm))) * 960 / bpm > .035: continue
        n = min(a1, N) - L - W - a0; d = ((R[a0:a0 + n + W] - R[a0 + L:a0 + L + n + W]) ** 2).mean(1); c = np.cumsum(np.r_[0, d]); q = (c[W:] - c[:-W]) / W; i = int(q[:n].argmin()); mejor.append((q[i], a0 + i, L))
    mejor.sort(); return [(v, i * hop / SR, L * hop / SR) for v, i, L in mejor[:5]]
def fino(x, s, L):
    """afina el largo a la muestra, por correlación"""
    a = int((s + 1.2) * SR); n = int(.6 * SR); m = x.mean(1); p = m[a:a + n]; r = int(.03 * SR); b = a + int(L * SR); q = m[b - r:b + n + r]; k = np.correlate(q, p, 'valid') / np.sqrt(np.convolve(q ** 2, np.ones(n), 'valid') + 1e-9); return (int(L * SR) + int(k.argmax()) - r), float(k.max() / (np.linalg.norm(p) + 1e-9))
def hace(x, s, n, fun=.25):
    """el trozo [s, s+n) con el final fundido con lo que va justo antes de s"""
    a = int((s + 1.2) * SR); o = x[a:a + n].copy(); f = int(fun * SR); k = np.linspace(0, 1, f)[:, None]; o[-f:] = o[-f:] * np.cos(k * np.pi / 2) + x[a - f:a] * np.sin(k * np.pi / 2); return o
if __name__ == '__main__':
    e, sal = sys.argv[1:3]; q = [float(v) for v in sys.argv[3:]]; x = lee(e); c = busca(x, *q); print('candidatos (parecido, desde, largo):', [tuple(round(v, 3) for v in k) for k in c]); v, s, L = c[0]; n, r = fino(x, s, L); o = hace(x, s, n)
    rms = np.sqrt((o ** 2).mean()); o = o * min(.13 / rms, .97 / np.abs(o).max()); y = np.concatenate([o[-4410:], o, o[:4410]]).astype(np.float32)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', sal], input=y.tobytes(), check=True); print(f'{sal}: empieza en {s + 1.2:.2f} s, bucle {n / SR:.4f} s, corr {r:.3f}')
