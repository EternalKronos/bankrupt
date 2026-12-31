"""La boveda del banco.  python3 boveda.py prueba|fondo|entorno|piezas"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'juego', 'img', ''); M = TALLER; R = random.Random(4)
CAM, TGT, FOV, SUBE = (0, 4.6, 22), (0, 4.0, 0), 50, .03; CY = 4.1   # centro de la puerta
def mats():
    g = {}; g['acero'] = mat('acero', '#aeb4bb', .3, 1, bump=('noise', 60, .03)); g['pulido'] = mat('pulido', '#d3d7dc', .13, 1); g['oscuro'] = mat('oscuro', '#4a5058', .36, 1); g['laton'] = mat('laton', '#d6a04a', .22, 1); g['viejo'] = mat('viejo', '#9c6e30', .38, 1, bump=('noise', 14, .1)); g['negro'] = mat('negro', '#0b0c0e', .5); g['rojo'] = mat('rojo', '#a81f1a', .3, coat=.6); g['hueso'] = mat('hueso', '#efe4cc', .4)
    return g
def anillo2(ri, ro, z0, z1, m, n=128, b=.04): return at(lathe('an', [(ri, z0), (ri, z1 - b), (ri + b, z1), (ro - b, z1), (ro, z1 - b), (ro, z0)], m, n), (0, 0, 0))
def gira(o): o.matrix_world = Matrix.Rotation(pi / 2, 4, 'X') @ o.matrix_world; return o   # de tumbado a mirar a camara
def tornillo(m, r=.09): return join('tornillo', [lathe('c', [(0, .06), (r * .55, .06), (r * .9, .035), (r, 0)], m, 6), lathe('a', [(r * 1.35, 0), (r * 1.3, .018), (r * .9, .022)], m, 20)])
LET = []
def puerta(g, dec=None):
    """tumbada sobre Z y con la cara hacia +Z; luego se levanta"""
    o = [lathe('hoja', [(0, -1.0), (2.45, -1.0), (2.5, -.95), (2.5, -.55), (2.66, -.5), (2.66, -.12), (2.86, -.06), (2.9, -.02), (2.9, .16), (2.84, .22), (2.62, .24), (2.6, .2), (2.5, .2), (2.48, .27), (2.44, .29), (1.9, .29), (1.86, .25), (1.8, .25), (1.76, .31), (1.7, .33), (1.02, .33), (.98, .29), (.9, .29), (.86, .4), (.8, .44), (.5, .44), (0, .44)], g['acero'], 160, angle=.5)]
    o += [anillo2(2.52, 2.585, .1, .26, g['laton'], b=.02), anillo2(1.815, 1.85, .1, .3, g['laton'], b=.015), anillo2(.93, .97, .1, .36, g['laton'], b=.015)]
    t = tornillo(g['pulido'], .085)
    for i in range(24): a = (i + .5) / 24 * 2 * pi; o.append(dup(t, (2.73 * math.cos(a), 2.73 * math.sin(a), .235), (0, 0, R.random())))
    for i in range(10): a = (i + .5) / 10 * 2 * pi; o.append(dup(t, (.66 * math.cos(a), .66 * math.sin(a), .44), (0, 0, R.random()), .7))
    bpy.data.objects.remove(t)
    # escala grabada de 0 a 100 en el aro ancho
    for i in range(100): a = pi / 2 - i / 100 * 2 * pi; L = .2 if i % 10 == 0 else .13 if i % 5 == 0 else .08; r = 2.4 - L / 2; o.append(at(box('ra', L, .022 if i % 10 else .034, .012, g['negro'], 0), (r * math.cos(a), r * math.sin(a), .292), (0, 0, a)))
    for i in range(10): a = pi / 2 - i / 10 * 2 * pi; LET.append(at(text('n', str(i * 10), .24, .016, g['negro'], 0, font(), res=2), (2.07 * math.cos(a), 2.07 * math.sin(a), .294), (0, 0, a - pi / 2)))
    # guilloche en el aro interior
    for i in range(72): a = i / 72 * 2 * pi; o.append(tube('g', [(1.08 * math.cos(a), 1.08 * math.sin(a), .333), (1.37 * math.cos(a + .06), 1.37 * math.sin(a + .06), .338), (1.65 * math.cos(a), 1.65 * math.sin(a), .333)], .011, g['oscuro'], 4))
    # bisagra: brazo macizo a la derecha
    for y in (-1.05, 1.05): o.append(box('brazo', 1.55, .5, .42, g['oscuro'], .07, loc=(2.75, y, .3))); o.append(box('nervio', 1.35, .14, .12, g['laton'], .03, loc=(2.72, y, .53))); o.append(at(lathe('per', [(0, .1), (.13, .1), (.16, .06), (.16, 0)], g['pulido'], 6), (2.2, y, .5))); o.append(at(lathe('per', [(0, .1), (.13, .1), (.16, .06), (.16, 0)], g['pulido'], 6), (2.95, y, .5)))
    o.append(at(lathe('eje', smooth_prof([(0, -1.75), (.12, -1.72), (.16, -1.6), (.2, -1.55), (.24, -1.45), (.24, 1.45), (.2, 1.55), (.16, 1.6), (.12, 1.72), (0, 1.75)], 2), g['pulido'], 28), (3.5, 0, .3), (-pi / 2, 0, 0)))
    for y in (-1.42, -.68, .68, 1.42): o.append(at(lathe('casq', [(.25, -.05), (.3, -.03), (.3, .03), (.25, .05)], g['laton'], 28), (3.5, y, .3), (-pi / 2, 0, 0)))
    # placa del fabricante, bocallaves y combinacion
    o.append(at(shape('placa', [[(.52 * math.cos(a), .2 * math.sin(a)) for a in np.linspace(0, 2 * pi, 40)[:-1]]], .05, g['laton'], .015), (0, -1.34, .36))); LET.append(at(text('ph', 'ARCA Nº 29', .145, .012, g['negro'], 0, font(), res=2), (0, -1.335, .388)))
    for s in (-1, 1): x = s * 1.36; o.append(at(lathe('boca', [(0, .07), (.11, .07), (.15, .04), (.16, 0)], g['laton'], 30), (x, .0, .33))); o.append(at(shape('ojo', [[(.035 * math.cos(a), .03 + .035 * math.sin(a)) for a in np.linspace(-.9, pi + .9, 16)] + [(-.03, -.075), (.03, -.075)]], .01, g['negro'], .001), (x, 0, .403)))
    # por dentro: engranajes, varillas de los cerrojos y tapa de cristal
    def rueda(r, n, m, x, y, z):
        L = []; 
        for i in range(n): a = i / n * 2 * pi; w = pi / n; L += [((r - .06) * math.cos(a - w * .7), (r - .06) * math.sin(a - w * .7)), (r * math.cos(a - w * .35), r * math.sin(a - w * .35)), (r * math.cos(a + w * .35), r * math.sin(a + w * .35)), ((r - .06) * math.cos(a + w * .7), (r - .06) * math.sin(a + w * .7))]
        H = [[(r * .55 * math.cos(b) + r * .2 * math.cos(t), r * .55 * math.sin(b) + r * .2 * math.sin(t)) for t in np.linspace(0, 2 * pi, 14)[:-1]] for b in np.linspace(0, 2 * pi, 6)[:-1]]; return at(shape('r', [L] + H, .09, m, .012, 2), (x, y, z))
    o += [anillo2(2.1, 2.42, -1.12, -.98, g['pulido']), rueda(.95, 40, g['laton'], 0, 0, -1.1), rueda(.5, 22, g['pulido'], 1.42, .1, -1.08), rueda(.5, 22, g['laton'], -1.0, 1.02, -1.08), rueda(.42, 18, g['pulido'], -1.0, -.92, -1.08), rueda(.34, 15, g['laton'], .62, -1.14, -1.12)]
    for i in range(10): a = (i + .5) / 10 * 2 * pi; o.append(box('v', 1.3, .13, .1, g['pulido'], .03, 2, loc=(1.75 * math.cos(a), 1.75 * math.sin(a), -1.05), rot=(0, 0, a)))
    aros, o = o[:4], join('puerta', o[4:])
    if dec: mod(o, 'DECIMATE', ratio=dec); apply(o)   # las letras y los aros grandes se quedan enteros: aligerados se ven a trompicones
    return join('puerta', [o] + aros + LET)
def volante(g):
    o = [lathe('cubo', smooth_prof([(0, .62), (.16, .61), (.24, .55), (.26, .44), (.34, .4), (.4, .32), (.42, .2), (.34, .12), (.3, 0), (0, 0)], 4), g['laton'], 56), at(lathe('aro', [(1.0 + .075 * math.cos(a), .3 + .075 * math.sin(a)) for a in np.linspace(0, 2 * pi, 17)], g['laton'], 96), (0, 0, 0)), lathe('tapa', [(0, .665), (.09, .66), (.12, .62), (.12, .58)], g['rojo'], 32)]
    for i in range(5):
        a = pi / 2 + i / 5 * 2 * pi; c, s = math.cos(a), math.sin(a); p = smooth_prof([(.0, .3), (.085, .3), (.095, .45), (.06, .55), (.052, .85), (.075, .93), (.1, .98), (.1, 1.03), (.07, 1.1), (.05, 1.16), (.09, 1.24), (.125, 1.4), (.115, 1.56), (.07, 1.66), (0, 1.69)], 4); k = lathe('radio', p, g['rojo'] if i == 0 else g['laton'], 20); k.matrix_world = Matrix.Translation((0, 0, .3)) @ Matrix.Rotation(a - pi / 2, 4, 'Z') @ Matrix.Rotation(-pi / 2, 4, 'X'); o.append(k)
        k = lathe('anilla', [(.09, -.03), (.13, -.02), (.13, .02), (.09, .03)], g['pulido'], 18); k.matrix_world = Matrix.Translation((c * 1.0, s * 1.0, .3)) @ Matrix.Rotation(a - pi / 2, 4, 'Z') @ Matrix.Rotation(-pi / 2, 4, 'X'); o.append(k)
    return join('volante', o)
def cerrojo(g): return lathe('cerrojo', [(0, 0), (.15, 0), (.17, .02), (.17, .5), (.15, .56), (.12, .58), (0, .58)], g['pulido'], 24)
def lingote(m):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1)
    for v in b.verts: s = 1 if v.co.z < 0 else .8; v.co = Vector((v.co.x * .9 * (s + (1 - s) * .55), v.co.y * .42 * s, v.co.z * .24))
    bmesh.ops.bevel(b, geom=b.edges[:], offset=.022, segments=3, affect='EDGES', profile=.5); d = bpy.data.meshes.new('l'); b.to_mesh(d); b.free(); return link(bpy.data.objects.new('lingote', d), m)
def saco(m, hilo):
    v = smooth_prof([(0, 0), (.36, .0), (.5, .1), (.54, .34), (.46, .64), (.26, .86), (.13, .96), (.15, 1.04), (.25, 1.18), (.22, 1.19), (.1, 1.06), (0, 1.02)], 5); o = lathe('saco', v, m, 72)
    for q in o.data.vertices: a = math.atan2(q.co.y, q.co.x); z = q.co.z; k = max(0, min(1, (z - .55) / .4)); w = 1 + .16 * k * math.sin(a * 11) + .035 * math.sin(a * 3 + 1) * (1 - k); q.co.x *= w; q.co.y *= w
    return join('saco', [o, at(lathe('h', [(.13, -.03), (.19, -.015), (.19, .015), (.13, .03)], hilo, 24), (0, 0, .965))])
def sala(g):
    marmol = ramp_mat('marmol', 'noise', .45, [(.0, '#4a4038'), (.44, '#5b5046'), (.5, '#82745f'), (.54, '#5e5348'), (.7, '#463d35')], .2, distort=1.6, detail=9); negro = ramp_mat('marmoln', 'noise', .6, [(0, '#0d0f12'), (.48, '#14171b'), (.5, '#7c7a72'), (.52, '#15181c')], .1, distort=4, detail=9); claro = ramp_mat('marmolc', 'noise', .6, [(0, '#b8ab95'), (.48, '#cbbfa8'), (.5, '#857866'), (.52, '#cfc3ad')], .1, distort=4, detail=9); oro = mat('oro', '#ffc24a', .2, 1); tela = mat('arpillera', '#b79a68', .9, bump=('noise', 40, .4), sheen=.4); hilo = mat('hilo', '#5a3b1c', .9); tapiz = mat('terciopelo', '#7a0f1e', .85, sheen=.12)
    # muro con hueco redondo
    w = shape('muro', [[(-26, -.4), (26, -.4), (26, 20), (-26, 20)], [(3.35 * math.cos(a), CY + 3.35 * math.sin(a)) for a in np.linspace(0, 2 * pi, 128)[:-1]]], .5, g['oscuro'], .001); w.matrix_world = Matrix.Translation(P(0, 0, -.55)) @ Matrix.Rotation(pi / 2, 4, 'X')
    # cajas de alquiler
    cara = [box('c', 1.36, .16, .86, g['acero'], .035), box('m', 1.2, .03, .7, g['oscuro'], .02, loc=(0, -.085, 0)), box('n', 1.12, .04, .62, g['acero'], .025, loc=(0, -.095, 0)), at(lathe('k', [(0, .05), (.07, .05), (.1, .025), (.105, 0)], g['laton'], 24), (.2, -.115, -.05), (pi / 2, 0, 0)), at(lathe('k2', [(0, .05), (.07, .05), (.1, .025), (.105, 0)], g['laton'], 24), (.44, -.115, -.05), (pi / 2, 0, 0)), box('kk', .02, .01, .08, g['negro'], 0, loc=(.2, -.168, -.05)), box('kk', .02, .01, .08, g['negro'], 0, loc=(.44, -.168, -.05)), box('pl', .5, .02, .2, g['laton'], .008, loc=(-.26, -.122, .08))] + [at(lathe('bis', [(0, -.1), (.035, -.09), (.035, .09), (0, .1)], g['pulido'], 12), (-.66, -.09, z)) for z in (-.22, .22)]
    caja = join('caja', cara); k = 101
    for j in range(11):
        for i in range(-12, 13):
            x, y = i * 1.42, .25 + j * .92 + .45
            if max(abs(x) - .7, 0) ** 2 + max(abs(y - CY) - .45, 0) ** 2 < 3.98 ** 2 or y > 9.2: continue
            dup(caja, P(x, y, -.28)); o = text('num', str(k), .15, .008, g['negro'], .001, font()); o.matrix_world = Matrix.Translation(P(x - .26, y + .08, -.145)) @ Matrix.Rotation(pi / 2, 4, 'X'); k += 1
            if R.random() < .035: q = [at(lathe('ll', [(0, 0), (.02, 0), (.02, .2), (0, .2)], g['laton'], 10), P(x + .2, y - .05, -.12), (pi / 2, 0, 0)), at(lathe('lla', [(.05, -.012), (.075, 0), (.05, .012), (.05, -.012)], g['laton'], 20), P(x + .2, y - .05, .1), (pi / 2, pi / 2, 0))]
    bpy.data.objects.remove(caja)
    # enmarcado de la puerta: aros escalonados, tornilleria y alojamientos
    for q in (lathe('marco', [(2.95, -1.6), (2.95, -.1), (3.0, 0), (3.12, .02), (3.14, .16), (3.2, .2), (3.62, .2), (3.66, .16), (3.68, .02), (3.86, -.02), (3.9, -.1), (3.92, -.4)], g['acero'], 192, angle=.5), anillo2(3.145, 3.185, .1, .23, g['laton'], b=.012), anillo2(3.7, 3.78, -.1, .05, g['laton'], b=.02), lathe('tunel', [(2.96, -3.2), (2.96, -1.5)], g['oscuro'], 128)): q.matrix_world = Matrix.Translation(P(0, CY, 0)) @ gira(q).matrix_world
    t = tornillo(g['pulido'], .1)
    for i in range(36): a = (i + .5) / 36 * 2 * pi; dup(t, P(3.42 * math.cos(a), CY + 3.42 * math.sin(a), .2), (pi / 2, 0, 0))
    bpy.data.objects.remove(t)
    for y in (-1.05, 1.05): box('gozne', .75, .55, .62, g['oscuro'], .06, loc=P(3.62, CY + y * .0 + (y * 1.98), .28)); box('goznel', .55, .1, .2, g['laton'], .03, loc=P(3.62, CY + y * 1.98, .58))
    # friso con letrero
    box('friso', 52, .5, 1.5, marmol, .02, loc=P(0, 10.35, -.35)); box('cornisa', 52, .9, .22, marmol, .05, loc=P(0, 11.2, -.25)); box('cornisa2', 52, 1.15, .2, marmol, .06, loc=P(0, 11.42, -.2)); box('fil', 52, .06, .06, g['laton'], .01, loc=P(0, 9.68, -.08)); box('fil', 52, .06, .06, g['laton'], .01, loc=P(0, 11.02, -.08))
    o = text('letrero', 'BANCO DE LA RUINA', .82, .12, g['laton'], .018, font()); o.matrix_world = Matrix.Translation(P(0, 10.33, .0)) @ Matrix.Rotation(pi / 2, 4, 'X')
    box('muroalto', 52, .4, 10, marmol, 0, loc=P(0, 16.4, -.5))
    for x in range(-24, 25): box('dentellon', .3, .3, .22, marmol, .02, loc=P(x * .62, 11.05, .02))
    # interior: suelo, paredes, baldas y tesoro
    box('in_suelo', 9, 7, .3, negro, .01, loc=P(0, .95, -5)); box('in_fondo', 9, .3, 9, g['oscuro'], .01, loc=P(0, 4, -8.2)); box('in_techo', 9, 7, .3, g['oscuro'], .01, loc=P(0, 7.4, -5))
    for s in (-1, 1): box('in_lado', .3, 7, 9, g['oscuro'], .01, loc=P(s * 3.9, 4, -5))
    L = lingote(oro); S1 = saco(tela, hilo); fajo = join('fajo', [box('b', .62, .32, .15, mat('billete', '#b9c7a4', .8, bump=('wave', 40, .5)), .01), box('f', .14, .33, .156, g['hueso'], .004)])
    for y in (2.55, 4.05, 5.5):
        box('balda', 7.4, 1.5, .1, g['acero'], .03, loc=P(0, y, -7.3)); box('canto', 7.4, .06, .16, g['laton'], .02, loc=P(0, y, -6.53))
        for x in (-3.4, 0, 3.4): box('pie', .1, 1.4, 1.45, g['acero'], .02, loc=P(x, y - .72, -7.35))
    def pila(x, y, z, n, f):
        for j in range(n):
            m2 = n - j
            for i in range(m2): dup(L, P(x + (i - (m2 - 1) / 2) * .47, y + .13 + j * .245, z + R.uniform(-.02, .02)), (0, 0, pi / 2 + R.uniform(-.03, .03)))
    pila(-1.6, 2.6, -7.1, 5, 0); pila(1.5, 2.6, -7.1, 4, 0); pila(0, 4.1, -7.1, 4, 0); pila(-2.4, 5.55, -7.1, 3, 0)
    for i in range(24): dup(fajo, P(1.7 + (i % 4) * .4 - .6, 4.18 + (i // 8) * .16, -7.3 + (i // 4 % 2) * .4), (0, 0, pi / 2 + R.uniform(-.06, .06)))
    for x, y, z, s in ((-2.6, 4.1, -7.2, .95), (-1.75, 4.1, -7.0, .85), (.6, 5.55, -7.1, .8), (1.5, 5.55, -7.2, .95), (-2.6, 1.1, -5.6, 1.25), (2.65, 1.1, -5.9, 1.3), (2.1, 1.1, -4.9, 1.0)): dup(S1, P(x, y, z), (R.uniform(-.05, .05), R.uniform(-.05, .05), R.random() * 6), s)
    for o in (L, S1, fajo): bpy.data.objects.remove(o)
    area(P(0, 7.1, -5.2), P(0, 0, -5.4), 4, 260, '#ffc070'); point(P(0, 4.6, -3.2), 60, '#ffb055', .4)
    # suelo de damero, alfombra y catenarias
    for i in range(-12, 13):
        for j in range(0, 9): box('losa', 1.98, 1.98, .2, negro if (i + j) % 2 else claro, .012, 2, loc=P(i * 2, -.5, 1 + j * 2 - .0))
    a = box('alfombra', 5.2, 9, .05, tapiz, .02, loc=P(0, -.375, 6.4))
    for s in (-1, 1): box('ribete', .12, 9, .056, g['laton'], .01, loc=P(s * 2.35, -.372, 6.4))
    for s in (-1, 1):
        for z in (1.9, 5.4): at(lathe('poste', smooth_prof([(0, 0), (.42, 0), (.45, .06), (.3, .14), (.1, .22), (.075, .4), (.07, 1.7), (.13, 1.78), (.09, 1.88), (.08, 1.95), (.15, 2.08), (.12, 2.22), (0, 2.28)], 4), g['laton'], 36), P(s * 3.15, -.4, z))
        tube('cordon', [P(s * 3.15, 1.35 - .62 * math.sin(t * pi), 1.9 + 3.5 * t) for t in np.linspace(0, 1, 22)], .085, tapiz, 12)
    # apliques de concha a los lados
    alab = mat('alabastro', '#ffb868', .5, emit=2.4)
    for s in (-1, 1): x, y, z = s * 4.2, 8.15, .55; at(lathe('concha', smooth_prof([(.06, 0), (.36, .12), (.68, .46), (.8, .84), (.76, .86), (.62, .5), (.32, .2), (0, .1)], 5), alab, 64, flute=(16, .07)), P(x, y, z)); at(lathe('pie', smooth_prof([(0, -.5), (.08, -.44), (.05, -.36), (.15, -.26), (.09, -.14), (.22, -.01), (.26, .04), (.08, .06)], 4), g['laton'], 28), P(x, y, z)); box('placa', .36, .1, 1.5, g['laton'], .05, loc=P(x, y - .2, -.05)); tube('brazo', [P(x, y - .6, -.05), P(x, y - .85, .3), P(x, y - .7, .5), P(x, y - .4, .55)], .05, g['laton'], 10, kind='N'); point(P(x, y + 1.0, z + .15), 260, '#ffb060', .3)
    area(P(0, 13, 14), P(0, 3, 0), 7, 900, '#ffdcb0'); area(P(-13, 8, 10), P(-2, 3, 0), 5, 380, '#9fc0ff'); area(P(13, 6, 12), P(2, 4, 0), 4, 420, '#ffc489'); world('#1a1614', .5)
if __name__ == '__main__':
    q = sys.argv[1]; reset(int(os.environ.get('N', 24))); g = mats()
    if q == 'piezas':
        for n, f, d in (('puerta', lambda g: puerta(g, .36), None), ('volante', volante, None), ('cerrojo', cerrojo, None)): o = f(g); gira(o); pieza(OUT + f'boveda_{n}.pza', o, dec=d, dist=.6); bpy.data.objects.remove(o)
    else:
        sala(g)
        if q == 'prueba': d = join('d', [puerta(g), at(volante(g), (0, 0, .44))]); d.matrix_world = Matrix.Translation(P(0, CY, .05)) @ gira(d).matrix_world
        if q == 'entorno': camera(P(0, CY, 3), P(0, CY, 0), pano=True); save(grab(1024, 512, 96), M + 'boveda_env.jpg', 1.15)
        else:
            camera(P(*CAM), P(*TGT), FOV, dof=22, fst=2.5); bpy.context.scene.camera.data.shift_y = SUBE
            w, h = (800, 720) if q in ('prueba', 'vacia') else (2200, 1980); save(grab(w, h), M + f'boveda_{q}.jpg' if q != 'fondo' else OUT + 'boveda_fondo.webp', 1.2, q=84)
