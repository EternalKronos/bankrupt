"""El fuego de la racha: una simulacion de fluidos hecha aqui (numpy + numba), mirada de frente. No se renderiza: se suma la llama a lo largo de la vista y el color lo pone el juego.
python3 fuego.py simula [ancho en celdas] [fotogramas]   deja ~/m/fuego.npy (200 celdas y 112 fotogramas: media hora larga)
python3 fuego.py tira                                    hace juego/img/fuego.webp"""
import sys, os, math, time, random
import numpy as np
from numba import njit, prange
import scipy.fft as sf
from scipy.ndimage import zoom, gaussian_filter
TALLER = os.path.expanduser('~/m/'); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'juego', 'img', '')
W, D, H = 3.9, 2.7, 4.8   # caja, en unidades del juego. La base esta a la altura de las brasas; el centro del cuenco, en medio
LENOS = [(.35, 1.02, 1.75), (1.55, .98, 1.7), (2.65, 1.05, 1.8), (3.75, .95, 1.65), (4.75, 1.0, 1.75), (5.75, 1.02, 1.6)]   # giro, separacion del centro, largo
def eje(i):
    """punto de apoyo y direccion de cada leno (z hacia arriba), los mismos que en racha.py"""
    a, d, l = LENOS[i]; p = np.array([d * math.cos(a), d * math.sin(a), -.02]); q = np.array([-.13 * math.cos(a + .5), -.13 * math.sin(a + .5), 1.02 + .1 * math.sin(i * 2.1)]) - p; return p, q / np.linalg.norm(q), l
@njit(fastmath=True)
def sm(f, z, y, x):
    K, J, I = f.shape; z = min(max(z, 0.), K - 1.001); y = min(max(y, 0.), J - 1.001); x = min(max(x, 0.), I - 1.001); k, j, i = int(z), int(y), int(x); c, b, a = z - k, y - j, x - i
    return ((f[k, j, i] * (1 - a) + f[k, j, i + 1] * a) * (1 - b) + (f[k, j + 1, i] * (1 - a) + f[k, j + 1, i + 1] * a) * b) * (1 - c) + ((f[k + 1, j, i] * (1 - a) + f[k + 1, j, i + 1] * a) * (1 - b) + (f[k + 1, j + 1, i] * (1 - a) + f[k + 1, j + 1, i + 1] * a) * b) * c
@njit(parallel=True, fastmath=True)
def lleva(f, u, v, w, h, oz, oy, ox):
    """adveccion por MacCormack con limite; (oz,oy,ox) es donde esta la muestra 0 dentro de su celda. h = dt/dx"""
    K, J, I = f.shape; a = np.empty_like(f); b = np.empty_like(f); r = np.empty_like(f)
    for paso in range(2):
        s = h if paso == 0 else -h; g = f if paso == 0 else a; o = a if paso == 0 else b
        for k in prange(K):
            for j in range(J):
                for i in range(I):
                    z, y, x = k + oz, j + oy, i + ox; U = sm(u, z - .5, y - .5, x); V = sm(v, z - .5, y, x - .5); Q = sm(w, z, y - .5, x - .5); z1, y1, x1 = z - .5 * s * Q, y - .5 * s * V, x - .5 * s * U; U = sm(u, z1 - .5, y1 - .5, x1); V = sm(v, z1 - .5, y1, x1 - .5); Q = sm(w, z1, y1 - .5, x1 - .5); o[k, j, i] = sm(g, z - s * Q - oz, y - s * V - oy, x - s * U - ox)
    for k in prange(K):
        for j in range(J):
            for i in range(I):
                z, y, x = k + oz, j + oy, i + ox; U = sm(u, z - .5, y - .5, x); V = sm(v, z - .5, y, x - .5); Q = sm(w, z, y - .5, x - .5); c = min(max(int(z - h * Q - oz), 0), K - 2); d = min(max(int(y - h * V - oy), 0), J - 2); e = min(max(int(x - h * U - ox), 0), I - 2); lo = 1e9; hi = -1e9
                for p in range(2):
                    for q in range(2):
                        for t in range(2): n = f[c + p, d + q, e + t]; lo = min(lo, n); hi = max(hi, n)
                r[k, j, i] = min(max(a[k, j, i] + .5 * (f[k, j, i] - b[k, j, i]), lo), hi)
    return r
