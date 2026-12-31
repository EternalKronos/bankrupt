"""El castillo de naipes y cómo revienta: 52 cartas rígidas con aire (planean y dan vueltas), suelo y mesas, y un poco de flexión.
Devuelve posiciones por tiempo del mundo; la cámara lenta la pone la película al leerlas. Eje y = avance de la moneda; el castillo está centrado en y=0."""
import os, numpy as np, math
from numba import njit
A, H = .82, 1.146; FIL = os.path.join(os.path.expanduser('~'), 'm', 'castillo.npz'); INC = math.radians(18); ALTO = H * math.cos(INC) + .012; PASO = 2 * H * math.sin(INC) + .012; DT = 1 / 240
def rot(ax, a):
    ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def castillo(niveles=4):
    """centros y giros. Carta: ancho en x local, alto en y local, cara hacia +z local"""
    C, R = [], []; base = np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]])   # de pie: ancho local -> y, alto local -> z, normal -> x
    for fila in (-.46, .46):
        for n in range(niveles):
            m = niveles - n; z0 = .03 + n * (ALTO + .014)
            for i in range(m):
                x = (i - (m - 1) / 2) * PASO
                for s in (-1, 1): R.append(rot((0, 1, 0), -s * INC) @ base @ (np.eye(3) if s > 0 else np.diag([1, 1, 1.]))); C.append((x + s * H / 2 * math.sin(INC), fila, z0 + H / 2 * math.cos(INC)))
            for i in range(m - 1): x = (i - (m - 2) / 2) * PASO; C.append((x, fila, z0 + ALTO + .004)); R.append(np.array([[0, 1., 0], [-1, 0, 0], [0, 0, 1]]) @ np.eye(3))   # tumbadas entre picos: el alto va en x
    return np.array(C), np.array(R)
@njit(cache=True)
def paso(c, v, R, w, b, bv, act, t, dt, seed_f):
    g = 9.8; n_ = len(c); Ix = 1 / 12 * 1.146 ** 2; Iy = 1 / 12 * .82 ** 2; Iz = Ix + Iy
    for i in range(n_):
        if t < act[i]: continue
        M = R[i]; nn = M[:, 2].copy(); vi = v[i]; sp = math.sqrt(vi[0] ** 2 + vi[1] ** 2 + vi[2] ** 2) + 1e-9; vn = vi[0] * nn[0] + vi[1] * nn[1] + vi[2] * nn[2]; f = np.zeros(3); f[2] = -g; an = -1.7 * sp * vn; T = np.zeros(3)
        for k in range(3): f[k] += an * nn[k] - .10 * sp * vi[k]
        vt = np.empty(3)
        for k in range(3): vt[k] = (vi[k] - vn * nn[k]) / sp
        # el empuje cae por delante del centro: da cabeceo
        r = vt * .16; T[0] += r[1] * an * nn[2] - r[2] * an * nn[1]; T[1] += r[2] * an * nn[0] - r[0] * an * nn[2]; T[2] += r[0] * an * nn[1] - r[1] * an * nn[0]
        for sx in (-.41, .41):
            for sy in (-.573, 0., .573):
                rx = M[0, 0] * sx + M[0, 1] * sy; ry = M[1, 0] * sx + M[1, 1] * sy; rz = M[2, 0] * sx + M[2, 1] * sy; X = c[i, 0] + rx; Z = c[i, 2] + rz; piso = .028 + .0016 * i
                if abs(X) > 2.5: piso = 1.24 + .0016 * i
                if Z < piso and (piso < 1 or Z > .9):
                    px = vi[0] + w[i, 1] * rz - w[i, 2] * ry; py = vi[1] + w[i, 2] * rx - w[i, 0] * rz; pz = vi[2] + w[i, 0] * ry - w[i, 1] * rx; N = 420 * (piso - Z) - 9 * min(pz, 1.)
                    if N < 0: N = 0.
                    mu = .5 * N / (math.sqrt(px * px + py * py) + .15); fx, fy = -mu * px, -mu * py; f[0] += fx; f[1] += fy; f[2] += N; T[0] += ry * N - rz * fy; T[1] += rz * fx - rx * N; T[2] += rx * fy - ry * fx
        for k in range(3): v[i, k] += f[k] * dt
        L = np.empty(3)
        for k in range(3): L[k] = M[0, k] * T[0] + M[1, k] * T[1] + M[2, k] * T[2]
        wl = np.empty(3)
        for k in range(3): wl[k] = M[0, k] * w[i, 0] + M[1, k] * w[i, 1] + M[2, k] * w[i, 2]
        I = (Ix, Iy, Iz); q0 = (I[1] - I[2]) * wl[1] * wl[2]; q1 = (I[2] - I[0]) * wl[2] * wl[0]; q2 = (I[0] - I[1]) * wl[0] * wl[1]; aw = (1.1, 1.1, .5)
        wl[0] += ((L[0] + q0) / I[0] - aw[0] * wl[0]) * dt; wl[1] += ((L[1] + q1) / I[1] - aw[1] * wl[1]) * dt; wl[2] += ((L[2] + q2) / I[2] - aw[2] * wl[2]) * dt; m = math.sqrt(wl[0] ** 2 + wl[1] ** 2 + wl[2] ** 2)
        if m > 26: wl *= 26 / m
        for k in range(3): w[i, k] = M[k, 0] * wl[0] + M[k, 1] * wl[1] + M[k, 2] * wl[2]
        bv[i] += (-38. ** 2 * b[i] - 2 * .13 * 38 * bv[i] + 34 * (f[0] * nn[0] + f[1] * nn[1] + f[2] * nn[2] + g * nn[2])) * dt; b[i] += bv[i] * dt; b[i] = min(.5, max(-.5, b[i]))
        for k in range(3): c[i, k] += v[i, k] * dt
        a = math.sqrt(w[i, 0] ** 2 + w[i, 1] ** 2 + w[i, 2] ** 2)
        if a > 1e-6:
            x, y, z = w[i, 0] / a, w[i, 1] / a, w[i, 2] / a; s, co = math.sin(a * dt), math.cos(a * dt); K = np.array(((co + x * x * (1 - co), x * y * (1 - co) - z * s, x * z * (1 - co) + y * s), (y * x * (1 - co) + z * s, co + y * y * (1 - co), y * z * (1 - co) - x * s), (z * x * (1 - co) - y * s, z * y * (1 - co) + x * s, co + z * z * (1 - co)))); Q = np.zeros((3, 3))
            for p in range(3):
                for q in range(3):
                    for k in range(3): Q[p, q] += K[p, k] * M[k, q]
            u = math.sqrt(Q[0, 0] ** 2 + Q[1, 0] ** 2 + Q[2, 0] ** 2); Q[:, 0] /= u; d = Q[0, 0] * Q[0, 1] + Q[1, 0] * Q[1, 1] + Q[2, 0] * Q[2, 1]; Q[:, 1] -= d * Q[:, 0]; u = math.sqrt(Q[0, 1] ** 2 + Q[1, 1] ** 2 + Q[2, 1] ** 2); Q[:, 1] /= u; Q[0, 2] = Q[1, 0] * Q[2, 1] - Q[2, 0] * Q[1, 1]; Q[1, 2] = Q[2, 0] * Q[0, 1] - Q[0, 0] * Q[2, 1]; Q[2, 2] = Q[0, 0] * Q[1, 1] - Q[1, 0] * Q[0, 1]; R[i] = Q
