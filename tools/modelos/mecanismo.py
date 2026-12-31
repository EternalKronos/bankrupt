#!/usr/bin/env python3
"""Las tripas de la tragaperras: la moneda entra por la ranura, rueda por el raíl, cae en el platillo, y el peso suelta los engranajes y cierra el interruptor. Unidades: la moneda mide 1 de radio. x derecha, z arriba, la cámara mira hacia +y."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
import arte, monedero, cv2
from mathutils import Quaternion
cl = lambda x, a=0., b=1.: max(a, min(b, x)); lerp = lambda a, b, k: a + (b - a) * k
def ss(a, b, x): x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x)
T0 = 15.73; MO = .115   # módulo: radio = MO * dientes / 2
def engrane(n, t, m, ra=5, cubo=.0, col=None, eje=None):
    """rueda dentada con radios curvos, aro y cubo; eje en y"""
    r = MO * n / 2; ro, ri = r + MO * .92, r - MO * 1.15; p = []
    for i in range(n):
        for k, rr in ((-.27, ri), (-.235, r), (-.13, ro), (.13, ro), (.235, r), (.27, ri)): a = 2 * pi * (i + k) / n; p.append((rr * math.cos(a), rr * math.sin(a)))
    h = []; r1, r0 = ri - .16 - .03 * r, .2 + .16 * r
    if r > .9:
        for i in range(ra):
            a0, a1 = 2 * pi * i / ra, 2 * pi * (i + 1) / ra; g = .1 + .03 * r; c = [(r1 * math.cos(a), r1 * math.sin(a)) for a in np.linspace(a0 + g / r1, a1 - g / r1, 14)] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in np.linspace(a1 - g / r0 * .8, a0 + g / r0 * .8, 8)]; h.append(c[::-1])
    o = [shape('e', [p] + h, t, m, .018, 2), lathe('cu', smooth_prof([(0, t * .5 + .16), (.1, t * .5 + .16), (.14, t * .5 + .1), (.14, t * .5 + .06), (.24 + .05 * r, t * .5 + .05), (.26 + .05 * r, t * .5), (.26 + .05 * r, -t * .5)], 3), eje or m, 40)]
    if r > 1.2: o.append(lathe('ar', [(r1 - .02, t * .5), (r1 + .0, t * .5 + .025), (r1 + .05, t * .5 + .025), (r1 + .07, t * .5)], m, 96))
    if r > .9: o += [at(lathe('to', [(0, .05), (.045, .045), (.06, .0)], eje or m, 14), ((r0 * .72) * math.cos(a), (r0 * .72) * math.sin(a), t * .5 + .04)) for a in np.linspace(0, 2 * pi, 6)[:-1]] if r > 1.2 else []
    q = join('eng', o); q.data.transform(Matrix.Rotation(pi / 2, 4, 'X')); return q   # tapa hacia -y
def perlado(n=1024, c=26):
    """acabado de relojería: círculos cepillados que se pisan"""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); h = np.zeros((n, n), np.float32); s = n / c; k = np.full((n, n), -1.)
    for j in range(-1, c + 1):
        for i in range(-1, c + 1): cx, cy = (i + .5 + .5 * (j % 2)) * s, (j + .5) * s; a0, a1, b0, b1 = [int(np.clip(v, 0, n)) for v in (cy - s, cy + s, cx - s, cx + s)]; d = np.hypot(x[a0:a1, b0:b1] - cx, y[a0:a1, b0:b1] - cy); m = d < s * .78; h[a0:a1, b0:b1][m] = (.5 + .5 * np.sin(d * 1.9))[m]
    return h
class Mecanismo:
    def __init__(s):
        s.sc = reset(8); world('#1a120c', .25); G = dict(laton=mat('laton', '#e2a74c', .2, 1, bump=('noise', 60, .03)), cobre=mat('cobre', '#c8683a', .2, 1), acero=mat('acero', '#b9bec6', .16, 1), oscuro=mat('oscuro', '#4a3524', .32, 1), rubi=mat('rubi', '#d01530', .05, coat=1.), negro=mat('negro', '#0b0c10', .25, coat=.5), brasa=mat('brasa', '#ffb050', .5, emit=9)); s.G = G; s.gir = []
        pl = mat('placa', '#26313f', .3, 1); N, Lk = pl.node_tree.nodes, pl.node_tree.links; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, .7, 0); Lk.new(tc.outputs['Object'], mp.inputs[0]); w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'X'; w.wave_profile = 'SAW'; w.inputs['Scale'].default_value = .42; Lk.new(mp.outputs[0], w.inputs['Vector']); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 5; m2 = N.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value = (.1, 1, 14); Lk.new(mp.outputs[0], m2.inputs[0]); Lk.new(m2.outputs[0], n2.inputs['Vector']); ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; Lk.new(n2.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .12; Lk.new(w.outputs[1], ad.inputs[2]); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .12; Lk.new(ad.outputs[0], bu.inputs['Height']); Lk.new(bu.outputs[0], N['Principled BSDF'].inputs['Normal'])
        mesh('placa', [(-14, 2.6, -14), (14, 2.6, -14), (14, 2.6, 12), (-14, 2.6, 12)], [(0, 1, 2, 3)], pl, False); random.seed(4)
        for (x, z, r0) in ((-3.6, -2.0, 3.1), (1.0, 3.9, 3.4), (7.2, 2.6, 2.7), (4.9, -4.2, 3.6)): [tube('fil', [(x + q * math.cos(a), 2.58, z + q * math.sin(a)) for a in np.linspace(0, 2 * pi, 90)[:-1]], .025, G['laton'], 5, True) for q in (r0, r0 + .14)]
        for i in range(46): at(lathe('tor', smooth_prof([(0, .1), (.1, .09), (.16, .03), (.17, 0)], 3), G['oscuro' if i % 3 else 'acero'], 6 if i % 2 else 24), (random.uniform(-9, 9), 2.58, random.uniform(-9, 8)), (pi / 2, 0, 0))
        # tren de engranajes: cada uno engrana con el anterior (dientes, padre, ángulo, capa, material)
        tren = [(46, None, (4.9, -4.2), .55, 'laton'), (18, 0, 2.35, .55, 'acero'), (34, 1, 1.75, .55, 'cobre'), (14, 2, .55, .55, 'laton'), (40, 3, .25, .55, 'laton'), (22, 0, -2.5, .55, 'cobre'), (58, 5, -2.75, .55, 'laton'), (16, 6, 1.9, .55, 'acero'), (30, 7, 2.3, .55, 'cobre'), (20, 2, 2.6, .55, 'acero'), (52, 9, 2.2, .55, 'laton')]
        P = []
        for i, (n, pa, a, y, m) in enumerate(tren):
            r = MO * n / 2
            if pa is None: x, z = a; w, fa = 1., 0.
            else: n0, x0, z0, w0, f0 = P[pa]; r0 = MO * n0 / 2; x, z = x0 + (r + r0) * math.cos(a), z0 + (r + r0) * math.sin(a); w = -w0 * n0 / n; fa = a + pi + pi / n - (a - f0) * -n0 / n * 1.0; fa = (a + pi) + pi / n + (a - f0) * n0 / n
            P.append((n, x, z, w, fa)); g = engrane(n, .26, G[m], 5 if n < 40 else 6, eje=G['acero' if m != 'acero' else 'laton']); g.location = (x, y + 1.1, z); s.gir.append((g, w, fa))
        for n, x, z, w, y, m in ((26, 3.2, -1.2, -1.3, .75, 'acero'), (18, 6.4, -1.9, 2.1, .7, 'cobre'), (24, .7, -5.6, 1.6, .6, 'acero'), (38, -3.6, -2.0, -.8, 2.1, 'oscuro'), (44, 1.0, 3.9, .7, 2.2, 'oscuro'), (32, 7.2, 2.6, -.9, 2.1, 'oscuro')): g = engrane(n, .2, G[m], 5, eje=G['laton']); g.location = (x, y, z); s.gir.append((g, w, 0.))
        # raíl
        s.R0, s.R1 = V3(-5.6, 0, 3.55), V3(.4, 0, 2.0); d = (s.R1 - s.R0).normalized(); nrm = Vector((-d.z, 0, d.x)); s.d, s.n = d, nrm
        for y in (-.2, .2): tube('ra', [tuple(s.R0 - d * 1.5 + Vector((0, y, 0))), tuple(s.R1 + Vector((0, y, 0))), tuple(s.R1 + d * .25 - nrm * .12 + Vector((0, y, 0)))], .055, G['laton'], 12)
        for k in range(7): p = s.R0.lerp(s.R1, k / 6); tube('tr', [tuple(p + Vector((0, -.2, -.05))), tuple(p + Vector((0, 0, -.22))), tuple(p + Vector((0, .2, -.05)))], .035, G['acero'], 8); tube('ti', [tuple(p + Vector((0, 0, -.2))), tuple(p + Vector((0, 1., -.45))), tuple(p + Vector((0, 2.6, -.45)))], .05, G['oscuro'], 8)
        for k in range(9): p = s.R0.lerp(s.R1, (k + .5) / 9) + nrm * 2.35; at(lathe('bo', [(.11 * math.sin(a), -.11 * math.cos(a)) for a in np.linspace(0, pi, 12)], G['brasa'], 18), tuple(p + Vector((0, .55, 0)))); at(lathe('ca', [(.08, 0), (.15, .02), (.16, .12), (.1, .16)], G['laton'], 20), tuple(p + Vector((0, .62, 0))), (-pi / 2, 0, 0))
        # el tope del final del raíl: aquí se para la moneda antes de caer al platillo
        pt = Vector((1.78, 0, 2.46)); xt = pt.x + 1.006; o = [box('tp', .1, .5, 1.5, G['laton'], .03, 3, (xt + .09, 0, pt.z + .1)), at(lathe('tg', smooth_prof([(0, .04), (.16, .035), (.2, 0), (.2, -.05)], 3), G['rubi'], 28), (xt + .035, 0, pt.z), (0, -pi / 2, 0)), tube('ts', [(xt + .13, 0, pt.z + .1), (xt + .5, .05, pt.z + .1), (xt + .62, .5, pt.z + .1), (xt + .62, 2.6, pt.z + .1)], .07, G['acero'], 10)]; [at(lathe('tt', [(0, .06), (.07, .05), (.08, 0)], G['acero'], 6), (xt + .035, 0, pt.z + q), (0, -pi / 2, 0)) for q in (-.52, .72)]
        # palanca con platillo
        s.PIV = Vector((3.7, 0, -.75)); L_ = [tube('bz', [(-2.1, 0, 0), (0, 0, .1), (2.3, 0, 0)], .11, G['acero'], 12, rs=[.7, 1.3, .7]), at(lathe('pl', smooth_prof([(0, -.02), (.8, 0), (1.0, .14), (1.06, .16), (1.02, .06), (.8, -.1), (0, -.14)], 3), G['laton'], 48), (-2.1, 0, .02)), at(lathe('pe', smooth_prof([(0, -.6), (.4, -.6), (.46, -.5), (.46, .0), (.3, .1), (.12, .16), (0, .16)], 3), G['cobre'], 40), (2.3, 0, -.2)), at(lathe('ej', smooth_prof([(0, .4), (.16, .38), (.24, .28), (.24, -.28), (.16, -.38), (0, -.4)], 3), G['laton'], 32), (0, 0, .1), (pi / 2, 0, 0)), at(lathe('ru', smooth_prof([(0, .52), (.08, .48), (.12, .4)], 3), G['rubi'], 24), (0, 0, .1), (pi / 2, 0, 0))]; s.pal = join('palanca', L_); s.pal.location = s.PIV
        tube('so', [(3.7, .45, -.65), (3.7, .45, -3.6), (3.7, 1.2, -4.4), (3.7, 2.6, -4.4)], .14, G['oscuro'], 12)
        # interruptor de cuchillas
        s.SW = Vector((6.6, -.35, -3.3)); at(box('ba', 2.4, .3, 1.5, G['negro'], .08, 4), tuple(s.SW + Vector((.55, .42, 0)))); 
        for z in (-.38, .38):
            for y in (-.13, .13): at(box('mo', .5, .06, .3, G['cobre'], .02, 2), tuple(s.SW + Vector((-.3, y, z))))
            at(box('bi', .4, .34, .34, G['cobre'], .04, 3), tuple(s.SW + Vector((1.45, .06, z))))
        s.cu = join('cuchilla', [box('c1', 1.95, .1, .22, G['cobre'], .02, 2, (-.95, 0, -.38)), box('c2', 1.95, .1, .22, G['cobre'], .02, 2, (-.95, 0, .38)), box('c3', .22, .16, 1.0, G['negro'], .05, 3, (-1.6, 0, 0)), at(lathe('mg', smooth_prof([(0, .9), (.16, .86), (.2, .6), (.13, .3), (.11, 0)], 3), G['rubi'], 28), (-1.6, -.05, 0), (pi / 2, 0, 0))]); s.cu.location = s.SW + Vector((1.45, 0, 0))
        s.chi = [at(mesh('ch', *esferita(), mat('chispa', '#cfe4ff', .5, emit=70), True, None), tuple(s.SW + Vector((-.1, -.1, z)))) for z in (-.38, .38)]; s.cel = point(tuple(s.SW + Vector((-.2, -.7, 0))), 0, '#bcd8ff', .15); s.vuelan = []
        random.seed(9); mc = mat('chis', '#ffc46a', .5, emit=40); mc.cycles.emission_sampling = 'NONE'
        for i in range(70): a = random.uniform(0, 2 * pi); q = mesh('cs', [(-.02, 0, -.16), (.02, 0, -.16), (.012, 0, .16), (-.012, 0, .16), (0, -.02, 0), (0, .02, 0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], mc, False); s.vuelan.append((q, Vector((math.cos(a) * random.uniform(1, 7) - 2, random.uniform(-7, .5), math.sin(a) * random.uniform(1, 6) + 1.5)), random.uniform(0, .05)))
        s.mon = monedero.moneda_fina(); s.mon.rotation_mode = 'QUATERNION'
        area((-7.5, -4.5, 7.5), (-1, .5, 1), 2.2, 900, '#ffdca8'); area((8, -5, 3.), (4, 1, -2), 1.6, 520, '#ff9a4a', 4); area((-3, -6, -6), (2, 1, -2), 3, 260, '#6f9fe0'); area((3.5, -6.5, -7.5), (3.4, 1, -3), 2.2, 760, '#ffb866', 5); area((-4, -5, 0), (2.5, 1, -2.5), 1.2, 420, '#ffd9a0', 4); area((9.5, -3, -5), (6, 1, -3), 1.4, 380, '#ff7a3a', 4); area((2, -2.5, 7), (2, 1, 0), 1., 240, '#ffe8c4', 5); area((-6.6, 0, 7.4), (-5.2, 0, 3), .5, 420, '#fff0d0', 1.6)
        s.cam = camera((0, -9, 0), (0, 0, 0), 50); s.cam.rotation_mode = 'QUATERNION'; s.cam.data.dof.use_dof = True
    def moneda(s, u):
        """cae al raíl, bota, rueda, da contra el tope y cae al platillo: todo con la misma gravedad y sin tocar nada antes de tiempo"""
        LR = (s.R1 - s.R0).length; e = 1.05; G_ = 125.; T1 = .17; T2 = .69; T3 = .94; TT = .755
        if u < T1: a = u - T1; return s.R0 + s.n * e + Vector((3.2 * a, 0, -11. * a - .5 * G_ * a * a + 0)), -3. * a, .25 * (1 - u / T1)
        if u < T2: k = (u - T1) / (T2 - T1); dd = LR * (.42 * k + .58 * k * k); b = u - T1; h = max(0, 5.2 * b - .5 * G_ * b * b, (2.1 * (b - .0832) - .5 * G_ * (b - .0832) ** 2) if b > .0832 else 0); return s.R0 + s.d * dd + s.n * (e + h), -dd / 1., 0.
        p0 = s.R1 + s.n * e; tgt = s.PIV + Vector((-2.1, 0, 1.04)); a = u - T2; v0 = s.d * (LR * 1.58 / (T2 - T1)); f = lambda q: Vector((p0.x + (1.78 - p0.x) * q / (TT - T2), 0, p0.z + v0.z * q - .5 * G_ * q * q)); p = f(min(a, TT - T2))
        if u > TT: b = u - TT; D = T3 - TT; k = min(1, b / D); vz = (tgt.z - p.z + .5 * G_ * D * D) / D; p = p + Vector(((tgt.x - p.x) * k, 0, vz * b - .5 * G_ * b * b))
        if u > T3: q = s.brazo(u); b = u - T3; p = s.PIV + Matrix.Rotation(q, 3, 'Y') @ Vector((-2.1, 0, 1.04 + .16 * abs(math.sin(b * 13)) * math.exp(-b * 7)))
        return p, -LR - 5.5 * (1 - math.exp(-a * 3.)) * .55, .0
    def brazo(s, u): a = u - .94; return -.02 if a < 0 else -.02 - .42 * (1 - math.exp(-a * 9) * math.cos(a * 17))
    def giro(s, u): a = max(0, u - .97); return 5.5 * (a ** 2 / (a + .22)) + .05 * u
    def corte(s, u): return ss(1.2, 1.44, u) ** 2
    def camara(s, t):
        u = t - T0; m, _, _ = s.moneda(max(0, u)); a = ss(.0, .7, u); b = ss(.74, 1.12, u); c = ss(1.02, 1.5, u)
        p = (m + Vector((-1.6, -4.4, 1.5))).lerp(m + Vector((1.7, -4.6, .6)), a); l = m + Vector((lerp(-.1, .6, a), 0, lerp(.35, -.1, a))); p = p.lerp(Vector((.4, -10.2, .4)), b); l = l.lerp(Vector((2.9, 0, -1.5)), b); p = p.lerp(Vector((4.6, -4.6, -1.7)), c); l = l.lerp(s.SW + Vector((.2, 0, .05)), c); foc = lerp((m - p).length - .1, (s.SW - p).length, c); return p, l, lerp(.22, -.14, a) + lerp(0, .34, b) - lerp(0, .3, c), lerp(48, 58, b) - 8 * c, foc, 1.1
    def clava(s, f0, f1, fps=30):
        """devuelve nada: deja claves imagen a imagen"""
        V0 = [s.cam, s.mon, s.pal, s.cu, s.cel] + [g for g, _, _ in s.gir] + [q for q, _, _ in s.vuelan] + s.chi; qa = qb = None
        for f in range(f0, f1 + 1):
            t = f / fps; u = t - T0; k = lambda o, dp: o.keyframe_insert(dp, frame=f); p, l, r, fov, foc, fst = s.camara(t); a = max(0, u - .94); p = p + Vector((math.sin(a * 70), 0, math.cos(a * 81))) * .05 * math.exp(-a * 9) * (a > 0) + Vector((math.sin(t * 5), 0, math.sin(t * 6.1))) * .012; q = (l - p).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), r)
            if qa and qa.dot(q) < 0: q.negate()
            qa = q.copy(); s.cam.location = p; s.cam.rotation_quaternion = q; s.cam.data.angle = math.radians(fov); s.cam.data.dof.focus_distance = foc; s.cam.data.dof.aperture_fstop = fst / 2.4; k(s.cam, 'location'); k(s.cam, 'rotation_quaternion'); k(s.cam.data, 'lens'); k(s.cam.data.dof, 'focus_distance')
            m, g, la = s.moneda(max(0, u)); q = Quaternion((0, 0, 1), la) @ Quaternion((0, 1, 0), -g)
            if qb and qb.dot(q) < 0: q.negate()
            qb = q.copy(); s.mon.location = m; s.mon.rotation_quaternion = q; k(s.mon, 'location'); k(s.mon, 'rotation_quaternion'); s.pal.rotation_euler.y = s.brazo(u); k(s.pal, 'rotation_euler'); G = s.giro(u)
            for g_, w, fa in s.gir: g_.rotation_euler.y = -(fa + w * G); k(g_, 'rotation_euler')
            s.cu.rotation_euler.y = -.0 + 1.0 * (1 - s.corte(u)); k(s.cu, 'rotation_euler'); fl = ss(1.4, 1.43, u) * (.55 + .45 * math.sin(u * 230)); s.cel.data.energy = 900 * fl * (1 + 4 * ss(1.46, 1.58, u)); k(s.cel.data, 'energy')
            for c_ in s.chi: c_.scale = (fl * .5 + ss(1.46, 1.58, u) * 3 + 1e-4,) * 3; k(c_, 'scale')
            for q_, v, r0 in s.vuelan:
                a = max(0, u - 1.41 - r0); vv = v + Vector((0, 0, -14 * a)); q_.location = s.SW + Vector((-.1, -.1, 0)) + v * a + Vector((0, 0, -7 * a * a)); q_.rotation_mode = 'QUATERNION'; q_.rotation_quaternion = vv.to_track_quat('Z', 'Y'); q_.scale = (1 if a > 0 else 1e-4,) * 3; [k(q_, d) for d in ('location', 'rotation_quaternion', 'scale')]
        import cine; cine.recta(*V0)
V3 = lambda x, y, z: Vector((x, y, z))
def esferita(n=14): v = [(.16 * math.sin(pi * j / 8) * math.cos(2 * pi * i / n), .16 * math.sin(pi * j / 8) * math.sin(2 * pi * i / n), .16 * math.cos(pi * j / 8)) for j in range(9) for i in range(n)]; return v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(8) for i in range(n)]