@njit(parallel=True, fastmath=True)
def remolinos(u, v, w, T, eps, B, dt, dx, sol):
    """empuje del calor y refuerzo de los remolinos pequenos"""
    K, J, I = T.shape; cu = np.zeros((K, J, I), np.float32); cv = np.zeros((K, J, I), np.float32); cw = np.zeros((K, J, I), np.float32)
    for k in prange(K):
        for j in range(J):
            for i in range(I): cu[k, j, i] = .5 * (u[k, j, i] + u[k, j, i + 1]); cv[k, j, i] = .5 * (v[k, j, i] + v[k, j + 1, i]); cw[k, j, i] = .5 * (w[k, j, i] + w[k + 1, j, i])
    a = np.zeros((K, J, I), np.float32); b = np.zeros((K, J, I), np.float32); c = np.zeros((K, J, I), np.float32); m = np.zeros((K, J, I), np.float32); q = .5 / dx
    for k in prange(1, K - 1):
        for j in range(1, J - 1):
            for i in range(1, I - 1):
                a[k, j, i] = (cw[k, j + 1, i] - cw[k, j - 1, i] - cv[k + 1, j, i] + cv[k - 1, j, i]) * q; b[k, j, i] = (cu[k + 1, j, i] - cu[k - 1, j, i] - cw[k, j, i + 1] + cw[k, j, i - 1]) * q; c[k, j, i] = (cv[k, j, i + 1] - cv[k, j, i - 1] - cu[k, j + 1, i] + cu[k, j - 1, i]) * q; m[k, j, i] = math.sqrt(a[k, j, i] ** 2 + b[k, j, i] ** 2 + c[k, j, i] ** 2)
    fx = np.zeros((K, J, I), np.float32); fy = np.zeros((K, J, I), np.float32); fz = np.zeros((K, J, I), np.float32)
    for k in prange(2, K - 2):
        for j in range(2, J - 2):
            for i in range(2, I - 2):
                gx = m[k, j, i + 1] - m[k, j, i - 1]; gy = m[k, j + 1, i] - m[k, j - 1, i]; gz = m[k + 1, j, i] - m[k - 1, j, i]; n = math.sqrt(gx * gx + gy * gy + gz * gz) + 1e-4; gx /= n; gy /= n; gz /= n; e = eps * dx * min(1., T[k, j, i] * 2 + .15)
                fx[k, j, i] = e * (gy * c[k, j, i] - gz * b[k, j, i]); fy[k, j, i] = e * (gz * a[k, j, i] - gx * c[k, j, i]); fz[k, j, i] = e * (gx * b[k, j, i] - gy * a[k, j, i])
    for k in prange(K):
        for j in range(J):
            for i in range(1, I): u[k, j, i] = (u[k, j, i] + dt * .5 * (fx[k, j, i] + fx[k, j, i - 1])) * (1 - .5 * (sol[k, j, i] + sol[k, j, i - 1]))
        for j in range(1, J):
            for i in range(I): v[k, j, i] = (v[k, j, i] + dt * .5 * (fy[k, j, i] + fy[k, j - 1, i])) * (1 - .5 * (sol[k, j, i] + sol[k, j - 1, i]))
        if k:
            for j in range(J):
                for i in range(I): w[k, j, i] = (w[k, j, i] + dt * (.5 * (fz[k, j, i] + fz[k - 1, j, i]) + B * .5 * (T[k, j, i] + T[k - 1, j, i]))) * (1 - .5 * (sol[k, j, i] + sol[k - 1, j, i]))
