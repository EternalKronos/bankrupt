"""El castillo de naipes y cómo revienta. Física de verdad (MuJoCo): 52 cartas que se apoyan unas en otras y la moneda, que lleva el camino de cine.py. Nada se mueve hasta que algo lo toca: el castillo se sostiene solo, por rozamiento.
A eso se le suma el aire (las cartas planean y cabecean) y un poco de flexión cuando las golpean. Devuelve posiciones por tiempo del mundo; la cámara lenta la pone la película al leerlas. Eje y = avance de la moneda; el castillo está centrado en y=0."""
import os, sys, numpy as np, math
A, H = .82, 1.146; G = .0065; FIL = os.path.join(os.path.expanduser('~'), 'm', 'castillo.npz'); INC = math.radians(18); DT = 1 / 240; GRAV = 9.8
ALTO = H * math.cos(INC) + 2 * G * math.sin(INC); PASO = 2 * H * math.sin(INC) + .02
def rot(ax, a):
    ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def castillo(niveles=4):
    """centros y giros. Carta: ancho en x local, alto en y local, cara hacia +z local"""
    C, R = [], []; base = np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]); e = G / math.cos(INC)   # de pie: ancho local -> y, alto local -> z, normal -> x
    for fila in (-.46, .46):
        for n in range(niveles):
            m = niveles - n; z0 = n * (ALTO + 4 * G + .003)
            for i in range(m):
                x = (i - (m - 1) / 2) * PASO
                for s in (-1, 1): R.append(rot((0, 1, 0), -s * INC) @ base); C.append((x + s * (H / 2 * math.sin(INC) + e), fila, z0 + H / 2 * math.cos(INC) + G * math.sin(INC)))
            for i in range(m - 1): x = (i - (m - 2) / 2) * PASO; C.append((x, fila, z0 + ALTO + G + .001 + (2 * G + .001) * (i % 2))); R.append(np.array([[0, 1., 0], [-1, 0, 0], [0, 0, 1]]))   # tumbadas entre picos: el alto va en x
    return np.array(C), np.array(R)
def quat(R):
    import mujoco; q = np.zeros(4); mujoco.mju_mat2Quat(q, np.asarray(R, float).ravel()); return q
def modelo(RM, GM, roz=.55):
    import mujoco
    C, R = castillo(); f = lambda v: ' '.join(f'{x:.6f}' for x in v); b = ''.join(f'<body name="c{i}" pos="{f(C[i])}" quat="{f(quat(R[i]))}"><freejoint/><geom type="box" size="{A / 2} {H / 2} {G}" mass=".02" friction="{roz} .002 .0001" solref=".0025 1" solimp=".95 .99 .001" condim="4"/></body>' for i in range(len(C)))
    x = f'''<mujoco><option timestep=".0004" gravity="0 0 -{GRAV}" cone="elliptic" impratio="20" integrator="implicitfast" iterations="60" noslip_iterations="6"/><size memory="400M"/><worldbody>
    <geom name="suelo" type="plane" size="20 20 1" friction=".6 .002 .0001" solref=".003 1" condim="4"/><geom type="box" pos="4 0 .62" size="1.5 9 .62" friction=".6 .01 .001" solref=".004 1"/><geom type="box" pos="-4 0 .62" size="1.5 9 .62" friction=".6 .01 .001" solref=".004 1"/>
    <body name="moneda" pos="0 -5 {RM}"><freejoint/><geom name="moneda" type="cylinder" size="{RM} {GM}" quat=".70710678 .70710678 0 0" mass="4" friction=".35 .002 .0001" solref=".0015 .7" contype="1" conaffinity="1" condim="4"/></body>{b}</worldbody></mujoco>'''
    m = mujoco.MjModel.from_xml_string(x); s = m.geom('suelo').id; q = m.geom('moneda').id; m.geom_contype[q] = 2; m.geom_conaffinity[q] = 2   # la moneda no choca con el suelo: su camino ya lo tiene en cuenta
    for g in range(m.ngeom):
        if g != q and m.geom_type[g] == mujoco.mjtGeom.mjGEOM_BOX and m.geom_bodyid[g]: m.geom_contype[g] = 3; m.geom_conaffinity[g] = 3
    return m
def asienta(m, d, bc, t=.8):
    """deja que el castillo se apoye solo, con mucho freno, hasta que se queda quieto"""
    import mujoco
    fr = m.geom_friction[:, 0].copy(); m.geom_friction[:, 0] = 1.2; d.qpos[:3] = (0, -50, 50); K = int(t / m.opt.timestep)
    for k in range(K): d.qpos[:3] = (0, -50, 50); d.qvel[:6] = 0; d.qvel[6:] *= .9 if k < K * .7 else .97; mujoco.mj_step(m, d)
    m.geom_friction[:, 0] = fr; d.qvel[:] = 0; d.time = 0; mujoco.mj_forward(m, d); return d.qpos.copy()
