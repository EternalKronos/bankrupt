"""Los movimientos de las portadas, con choques de verdad (MuJoCo).  python3 portada_mov.py filo
Sale img/port_ID_mov.pza: MOV1, cabecera JSON {hz, n cuerpos, t: {nombre: [desde, hasta]}, g: {nombre: [[segundo, fuerza, x]...]}} y por fotograma y cuerpo x y z (metros*1000) y cuaternión (x y z w *30000) en int16. Core.mov lo abre.
Ejes de MuJoCo: x, -z, y del juego."""
import mujoco, numpy as np, json, struct, os, sys, math
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'juego', 'img', ''); HZ = 60
def guarda(ID, tramos, golpes):
    fr = []; t = {}
    for k, f in tramos.items(): t[k] = [len(fr), len(fr) + len(f)]; fr += f
    a = np.array(fr); n = a.shape[1]; p = np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1); w, x, y, z = (a[..., 3 + i] for i in range(4)); q = np.stack([x, z, -y, w], -1)
    for i in range(1, len(q)): s = (q[i] * q[i - 1]).sum(-1) < 0; q[i][s] *= -1
    h = json.dumps(dict(hz=HZ, n=n, t=t, g=golpes), separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); b = b'MOV1' + struct.pack('<I', len(h)) + h + np.concatenate([np.round(p * 1000).clip(-32767, 32767), np.round(q * 30000)], -1).astype('<i2').tobytes(); open(OUT + f'port_{ID}_mov.pza', 'wb').write(b); print(ID, t, {k: len(v) for k, v in golpes.items()}, len(b) // 1024, 'KB')
def graba(m, d, cuerpos, seg, antes=None, para=None, libre=0):
    """simula y devuelve los fotogramas y los golpes"""
    ids = [m.body(c).id for c in cuerpos]; dt = m.opt.timestep; n = int(round(1 / HZ / dt)); fr = []; go = []; ult = {}; F = np.zeros(6); t0 = d.time; geo = {g: ids.index(m.geom_bodyid[g]) for g in range(m.ngeom) if m.geom_bodyid[g] in ids}
    for k in range(int(seg * HZ)):
        fr.append(np.concatenate([d.xpos[ids], d.xquat[ids]], 1).copy()); mx = {}
        for _ in range(n):
            if antes: antes(d.time - t0)
            mujoco.mj_step(m, d)
            for c in range(d.ncon):
                C = d.contact[c]; i = geo.get(C.geom1, geo.get(C.geom2)); mujoco.mj_contactForce(m, d, c, F); mx[i] = max(mx.get(i, 0), F[0])
        for i, f in mx.items():
            if f > 9 * ult.get(i, 0) + libre: go.append([round(k / HZ, 3), round(float(f), 1), round(float(d.xpos[ids[i]][0]), 2)])
        ult = {i: max(mx.get(i, 0), ult.get(i, 0) * .8) for i in range(len(ids))}
        if para and para(): break
    return fr, go
def filo():
    S = 1.75; H = S / 2; BORDE = 3.; G = 62.; X = [-2.86, -.95, .96, 2.87]; sitio = [(X[0], 1.86), (X[1], 1.9), (X[2], 1.84), (X[3], 2.86), (-1.02, 1.8), (.93, 1.92)]; carr = [-4, -2, 0, 2, 4]; anch = [.62, .7, .72, .85, .62]; largo = .6
    cu = ''.join(f'<body name="b{i}" pos="0 0 {40 + 5 * i}"><freejoint name="b{i}"/><geom type="box" size="{H - .045} {H - .045} {H - .045}" density="1" friction=".55 .01 .001" solref=".008 1.15" solimp=".85 .97 .01"/></body>' for i in range(6))
    ju = ''.join(f'<body name="j{i}" pos="{carr[i]} 0 .95"><joint name="j{i}" type="slide" axis="0 -1 0" damping="0"/><geom type="box" size="{anch[i]} {largo} .75" mass="400" friction=".3 .01 .001" solref=".008 .9" contype="2" conaffinity="1"/></body>' for i in range(5))
    m = mujoco.MjModel.from_xml_string(f'''<mujoco><option timestep="0.00041666" gravity="0 0 {-G}" integrator="implicitfast" cone="elliptic" impratio="4"/><default><geom margin="0"/></default><worldbody>
      <geom name="mesa" type="box" pos="0 7 -.5" size="30 {7 + BORDE + .0} .5" friction=".55 .01 .001" solref=".008 1.1" contype="1" conaffinity="1"/>
      <geom name="frente" type="box" pos="0 {-5.62 - .5} -5.3" size="30 .5 4.95" friction=".4 .01 .001" solref=".008 .6"/>{cu}{ju}</worldbody></mujoco>''')
    d = mujoco.MjData(m); r = np.random.default_rng(4); q = lambda i: m.jnt_qposadr[m.joint(f'b{i}').id]; v = lambda i: m.jnt_dofadr[m.joint(f'b{i}').id]; J = [m.joint(f'j{i}').id for i in range(5)]; jq = [m.jnt_qposadr[j] for j in J]; jv = [m.jnt_dofadr[j] for j in J]
    def pon(i, p, e, w=(0, 0, 0), vel=(0, 0, 0)): Q = np.empty(4); mujoco.mju_euler2Quat(Q, np.array(e, float), 'xyz'); d.qpos[q(i):q(i) + 7] = [p[0], -p[1], p[2], *Q]; d.qvel[v(i):v(i) + 6] = [*vel, *w]
    lejos = lambda: [(d.qpos.__setitem__(a, -60.), d.qvel.__setitem__(b, 0.)) for a, b in zip(jq, jv)]
    # entrada: caen de uno en uno, un poco ladeados
    sale_en = [.0, .1, .2, .32, .5, .62]; puestos = set()
    for i in range(6): pon(i, (sitio[i][0], sitio[i][1], 14 + 3 * i), (0, 0, 0))
    giro = [(r.uniform(-.07, .07), r.uniform(-.06, .06), r.uniform(-.05, .05)) for _ in range(6)]; giro[3] = (.015, .02, .03); giro[4] = (.02, -.03, .05); giro[5] = (-.03, .02, -.04); VO = float(os.environ.get('VO', 2.3))
    def entra(t):
        lejos()
        for i in range(6):
            if t < sale_en[i]: pon(i, (sitio[i][0], sitio[i][1] - (1.0 if i == 3 else 0), 9.5 + (1.75 if i > 3 else 0)), giro[i], (0, 0, 0))
            elif i not in puestos: puestos.add(i); pon(i, (sitio[i][0], sitio[i][1] - (1.0 if i == 3 else 0), 9.5 + (1.75 if i > 3 else 0)), giro[i], (0, 0, 0), (0, -VO if i == 3 else 0, -4 if i > 3 else -7))   # la O llega resbalando y se queda en el canto
    mujoco.mj_forward(m, d); A, ga = graba(m, d, [f'b{i}' for i in range(6)], 1.9, entra, None, 25); print('quietas', np.abs(d.qvel[:36]).max().round(3)); print(np.array(A[-1])[:, :3].round(2))
    if os.environ.get('SOLO'): return
    # salida: los cinco juguetes arrancan, las alcanzan por detrás y las tiran
    z0 = -8.05 + .5; t0 = [.03, 0, .05, .02, .07]; sigue = [1., 1., 1., 1., 1.]
    def cur(t):   # punta del juguete: de z=-8.05 al borde
        T1, L, D, V1 = .6, 8.85, 10.95, 8.5   # llega a los tacos a V1 y los empuja frenando
        if t <= 0: return 0., 0.
        if t < T1: u = t / T1; return L * (3 * u * u - 2 * u ** 3) + V1 * T1 * (u ** 3 - u * u), (L * (6 * u - 6 * u * u) + V1 * T1 * (3 * u * u - 2 * u)) / T1
        k = V1 / (D - L); return D - (D - L) * math.exp(-k * (t - T1)), V1 * math.exp(-k * (t - T1))
    def corre(t):
        for i in range(5):
            p, w = cur(t - t0[i]); d.qpos[jq[i]] = z0 + p - largo - .5; d.qvel[jv[i]] = w
        for i in range(6):   # las virutas frenan lo que entra en ellas
            if d.qpos[q(i) + 2] < -1.3: d.qvel[v(i):v(i) + 3] *= .996; d.qvel[v(i) + 3:v(i) + 6] *= .994
    B, gb = graba(m, d, [f'b{i}' for i in range(6)], 1.9, corre, None, 25); print(np.array(B[-1])[:, :3].round(2)); print('salida golpes', gb[:20]); print('entrada golpes', ga)
    guarda('filo', dict(entra=A, sale=B), dict(entra=ga, sale=gb)); json.dump([[cur(i / 60 - t0[k])[0] for k in range(5)] for i in range(60)], open('/tmp/filo_corre.json', 'w'))
def domino():
    """dos columnas de fichas grandes que caen hacia delante: DO / MI / NO"""
    W, Hh, D = 2.2, 4.4, .66; X = 1.24; Z = [-5.0, -1.26, 2.48]; G = 62.
    cu = ''.join(f'<body name="b{r * 2 + c}" pos="{(-1, 1)[c] * X} {-Z[r]} {Hh / 2}"><freejoint name="b{r * 2 + c}"/><geom type="box" size="{W / 2 - .05} {D / 2 - .05} {Hh / 2 - .05}" density="1" friction=".5 .01 .001" solref=".008 1.1" solimp=".85 .97 .01"/></body>' for r in range(3) for c in range(2))
    m = mujoco.MjModel.from_xml_string(f'''<mujoco><option timestep="0.00041666" gravity="0 0 {-G}" integrator="implicitfast" cone="elliptic" impratio="4"/><worldbody><geom name="mesa" type="box" pos="0 0 -.5" size="30 30 .5" friction=".5 .01 .001" solref=".008 1.1"/>{cu}</worldbody></mujoco>''')
    d = mujoco.MjData(m); mujoco.mj_forward(m, d); v = lambda i: m.jnt_dofadr[m.joint(f'b{i}').id]; dado = set()
    def dedo(t):   # el empujón: solo a las dos de atrás
        for i, a in ((0, .03), (1, .17)):
            if t >= a and i not in dado: dado.add(i); d.qvel[v(i) + 3] = 1.9; d.qvel[v(i) + 1] = -1.9 * Hh / 2
    graba(m, d, [f'b{i}' for i in range(6)], .3); A, ga = graba(m, d, [f'b{i}' for i in range(6)], 1.7, dedo, None, 60); print(np.array(A[-1])[:, :3].round(2)); print(ga); guarda('domino', dict(sale=A), dict(sale=ga))
if __name__ == '__main__': globals()[sys.argv[1]]()