class Presion:
    """proyeccion exacta con transformadas: lados y techo abiertos, suelo cerrado"""
    def __init__(s, K, J, I, dx): e = lambda n, o: 2 * np.cos(np.pi * (np.arange(n) + o) / n) - 2; s.l = (e(K, .5)[:, None, None] + e(J, 1)[None, :, None] + e(I, 1)[None, None, :]).astype(np.float32) / dx ** 2; s.dx = dx
    def __call__(s, u, v, w, exp):
        d = ((u[:, :, 1:] - u[:, :, :-1]) + (v[:, 1:] - v[:, :-1]) + (w[1:] - w[:-1])) / s.dx - exp; o = dict(norm='ortho', workers=2); d = sf.dst(sf.dst(sf.dct(d, 4, axis=0, **o), 2, axis=1, **o), 2, axis=2, **o) / s.l; p = sf.idst(sf.idst(sf.idct(d, 4, axis=0, **o), 2, axis=1, **o), 2, axis=2, **o) / s.dx
        u[:, :, 1:-1] -= p[:, :, 1:] - p[:, :, :-1]; u[:, :, 0] -= 2 * p[:, :, 0]; u[:, :, -1] += 2 * p[:, :, -1]; v[:, 1:-1] -= p[:, 1:] - p[:, :-1]; v[:, 0] -= 2 * p[:, 0]; v[:, -1] += 2 * p[:, -1]; w[1:-1] -= p[1:] - p[:-1]; w[-1] += 2 * p[-1]