def simula(pose, RM=.41, GM=.041, dur=7., t0=0., aire=1., golpe=1.3, umbral=.5, demora=.035, merma=.86, sem=17, verb=True):
    """pose(t) -> (posición, giro 3x3) de la moneda en tiempo del mundo, con el castillo en y=0. golpe: empujón extra que se lleva cada carta la primera vez que la toca la moneda o algo que ya vuela"""
    import mujoco
    m = modelo(RM, GM); d = mujoco.MjData(m); n = 52; h = m.opt.timestep; K = int(dur / DT); sub = round(DT / h); h = DT / sub; m.opt.timestep = h; jm = 0; bc = [m.body(f'c{i}').id for i in range(n)]; gm = m.geom('moneda').id; g2c = np.full(m.ngeom, -1); g2c[[m.body_geomadr[b] for b in bc]] = np.arange(n)
    C, Q, B = [], [], []; b = np.zeros(n); bv = np.zeros(n); toc = np.full(n, np.inf); vant = np.zeros((n, 3)); mas = m.body_mass[bc[0]]; rg = np.random.default_rng(sem); qp = np.array([m.jnt_qposadr[m.body_jntadr[x]] for x in bc]); qv = np.array([m.jnt_dofadr[m.body_jntadr[x]] for x in bc]); viva = False; cola = []; E = np.zeros(n); gc = np.array([m.body_geomadr[b_] for b_ in bc])
    def pon(t):
        p, R = pose(t); p2, R2 = pose(t + h); d.qpos[:3] = p; d.qpos[3:7] = quat(R); d.qvel[:3] = (np.asarray(p2) - p) / h; dR = np.asarray(R).T @ np.asarray(R2); d.qvel[3:6] = np.array([dR[2, 1] - dR[1, 2], dR[0, 2] - dR[2, 0], dR[1, 0] - dR[0, 1]]) / 2 / h
    q0 = asienta(m, d, bc)
    for k in range(K):
        X = d.xpos[bc].copy(); M = d.xmat[bc].reshape(n, 3, 3).copy(); C.append(X); Q.append(M); B.append(b.copy()); 
        for j in range(sub):
            t = t0 + k * DT + j * h; pon(t)
            if not viva: d.qpos[7:] = q0[7:]; d.qvel[6:] = 0
            M = d.xmat[bc].reshape(n, 3, 3); v = d.qvel[qv[:, None] + np.arange(3)]; nn = M[:, :, 2]; sp = np.linalg.norm(v, axis=1) + 1e-9; vn = (v * nn).sum(1); an = -1.7 * sp * vn * aire; F = an[:, None] * nn - .10 * sp[:, None] * v; r = (v - vn[:, None] * nn) / sp[:, None] * .16 * np.minimum(1, sp / 2)[:, None]; T = np.cross(r, an[:, None] * nn); wl = d.qvel[qv[:, None] + np.arange(3, 6)]; ww = np.einsum('nij,nj->ni', M, wl); T -= .11 * ww * aire
            F *= mas; T *= mas; d.xfrc_applied[bc, :3] = F; d.xfrc_applied[bc, 3:] = T
            mujoco.mj_step(m, d)
            if d.ncon:
                g = d.contact.geom[:d.ncon]; a, c = g2c[g[:, 0]], g2c[g[:, 1]]; mon = (g == gm).any(1)
                nuevos = np.unique(np.concatenate([a[mon], c[mon]])); nuevos = [i for i in nuevos if i >= 0 and toc[i] == np.inf]; vm = d.qvel[:3].copy()
                for i in nuevos:
                    viva = True; toc[i] = t
                    if golpe: E[i] = 1.; u = d.xpos[bc[i]] - d.qpos[:3]; u /= np.linalg.norm(u) + .1; d.qvel[qv[i]:qv[i] + 3] += golpe * (vm * .55 + u * 2.6 + np.array([0, 0, 2.6]) * rg.uniform(.6, 1.2)); d.qvel[qv[i] + 3:qv[i] + 6] += golpe * rg.normal(0, 1, 3) * (5, 5, 1.5)
                if golpe and viva:   # una carta que ya vuela y choca de verdad con otra (no la que solo estaba apoyada) le pasa parte del golpe
                    V_ = d.qvel[qv[:, None] + np.arange(3)]
                    for z in np.nonzero(~mon & (a >= 0) & (c >= 0))[0]:
                        i, l = a[z], c[z]; e = d.contact.frame[z][:3]
                        if E[i] < E[l]: i, l, e = l, i, -e
                        if E[l] or E[i] < .2 or t < toc[i] + .012: continue
                        W_ = lambda q: V_[q] + np.cross(d.xmat[bc[q]].reshape(3, 3) @ d.qvel[qv[q] + 3:qv[q] + 6], d.contact.pos[z] - d.xpos[bc[q]])
                        if (W_(i) - W_(l)) @ e < umbral: continue
                        E[l] = E[i] * merma; toc[l] = min(toc[l], t); cola.append((t + demora * rg.uniform(.7, 1.3), l, e * 1.2 + V_[i] * .3))
                for q_ in [q_ for q_ in cola if q_[0] <= t]:   # y sale despedida un instante después: el golpe sube por el castillo carta a carta
                    cola.remove(q_); _, l, dv = q_; u = d.xpos[bc[l]] - np.array([d.qpos[0] * .3, d.qpos[1] * .5, .3]); u /= np.linalg.norm(u) + .3; d.qvel[qv[l]:qv[l] + 3] += golpe * E[l] * (dv + u * 2.4 + np.array([0, .5, 2.4]) * rg.uniform(.5, 1.2)); d.qvel[qv[l] + 3:qv[l] + 6] += golpe * E[l] * rg.normal(0, 1, 3) * (5, 5, 1.5)
                if viva: suelta = np.linalg.norm(d.qvel[qv[:, None] + np.arange(3)], axis=1) > .6; m.geom_friction[gc[suelta], 0] = .2
            v2 = d.qvel[qv[:, None] + np.arange(3)]; ac = ((v2 - v) / h * nn).sum(1) - an if viva else 0 * b; ac = np.where(np.linalg.norm(v2, axis=1) > .15, ac, 0)
            bv += (-38. ** 2 * b - 2 * .13 * 38 * bv - 30 * np.clip(ac, -400, 400)) * h; b += bv * h; b = np.clip(b, -.4, .4)
    C, Q, B = np.array(C, np.float32), np.array(Q, np.float32), np.array(B, np.float32); np.savez_compressed(FIL, C=C, R=Q, B=B, toc=toc)
    if verb: mo = np.linalg.norm(C - C[0], axis=2) > .004; pr = np.where(mo.any(0), mo.argmax(0) * DT, 9); print('primer toque de la moneda', np.sort(toc)[:6].round(3), 'empiezan a moverse', np.sort(pr)[[0, 1, 5, 10, 20, 30, 40, 51]].round(3), 'finito', np.isfinite(C).all(), 'flexión', np.abs(B).max().round(2))
    return C, Q, B, toc
