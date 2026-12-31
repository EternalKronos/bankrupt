"""Al filo: la juguetería de noche, con la mesa de carreras, el foso de virutas y el tablero de apuestas.  python3 filo.py prueba|fondo|entorno|noria|tren
Los juguetes que corren están en filo_juguetes.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
from gota import moldura
import filo_juguetes as J
CAM, TGT, FOV, SUBE = (0, 13, 21), (0, -.2, -1), 46, .06   # la misma cámara que filo.js
OUT = J.OUT; R = random.Random(11); BORDE, SALIDA, CM = 3., -8., .11; A0, B0 = (-.35, 5.5), (-3.1, 7.95); LV = math.hypot(B0[0] - A0[0], B0[1] - A0[1])
_u = Vector((0, -(A0[1] - B0[1]), A0[0] - B0[0])) / LV; _n = Vector((1, 0, 0)).cross(_u); RIEL = Matrix.Translation(P(0, *A0)) @ Matrix(((1, _u.x, _n.x), (0, _u.y, _n.y), (0, _u.z, _n.z))).to_4x4()   # x, hacia arriba del tablero, normal
def riel(o, x, v, h=0, rz=0): o.matrix_world = RIEL @ Matrix.Translation((x, -v, h)) @ Matrix.Rotation(rz, 4, 'Z') @ o.matrix_world; return o
def gajos(name, prof, ms, n=8, k=8):
    """torno con un material distinto en cada gajo"""
    v, f, mi = [], [], []; N = n * k; p = len(prof)
    for i in range(N):
        for r, z in prof: v.append((r * math.cos(2 * pi * i / N), r * math.sin(2 * pi * i / N), z))
    for i in range(N):
        for q in range(p - 1): f.append((i * p + q, (i + 1) % N * p + q, (i + 1) % N * p + q + 1, i * p + q + 1)); mi.append((i // k) % len(ms))
    d = bpy.data.meshes.new(name); d.from_pydata(v, [], f); d.update()
    for m in ms: d.materials.append(m)
    d.polygons.foreach_set('material_index', mi); d.shade_smooth(); o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); return o
def esfera_p(r, n=20, a=1.): return [(r * math.sin(t), -r * math.cos(t) * a) for t in np.linspace(0, pi, n)]
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
class Mat:
    def __init__(s):
        s.laton = mat('laton', '#dba650', .22, 1); s.laton2 = mat('laton viejo', '#a5762f', .38, 1, bump=('noise', 9, .08)); s.acero = mat('acero', '#c9ced4', .25, 1)
        s.nogal = ramp_mat('nogal', 'noise', 1.5, [(.3, '#2b150b'), (.5, '#512a15'), (.62, '#70401f'), (.75, '#3b1d0f')], .34, coat=.45, distort=1.2, stretch=(.6, 6, 6), bump=.1)
        s.caoba = ramp_mat('caoba', 'noise', 1.3, [(.3, '#3d120a'), (.5, '#6e2413'), (.65, '#8a331b'), (.8, '#4c170c')], .22, coat=.8, distort=1.4, stretch=(.5, 7, 7), bump=.05)
        s.arce = ramp_mat('arce', 'noise', 1.1, [(.25, '#c98f4e'), (.5, '#e0ad69'), (.6, '#d39c58'), (.8, '#edc283')], .3, coat=.55, distort=1.1, stretch=(7, .55, 7), bump=.05)
        s.verde = mat('verde', '#12433d', .5, sheen=.3); s.rojo = mat('laca roja', '#b3221c', .2, coat=.9); s.crema = mat('crema', '#f6e8c8', .35, coat=.4); s.negro = mat('tinta', '#1b120d', .5); s.fondo = mat('fondo', '#123a44', .7); s.letra = mat('letra', '#f3cf86', .4, .15, coat=.4); s.oro = mat('estrella', '#e0aa48', .3, 1)
        s.col = [mat('c%d' % i, c, .3, coat=.5) for i, c in enumerate(('#2f7fd0', '#f0b51c', '#d32f22', '#43a637', '#8a7fd0'))]; s.viruta = [mat('v%d' % i, c, .65) for i, c in enumerate(('#e9c48a', '#d9a964', '#f3d9a8'))]
def mesa(m):
    # tablero: nogal a los lados y la pista de arce en medio
    for s in (-1, 1): box('lado', 22, 13.4, .5, m.nogal, .04, loc=P(s * 16.32, -.25, -3.7))
    for k in range(5): box('calle', 1.985, 13.4, .5, m.arce, .004, loc=P((k - 2) * 2, -.25, -3.7))
    for s in (-1, 1): box('margen', .3, 13.4, .5, m.caoba, .004, loc=P(s * 5.16, -.25, -3.7))
    for k in range(6): box('filete', .05, 13.35, .02, m.laton, .004, loc=P((k - 2.5) * 2, .006, -3.7))
    for k in range(5):
        x = (k - 2) * 2
        for s in (-1, 1): box('raya', .05, 13.3, .01, m.col[k], 0, loc=P(x + s * .86, .003, -3.7))
        at(lathe('salida', [(.62, 0), (.62, .008), (.72, .008), (.72, 0)], m.col[k], 56), P(x, 0, SALIDA - .85)); at(lathe('salida2', [(0, 0), (0, .006), (.5, .006), (.5, 0)], m.col[k], 56), P(x, 0, SALIDA - .85))
    for c in range(0, 101, 5):
        z = BORDE - c * CM
        if c % 10 == 0 and c: box('linea', 10, .035 if c < 100 else .09, .014, m.laton if c < 100 else m.negro, 0, loc=P(0, .004, z))
        if c % 10 == 0 and 0 < c < 100:
            for s in (-1, 1): at(text('n', str(c), .62, .012, m.letra, .004, font()), P(s * 5.78, .004, z + .02))
    for c in range(1, 31):
        for s in (-1, 1): L = .3 if c % 5 == 0 else .17; box('tic', L, .026, .012, m.letra, 0, loc=P(s * (5.02 + L / 2), .006, BORDE - c * CM))
    # los últimos diez centímetros, en laca roja con dientes de crema
    for k in range(5):
        x = (k - 2) * 2; box('zona', 1.6, 10 * CM - .03, .012, m.rojo, 0, loc=P(x, .003, BORDE - 5 * CM))
        for i in range(8): o = mesh('diente', [P(x - .8 + i * .2, .0105, BORDE - 10 * CM), P(x - .6 + i * .2, .0105, BORDE - 10 * CM), P(x - .7 + i * .2, .0105, BORDE - 8 * CM)], [(0, 1, 2)], m.crema, False)
        box('cinco', 1.6, .03, .004, m.crema, 0, loc=P(x, .0105, BORDE - 5 * CM))
    tube('canto', [P(-27, -.06, BORDE), P(27, -.06, BORDE)], .085, m.laton, 14)
    # pared de la mesa y foso
    box('pared', 54, .3, 3.4, m.verde, .02, loc=P(0, -1.95, BORDE - .2)); moldura('m', [(-27, -.42), (27, -.42)], [(-.12, BORDE - .06), (-.1, BORDE + .05), (0, BORDE + .09), (.1, BORDE + .04), (.14, BORDE - .06)], m.caoba)
    for k in range(-9, 10): moldura('cuarteron', rect(k * 2 - .82, -2.9, k * 2 + .82, -.78), [(-.05, BORDE - .06), (-.03, BORDE + .02), (.03, BORDE + .02), (.05, BORDE - .06)], m.laton2, True)
    box('suelo foso', 54, 2.8, .2, m.nogal, 0, loc=P(0, -1.9, 4.3))
    base = []
    for q in range(9):   # virutas de cepillo
        n = R.choice((1.4, 2, 2.6, 3.2)); r = R.uniform(.09, .19); w = R.uniform(.09, .2); v, f = [], []; K = int(n * 14)
        for i in range(K + 1): t = i / K; a = t * n * 2 * pi; rr = r * (1 - .45 * t); y = t * w * n * .5; v += [(rr * math.cos(a), y, rr * math.sin(a)), (rr * math.cos(a) * 1.03, y + w, rr * math.sin(a) * 1.03)]
        for i in range(K): f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        base.append(mesh('viruta', v, f, m.viruta[q % 3], True, None))
    for i in range(3800): x = R.uniform(-9, 9) if i % 6 else R.uniform(-18, 18); z = R.uniform(BORDE + .08, 5.4); dup(R.choice(base), P(x, -1.75 + .4 * R.random() ** .8 + .12 * math.sin(x * 1.7) + .1 * math.cos(x * .6 + z), z), (R.random() * 6.3, R.random() * 6.3, R.random() * 6.3))
    for o in base: o.location.z -= 60
    # tablero inclinado de las apuestas
    riel(box('riel', 54, LV, .4, m.caoba, .03), 0, LV / 2, -.2); riel(tube('canto', [(-27, 0, 0), (27, 0, 0)], .11, m.laton, 14), 0, 0, -.06); riel(tube('canto', [(-27, 0, 0), (27, 0, 0)], .09, m.laton, 14), 0, LV, -.05)
    def marco(x0, x1, v0, v1):
        pr = [(-.075, 0), (-.07, .05), (-.03, .075), (.02, .06), (.045, .02), (.05, 0)]; o = moldura('marco', [(x0, v0), (x1, v0), (x1, v1), (x0, v1)], [(a, -b) for a, b in pr], m.laton, True); o.matrix_world = RIEL @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))) ; o.data.transform(Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
        riel(box('chapa', x1 - x0, v1 - v0, .02, m.crema, .004), (x0 + x1) / 2, (v0 + v1) / 2, .01)
        for a in (x0 + .13, x1 - .13): pass
    for k in range(5): x = (k - 2) * 2; marco(x - .91, x + .91, .2, 1.42); marco(x - .91, x + .91, 1.62, 2.62)
    marco(-4.91, 4.91, 2.82, 3.48)
    for s in (-1, 1):
        o = [text('t', 'AL FILO', 1.2, .05, m.letra, .015, font())]; riel(o[0], s * 8.0, 1.5, .02); riel(box('f', 4.6, .05, .02, m.laton, 0), s * 8.0, .6, .005); riel(box('f', 4.6, .05, .02, m.laton, 0), s * 8.0, 2.4, .005)
        for i in range(6): riel(lathe('hueco', [(.42, .0), (.45, .05), (.52, .06), (.56, .0)], m.laton, 40), s * (6.2 + i * 1.05), 3.02, 0); riel(lathe('hueco2', [(0, .012), (.42, .012)], m.negro, 32), s * (6.2 + i * 1.05), 3.02, 0)
        for v in (.28, 3.42): 
            for i in range(4): riel(lathe('tornillo', smooth_prof([(0, .05), (.05, .045), (.08, .015), (.085, 0)], 3), m.laton, 16), s * (5.4 + i * 4.9), v, 0)
    box('frente', 54, .4, 9, m.caoba, .02, loc=P(0, B0[0] - 4.6, B0[1] - .15)); 
    for k in range(-5, 6): moldura('c', rect(k * 4 - 1.8, -9, k * 4 + 1.8, -3.9), [(-.1, B0[1] - .02), (-.06, B0[1] + .14), (.02, B0[1] + .16), (.09, B0[1] + .06), (.1, B0[1] - .02)], m.caoba, True)
def estante(m):
    F, D = -12.4, -14.6; ys = (.55, 4.75, 9.1, 13.2); xs = (3.35, 8.1, 12.9, 17.5, 22.2)
    box('trasera', 56, .2, 34, m.fondo, 0, loc=P(0, 4, D)); st = shape('estrella', [[((.13 if i % 2 == 0 else .055) * math.sin(i * pi / 5), (.13 if i % 2 == 0 else .055) * math.cos(i * pi / 5)) for i in range(10)]], .02, m.oro, .006)
    for i in range(-32, 33):
        for j in range(0, 16): dup(st, P(i * .78 + (j % 2) * .39, .9 + j * .82, D + .12), (pi / 2, R.uniform(-.3, .3), 0), .75)
    st.location.z -= 60; pr = [(-.16, F - .1), (-.14, F + .05), (-.06, F + .1), (0, F + .2), (.08, F + .2), (.14, F + .08), (.15, F - .1)]
    for y in ys:
        for a, b in ((-24, -3.3), (3.3, 24)) if y == ys[1] else ((-24, 24),): box('balda', b - a, F - D, .24, m.nogal, .02, loc=P((a + b) / 2, y - .12, (F + D) / 2)); moldura('canto', [(a, y - .12), (b, y - .12)], pr, m.nogal); box('vivo', b - a, .02, .035, m.laton, 0, loc=P((a + b) / 2, y - .13, F + .215))
    for x in xs:
        for s in (-1, 1):
            box('montante', .3, F - D, 22, m.nogal, .03, loc=P(s * x, 3, (F + D) / 2)); 
            for q in (-.075, .075): tube('caña', [P(s * x + q, -7, F + .02), P(s * x + q, 13, F + .02)], .055, m.nogal, 8)
            for y in ys: at(lathe('roseta', smooth_prof([(0, .1), (.05, .09), (.08, .04), (.14, .06), (.17, .0)], 3), m.laton, 24, flute=(8, .12)), P(s * x, y - .12, F + .2), (pi / 2, 0, 0))
    box('zocalo', 52, .3, 8, m.nogal, .02, loc=P(0, -3.7, F + .1)); moldura('arco', [(3.18, .55)] + [(3.18 * math.cos(a), 5.6 + 3.18 * math.sin(a)) for a in np.linspace(0, pi, 40)] + [(-3.18, .55)], [(-.22, F), (-.18, F + .1), (-.06, F + .14), (.04, F + .06), (.08, F - .2)], m.nogal); moldura('arco2', [(3.05 * math.cos(a), 5.6 + 3.05 * math.sin(a)) for a in np.linspace(0, pi, 40)], [(-.03, F + .02), (0, F + .08), (.03, F + .02)], m.laton)
    for x, w in ((0, 5), (5.72, 3.6), (10.5, 3.6), (15.2, 3.4)):
        for s in ((-1, 1) if x else (1,)):
            for y in ys[1:]:
                if x == 0 and y == ys[1]: continue
                o = area(P(s * x, y - .32, F - .35), P(s * x, y - 4, D + .9), w, 75 if x else 120, '#ffc88a', .15); o.visible_glossy = False
    # vía del tren a lo largo de la balda de abajo
    z0 = F - .28
    for s in (-1, 1): tube('via', [P(-24, .6, z0 + s * .2), P(24, .6, z0 + s * .2)], .028, m.acero, 8)
    for i in range(-62, 63): box('traviesa', .13, .62, .035, m.negro, .008, loc=P(i * .38, .57, z0))
    return F, D, ys
def oso(m):
    pel = ramp_mat('peluche', 'noise', 26, [(.35, '#8a5226'), (.65, '#c98b4a')], .95, bump=.9); pel.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = 1; cl = ramp_mat('peluche2', 'noise', 26, [(.35, '#dcb27a'), (.65, '#f0d3a2')], .95, bump=.8); b = J.bola; o = [b(.72, pel, (0, 0, .75), (1, .85, 1.05)), b(.5, cl, (0, -.24, .72), (.9, .8, .95)), b(.58, pel, (0, -.05, 1.78), (1.05, .95, .95)), b(.26, cl, (0, -.5, 1.66), (1.1, .9, .85)), b(.08, m.negro, (0, -.74, 1.75), (1.3, .8, .9))]
    for s in (-1, 1): o += [b(.2, pel, (s * .45, 0, 2.2), (1, .6, 1)), b(.13, cl, (s * .45, -.09, 2.2), (1, .5, 1)), b(.055, m.negro, (s * .2, -.55, 1.88)), tube('brazo', [(s * .55, -.05, 1.2), (s * .85, -.25, .95), (s * .8, -.5, .65)], .2, pel, 14, kind='N', rs=[.9, 1, 1.05]), tube('pierna', [(s * .4, -.2, .28), (s * .6, -.75, .24)], .27, pel, 14), b(.27, pel, (s * .6, -.8, .27), (1, .6, 1.15)), b(.17, cl, (s * .6, -.95, .28), (1, .3, 1.1))]
    for s in (-1, 1): o.append(at(shape('lazo', [[(0, .05), (s * .34, .18), (s * .38, 0), (s * .34, -.18), (0, -.05)]], .08, m.rojo, .03), (0, -.52, 1.3), (pi / 2 - .3, 0, 0)))
    o.append(b(.08, m.rojo, (0, -.56, 1.3))); return join('oso', o)
def matrioska(m, c1, c2):
    p = smooth_prof([(0, 0), (.42, 0), (.45, .06), (.56, .42), (.55, .78), (.4, 1.08), (.33, 1.2), (.4, 1.42), (.36, 1.68), (.18, 1.84), (0, 1.87)], 6); lo = [q for q in p if q[1] <= .72]; hi = [q for q in p if q[1] >= .7]; o = [lathe('b', lo, c1, 48), lathe('h', hi, c2, 48), lathe('anillo', [(.55, .7), (.575, .72), (.55, .74)], m.laton, 48)]
    cara = mat('cara', '#f7d3b0', .3, coat=.5); o.append(at(lathe('cara', [(0, .04), (.16, .03), (.23, 0)], cara, 36), (0, -.36, 1.47), (pi / 2, 0, 0))); f = lambda x, z, r, mm, y=-.41: o.append(at(lathe('p', [(0, .012), (r, .0)], mm, 16), (x, y, z), (pi / 2, 0, 0)))
    for s in (-1, 1): f(s * .085, 1.5, .026, m.negro); f(s * .13, 1.41, .036, m.col[2], -.4)
    f(0, 1.38, .024, m.col[2])
    for a, z in ((0, .36), (-.5, .42), (.5, .42), (-.95, .34), (.95, .34)):
        for k in range(6): t = k * pi / 3; q = .56 - .02 * (z < .4); u = a + .11 * math.cos(t) / q; o.append(at(J.bola(.05, m.crema, (0, 0, 0), (1, .3, 1), 10), (q * math.sin(u), -q * math.cos(u) * .985, z + .1 * math.sin(t))))
        o.append(at(J.bola(.05, m.laton, (0, 0, 0), (1, .5, 1), 10), (.55 * math.sin(a), -.55 * math.cos(a), z)))
    return join('matrioska', o)
def cubo(m, ch, c): 
    mad = mat('taco', '#eec98d', .45); o = [box('taco', 1, 1, 1, mad, .06)]
    for r in range(4): rz = r * pi / 2; o.append(at(moldura('m', rect(-.38, -.38, .38, .38), [(-.03, 0), (-.02, .025), (.02, .025), (.03, 0)], c, True), (0, 0, 0))); o[-1].matrix_world = Matrix.Rotation(rz, 4, 'Z') @ Matrix.Translation((0, -.5, 0)); q = text('l', ch[r % len(ch)], .72, .03, c, .008, font()); q.matrix_world = Matrix.Rotation(rz, 4, 'Z') @ Matrix.Translation((0, -.505, 0)) @ Matrix.Rotation(pi / 2, 4, 'X'); o.append(q)
    return join('cubo', o)
def regalo(w, d, h, c, l, m):
    o = [box('caja', w, d, h, c, .02, loc=(0, 0, h / 2)), box('tapa', w + .06, d + .06, h * .22, c, .02, loc=(0, 0, h * .9)), box('c1', .16, d + .075, h + .012, l, .004, loc=(0, 0, h / 2 + .002)), box('c2', w + .075, .16, h + .012, l, .004, loc=(0, 0, h / 2 + .002))]
    for a in range(6): t = a * pi / 3; o.append(tube('lazo', [(0, 0, h), (.16 * math.cos(t), .16 * math.sin(t), h + .22), (.3 * math.cos(t + .25), .3 * math.sin(t + .25), h + .16), (.17 * math.cos(t + .4), .17 * math.sin(t + .4), h + .04), (0, 0, h)], .035, l, 6, kind='N'))
    return join('regalo', o)
def tambor(m):
    o = [lathe('caja', [(.98, 0), (.98, 1.25)], m.rojo, 64), lathe('parche', [(0, 1.27), (.95, 1.27), (.99, 1.24)], m.crema, 64)] + [lathe('aro', [(.97, z), (1.05, z), (1.06, z + .07), (1.05, z + .14), (.97, z + .14)], m.laton, 64) for z in (0, 1.13)]; n = 12
    for i in range(n): a, b, c = (2 * pi * (i + q) / n for q in (0, .5, 1)); o.append(tube('cuerda', [(1.03 * math.cos(a), 1.03 * math.sin(a), 1.14), (1.02 * math.cos(b), 1.02 * math.sin(b), .13), (1.03 * math.cos(c), 1.03 * math.sin(c), 1.14)], .024, m.crema, 6))
    for s in (-1, 1): o += [tube('palillo', [(s * .1 - .2, -.7, 1.36 + .03 * s), (s * .55 + .3, .7, 1.36 + .03 * s)], .04, m.arce, 10), J.bola(.09, m.arce, (s * .1 - .2, -.72, 1.36 + .03 * s), n=14)]
    return join('tambor', o)
def casita(m):
    luz = mat('ventana', '#ffc46a', .5, emit=4); pa = mat('pared rosa', '#d98a7a', .55); te = mat('teja', '#3a5f78', .5); o = [box('casa', 2.3, 1.3, 1.9, pa, .02, loc=(0, 0, .95)), mesh('hastial', [(-1.15, s * .65, 1.9) for s in (-1, 1)] + [(1.15, s * .65, 1.9) for s in (-1, 1)] + [(0, s * .65, 2.75) for s in (-1, 1)], [(0, 2, 4), (1, 5, 3), (0, 4, 5, 1), (2, 3, 5, 4)], pa, False)]
    for s in (-1, 1):
        for r in range(7):
            for c in range(9): t = (r + .5) / 7; o.append(box('teja', .25, .19, .03, te, .008, loc=(s * (1.33 - 1.33 * t), -.72 + .18 * c, 1.8 + 1.02 * t + .02), rot=(0, s * .655, 0)))
    for x, z in ((-.7, 1.35), (0, 1.35), (.7, 1.35), (-.7, .55), (.7, .55), (0, 2.18)): o += [box('luz', .38, .03, .46, luz, 0, loc=(x, -.655, z)), box('cruz', .03, .05, .46, m.crema, 0, loc=(x, -.67, z)), box('cruz', .38, .05, .03, m.crema, 0, loc=(x, -.67, z)), box('alf', .52, .12, .05, m.crema, .01, loc=(x, -.7, z - .26))] + [box('cont', .13, .04, .48, te, .01, loc=(x + q * .27, -.675, z)) for q in (-1, 1)]
    o += [box('puerta', .42, .05, .75, m.rojo, .02, loc=(0, -.66, .38)), J.bola(.03, m.laton, (.13, -.7, .4), n=10), box('escalon', .6, .25, .08, m.crema, .02, loc=(0, -.75, .04)), box('chimenea', .28, .28, .7, m.rojo, .02, loc=(.6, .1, 2.6)), box('ch', .36, .36, .08, m.crema, .02, loc=(.6, .1, 2.97))]; return join('casita', o)
def peonza(m, a, b):
    p = smooth_prof([(0, 0), (.03, .02), (.06, .14), (.42, .4), (.62, .62), (.6, .78), (.4, .95), (.14, 1.05), (.07, 1.12), (.06, 1.5), (.1, 1.56), (.07, 1.64), (0, 1.66)], 6); bs = [0, .16, .36, .5, .62, .72, .86, 1.0, 1.1, 1.7]; ms = [m.laton, a, b, a, m.crema, b, a, b, m.laton]; return join('peonza', [lathe('b', [q for q in p if x - .035 <= q[1] <= y + .035], c, 48) for x, y, c in zip(bs, bs[1:], ms)])
def globo(m):
    o = [gajos('g', smooth_prof([(.12, 0), (.35, .4), (.85, 1.0), (1.02, 1.6), (.75, 2.2), (.3, 2.48), (0, 2.52)], 5), [m.rojo, m.crema, m.col[0], m.crema], 12, 5)] + [tube('c', [(.13 * math.cos(a), .13 * math.sin(a), 0), (.16 * math.cos(a), .16 * math.sin(a), -.5)], .01, m.laton, 5) for a in np.linspace(0, 2 * pi, 7)[:-1]] + [at(box('cesta', .36, .36, .3, mat('mimbre', '#a8743a', .7, bump=('wave', 9, .6)), .05), (0, 0, -.62))]; return join('globo', o)
def mundo(m):
    t = ramp_mat('mapa', 'noise', 1.7, [(.47, '#1f6f9c'), (.5, '#d9b26a'), (.6, '#8fa653')], .25, coat=.7, distort=.6); return join('mundo', [at(lathe('bola', esfera_p(.8, 28), t, 48), (0, 0, 1.35), (.4, 0, 0)), at(lathe('aro', [(.86, -.03), (.92, -.03), (.92, .03), (.86, .03), (.86, -.03)], m.laton, 64), (0, 0, 1.35), (pi / 2, 0, .2)), lathe('pie', smooth_prof([(0, 0), (.5, 0), (.52, .07), (.2, .14), (.08, .25), (.1, .38), (.06, .47), (0, .47)], 4), m.nogal, 36)])
def atrezo(m, F, D, ys):
    z = (F + D) / 2 - .25; a, b, c = ys[:3]; juegos = {}
    for k in J.TODOS: q, _, im = J.hacer(k, 512, True, 6); J.textura(q, k, im); q.location = P(0, -80, 0); juegos[k] = q
    pone = lambda o, x, y, dz=0, r=0, s=1: at(o, P(x, y, z + dz), (0, 0, r), s)
    pone(oso(m), 6.55, a, -.1, -.25, 1.18); pone(tambor(m), 4.55, a, -.1, .3, .95)
    for x, s, c1, c2 in ((-7.35, 1.35, m.rojo, m.col[1]), (-6.2, 1.05, m.col[0], m.rojo), (-5.3, .8, m.col[3], m.col[1])): pone(matrioska(m, c1, c2), x, a, .1, -x * .04, s)
    for x, y, r, ch, k in ((-4.2, a + .5, .15, 'BRUT', 2), (-4.35, a + 1.5, -.2, 'RUPT', 0)): pone(cubo(m, ch, m.col[k]), x, y, .1, r, .98)
    pone(casita(m), 5.75, b, -.1, -.12, 1.25); pone(mundo(m), -6.9, b, 0, 0, 1.15); pone(peonza(m, m.rojo, m.col[1]), -4.7, b, .2, 0, 1.25); juegos_p = [('rana', -9.3, a, .4), ('pato', -11.6, a, -.3), ('robot', 9.4, a, -.3), ('coche', 11.6, a, .5), ('raton', 10.4, b, -.5), ('robot', -11.8, b, .3), ('pato', 15, a, .2), ('coche', -15, a, -.4)]
    for k, x, y, r in juegos_p: o = dup(juegos[k], P(x, y, z + .1), (0, 0, r), 1.15)
    for x, y, w, d, h, c1, l, r in ((-9.4, b, 1.5, 1.1, 1.1, m.verde, m.laton, .1), (-9.3, b + 1.35, 1.1, .9, .7, m.rojo, m.crema, -.2), (12, b, 1.0, 1, 1.6, m.col[0], m.laton, .1), (9.1, b, .8, .8, .8, m.rojo, m.crema, .2), (15, b, 2, 1.2, 1.2, m.verde, m.rojo, 0), (-15, b, 1.8, 1.2, 1.5, m.col[1], m.rojo, .1), (4.7, c, 1.8, 1.2, 1.1, m.rojo, m.laton, .1), (6.8, c, 1.1, 1.1, 1.6, m.col[0], m.crema, -.1), (-5, c, 2, 1.2, .9, m.col[3], m.crema, 0), (-7, c, 1, 1, 1.8, m.col[1], m.verde, .2), (19.6, a, 2, 1.2, 1.7, m.rojo, m.crema, .1), (-19.6, a, 1.6, 1.2, 2.2, m.col[0], m.crema, -.1), (19.4, b, 1.3, 1.2, 1.3, m.col[3], m.crema, .1), (-19.8, b, 2, 1.2, 1, m.rojo, m.laton, 0)): pone(regalo(w, d, h, c1, l, m), x, y, 0, r)
    for x, y, r, cs in ((-10.9, a, .55, (m.rojo, m.crema, m.col[0], m.crema)), (7.6, a, .42, (m.col[1], m.col[0], m.crema, m.rojo)), (11.9, a + 0, .3, (m.col[3], m.crema))): at(gajos('pelota', esfera_p(r, 18), cs, 12, 4), P(x, y + r, z + .75), (.6, .5, 0))
    pone(peonza(m, m.col[0], m.crema), 13.9, a, .3, .0, .9)
    for x, y, zz, s in ((-10.4, 7.6, -11.2, 1.1), (10.8, 8.2, -11.4, 1.15)): at(globo(m), P(x, y, zz), (0, 0, .3), s)
    # noria: solo el pie; la rueda gira en el juego
    for s in (-1, 1): 
        for q in (-1, 1): tube('pie', [P(s * 1.5, a + .1, -13.35 + q * .5), P(0, 4.35, -13.35 + q * .4)], .085, m.rojo, 12)
        box('zapata', .5, 1.4, .14, m.laton, .04, loc=P(s * 1.5, a + .07, -13.35))
    box('base', 4.4, 1.7, .16, m.caoba, .05, loc=P(0, a + .02, -13.35))
    # banco del juguetero: a los lados de la pista
    bote = lathe('bote', smooth_prof([(0, 0), (.42, 0), (.45, .06), (.42, .5), (.45, .95), (.42, .97), (.38, .5), (0, .08)], 4), m.laton2, 36); at(bote, P(-7.2, 0, -5.4))
    for i in range(7): a_ = i * .9; t = Vector((.28 * math.cos(a_), .28 * math.sin(a_), 0)); p0 = P(-7.2, .2, -5.4) + t * .5; p1 = P(-7.2, 1.9 + .3 * R.random(), -5.4) + t * 1.6; tube('pincel', [p0, p1], .035, m.col[i % 5], 8); tube('virola', [p1, p1 + (p1 - p0) * .12], .045, m.acero, 8); tube('pelo', [p1 + (p1 - p0) * .12, p1 + (p1 - p0) * .28], .05, m.nogal, 8, rs=[1, .2])
    for i, c_ in enumerate((2, 0, 1, 3)): x, zz = -7.0 - (i % 2) * 1.1, -2.7 + (i // 2) * 1.2; at(lathe('lata', [(0, 0), (.36, 0), (.36, .5), (.39, .52), (.36, .54), (.33, .5), (.33, .4), (0, .4)], m.acero, 36), P(x, 0, zz)); at(lathe('pintura', [(0, .42), (.33, .42)], m.col[c_], 36), P(x, 0, zz))
    ac = lathe('aceitera', smooth_prof([(0, 0), (.55, 0), (.6, .1), (.52, .3), (.2, .6), (.1, .75), (.05, 1.3), (.02, 1.7)], 5), m.laton, 40); at(ac, P(7.4, 0, -4.8))
    def engranaje(r, n, h, mm): return join('eng', [shape('e', [[(q * math.cos(t), q * math.sin(t)) for i in range(n) for q, t in ((r * .86, (i - .3) * 2 * pi / n), (r, (i - .17) * 2 * pi / n), (r, (i + .17) * 2 * pi / n), (r * .86, (i + .3) * 2 * pi / n))]] + [[(c0[0] + r * .19 * math.cos(t), c0[1] + r * .19 * math.sin(t)) for t in np.linspace(0, 2 * pi, 16)[:-1]] for c0 in [(r * .5 * math.cos(q), r * .5 * math.sin(q)) for q in np.linspace(0, 2 * pi, 6)[:-1]]], h, mm, .012), lathe('cubo', [(0, h), (r * .16, h), (r * .18, 0)], m.acero, 20)])
    for x, zz, r, n, y in ((7.0, -2.4, .7, 24, .05), (8.2, -1.8, .5, 18, .05), (7.5, -2.0, .4, 14, .16), (7.1, .2, .55, 20, .05), (-6.9, .5, .45, 16, .05)): at(engranaje(r, n, .1, R.choice((m.laton, m.acero, m.laton2))), P(x, y, zz), (0, 0, R.random()))
    tube('mango', [P(8.6, .16, 1.2), P(7.8, .16, 1.75)], .14, m.rojo, 14, rs=[1, .85]); tube('vastago', [P(7.8, .16, 1.75), P(6.7, .1, 2.5)], .045, m.acero, 10)
    for x, zz, r in ((8.3, .6, .3), (-8.6, 1.5, .26)): tube('muelle', [P(x + t * .035, r + .02 + r * math.sin(t * .7), zz + r * math.cos(t * .7)) for t in range(60)], .028, m.acero, 6)
    for i in range(26): s = R.choice((-1, 1)); at(lathe('tornillo', [(0, .05), (.07, .05), (.08, .02), (.03, 0), (.03, -.22), (0, -.25)], R.choice((m.laton, m.acero)), 10), P(s * R.uniform(6.6, 9.5), .06, R.uniform(-4, 2.6)), (pi / 2 * R.choice((1, -1)), 0, R.random() * 6))
def luces():
    area(P(0, 14.5, -1.5), P(0, 0, -2.2), 4.5, 2300, '#ffe9c8'); area(P(0, 9, 17), P(0, -1, 5), 6, 620, '#ffe0b8'); area(P(-11, 9, 9), P(-2, 0, -2), 4, 300, '#ffb877'); area(P(12, 10, 6), P(2, 0, -3), 4, 260, '#8fb4ff'); area(P(0, 7, 5.4), P(0, -1.7, 4.2), 3, 160, '#ffe2b0', 1); area(P(0, 12, -6), P(0, 3, -13), 6, 230, '#ffcf9a'); world('#1b1622', .6)
def noria(m):
    """rueda de la noria (gira) y una cesta (se cuelga ocho veces). Eje en Z del juego"""
    o = []; r = 2.55
    for s in (-1, 1):
        y = s * .3; o += [at(lathe('aro', [(q - .04, 0), (q, .035), (q + .04, 0), (q, -.035), (q - .04, 0)], m.laton, 80), (0, y, 0), (pi / 2, 0, 0)) for q in (r, r * .72)] + [tube('radio', [(.16 * math.cos(a), y * .6, .16 * math.sin(a)), (r * math.cos(a), y, r * math.sin(a))], .035, m.rojo, 8) for a in np.linspace(0, 2 * pi, 9)[:-1]]
        for i in range(16): a, b = i * pi / 8, (i + 1) * pi / 8; q, w = (r, r * .72) if i % 2 else (r * .72, r); o.append(tube('zig', [(q * math.cos(a), y, q * math.sin(a)), (w * math.cos(b), y, w * math.sin(b))], .018, m.crema, 6))
        o.append(at(lathe('estrella', smooth_prof([(0, .12), (.2, .1), (.32, .04), (.36, 0)], 3), m.laton, 40, flute=(8, .2)), (0, y * 1.3, 0), (pi / 2 * -s * -1, 0, 0)))
    for a in np.linspace(0, 2 * pi, 9)[:-1]: o.append(tube('eje', [(r * math.cos(a), -.32, r * math.sin(a)), (r * math.cos(a), .32, r * math.sin(a))], .035, m.laton, 8))
    rueda = join('noria', o); q = [loft_c(m)] ; return rueda, q[0]
def loft_c(m):
    return join('cesta', [lathe('c', smooth_prof([(0, -.62), (.2, -.6), (.27, -.5), (.29, -.36), (.27, -.36), (.24, -.48), (0, -.56)], 3), m.crema, 24), lathe('toldo', smooth_prof([(0, .04), (.05, .02), (.2, -.04), (.33, -.12), (.32, -.14), (0, -.04)], 3), m.rojo, 24, flute=(8, .06))] + [tube('b', [(.26 * math.cos(a), .26 * math.sin(a), -.38), (.26 * math.cos(a), .26 * math.sin(a), -.1)], .014, m.laton, 5) for a in (.8, 2.4, 3.9, 5.5)])
def tren(m):
    """locomotora y dos vagones; avanza hacia +X, centrado en su largo, con las ruedas en y = 0"""
    neg = m.verde; o = [at(lathe('caldera', smooth_prof([(0, 0), (.2, .0), (.24, .05), (.24, .9), (0, .92)], 2), neg, 30), (1.35, 0, .52), (0, pi / 2, 0)), at(lathe('morro', [(0, .04), (.16, .03), (.25, 0), (.25, -.04)], m.laton, 30), (2.27, 0, .52), (0, pi / 2, 0)), box('cabina', .5, .56, .62, m.rojo, .03, loc=(1.15, 0, .62)), box('techo', .62, .66, .06, neg, .02, loc=(1.15, 0, .96)), box('chasis', 1.3, .46, .1, m.negro, .02, loc=(1.6, 0, .25)), at(lathe('chim', smooth_prof([(.07, 0), (.06, .18), (.12, .3), (.12, .33), (0, .32)], 3), m.laton, 20), (2.08, 0, .72)), at(J.bola(.1, m.laton, (0, 0, 0), n=16), (1.72, 0, .76)), mesh('quita', [(2.2, -.24, .2), (2.2, .24, .2), (2.5, 0, .08), (2.2, 0, .3)], [(0, 2, 3), (1, 3, 2), (0, 1, 2)], m.laton, False)]
    luz = mat('luz', '#ffd98a', .5, emit=1)
    for s in (-1, 1): o += [box('v', .26, .02, .22, luz, 0, loc=(1.15, s * .283, .72))]
    for x, r in ((1.2, .17), (1.6, .13), (1.9, .13), (2.15, .1)): o += [at(lathe('r', [(0, .06), (r * .5, .05), (r * .55, .02), (r * .85, .02), (r, .04), (r, -.03), (0, -.03)], m.laton, 20), (x, s * .24, r), (-s * pi / 2, 0, 0)) for s in (-1, 1)]
    for k, c in ((0, m.col[1]), (1, m.col[0])):
        x = .15 - k * 1.45; o += [box('vagon', 1.22, .54, .5, c, .04, loc=(x, 0, .52)), loft_t(m, x), box('ch', 1.3, .44, .07, m.negro, .01, loc=(x, 0, .22)), tube('g', [(x + .6, 0, .24), (x + .82, 0, .24)], .025, m.acero, 6)] + [box('v', .2, .02, .2, luz, 0, loc=(x + d, s * .275, .6)) for d in (-.4, -.13, .14, .41) for s in (-1, 1)] + [at(lathe('r', [(0, .06), (.06, .05), (.07, .02), (.1, .02), (.12, .04), (.12, -.03), (0, -.03)], m.laton, 18), (x + d, s * .22, .12), (-s * pi / 2, 0, 0)) for d in (-.4, .4) for s in (-1, 1)]
    t = join('tren', o); t.data.transform(Matrix.Translation((-.25, 0, 0))); return t
def loft_t(m, x): o = lathe('techo', [(.34 * math.cos(a), .34 * math.sin(a) * .5) for a in np.linspace(0, pi / 2, 8)], m.crema, 32); o.scale = (1.95, .92, 1); o.location = (x, 0, .77); return o
if __name__ == '__main__':
    q = sys.argv[1]; S = reset(int(os.environ.get('N', 24))); m = Mat()
    if q == 'noria': a, b = noria(m); pieza(OUT + 'filo_noria.pza', a, dist=.3, dec=.6); pieza(OUT + 'filo_cesta.pza', b, dist=.3)
    elif q == 'tren': pieza(OUT + 'filo_tren.pza', tren(m), dist=.4)
    elif q == 'ver':
        a, b = noria(m); at(a, (0, 0, 3)); [dup(b, (2.55 * math.cos(t), 0, 3 + 2.55 * math.sin(t))) for t in np.linspace(0, 2 * pi, 9)[:-1]]; t = tren(m); t.location = (0, -2, 0); area((-4, -8, 9), (0, 0, 2), 4, 1300, '#fff0d8'); world('#888888', .6); camera((0, -15, 4), (0, 0, 2.6), 26); shot(TALLER + 'filo_ver.jpg', 900, 900, 24)
    else:
        mesa(m); F = estante(m); atrezo(m, *F); luces(); print('escena lista', flush=True)
        if q == 'entorno': camera(P(0, 2.2, 0), P(0, 2.2, -5), pano=True); a = grab(1024, 512, 64); np.save(TALLER + 'filo_env.npy', a); save(a, OUT + 'filo_env.jpg', 1.15, 84)
        else:
            camera(P(*CAM), P(*TGT), FOV); bpy.context.scene.camera.data.shift_y = SUBE; w, h = (640, 592) if q == 'prueba' else (2800, 1943); a = grab(w, h); np.save(TALLER + 'filo_%s.npy' % q, a); save(a, TALLER + 'filo_%s.jpg' % q, 1.15)