def simula(dur=7., vc=5.4, sem=4):
    rg = np.random.default_rng(sem); c, R = castillo(); n = len(c); v = np.zeros((n, 3)); w = np.zeros((n, 3)); b = np.zeros(n); bv = np.zeros(n); y0 = -.92; act = np.zeros(n); imp = np.zeros((n, 3)); iw = np.zeros((n, 3))
    for i in range(n):
        p = c[i] - np.array([0, 0, .42]); d = math.hypot(math.hypot(p[0], p[1] * .4), p[2]); act[i] = max(0, (c[i][1] - .41 - y0) / vc) * (1 if d < 1 else .4) + .035 * d; u = p / (np.linalg.norm(p) + .12); cerca = math.exp(-d * .75)
        imp[i] = np.array([u[0] * (1.7 + 6.2 * cerca), u[1] * 1.4 + 5.2 * math.exp(-d * .9), (2.1 + 5.0 * math.exp(-d * .45)) * (1 if p[2] > .1 else .8)]) * rg.uniform(.75, 1.25) + rg.normal(0, .5, 3); iw[i] = R[i] @ np.array([rg.normal(0, 4.), rg.normal(0, 4.), rg.normal(0, 1.5)]) * (.5 + 1.2 * cerca)
    C, Q, B = [], [], []; sub = 8; dt = DT / sub; K = int(dur / DT); hecho = np.zeros(n, bool)
    for k in range(K):
        C.append(c.copy()); Q.append(R.copy()); B.append(b.copy()); t = k * DT
        for j in range(sub):
            tt = t + j * dt
            for i in np.nonzero(~hecho & (act <= tt))[0]: v[i] = imp[i]; w[i] = iw[i]; bv[i] = rg.choice((-1, 1)) * rg.uniform(4, 11) * math.exp(-c[i][2] * .25); hecho[i] = True
            paso(c, v, R, w, b, bv, act, tt, dt, 0)
    np.savez_compressed(FIL, C=np.array(C, np.float32), R=np.array(Q, np.float32), B=np.array(B, np.float32), act=act); return np.array(C), np.array(Q), np.array(B)
if __name__ == '__main__':
    import cv2, time
    t0 = time.time(); C, R, B = simula(); print('sim', time.time() - t0, np.isfinite(C).all(), np.abs(B).max()); L = []
    for t in (0, .05, .12, .25, .5, .9, 1.6, 3.5):
        im = np.full((620, 520, 3), 18, np.uint8); k = int(t / DT); cam = np.array([1.5, 7.5, 1.6]); f = 520
        fw = np.array([-.2, -1, .02]); fw /= np.linalg.norm(fw); ri = np.cross(fw, [0, 0, 1]); ri /= np.linalg.norm(ri); up = np.cross(ri, fw); q = []
        for i in range(52): e = [C[k, i] + R[k, i] @ np.array([sx * .41, sy * .573, 0]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; p = [(e_ - cam) for e_ in e]; q.append((np.mean([x @ fw for x in p]), [(260 + f * (x @ ri) / max(.2, x @ fw), 330 - f * (x @ up) / max(.2, x @ fw)) for x in p], (R[k, i][:, 2] @ (cam - C[k, i])) > 0))
        for d, p, fr in sorted(q, key=lambda x: -x[0]): cv2.fillConvexPoly(im, np.array(p, np.int32), (215, 235, 245) if fr else (60, 50, 150), cv2.LINE_AA); cv2.polylines(im, [np.array(p, np.int32)], True, (30, 30, 30), 1, cv2.LINE_AA)
        cv2.putText(im, str(t), (10, 30), 0, .8, (0, 200, 255), 2); L.append(im)
    cv2.imwrite('/home/claude/c/cas.png', np.vstack([np.hstack(L[:4]), np.hstack(L[4:])]))