def pinta(C, R, ts, sal, cam=(1.5, 7.5, 1.6), mira=(-.2, -1, .02), f=520, pose=None, RM=.41, alto=620, col=4):
    import cv2; L = []; cam = np.array(cam, float)
    for t in ts:
        im = np.full((alto, 520, 3), 18, np.uint8); k = min(len(C) - 1, int(round(t / DT))); fw = np.array(mira, float); fw /= np.linalg.norm(fw); ri = np.cross(fw, [0, 0, 1]); ri /= np.linalg.norm(ri); up = np.cross(ri, fw); q = []; P = lambda e: [(260 + f * ((x - cam) @ ri) / max(.2, (x - cam) @ fw), alto * .53 - f * ((x - cam) @ up) / max(.2, (x - cam) @ fw)) for x in e]
        for i in range(len(C[0])): e = [C[k, i] + R[k, i] @ np.array([sx * .41, sy * .573, 0]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; q.append((np.mean([(x - cam) @ fw for x in e]), P(e), (215, 235, 245) if (R[k, i][:, 2] @ (cam - C[k, i])) > 0 else (60, 50, 150)))
        if pose: p, Rm = pose(t); e = [np.asarray(p) + np.asarray(Rm) @ np.array([RM * math.cos(a), 0, RM * math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 30)[:-1]]; q.append((np.mean([(x - cam) @ fw for x in e]), P(e), (40, 180, 255)))
        for d_, p, c in sorted(q, key=lambda x: -x[0]): cv2.fillConvexPoly(im, np.array(p, np.int32), c, cv2.LINE_AA); cv2.polylines(im, [np.array(p, np.int32)], True, (30, 30, 30), 1, cv2.LINE_AA)
        cv2.putText(im, f'{t:.2f}', (10, 30), 0, .8, (0, 200, 255), 2); L.append(im)
    L += [L[-1] * 0] * (-len(L) % col); cv2.imwrite(sal, np.vstack([np.hstack(L[i:i + col]) for i in range(0, len(L), col)]))
if __name__ == '__main__':
    import time
    t0 = time.time(); q = float(sys.argv[1]) if len(sys.argv) > 1 else .28; VEL = 5.52; y0 = -.92 - .41
    def pose(t): y = y0 + VEL * t; x = q * y; a = -math.pi / 2 - math.atan(q); return np.array([x, y, .41]), rot((0, 0, 1), a) @ rot((0, 1, 0), -y * math.hypot(1, q) / .41)
    if 'quieto' in sys.argv: C, R, B, toc = simula(lambda t: (np.array([0, -5 + .0 * t, .41]), np.eye(3)), dur=.05)
    else: C, R, B, toc = simula(pose, dur=2.5)
    print('sim', round(time.time() - t0, 1)); pinta(C, R, (0, .03, .07, .12, .2, .3, .45, .6, .8, 1.1, 1.6, 2.4), '/home/claude/c/cas.png', pose=pose)