def simula(nx=96, fin=90, previo=45, sub=2, fps=30, B=15., vida=.78, eps=.5, nombre='fuego', rico=1., exp=.9, alb=9., tira=0., semilla=4):
    dx = W / nx; ny, nz = int(round(D / dx / 2)) * 2, int(round(H / dx / 2)) * 2; F = np.float32; u, v, w = np.zeros((nz, ny, nx + 1), F), np.zeros((nz, ny + 1, nx), F), np.zeros((nz + 1, ny, nx), F); Y, T = np.zeros((nz, ny, nx), F), np.zeros((nz, ny, nx), F); P = Presion(nz, ny, nx, dx); r = np.random.default_rng(semilla)
    Z, YY, X = np.meshgrid((np.arange(nz) + .5) * dx, (np.arange(ny) + .5) * dx - D / 2, (np.arange(nx) + .5) * dx - W / 2, indexing='ij'); R = np.hypot(X, YY); sol = np.zeros_like(Y); cerca = np.zeros_like(Y)
    for i in range(len(LENOS)):
        p, q, l = eje(i); a = (X - p[0]) * q[0] + (YY - p[1]) * q[1] + (Z - p[2]) * q[2]; c = np.clip(a, 0, l); d = np.sqrt((X - p[0] - c * q[0]) ** 2 + (YY - p[1] - c * q[1]) ** 2 + (Z - p[2] - c * q[2]) ** 2); sol = np.maximum(sol, np.clip((.12 - d) / dx + .5, 0, 1)); cerca = np.maximum(cerca, np.clip(1 - np.abs(d - .13) / .07, 0, 1) * np.clip(1.15 - a / l * 1.0, 0, 1))
    sol = (sol * .6).astype(F); cerca = cerca.astype(F); suelo = (np.clip((.16 - Z) / .06, 0, 1) * np.clip((1.12 - R) / .12, 0, 1)).astype(F); dt = 1 / fps / sub; bl = np.minimum(np.minimum(X + W / 2, W / 2 - X), np.minimum(YY + D / 2, D / 2 - YY)); alza = np.clip((Z - .5) / 1.2, 0, 1).astype(F); cal = (1 - (.006 + .16 * np.clip(1 - bl / .5, 0, 1) ** 2)).astype(F)
    # manchas de brasa: ruido en 2D que cambia con el tiempo
    kt = previo + fin + 8; n2 = zoom(r.normal(size=(kt // 5 + 3, 9, 13)), (5, 1, 1), order=3)[:kt]; tono = lambda f: np.clip(.62 + .5 * zoom(n2[f], (ny / 9, nx / 13), order=3)[:ny, :nx], 0, 1.5).astype(F); sal = []; t0 = time.time(); an = r.normal(size=(2, 9, 7, 9)); alt = (np.clip((3.6 - Z) / 1.2, 0, 1) * np.clip((Z - .2) / .8, 0, 1)).astype(F); sua = lambda q: zoom(q, (nz / 9, ny / 7, nx / 9), order=3, grid_mode=True, mode='nearest')[:nz, :ny, :nx].astype(F) * alt
    for f in range(previo + fin):
        m = tono(f)[None]; fu = (suelo * m * np.clip(1.5 - .95 * R, .12, 2) + cerca * m * .5) * rico
        for _ in range(sub):
            Y = np.maximum(Y, fu); T = np.maximum(T, np.clip(Y * 3, 0, 1)); an = .93 * an + .37 * r.normal(size=an.shape); an -= an.mean((1, 2, 3), keepdims=True); u[:, :, 1:] += sua(an[0]) * dt * alb; v[:, 1:] += sua(an[1]) * dt * alb
            u[:, :, 1:] -= dt * tira * T * X * alza; v[:, 1:] -= dt * tira * T * YY * alza; remolinos(u, v, w, T, eps, B, dt, dx, sol); w[0] = 0; P(u, v, w, (exp * (Y > .02) * np.clip(1 - Y, .2, 1)).astype(F)); h = F(dt / dx)
            Y2, T2 = lleva(Y, u, v, w, h, .5, .5, .5), lleva(T, u, v, w, h, .5, .5, .5); u, v, w = lleva(u, u, v, w, h, .5, .5, 0.), lleva(v, u, v, w, h, .5, 0., .5), lleva(w, u, v, w, h, 0., .5, .5); Y = np.maximum(0, Y2 - F(dt / vida)); T = np.maximum(0, T2 - F(dt) * (1.1 * T2 ** 2 + .5)); borde = np.clip(np.minimum(np.minimum(X + W / 2, W / 2 - X), np.minimum(YY + D / 2, D / 2 - YY)) / .3, 0, 1).astype(F); Y *= borde; T *= borde
        # sin esto acaba soplando viento: el aire de los lados se calma y se quita la deriva
        u[:, :, 1:-1] *= cal[:, :, 1:]; v[:, 1:-1] *= cal[:, 1:]; w[1:-1] *= .5 + .5 * cal[1:]; u -= u[: nz * 2 // 3].mean() * .5; v -= v[: nz * 2 // 3].mean() * .5
        if f >= previo: e = np.clip(Y / .22, 0, 1) * (1 - sol); sal.append(np.stack([e.sum(1) * dx, (e * np.clip(Y, 0, 1)).sum(1) * dx, T.sum(1) * dx])[:, ::-1].astype(F))
        if f % 10 == 0 and sal: np.save(TALLER + nombre + '.npy', np.array(sal))
        if f % 10 == 0: print(f, round(time.time() - t0), 's  vel', round(float(w.max()), 1), 'alto', round(float((Z * (Y > .1)).max()), 2), flush=True)
    np.save(TALLER + nombre + '.npy', np.array(sal)); print('rejilla', nx, ny, nz)
def tira(nombre='fuego', N=80, X=32, cols=10):
    """bucle de N fotogramas (los X ultimos se funden con los primeros) en una sola imagen. R: llama sumada; G: la parte caliente. Raiz para no perder los oscuros"""
    from PIL import Image
    a = np.load(TALLER + nombre + '.npy')[:, :2]; o = a[:N].copy(); k = np.linspace(0, 1, X, endpoint=False); k = (k * k * (3 - 2 * k))[:, None, None, None]; o[:X] = a[:X] * k + a[N:N + X] * (1 - k); r = 1 - np.exp(-2.2 * o[:, 0]); g = 1 - np.exp(-1.7 * o[:, 1]); h, w = r.shape[1:]; f = -(-N // cols); im = np.zeros((h * f, w * cols, 3), np.float32)
    b = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / (w * .05), 0, 1)[None] * np.clip(np.arange(h) / (h * .06), 0, 1)[:, None]
    for i in range(N): y, x = i // cols * h, i % cols * w; im[y:y + h, x:x + w, 0] = r[i] * b; im[y:y + h, x:x + w, 1] = g[i] * b; im[y:y + h, x:x + w, 2] = g[i] * b
    Image.fromarray((np.clip(im, 0, 1) ** (1 / 1.6) * 255 + .5).astype(np.uint8)).save(OUT + 'fuego.webp', quality=90, method=6); print('fuego.webp', im.shape, os.path.getsize(OUT + 'fuego.webp') // 1024, 'KB', cols, f, 'celda', w, h)
if __name__ == '__main__':
    a = sys.argv[2:]
    if sys.argv[1] == 'simula': simula(int(a[0]) if a else 200, int(a[1]) if len(a) > 1 else 112, 45, vida=.92, eps=.4, rico=1.5, exp=3., alb=5., B=14., tira=9.)
    elif sys.argv[1] == 'tira': tira(a[0] if a else 'fuego', *[int(x) for x in a[1:]])
