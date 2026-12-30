"""La racha: un santuario con su pebetero, y los cofres.  python3 racha.py prueba|fondo|lena|pega|cofres|piezas
El fondo sale en dos fotos: una con la luna y los faroles, y otra solo con la luz del fuego en blanco. El juego las suma y le da color a la segunda."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'juego', 'img', ''); R = random.Random(12)
CAM, TGT, FOV, SUBE = (0, 4.6, 20), (0, 4.2, 0), 46, -.1   # la misma camara que racha.js
def esfera(r, m, loc, sc=(1, 1, 1), n=20): o = lathe('e', [(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, pi, n // 2 + 1)], m, n); return at(o, loc, (0, 0, 0), sc)
def columna(m, x, z, h=8.6, y0=-.9, r=.62):
    b = lathe('basa', smooth_prof([(0, 0), (r * 1.55, 0), (r * 1.55, .16), (r * 1.42, .18), (r * 1.5, .26), (r * 1.46, .38), (r * 1.2, .44), (r * 1.18, .5), (r * 1.3, .56), (r * 1.27, .66), (r * 1.05, .74), (0, .74)], 3), m, 48); at(b, P(x, y0, z)); n = 20; v, f = [], []; K = 14; S = n * 8
    for j in range(K + 1):
        t = j / K; q = r * (1 - .16 * t ** 1.6)
        for i in range(S): a = i / S * 2 * pi; g = abs(math.sin(a * n / 2)); v.append((q * (1 - .085 * math.sqrt(g)) * math.cos(a), q * (1 - .085 * math.sqrt(g)) * math.sin(a), t * (h - 1.6)))
    for j in range(K):
        for i in range(S): k = (i + 1) % S; f.append((j * S + i, j * S + k, (j + 1) * S + k, (j + 1) * S + i))
    at(mesh('fuste', v, f, m, True, .5), P(x, y0 + .74, z)); y = y0 + .74 + h - 1.6; q = r * .84
    at(lathe('collar', smooth_prof([(q, 0), (q * 1.1, .03), (q * 1.1, .08), (q, .1), (q * 1.02, .2), (q * 1.35, .42), (q * 1.4, .5), (0, .5)], 3), m, 48), P(x, y, z))
    for s in (-1, 1):   # volutas jonicas
        p = [(s * (q * 1.02 + .27 * (1 - t / 26) * math.cos(t * .62 + (0 if s > 0 else 0)) * 1.0), .26 + .27 * (1 - t / 26) * math.sin(t * .62)) for t in range(24)]
        for zz in (.36, -.36): o = tube('v', [P(x + a, y + b, z + zz) for a, b in p], .055, m, 8)
        at(lathe('ojo', [(0, -.42), (.07, -.42), (.07, .42), (0, .42)], m, 16), P(x + s * q * 1.02, y + .26, z), (pi / 2, 0, 0)); at(lathe('rollo', [(.3, -.33), (.24, -.12), (.22, 0), (.24, .12), (.3, .33)], m, 32), P(x + s * q * 1.02, y + .26, z), (pi / 2, 0, 0))
    box('abaco', q * 3.1, q * 2.5, .14, m, .03, loc=P(x, y + .58, z)); return y + .65
LENOS = [(.35, 1.02, 1.75), (1.55, .98, 1.7), (2.65, 1.05, 1.8), (3.75, .95, 1.65), (4.75, 1.0, 1.75), (5.75, 1.02, 1.6)]   # los mismos que en fuego.py, que simula la llama alrededor de ellos
def leno(i, m, y0=4.5):
    """tronco a medio quemar: corteza con surcos, nudos y la punta comida por el fuego"""
    a, d, l = LENOS[i]; p = Vector((d * math.cos(a), d * math.sin(a), -.02)); q = (Vector((-.13 * math.cos(a + .5), -.13 * math.sin(a + .5), 1.02 + .1 * math.sin(i * 2.1))) - p).normalized(); g = random.Random(40 + i); n, K = 40, 46; v, f = [], []; ph = [g.uniform(0, 6.28) for _ in range(9)]; nud = [(g.uniform(.2, .8), g.uniform(0, 6.28)) for _ in range(3)]
    for k in range(K + 1):
        t = k / K; b = .128 * (1 - .16 * t) * (1 + .05 * math.sin(t * 9 + ph[0])); b *= 1 if t < .86 else max(.12, 1 - ((t - .86) / .14) ** 1.6 * .85); cx, cy = .03 * math.sin(t * 4 + ph[1]), .03 * math.sin(t * 5.3 + ph[2])
        for j in range(n): w = j / n * 2 * pi; e = 1 + .05 * math.sin(w * 7 + ph[3] + 2.2 * math.sin(t * 6 + ph[4])) + .045 * math.sin(w * 13 + ph[5] + 3 * math.sin(t * 9)) + .03 * math.sin(w * 3 + t * 21) + g.gauss(0, .012) + sum(.3 * math.exp(-((t - z) / .035) ** 2 - (math.remainder(w - z2, 2 * pi) / .35) ** 2) for z, z2 in nud); v.append((cx + b * e * math.cos(w), cy + b * e * math.sin(w), t * l))
    for k in range(K):
        for j in range(n): h = (j + 1) % n; f.append((k * n + j, k * n + h, (k + 1) * n + h, (k + 1) * n + j))
    f += [tuple(range(n))[::-1], tuple(range(K * n, K * n + n))]; o = mesh('leno', v, f, m, True, .9); o.matrix_world = Matrix.Translation(p + Vector((0, 0, y0))) @ q.to_track_quat('Z', 'Y').to_matrix().to_4x4()
def quemado(luz=0, osc=1.):
    """carbon de lena: negro cuarteado con ceniza; luz enciende las grietas y el corazon"""
    m = mat('carbon', '#120e0c', .95, spec=.35 * osc); n = m.node_tree.nodes; l = m.node_tree.links; b = n.get('Principled BSDF'); N = lambda k, **a: [x := n.new('ShaderNode' + k), [setattr(x, c, d) for c, d in a.items()]][0]; tc = N('TexCoord'); ge = N('NewGeometry'); mp = N('Mapping'); mp.inputs['Scale'].default_value = (1, 1, .5); l.new(tc.outputs['Object'], mp.inputs['Vector'])
    vo = N('TexVoronoi', feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value = 13; no = N('TexNoise'); no.inputs['Scale'].default_value = 5; no.inputs['Detail'].default_value = 8; mx = N('MixRGB'); mx.inputs[0].default_value = .3; l.new(mp.outputs[0], no.inputs['Vector']); l.new(mp.outputs[0], mx.inputs[1]); l.new(no.outputs['Color'], mx.inputs[2]); l.new(mx.outputs[0], vo.inputs['Vector'])
    bu = N('Bump'); bu.inputs['Strength'].default_value = .9; bu.inputs['Distance'].default_value = .03; cr = N('MapRange'); cr.inputs[1].default_value = 0; cr.inputs[2].default_value = .12; l.new(vo.outputs['Distance'], cr.inputs[0]); l.new(cr.outputs[0], bu.inputs['Height']); l.new(bu.outputs[0], b.inputs['Normal'])
    ra = N('ValToRGB'); e = ra.color_ramp.elements; e[0].position = .4; e[0].color = lin('#0d0a09'); e[1].position = .72; e[1].color = lin('#5d564f'); q = e.new(.56); q.color = lin('#1f1713'); [setattr(z, 'color', [c * osc for c in z.color[:3]] + [1]) for z in e]; l.new(no.outputs['Fac'] if 'Fac' in no.outputs else no.outputs[0], ra.inputs[0]); l.new(ra.outputs[0], b.inputs['Base Color'])
    if luz:
        M = lambda op, a, c: [x := N('Math', operation=op), [l.new(z, x.inputs[i]) if hasattr(z, 'links') else setattr(x.inputs[i], 'default_value', z) for i, z in enumerate((a, c))]][0].outputs[0]; se = N('SeparateXYZ'); l.new(ge.outputs['Position'], se.inputs[0]); ro = M('SQRT', M('ADD', M('MULTIPLY', se.outputs[0], se.outputs[0]), M('MULTIPLY', se.outputs[1], se.outputs[1])), 0.); ca = M('SUBTRACT', M('SUBTRACT', 1.5, M('MULTIPLY', ro, .75)), M('MULTIPLY', M('SUBTRACT', se.outputs[2], 4.5), .75))
        n2 = N('TexNoise'); n2.inputs['Scale'].default_value = 2.6; n2.inputs['Detail'].default_value = 5; l.new(ge.outputs['Position'], n2.inputs['Vector']); ca = M('MULTIPLY', ca, M('MULTIPLY', M('MAXIMUM', M('SUBTRACT', n2.outputs[0], .43), 0.), 8.)); g1 = N('MapRange'); g1.inputs[1].default_value = .085; g1.inputs[2].default_value = .0; l.new(vo.outputs['Distance'], g1.inputs[0]); gr = M('ADD', M('POWER', g1.outputs[0], 2.2), M('MULTIPLY', no.outputs[0], .16)); b.inputs['Emission Color'].default_value = (1, 1, 1, 1); l.new(M('MULTIPLY', M('MULTIPLY', M('MAXIMUM', ca, 0.), gr), luz), b.inputs['Emission Strength'])
    return m
def pebetero(br, oro, carb):
    """cuenco de bronce sobre tres patas de garra; el borde queda a y = 4.5"""
    c = lathe('cuenco', smooth_prof([(0, 3.18), (.24, 3.2), (.5, 3.3), (.98, 3.62), (1.3, 4.05), (1.42, 4.34), (1.5, 4.46), (1.64, 4.5), (1.66, 4.56), (1.56, 4.6), (1.42, 4.56), (1.3, 4.4), (1.16, 4.1), (.8, 3.75), (0, 3.6)], 5), br, 144, flute=None)
    for q in c.data.vertices:   # gallones en la panza
        r = math.hypot(q.co.x, q.co.y); a = math.atan2(q.co.y, q.co.x)
        if 3.25 < q.co.z < 4.12 and r > .3: k = math.sin((q.co.z - 3.25) / .87 * pi) ** .7; w = 1 + .055 * k * abs(math.cos(a * 14)); q.co.x *= w; q.co.y *= w
    for i in range(48): a = i / 48 * 2 * pi; esfera(.052, oro, (1.62 * math.cos(a), 1.62 * math.sin(a), 4.48), n=12)
    at(lathe('cinta', [(1.4, 4.2), (1.45, 4.2), (1.47, 4.24), (1.45, 4.29), (1.42, 4.29)], oro, 96), (0, 0, 0)); at(lathe('pomo', smooth_prof([(0, 2.96), (.1, 2.98), (.16, 3.06), (.1, 3.14), (.2, 3.2), (0, 3.2)], 3), oro, 28), (0, 0, 0))
    for k in range(3):
        a = pi / 2 + k * 2 * pi / 3 + pi; C, S = math.cos(a), math.sin(a); p = [(.98, 2.42), (1.02, 2.56), (.86, 2.86), (.92, 3.2), (1.22, 3.5), (1.5, 3.86), (1.56, 4.2), (1.46, 4.42)]; tube('pata', [(r * C, r * S, z) for r, z in p], .1, br, 14, kind='N', rs=[1.25, 1.05, .85, 1.0, 1.25, 1.15, .95, .8])
        for d in (-.13, 0, .13): esfera(.095, br, (1.08 * C - d * S, 1.08 * S + d * C, 2.39), (1, 1, .8), 14); esfera(.03, oro, (1.17 * C - d * S, 1.17 * S + d * C, 2.36), n=8)
        o = lathe('roseta', [(0, .09), (.05, .085), (.08, .05), (.17, .06), (.19, .03), (.2, 0)], oro, 40, flute=(8, .16)); o.matrix_world = Matrix.Translation((1.63 * C, 1.63 * S, 3.92)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(pi / 2, 4, 'Y')
        b = a + pi / 3; C, S = math.cos(b), math.sin(b)   # argollas
        esfera(.12, oro, (1.44 * C, 1.44 * S, 4.02), n=16); o = lathe('argolla', [(.27 + .04 * math.cos(t), .04 * math.sin(t)) for t in np.linspace(0, 2 * pi, 11)], oro, 40); o.matrix_world = Matrix.Translation((1.56 * C, 1.56 * S, 3.74)) @ Matrix.Rotation(b, 4, 'Z') @ Matrix.Rotation(pi / 2 - .12, 4, 'Y')
    at(lathe('aro', [(.93 + .045 * math.cos(t), .045 * math.sin(t)) for t in np.linspace(0, 2 * pi, 11)], br, 72), (0, 0, 2.9))
    for i in range(130):   # carbones y unos lenos
        a = R.random() * 6.283; r = math.sqrt(R.random()) * 1.22; q = esfera(R.uniform(.11, .21), carb, (r * math.cos(a), r * math.sin(a), 4.36 + .2 * (1 - (r / 1.22) ** 2) + R.uniform(-.06, .08)), (R.uniform(.7, 1.2), R.uniform(.7, 1.2), R.uniform(.6, 1)), 8); q.data.shade_flat()
    for i in range(len(LENOS)): leno(i, carb)
def gato(m, b, x, y, z, rot):
    """sentado de espaldas, mirando el fuego"""
    o = [lathe('c', smooth_prof([(0, 0), (.3, .02), (.38, .16), (.34, .42), (.23, .74), (.17, .92), (0, 1.0)], 5), m, 32), esfera(.225, m, (0, -.1, 1.1), (1.1, 1, .92), 28)]
    for s in (-1, 1): o += [at(lathe('oreja', [(.095, -.05), (.055, .1), (.01, .2)], m, 12), (s * .13, -.1, 1.26), (0, s * .3, 0), (1, .55, 1)), esfera(.2, m, (s * .24, -.02, .16), (.75, 1.25, .8), 20), esfera(.085, m, (s * .3, -.3, .05), (.9, 1.7, .6), 14)]
    q = join('gato', o); mod(q, 'REMESH', mode='VOXEL', voxel_size=.016); mod(q, 'SMOOTH', iterations=6, factor=.5); apply(q); q.data.shade_smooth(); q.data.materials.clear(); q.data.materials.append(m)
    c = tube('cola', [(0, .3, .08), (.3, .42, .07), (.62, .3, .07), (.8, .02, .07), (.74, -.26, .1), (.56, -.36, .16)], .075, m, 12, kind='N', rs=[1.2, 1.1, 1, .95, .85, .6]); p = esfera(.055, b, (.55, -.36, .165), n=12)
    bpy.context.view_layer.update()
    for k in (q, c, p): k.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot + pi, 4, 'Z') @ Matrix.Scale(1.12, 4) @ k.matrix_world
def buho(m, cl, ne, pi_, x, y, z, e=1.2):
    o = [lathe('b', smooth_prof([(0, 0), (.16, .02), (.27, .2), (.3, .42), (.25, .62), (.2, .7)], 4), m, 28), esfera(.245, m, (0, 0, .82), (1.1, .95, .9), 28), at(lathe('pecho', [(0, .05), (.15, .035), (.2, 0)], cl, 24), (0, -.285, .36), (pi / 2 - .08, 0, 0), (1, 1.35, 1))]
    for s in (-1, 1): o += [at(lathe('p', [(.06, -.02), (.03, .1), (0, .2)], m, 8), (s * .17, -.03, .98), (0, s * .5, 0)), at(lathe('d', [(0, .03), (.09, .025), (.122, 0), (.122, -.04)], cl, 24), (s * .105, -.222, .85), (pi / 2, s * .28, 0)), esfera(.062, ne, (s * .108, -.25, .85), n=16), esfera(.24, m, (s * .21, .05, .38), (.45, .8, 1.25), 18), at(lathe('i', [(0, .008), (.075, .006), (.08, 0)], pi_, 24), (s * .108, -.254, .85), (pi / 2, s * .28, 0))]
    o += [at(lathe('pi', [(.035, 0), (0, .12)], pi_, 8), (0, -.25, .81), (pi / 2 + .8, 0, 0))]
    bpy.context.view_layer.update()
    for q in o: q.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(-.25, 4, 'Z') @ Matrix.Scale(e, 4) @ q.matrix_world
def anfora(m, b, x, y, z, s=1): at(lathe('a', smooth_prof([(0, 0), (.24, 0), (.26, .06), (.16, .14), (.34, .5), (.52, 1.0), (.5, 1.42), (.28, 1.72), (.17, 1.86), (.17, 2.12), (.27, 2.2), (.27, 2.26), (.14, 2.24), (.13, 2.0)], 5), m, 48), P(x, y, z), (0, 0, 0), s); at(lathe('f', [(.515, .98), (.535, 1.0), (.535, 1.2), (.52, 1.22)], b, 48), P(x, y, z), (0, 0, 0), s); [tube('asa', [P(x + q * s * a, y + s * h, z) for a, h in ((.17, 2.08), (.4, 2.12), (.56, 1.86), (.5, 1.5), (.42, 1.44))], .045 * s, m, 10, kind='N') for q in (-1, 1)]
PEB = []
def santuario(brasa=0, osc=1.):
    piedra = ramp_mat('piedra', 'noise', .9, [(.0, '#8d8271'), (.42, '#a59a86'), (.56, '#b9ae98'), (.7, '#93887a')], .62, distort=1.4, detail=12, bump=.16); marmol = ramp_mat('marmol', 'noise', .7, [(0, '#c9c0ae'), (.46, '#d8d0be'), (.5, '#a1957f'), (.53, '#dbd3c1'), (.75, '#c4baa6')], .3, distort=3, detail=10, coat=.2); br = mat('bronce', '#a9743a', .3, 1, bump=('noise', 26, .05)); oro = mat('oro', '#e0a848', .22, 1); carb = quemado(brasa, osc); barro = mat('barro', '#8a4326', .6, bump=('noise', 20, .06)); neg = mat('negro', '#15110f', .4); hoja = mat('hoja', '#2f5a2a', .55); hoja2 = mat('hoja2', '#477a34', .55); pelo = ramp_mat('pelo', 'noise', 1.1, [(.36, '#7d3a12'), (.46, '#d08a44'), (.6, '#dc9a55'), (.68, '#8f4414')], .85, distort=.6, detail=3, stretch=(1, 1, 6)); pluma = mat('pluma', '#6b5238', .8, bump=('noise', 34, .3)); claro = mat('claro', '#dbc48e', .6); farol = mat('farol', '#ffc070', .5, emit=6)
    losas = [ramp_mat(f'losa{i}', 'noise', .8, [(.0, a), (.45, b), (.7, a)], .4 + .1 * i, distort=1.2, detail=12, bump=.1, coat=.15) for i, (a, b) in enumerate((('#857a69', '#a39782'), ('#968a77', '#b3a78f'), ('#75695b', '#93866f')))]
    # escalones y suelo de anillos de losas
    for k, (r, y) in enumerate(((3.5, -.6), (2.75, -.3), (2.05, 0))): at(lathe('escalon', [(0, y), (r - .05, y), (r, y - .03), (r + .015, y - .08), (r - .03, y - .1), (r - .03, y - .3)], marmol if k == 2 else piedra, 160), (0, 0, 0))
    for k in range(9):
        r0, r1 = 3.5 + k * 1.05, 3.5 + (k + 1) * 1.05; n = int(9 + k * 4)
        for i in range(n):
            a0, a1 = (i + .5 * (k % 2)) / n * 2 * pi, (i + 1 + .5 * (k % 2)) / n * 2 * pi; S = 10; g = .018; lp = [((r0 + g) * math.cos(a), (r0 + g) * math.sin(a)) for a in np.linspace(a0 + g / r0, a1 - g / r0, S)] + [((r1 - g) * math.cos(a), (r1 - g) * math.sin(a)) for a in np.linspace(a1 - g / r1, a0 + g / r1, S)]; o = shape('losa', [lp], .2, R.choice(losas), .035, 2); o.location = (0, 0, -1.0 + R.uniform(-.012, .012)); o.rotation_euler = (R.uniform(-.003, .003), R.uniform(-.003, .003), 0)
    box('fondo', 60, 60, .1, neg, 0, loc=(0, 0, -1.16))
    # pedestal ochavado con lapida y laureles
    def oct(r): return [(r * math.cos(pi / 8 + i * pi / 4), r * math.sin(pi / 8 + i * pi / 4)) for i in range(8)]
    for r, y0, y1, m, b in ((1.62, 0, .22, marmol, .03), (1.5, .22, .34, marmol, .05), (1.32, .34, 2.0, marmol, .02), (1.44, 2.0, 2.1, marmol, .04), (1.58, 2.1, 2.32, marmol, .03)): o = shape('ped', [oct(r / math.cos(pi / 8))], y1 - y0, m, b); o.location = (0, 0, (y0 + y1) / 2)
    for i in range(8):
        a = i * pi / 4; 
        if i != 6: o = shape('panel', [[(-.4, -.6), (.4, -.6), (.4, .6), (-.4, .6)], [(-.34, -.54), (.34, -.54), (.34, .54), (-.34, .54)]], .06, marmol, .015); o.matrix_world = Matrix.Rotation(a + pi / 2, 4, 'Z') @ Matrix.Translation((0, -1.33, 1.17)) @ Matrix.Rotation(pi / 2, 4, 'X')
    # lapida delantera: hueco oscuro donde el juego pone los dias
    o = shape('lapida', [[(-1.12, -.72), (1.12, -.72), (1.12, .72), (-1.12, .72)], [(-1.0, -.6), (1.0, -.6), (1.0, .6), (-1.0, .6)]], .16, br, .03); o.matrix_world = Matrix.Translation(P(0, 1.2, 1.4)) @ Matrix.Rotation(pi / 2, 4, 'X'); box('tabla', 2.04, .05, 1.24, neg, .01, loc=P(0, 1.2, 1.38))
    for x in (-1.06, 1.06):
        for y in (.54, 1.86): esfera(.045, oro, P(x, y, 1.49), n=12)
    antes = set(bpy.data.objects); pebetero(br, oro, carb); PEB[:] = [o for o in bpy.data.objects if o not in antes]
    # columnata en semicirculo con su entablamento
    pts = [(math.sin(a) * 9.2, -math.cos(a) * 6.2 + 1.2) for a in (-1.42, -.98, -.44, .44, .98, 1.42)]
    for x, z in pts: top = columna(piedra, x, z)
    A = np.linspace(-1.5, 1.5, 66)
    def banda(prof, m):
        v, f = [], []; K = len(prof)
        for a in A:
            for d, y in prof: v.append(P(math.sin(a) * (9.2 - d), y, -math.cos(a) * (6.2 - d) + 1.2))
        for i in range(len(A) - 1):
            for k in range(K - 1): f.append((i * K + k, (i + 1) * K + k, (i + 1) * K + k + 1, i * K + k + 1))
        f += [tuple(range(K)), tuple(range(len(v) - 1, len(v) - K - 1, -1))]; mesh('banda', v, f, m, True, .5)
    banda([(-.6, top), (.6, top), (.6, top + .28), (.64, top + .3), (.64, top + .6), (.7, top + .64), (.62, top + .7), (.62, top + 1.3), (.72, top + 1.36), (.78, top + 1.46), (1.02, top + 1.56), (1.06, top + 1.78), (.98, top + 1.86), (-.6, top + 1.86)], piedra)
    for a in np.linspace(-1.44, 1.44, 39): x, z = math.sin(a) * 8.56, -math.cos(a) * 5.56 + 1.2; [box('trig', .07, .08, .52, marmol, .015, loc=P(x + q * .1 * math.cos(a), top + 1.0, z + q * .1 * math.sin(a)), rot=(0, 0, -a)) for q in (-1, 0, 1)]
    # balaustrada y jarrones
    for a in np.linspace(-1.35, 1.35, 46):
        if min(abs(a - q) for q in (-1.42, -.98, -.44, .44, .98, 1.42)) < .085: continue
        at(lathe('bal', smooth_prof([(0, 0), (.13, 0), (.13, .07), (.07, .12), (.15, .36), (.13, .52), (.06, .78), (.1, .86), (.13, .9), (.13, .98), (0, .98)], 3), piedra, 16), P(math.sin(a) * 9.2, -.72, -math.cos(a) * 6.2 + 1.2))
    banda([(-.2, -.9), (.2, -.9), (.2, -.74), (-.2, -.72)], piedra); banda([(-.22, .26), (.22, .26), (.25, .3), (.25, .42), (.2, .47), (-.22, .47)], piedra)
    anfora(barro, neg, -4.35, -.9, -1.9, 1.05); anfora(barro, neg, 3.55, -.9, -1.7, 1.2); anfora(mat('barro2', '#5d2f20', .5), claro, -6.6, -.9, -.4, .9)
    buho(pluma, claro, neg, oro, 3.55, 1.8, -1.7); gato(pelo, claro, -2.55, -.6, 1.5, -.35)
    # guirnaldas de laurel entre columnas
    H = [lathe('hj', [(0, -.17), (.06, -.03), (.045, .08), (0, .17)], q, 6) for q in (hoja, hoja2)]; [setattr(q, 'scale', (1, .3, 1)) for q in H]
    for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0); n = int(L * 22)
        for i in range(n):
            t = i / n; y = top - .55 - 1.25 * 4 * t * (1 - t) * min(1, L / 5); x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t + .62
            for _ in range(3): dup(R.choice(H), P(x + R.gauss(0, .07), y + R.gauss(0, .08), z + R.gauss(0, .07)), (R.uniform(0, 6.3), R.uniform(0, 6.3), R.uniform(0, 6.3)), (R.uniform(.8, 1.2), .35, R.uniform(.8, 1.2)))
            if i % 9 == 4: esfera(.055, oro, P(x, y - .06, z + .1), n=10)
    for q in H: bpy.data.objects.remove(q)
    # faroles colgados
    for x, z in ((-3.95, -3.1), (3.95, -3.1), (-7.2, -.6), (7.2, -.6)):
        y = 5.0; tube('cadena', [P(x, y + .95, z), P(x, top, z)], .018, br, 5); FAR.append((x, y, z)); at(lathe('techo', smooth_prof([(.0, .95), (.05, .9), (.08, .8), (.3, .62), (.36, .56), (.34, .53), (0, .53)], 3), br, 6), P(x, y, z)); at(lathe('base', [(0, -.12), (.1, -.08), (.3, 0), (.3, .06), (0, .06)], br, 6), P(x, y, z)); at(lathe('luz', [(0, .06), (.1, .1), (.12, .25), (.05, .4), (0, .46)], farol, 12), P(x, y, z)); [tube('v', [P(x + .29 * math.cos(q), y + .05, z + .29 * math.sin(q)), P(x + .29 * math.cos(q), y + .55, z + .29 * math.sin(q))], .018, br, 5) for q in np.linspace(0, 2 * pi, 7)[:-1]]
    # cipreses y colinas a lo lejos
    cip = mat('cipres', '#16281c', .9, bump=('noise', 6, 1))
    for x, z, h in ((-6.8, -16, 11), (-4.9, -19, 9), (5.8, -17, 10), (8.4, -20, 12), (1.1, -24, 7), (-11, -20, 12), (12.5, -18, 10)):
        o = lathe('cip', smooth_prof([(0, 0), (.8, .3), (1.05, 2), (.8, h * .55), (.35, h * .85), (0, h)], 6), cip, 40)
        for q in o.data.vertices: w = 1 + .16 * math.sin(q.co.z * 5 + math.atan2(q.co.y, q.co.x) * 7) + R.uniform(-.06, .06); q.co.x *= w; q.co.y *= w
        at(o, P(x, -3, z))
    col = mat('colina', '#1a2430', 1)
    for z, h, s in ((-46, 5.5, .10), (-62, 8.5, .07)): v = [(x, 46 if z == -46 else 62, -8) for x in range(-60, 61, 2)] + [(x, -z, h * (.45 + .3 * math.sin(x * s + 1) + .2 * math.sin(x * s * 2.7 + z)) - 1) for x in range(-60, 61, 2)]; n = 61; mesh('col', v, [(i, i + 1, i + n + 1, i + n) for i in range(n - 1)], col)
FAR = []
def luces(fuego):
    if fuego:
        world('#000000', 0); m = mat('llama', '#ffffff', emit=75); o = lathe('fuego', smooth_prof([(0, 4.7), (.75, 4.85), (.85, 5.3), (.55, 6.1), (.2, 6.9), (0, 7.2)], 4), m, 24); o.visible_camera = False; c = mat('brasas', '#ffffff', emit=26); d = at(lathe('br', [(0, .02), (1.2, 0)], c, 32), (0, 0, 4.72)); d.visible_camera = False; d.visible_shadow = False; area(P(0, 5.6, 6.5), P(0, 2.2, 0), 2.4, 130, '#ffffff')
    else:
        world('#223250', .34); area(P(-13, 17, -9), P(0, 2, 0), 5, 2600, '#a9c4ff'); area(P(6, 12, 16), P(0, 3, 0), 9, 340, '#7f95d8'); area(P(-3, 3, 13), P(0, 2.4, 0), 4, 260, '#ffd9ac')
        for x, y, z in FAR: point(P(x, y + .25, z + .45), 60, '#ffb060', .15)
def cofre(tb, hr, oro, neg, forro, abre=0):
    """cofre de 2.0 x 1.2; la bisagra esta detras, a y = .86. Devuelve (cuerpo, tapa, monedas)"""
    W, D, H = 2.0, 1.24, .86; c = []; t = []
    for i in range(4):
        y = .12 + i * .19
        for s in (-1, 1): c.append(box('t', W - .1, .09, .18, tb, .018, 2, loc=(0, s * (D / 2 - .045), y + .05))); c.append(box('t', .09, D - .1, .18, tb, .018, 2, loc=(s * (W / 2 - .045), 0, y + .05)))
    c.append(box('fondo', W - .1, D - .1, .08, tb, .01, 1, loc=(0, 0, .1))); c.append(box('forro', W - .2, D - .2, .02, forro, 0, loc=(0, 0, .16)))
    for x in (-.68, 0, .68): 
        for s in (-1, 1): c.append(box('fl', .15, .03, H - .06, hr, .01, 2, loc=(x, s * (D / 2 + .008), H / 2 + .02))); c += [at(lathe('r', [(0, .035), (.024, .028), (.034, 0)], hr, 12), (x, s * (D / 2 + .022), z), (-s * pi / 2, 0, 0)) for z in (.16, .44, .72)]
    for y in (.1, H - .02):
        for s in (-1, 1): c.append(box('b', W + .04, .05, .09, hr, .015, 2, loc=(0, s * (D / 2), y))); c.append(box('b', .05, D + .04, .09, hr, .015, 2, loc=(s * W / 2, 0, y)))
    for x in (-1, 1):
        for y in (-1, 1): c.append(box('esq', .13, .13, H + .02, hr, .03, 3, loc=(x * (W / 2 - .03), y * (D / 2 - .03), H / 2 + .02))); c.append(at(lathe('pie', smooth_prof([(0, -.1), (.07, -.09), (.1, -.03), (.06, .02), (.09, .07), (0, .07)], 3), hr, 18), (x * (W / 2 - .06), y * (D / 2 - .06), 0)))
        c.append(tube('asa', [(x * (W / 2 + .03), -.24, .56), (x * (W / 2 + .15), -.2, .44), (x * (W / 2 + .17), 0, .4), (x * (W / 2 + .15), .2, .44), (x * (W / 2 + .03), .24, .56)], .035, hr, 10, kind='N')); c += [esfera(.06, hr, (x * (W / 2 + .03), s * .24, .57), n=12) for s in (-1, 1)]
    c.append(at(shape('cerr', [[(-.19, -.2), (.19, -.2), (.21, .12), (.12, .2), (-.12, .2), (-.21, .12)]], .06, oro, .02), (0, -D / 2 - .03, .6), (pi / 2, 0, 0))); c.append(at(shape('ojo', [[(.035 * math.cos(a), .03 + .035 * math.sin(a)) for a in np.linspace(-.9, pi + .9, 14)] + [(-.03, -.09), (.03, -.09)]], .02, neg, .002), (0, -D / 2 - .065, .58), (pi / 2, 0, 0)))
    n = 9   # tapa abombada; origen en la bisagra
    for i in range(n): a = pi * (i + .5) / n; t.append(box('d', W - .08, D * math.pi / n / 2 * 1.02, .08, tb, .015, 2, loc=(0, -D / 2 + math.cos(a) * (D / 2 - .05) , math.sin(a) * .46 + .04), rot=(math.atan2(math.cos(a) * .46, -math.sin(a) * (D / 2 - .05)), 0, 0)))
    for x, r in ((-.68, 0), (0, 0), (.68, 0), (-W / 2 + .03, .02), (W / 2 - .03, .02)):
        pr = [(-D / 2 + math.cos(a) * (D / 2 + .012 + r), math.sin(a) * (.52 + r) + .02) for a in np.linspace(0, pi, 22)]; w = .15 if r == 0 else .12; v = [(x + s * w / 2, y, z) for y, z in pr for s in (-1, 1)] + [(x + s * w / 2, -D / 2 + (y + D / 2) * .94, z * .93) for y, z in pr for s in (-1, 1)]; k = len(pr); f = []
        for i in range(k - 1): f += [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1), (2 * i, 2 * k + 2 * i, 2 * k + 2 * i + 2, 2 * i + 2), (2 * i + 1, 2 * i + 3, 2 * k + 2 * i + 3, 2 * k + 2 * i + 1)]
        q = mesh('fl', v, f, hr, True, .5); b = bmesh.new(); b.from_mesh(q.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(q.data); b.free(); t.append(q); t += [at(lathe('r', [(0, .035), (.024, .028), (.034, 0)], hr, 12), (x, -D / 2 + math.cos(a) * (D / 2 + .02 + r), math.sin(a) * (.53 + r) + .02), (-(a - pi / 2), 0, 0)) for a in (.35, .95, pi / 2, pi - .95, pi - .35)]
    for s in (-1, 1): p = [(-D / 2 + math.cos(a) * (D / 2 - .06), math.sin(a) * .47) for a in np.linspace(0, pi, 24)]; q = shape('lado', [p], .07, tb, .01); q.matrix_world = Matrix.Translation((s * (W / 2 - .06), 0, .03)) @ Matrix.Rotation(pi / 2, 4, 'Z') @ Matrix.Rotation(pi / 2, 4, 'X'); t.append(q)
    for y in (0, -D): t.append(box('b', W + .04, .05, .1, hr, .015, 2, loc=(0, y, .03)))
    for s in (-1, 1): t.append(box('b', .05, D, .1, hr, .015, 2, loc=(s * W / 2, -D / 2, .03)))
    t.append(at(shape('pest', [[(-.1, -.2), (.1, -.2), (.12, .1), (-.12, .1)]], .05, oro, .015), (0, -D - .05, .0), (pi / 2, 0, 0))); [t.append(at(lathe('bi', [(0, -.09), (.045, -.09), (.045, .09), (0, .09)], oro, 14), (x, .02, 0), (0, pi / 2, 0))) for x in (-.68, .68)]
    mn = []; cn = lathe('mon', [(0, .016), (.105, .016), (.112, .024), (.128, .024), (.134, .016), (.134, -.016), (.128, -.024), (.112, -.024), (.105, -.016), (0, -.016)], oro, 22); r = random.Random(3)
    for i in range(210): x, y = r.uniform(-.86, .86), r.uniform(-.48, .48); z = .62 + .24 * (1 - (x / .95) ** 2) * (1 - (y / .56) ** 2) + r.uniform(-.05, .03); mn.append(dup(cn, (x, y, z), (r.gauss(0, .5), r.gauss(0, .5), r.random() * 6)))
    bpy.data.objects.remove(cn); T = join('tapa', t); T.matrix_world = Matrix.Translation((0, D / 2, H + .03)) @ Matrix.Rotation(-abre, 4, 'X'); return join('cuerpo', c), T, join('monedas', mn)
ACAB = {'bronce': ('#6b3f22', '#4b4a4d', '#c98b3a'), 'plata': ('#1f3f63', '#c9d0d8', '#e6b956'), 'oro': ('#7a1326', '#e0a63c', '#f3c764')}
def guarda(a, b): al = np.clip(a[..., 3:], 0, 1); a = a.copy(); a[..., :3] = np.where(al > .003, a[..., :3] / np.maximum(al, .003), 0); save(np.dstack([a[..., :3], al]), OUT + 'racha_fondo.webp', 1.6, q=88, tone=False, alpha=True); save(b, OUT + 'racha_luz.webp', .5, q=86, tone=False)
if __name__ == '__main__':
    q = sys.argv[1]; N = int(os.environ.get('N', 24))
    if q in ('prueba', 'fondo'):
        w, h = (800, 620) if q == 'prueba' else (2000, 1550); r = []
        for f in (0, 1):
            reset(N); R.seed(12); FAR.clear(); santuario(0, .05 if f else 1.); luces(f); camera(P(*CAM), P(*TGT), FOV, dof=20, fst=2.2); bpy.context.scene.camera.data.shift_y = SUBE; r.append(grab(w, h, alpha=True)); np.save(TALLER + f'racha_{q}{f}.npy', r[-1])
        a, b = r; sky = (1 - a[..., 3:]) * np.array(lin('#0c1430')[:3])
        if q == 'prueba': save(np.concatenate([a[..., :3] + sky] + [a[..., :3] + b[..., :3] * np.array(c) + sky for c in ([1, .34, .1], [.1, .4, 1.])], 1), TALLER + 'racha_prueba.jpg', 1.2)
        else: guarda(a, b)
    elif q == 'lena':
        # rehace solo el trozo del cuenco sobre las fotos grandes, y saca aparte que tapa la llama y donde brilla la brasa
        w, h = (2000, 1550); from bpy_extras.object_utils import world_to_camera_view as wv; k = float(sys.argv[2]) if len(sys.argv) > 2 else 1; res = []
        for f in (0, 1, 2):
            reset(N); R.seed(12); FAR.clear(); santuario(2.4 if f == 2 else 0, .05 if f == 1 else 1.)
            if f < 2: luces(f)
            else: world('#000000', 0); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.type == 'MESH' and o not in PEB]
            camera(P(*CAM), P(*TGT), FOV, dof=20, fst=2.2); sc = bpy.context.scene; sc.camera.data.shift_y = SUBE; sc.render.resolution_x, sc.render.resolution_y = w, h; bpy.context.view_layer.update(); c0, c1 = wv(sc, sc.camera, Vector(P(-1.95, 2.9, 0))), wv(sc, sc.camera, Vector(P(1.95, 6.0, 0))); x0, x1, y0, y1 = round(c0.x * w), round(c1.x * w), round((1 - c1.y) * h), round((1 - c0.y) * h); rd = sc.render; rd.use_border = rd.use_crop_to_border = True; rd.border_min_x, rd.border_max_x, rd.border_min_y, rd.border_max_y = x0 / w, x1 / w, 1 - y1 / h, 1 - y0 / h
            rd.film_transparent = True; rd.image_settings.file_format = 'OPEN_EXR'; rd.image_settings.color_depth = '32'; rd.filepath = p = f'/tmp/l{os.getpid()}.exr'; rd.resolution_percentage = int(100 * k); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); res.append(a.reshape(im.size[1], im.size[0], 4)[::-1]); np.save(TALLER + f'racha_lena{f}.npy', res[-1]); print('trozo', x0, y0, x1, y1, im.size[:])
    elif q == 'pega':
        # junta los trozos nuevos con las fotos grandes
        w, h = 2000, 1550; x0, y0 = int(sys.argv[2]), int(sys.argv[3]); r = []
        for f in (0, 1): A = np.load(TALLER + f'racha_fondo{f}.npy'); c = np.load(TALLER + f'racha_lena{f}.npy'); m = np.minimum.outer(np.minimum(np.arange(c.shape[0]), np.arange(c.shape[0])[::-1]), np.full(c.shape[1], 1e9)); m = np.minimum(m, np.minimum(np.arange(c.shape[1]), np.arange(c.shape[1])[::-1])[None]); m = np.clip(m / 12, 0, 1)[..., None]; q0 = A[y0:y0 + c.shape[0], x0:x0 + c.shape[1]]; q0[:] = q0 * (1 - m) + c * m; r.append(A)
        guarda(*r); c = np.load(TALLER + 'racha_lena2.npy'); g = c[..., :3].mean(-1); save(np.dstack([g, g, g, c[..., 3]]), OUT + 'racha_brasa.webp', 1., q=88, tone=False, alpha=True); print('caja', x0 / w, y0 / h, (x0 + c.shape[1]) / w, (y0 + c.shape[0]) / h, 'brasa max', g.max())
    else:
        for n, (tb, hr, oo) in ACAB.items():
            for ab in (0, 1):
                reset(48); mt = lambda: (ramp_mat('tabla', 'noise', 2.2, [(.3, tb), (.55, tb), (.7, '#%02x%02x%02x' % tuple(int(int(tb[i:i + 2], 16) * .6) for i in (1, 3, 5)))], .38, distort=1, stretch=(.6, 6, 6), coat=.4, bump=.1), mat('herraje', hr, .3, 1), mat('oro', oo, .22, 1), mat('negro', '#0a0a0c', .5), mat('forro', '#5a0f1c', .9)); o = cofre(*mt(), abre=1.75 * ab)
                if q == 'piezas':
                    if n == 'bronce' and not ab: bpy.data.objects.remove(o[2]); pieza(OUT + 'cofre_cuerpo.pza', o[0], dist=.4); o[1].matrix_world = Matrix.Identity(4); pieza(OUT + 'cofre_tapa.pza', o[1], dist=.4)
                    continue
                if not ab: bpy.data.objects.remove(o[2])
                area((-3, -5, 5), (0, 0, .6), 2.5, 330, '#ffe2bd'); area((4, -3, 3), (0, 0, .6), 2, 130, '#ffb27a'); area((0, 4, 4), (0, 0, .8), 3, 160, '#9fb8ff'); world('#3a3036', .7); camera((1.5, -6.2, 3.0), (0, .06, .62 + .14 * ab), 21.5 + 3 * ab); a = grab(340, 300, alpha=True); al = np.clip(a[..., 3:], 0, 1); a[..., :3] = np.where(al > .003, a[..., :3] / np.maximum(al, .003), 0); save(a, OUT + f'cofre_{n}_{"abierto" if ab else "cerrado"}.webp', 1.15, q=86, alpha=True)
