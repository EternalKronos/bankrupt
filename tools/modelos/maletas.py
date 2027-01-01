"""Sin dueño: la sala de recogida de un aeropuerto, de noche.  python3 maletas.py prueba|fondo|frente|noche|entorno|avion|objetos|casos|rivales|ver QUE
Dos fotos con la misma cámara que maletas.js: «fondo» (sala y cinta, con las ventanas transparentes) y «frente» (el escáner, el labio de la cinta y el banco, con lo demás transparente). Entre medias van las maletas y la gente, en directo; detrás de las ventanas, «noche»."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
from gota import moldura
from portada import redondo, anillos, rotulo, glifo, frente as de_frente
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(AQUI, '..', '..', 'juego', 'img', ''); R = random.Random(5)
CAM, TGT, FOV, SUBE = (0, 8.2, 25), (0, 4.6, 0), 33.5, -.055
AL = pi / 6; L0 = (1.25, 1.6)   # cinta inclinada: su labio (y, z) y cuánto se echa hacia atrás
RIEL = Matrix.Translation(P(0, *L0)) @ Matrix.Rotation(pi / 2 - AL, 4, 'X')   # x a lo ancho, y cinta arriba, z hacia fuera
def riel(o, x=0, v=0, h=0, rz=0): bpy.context.view_layer.update(); o.matrix_world = RIEL @ Matrix.Translation((x, v, h)) @ Matrix.Rotation(rz, 4, 'Z') @ o.matrix_world; bpy.context.view_layer.update(); return o
def bola(r, m, loc=(0, 0, 0), sc=(1, 1, 1), n=24): return at(lathe('bola', [(r * math.sin(t), -r * math.cos(t)) for t in np.linspace(0, pi, n)], m, n * 2), loc, (0, 0, 0), sc)
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def cil(r, h, m, loc=(0, 0, 0), rot=(0, 0, 0), n=32, b=.02): return at(lathe('cil', [(0, 0), (r - b, 0), (r, b), (r, h - b), (r - b, h), (0, h)], m, n), loc, rot)
class Mat:
    def __init__(s):
        s.laton = mat('laton', '#dba650', .24, 1); s.acero = mat('acero', '#cfd4d8', .24, 1); s.cromo = mat('cromo', '#e8ecef', .1, 1); s.goma = mat('goma', '#17181b', .62, bump=('noise', 60, .15)); s.goma2 = mat('goma2', '#0c0d0f', .5)
        s.crema = mat('crema', '#d6c49c', .3, coat=.5); s.teal = mat('teal', '#0f6a68', .22, coat=.8); s.teal2 = mat('teal2', '#0b4a4c', .3, coat=.5); s.rojo = mat('rojo', '#c0301f', .25, coat=.7); s.negro = mat('negro', '#101114', .4); s.ambar = mat('ambar', '#f2a51f', .3, coat=.5)
        s.nogal = ramp_mat('nogal', 'noise', 1.5, [(.3, '#3a1d0f'), (.5, '#6b3a1d'), (.62, '#8a5129'), (.75, '#4e2a15')], .3, coat=.5, distort=1.2, stretch=(.6, 6, 6), bump=.08)
        s.mate = mat('mate', '#07282b', .8, spec=.1); s.letra = mat('letra', '#fff0cf', .4); s.luz = mat('luz', '#ffcf90', .5, emit=1.5); s.luzf = mat('luzf', '#ffd79a', .5, emit=9); s.verde = mat('led verde', '#5dffa0', .5, emit=6); s.rled = mat('led rojo', '#ff4a30', .5, emit=6); s.aled = mat('led ambar', '#ffb13a', .5, emit=6)
def azulejo(name, c1, c2):
    m = mat(name, c1, .16, coat=.6); n = m.node_tree.nodes; l = m.node_tree.links; b = n.get('Principled BSDF'); t = n.new('ShaderNodeTexBrick'); g = n.new('ShaderNodeNewGeometry'); mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (pi / 2, 0, 0); l.new(g.outputs['Position'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], t.inputs['Vector']); t.offset = 0; t.inputs['Color1'].default_value = lin(c1); t.inputs['Color2'].default_value = lin(c2); t.inputs['Mortar'].default_value = lin('#06191a'); t.inputs['Scale'].default_value = 1; t.inputs['Brick Width'].default_value = .34; t.inputs['Row Height'].default_value = .95; t.inputs['Mortar Size'].default_value = .014; l.new(t.outputs['Color'], b.inputs['Base Color']); k = n.new('ShaderNodeBump'); k.inputs['Strength'].default_value = .5; k.inputs['Distance'].default_value = .03; k.invert = True; l.new(t.outputs['Fac'], k.inputs['Height']); l.new(k.outputs['Normal'], b.inputs['Normal']); return m
def terrazo():
    m = ramp_mat('terrazo', 'voronoi', 7, [(.0, '#e9dcc2'), (.16, '#d8c9ac'), (.2, '#2a6a68'), (.3, '#244f50'), (.45, '#1f4547')], .12, coat=.5, distort=0, coord='Object'); return m
def sala(m):
    teal = azulejo('azulejo', '#0e5a5a', '#0a4a4d'); Z = -9.2; V0, V1 = 3.4, 11.6   # ventanal corrido
    box('suelo', 60, 24, .3, terrazo(), 0, loc=P(0, -3.15, 2)); box('antepecho', 60, .4, V0 + 3.2, teal, 0, loc=P(0, (V0 - 3.2) / 2, Z)); box('repisa', 60, .9, .16, m.laton, .03, loc=P(0, V0 + .02, Z + .2))
    box('dintel', 60, .4, 5, teal, 0, loc=P(0, V1 + 2.5, Z))
    for i in range(-9, 10):   # montantes: cada tres, una columna
        x = i * 2.35 + 1.175; g = i % 3 == 0
        if g:
            c = lathe('columna', [(.42, 0), (.42, 15)], m.crema, 64, flute=(16, .07)); at(c, P(x, -3.1, Z + .9)); at(lathe('basa', smooth_prof([(.62, 0), (.62, .5), (.5, .62), (.55, .75), (.43, .85)], 4), m.laton, 48), P(x, -3.1, Z + .9))
            for y in (5.4,): at(lathe('anillo', [(.43, 0), (.47, .03), (.47, .17), (.43, .2)], m.laton, 48), P(x, y, Z + .9)); at(lathe('anillo', [(.43, 0), (.47, .03), (.47, .17), (.43, .2)], m.laton, 48), P(x, y + 2.1, Z + .9)); at(lathe('aplique', smooth_prof([(.5, 0), (.62, .2), (.66, .95), (.62, 1.7), (.5, 1.9)], 5), m.luz, 48), P(x, y + .2, Z + .9)); [tube('varilla', [P(x + .67 * math.cos(a), y + .2, Z + .9 + .67 * math.sin(a)), P(x + .67 * math.cos(a), y + 2.1, Z + .9 + .67 * math.sin(a))], .028, m.laton, 8) for a in np.linspace(0, 2 * pi, 13)[:-1]]; point(P(x, y + 1.1, Z + 2.6), 90, '#ffcf90', .5)
        else: box('montante', .14, .3, V1 - V0, m.laton, .02, loc=P(x, (V0 + V1) / 2, Z))
    for y in (6.9, 9.4): box('travesaño', 60, .2, .08, m.laton, .015, loc=P(0, y, Z))
    # techo con artesones y plafones
    box('techo', 60, 22, .3, m.teal2, 0, loc=P(0, 12.4, 1))
    for i in range(-6, 7):
        box('viga', .35, 20, .6, m.crema, .05, loc=P(i * 3.6 + 1.8, 12.1, 1))
        for z in (-5, -1): at(lathe('plafon', smooth_prof([(0, -.25), (.5, -.2), (.9, 0), (1.0, .1)], 4), m.luz, 40), P(i * 3.6, 12.05, z))
def maleta_simple(w, h, d, c, t, m, asa=True):
    o = [box('m', w, d, h, c, .12, 4, loc=(0, 0, h / 2)), box('junta', w + .02, .05, h + .02, t, .02, loc=(0, 0, h / 2))]
    for s in (-1, 1): o += [box('correa', .13, d + .05, h + .05, t, .02, loc=(s * w * .28, 0, h / 2)), box('hebilla', .2, .04, .16, m.laton, .02, loc=(s * w * .28, -d / 2 - .04, h * .62))]
    if asa: o.append(tube('asa', [(-.3, 0, h), (-.26, 0, h + .17), (.26, 0, h + .17), (.3, 0, h)], .045, t, 8))
    return join('simple', o)
def montones(m):
    """equipaje sin dueño, apilado detrás de la cinta"""
    cu = [ramp_mat('c%d' % i, 'noise', 5, [(.3, a), (.7, b)], .45, coat=.25, bump=.06) for i, (a, b) in enumerate((('#5f2f16', '#8a4a24'), ('#7a1d18', '#a62f24'), ('#1c4a66', '#2b6a8c'), ('#c29a5a', '#d8b577'), ('#2f4a2c', '#4c6b3e'), ('#3a2b44', '#57406a')))]; ti = [mat('t0', '#2c160c', .5), mat('t1', '#e9d6ae', .5)]
    for cx, filas in ((-4.9, (2, 2, 1)), (4.5, (2, 1)), (11.9, (3, 3, 2, 2)), (-11.4, (3, 2, 2, 1))):
        y = [0.] * 5
        for f, n in enumerate(filas):
            alto = []
            for k in range(n): w, h, d = R.uniform(1.5, 2.1), R.uniform(.75, 1.25), R.uniform(.9, 1.2); x = cx + (k - (n - 1) / 2) * 2.15 + R.uniform(-.1, .1); yy = max(y[min(4, k)], y[min(4, k + 1)]) if f else 0; at(maleta_simple(w, h, d, R.choice(cu), R.choice(ti), m, False), P(x, 4.3 + yy, -5.2), (0, 0, R.uniform(-.12, .12))); alto.append(yy + h)
            for k in range(5): y[k] = max(alto) if k <= n else y[k]
    box('carro', 30, 2, .25, m.acero, .04, loc=P(0, 4.16, -5.2))
def cinta(m):
    riel(box('goma', 44, 4.35, .3, m.goma, .03), 0, 2.17, -.16)
    for v in (-.05, 4.42): riel(tube('carril', [(-22, 0, 0), (22, 0, 0)], .1, m.cromo, 16), 0, v, -.02)
    riel(box('lomo', 44, .55, 1, m.crema, .12, 4), 0, 4.85, -.5); riel(box('vivo', 44, .07, .05, m.laton, .01), 0, 4.85, .02)
    for i in range(-20, 21): riel(at(lathe('tornillo', smooth_prof([(0, .05), (.05, .045), (.08, .015), (.085, 0)], 3), m.cromo, 16)), i * 1.07, 4.98, 0)
    for i in range(-17, 18): box('pata', .14, 2.6, .14, m.negro, .02, loc=P(i * 1.3, -2.8, 1))
def labio(m):
    """el tope de abajo y el frontal de la cinta"""
    o = [riel(box('tope', 44, .34, 1.5, m.acero, .1, 4), 0, -.22, .62), riel(tube('goma tope', [(-22, 0, 0), (22, 0, 0)], .13, m.goma2, 14), 0, -.14, 1.38)]
    y0, z0 = L0[0] - .42, L0[1] + 1.05; rayas = []
    for i in range(-44, 45): rayas.append(mesh('raya', [P(i * .5 + a, y0 - .27 + b, z0 + .012) for a, b in ((0, 0), (.25, 0), (.5, .3), (.25, .3))], [(0, 1, 2, 3)], m.ambar, False))
    o += rayas; o.append(box('banda', 44, .1, .4, m.negro, .02, loc=P(0, y0 - .12, z0 - .05))); o.append(box('frontal', 44, .2, 4, m.crema, .02, loc=P(0, y0 - 2.3, z0 - .16)))
    for y in (y0 - .36, y0 - 1.9): o.append(box('filete', 44, .08, .07, m.laton, .02, loc=P(0, y, z0 - .04)))
    for i in range(-60, 61): o.append(tube('caña', [P(i * .36, y0 - .42, z0 - .07), P(i * .36, y0 - 1.86, z0 - .07)], .165, m.teal2, 12))
    return o
GW, GV, GH = 2.62, (-.02, 3.72), 1.95   # cristal del escáner: medio ancho, de qué a qué altura y lo que sobresale
def escaner(m):
    o = []; W, a, b = GW, *GV; f = .56; p = [(-W - f, a - .46), (W + f, a - .46), (W + f, b + .62), (-W - f, b + .62)]
    cue = shape('marco', [redondo(2 * (W + f), b - a + 1.08, .42), [(x, y - .08) for x, y in redondo(2 * W, b - a, .22)[::-1]]], .5, m.crema, .07, 5); cue.data.transform(Matrix.Translation((0, (a + b) / 2 + .08, 0))); o.append(riel(cue, 0, 0, GH + .1))
    def aro(d, mm, r, h): q = [(x, y + (a + b) / 2) for x, y in redondo(2 * (W + d), b - a + 2 * d, .22 + d)]; return riel(tube('aro', [(x, y, 0) for x, y in q], r, mm, 12, True), 0, 0, h)
    o += [aro(.05, m.goma2, .07, GH + .36), aro(.145, m.laton, .032, GH + .365)]
    # cabezal: rótulo, pilotos y rejillas
    o.append(riel(anillos('placa', redondo, 2.5, .36, .1, [(0, -.02), (0, .03), (.03, .05), (.05, .035)], m.mate), 0, b + .33, GH + .36)); t = rotulo('RAYOS X', 'limelight', .2, 1.9, 0, .03, m.letra, .006, 1.08); o.append(riel(t, 0, b + .33, GH + .41))
    for s in (-1, 1):
        for i in range(4): x = s * (1.62 + i * .28); o += [riel(lathe('casq', [(.07, 0), (.095, .02), (.095, .05), (.07, .07)], m.laton, 20), x, b + .33, GH + .36), riel(bola(.068, (m.verde, m.aled, m.aled, m.rled)[i], n=12), x, b + .33, GH + .4)]
    # panel de la derecha: aguja, mandos y botones; a la izquierda, rejilla y tirador
    X = W + .37; gr = mat('esfera', '#fff6df', .3, emit=.6)
    for v, r in ((3.05, .155), (2.6, .155)):
        o += [riel(lathe('reloj', [(0, 0), (r * .82, 0), (r * .84, .05), (r, .06), (r * 1.06, .03), (r * 1.06, -.03)], gr, 32), X, v, GH + .36), riel(lathe('bisel', [(r * .84, .02), (r * .88, .075), (r * 1.02, .075), (r * 1.08, 0)], m.laton, 32), X, v, GH + .36), riel(box('aguja', .016, r * 1.1, .012, m.rojo, 0), X + .03, v + .03, GH + .385, .5 if v > 3 else -.6)]
        for k in range(7): an = -1.1 + k * .366; o.append(riel(box('marca', .012, .035, .006, m.negro, 0), X + r * .68 * math.sin(an), v + r * .68 * math.cos(an), GH + .365, -an))
    for i, v in enumerate((1.95, 1.5)): o += [riel(lathe('mando', smooth_prof([(0, .16), (.08, .155), (.1, .12), (.105, .03), (.14, .02), (.14, 0)], 3), m.negro, 36, flute=(12, .06)), X, v, GH + .36), riel(box('raya', .018, .1, .012, m.letra, 0), X, v + .05, GH + .52, .4)]
    for i, (v, c) in enumerate(((1.02, m.rojo), (.66, m.ambar), (.3, m.teal))): o += [riel(lathe('b', smooth_prof([(0, .1), (.09, .09), (.115, .06), (.118, 0)], 3), c, 28), X, v, GH + .36), riel(lathe('ba', [(.12, 0), (.125, .05), (.16, .05), (.17, 0)], m.cromo, 28), X, v, GH + .36)]
    for i in range(11): o.append(riel(anillos('rejilla', redondo, .25, .07, .034, [(0, 0), (.008, -.02), (.02, -.03)], m.goma2), -X, 3.2 - i * .135, GH + .362))
    o += [riel(tube('tirador', [(0, -.3, 0), (0, -.3, .16), (0, .3, .16), (0, .3, 0)], .04, m.cromo, 10), -X, 1.1, GH + .34), riel(anillos('chapa', redondo, .26, .2, .04, [(0, 0), (.01, .02), (.03, .02)], m.laton), -X, .35, GH + .355)]
    for x in (-W - f + .14, W + f - .14):
        for v in (a - .3, b + .46): o.append(riel(lathe('tor', smooth_prof([(0, .05), (.05, .045), (.075, .015), (.08, 0)], 3), m.cromo, 16), x, v, GH + .355))
    for s in (-1, 1):   # montantes que lo sujetan a la cinta
        o.append(riel(box('brazo', .3, .34, GH + 1, m.acero, .04), s * (W + .32), b + .46, GH / 2 - .3))
    return o
def banco(m):
    o = []; z = 6.5; yt = -.22
    for i in range(7): o.append(box('liston', 40, .09, .26, m.nogal, .035, loc=P(0, yt - .18 - i * .31, z + .05 * math.sin(i))))
    o.append(tube('tubo', [P(-20, yt, z), P(20, yt, z)], .075, m.cromo, 14))
    for x in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5): o += [tube('pie', [P(x, yt, z), P(x, yt - 3.2, z + .1)], .07, m.cromo, 12), at(lathe('remate', smooth_prof([(0, .1), (.07, .08), (.1, 0), (.07, -.08), (0, -.1)], 3), m.laton, 20), P(x, yt, z + .03))]
    return o
TY, TZ, TP = (7.43, 8.86), -1.5, 1.1   # panel de salidas: altura de cada fila, fondo y paso entre palas. Cada pala mide 1 x 1.32
def panel(m):
    """el panel de palas: caja, celdas y rótulo. Las palas van en directo"""
    w, h = 5 * TP + .28, 3.08; yc = (TY[0] + TY[1]) / 2; o = [box('caja', w + .3, .5, h + .3, m.teal2, .08, 4, loc=P(0, yc, TZ - .42))]
    f = shape('marco', [redondo(w + .42, h + .42, .24), redondo(w, h, .1)[::-1]], .34, m.laton, .07, 5); o.append(de_frente(f, P(0, yc, TZ + .02))); f = shape('marco2', [redondo(w + .04, h + .04, .12), redondo(w - .08, h - .08, .07)[::-1]], .2, m.negro, .02, 2); o.append(de_frente(f, P(0, yc, TZ + .02)))
    for y in TY:
        for c in range(5):
            x = (c - 2) * TP; o.append(box('hueco', 1.04, .1, 1.36, m.negro, .02, loc=P(x, y, TZ - .2)))
            for s in (-1, 1): o.append(at(cil(.055, .05, m.cromo, n=16, b=.01), P(x + s * .525 - .025, y, TZ + .04), (0, pi / 2, 0)))
    for c in range(1, 5): o.append(box('sep', .05, .2, h - .1, m.negro, .01, loc=P((c - 2.5) * TP, yc, TZ - .06)))
    o.append(box('sepH', w, .2, .06, m.negro, .01, loc=P(0, yc, TZ - .06)))
    # rótulo de encima, de luz
    y = yc + h / 2 + .56; o += [de_frente(anillos('rotulo', redondo, 4.5, .62, .2, [(0, -.3), (0, .04), (.03, .07), (.06, .05)], m.mate), P(0, y, TZ)), de_frente(anillos('rot2', redondo, 4.62, .74, .26, [(0, -.25), (0, .0), (.03, .05), (.06, .06), (.09, .02)], m.laton, False), P(0, y, TZ)), de_frente(rotulo('OBJETOS PERDIDOS', 'limelight', .29, 4.0, .07, .03, mat('neon', '#ffe9bd', .5, emit=1.15), .006, 1.04), P(0, y, TZ))]
    for s in (-1, 1): o += [tube('cable', [P(s * 2.6, yc + h / 2, TZ - .3), P(s * 2.6, 12.3, TZ - .3)], .05, m.laton, 10), tube('brazo', [P(s * 1.75, yc + h / 2 + .2, TZ - .2), P(s * 1.75, yc + h / 2 + .42, TZ + .5), P(s * 1.75, yc + h / 2 + .32, TZ + 1.05)], .035, m.laton, 10, kind='N')]
    return o
def luces(m):
    area(P(0, 11.6, 4.5), P(0, 2, 1), 7, 640, '#ffe4bd', 3); area(P(6.4, 9.2, 4.2), P(6.4, 2, 1), 1.6, 380, '#ffe2b4'); area(P(-6.4, 9.2, 4.2), P(-6.4, 2, 1), 1.6, 300, '#ffe2b4'); area(P(0, 10.6, 2.2), P(0, 8.1, -1.5), 3.4, 90, '#fff0d4', .4); area(P(-9, 8, 14), P(0, 2, 2), 5, 360, '#ffd0a0'); area(P(10, 9, 12), P(0, 3, 0), 5, 360, '#8fc4ff'); area(P(0, 9, -14), P(0, 2, -2), 14, 700, '#5f8fe0', 5); area(P(0, 3.5, 4.6), P(0, -2, 4), 7, 70, '#7fe8ff', .5); world('#121a26', .7)
def lamparas(m):
    for x in (-6.4, 6.4, 13.4, -13.4):
        at(lathe('campana', smooth_prof([(.16, .75), (.2, .6), (.5, .45), (1.15, .05), (1.2, 0), (1.14, .03), (.48, .4), (.1, .55)], 4), m.teal, 56), P(x, 8.9, 1.6)); at(lathe('vivo', [(1.19, 0), (1.23, .03), (1.19, .06)], m.laton, 56), P(x, 8.87, 1.6)); at(bola(.27, m.luzf), P(x, 9.1, 1.6)); tube('cable', [P(x, 9.6, 1.6), P(x, 12.4, 1.6)], .035, m.laton, 8); at(lathe('cap', smooth_prof([(.17, 0), (.2, .1), (.1, .22), (.03, .3)], 3), m.laton, 24), P(x, 9.62, 1.6))
def avion(m, c='#e9e6dc', f='#c0392b', luz=True):
    """bimotor de hélice, morro hacia +X, de unas 9 de largo, ruedas en z = 0"""
    bl = mat('fuselaje', c, .25, .2, coat=.4); ro = mat('franja', f, .3, coat=.4); ve = mat('ventanilla', '#ffd68a', .4, emit=4 if luz else 1); o = []
    fu = lathe('f', smooth_prof([(0, 0), (.16, .25), (.42, 1.2), (.66, 2.8), (.7, 4.5), (.7, 6.6), (.6, 7.8), (.36, 8.6), (.12, 8.95), (0, 9)], 6), bl, 40); o.append(at(fu, (-4.5, 0, 1.55), (0, pi / 2, 0)))
    for s in (-1, 1):
        o.append(box('linea', 6.6, .03, .13, ro, .005, loc=(.2, s * .69, 1.5))); o += [box('v', .2, .04, .24, ve, .03, loc=(-1.9 + i * .42, s * .675, 1.82)) for i in range(11)]
        a = mesh('ala', [(.9, s * .5, 1.25), (-.9, s * .5, 1.25), (-.45, s * 5.4, 1.75), (.25, s * 5.4, 1.75), (.9, s * .5, 1.45), (-.9, s * .5, 1.35), (-.45, s * 5.4, 1.82), (.25, s * 5.4, 1.82)], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7)], bl, False); o.append(a)
        o += [at(lathe('motor', smooth_prof([(0, 0), (.14, .1), (.27, .9), (.33, 1.7), (.3, 2.1), (.1, 2.2), (.06, 2.4), (0, 2.42)], 4), bl, 24), (-.7, s * 2.0, 1.42), (0, pi / 2, 0)), at(cil(.5, .02, mat('disco', '#aab4bd', .5)), (1.62, s * 2.0, 1.42), (0, pi / 2, 0)), cil(.24, .16, mat('rueda', '#111214', .6), (.2, s * 2.0 + .08, .24), (pi / 2, 0, 0)), box('pata', .08, .08, 1, bl, .01, loc=(.2, s * 2, .7))]
        o.append(mesh('est', [(-3.6, s * .1, 1.9), (-4.4, s * .1, 1.9), (-4.3, s * 1.8, 2.0), (-3.9, s * 1.8, 2.0), (-3.6, s * .1, 1.98), (-4.4, s * .1, 1.96), (-4.3, s * 1.8, 2.05), (-3.9, s * 1.8, 2.05)], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7)], bl, False))
    o.append(de_frente(shape('deriva', [[(-4.55, 1.8), (-3.1, 2.1), (-3.9, 3.9), (-4.6, 3.9)]], .12, ro, .04))); o.append(box('cabina', .5, .9, .2, mat('cristal', '#1a2733', .1), .06, loc=(3.3, 0, 1.98), rot=(0, .35, 0))); return join('avion', o)
def noche(m):
    """la pista: se ve por debajo del horizonte, entre el panel y la cinta"""
    Y = 2.1; pis = ramp_mat('asfalto', 'noise', .25, [(.35, '#0d1420'), (.65, '#172232')], .32, coat=.25); box('campo', 400, 260, .2, mat('hierba', '#0a1a17', .9), 0, loc=P(0, Y - .12, -120)); box('pista', 400, 15, .2, pis, 0, loc=P(0, Y - .08, -77)); box('plataforma', 400, 32, .2, pis, 0, loc=P(0, Y - .09, -42)); bla = mat('pintura', '#c9cfd6', .6)
    for i in range(-20, 21): box('eje', 3.2, .35, .02, bla, 0, loc=P(i * 6.5, Y + .03, -77))
    lz = [mat('l%d' % i, c, .5, emit=e) for i, (c, e) in enumerate((('#ffdf9a', 40), ('#5aa8ff', 40), ('#63ffb0', 36), ('#ff5a3c', 40)))]
    for i in range(-36, 37):
        for z in (-69, -85): bola(.13 if z > -80 else .17, lz[0], P(i * 3.1, Y + .25, z), n=6)
    for i in range(-22, 23): bola(.1, lz[1], P(i * 3.6, Y + .2, -60), n=6); bola(.09, lz[1], P(i * 3.6 + 1, Y + .2, -28), n=6)
    for k, (x, z, r, c, f) in enumerate(((-8.5, -43, .5, '#e9e6dc', '#c0392b'), (5.5, -47, 2.75, '#dfe6ea', '#0f7a78'), (19, -42, .4, '#efe3c6', '#d98a1f'), (-23, -45, 2.6, '#e4e8ea', '#244f9a'))): a = avion(m, c, f); at(a, P(x, Y, z), (0, 0, r), 1.02); area(P(x - 3, Y + 9, z + 9), P(x, Y + 1, z), 4, 2600, '#ffe2b8')
    gr = mat('edificio', '#18222e', .7)
    for x, w, h, z in ((-38, 22, 3.6, -104), (-16, 9, 2.6, -102), (12, 16, 3.2, -103), (40, 26, 4.2, -106)):
        box('hangar', w, 6, h, gr, .05, loc=P(x, Y + h / 2, z)); [box('v', .8, .1, .5, lz[0], 0, loc=P(x - w / 2 + .9 + i * 1.3, Y + h * .6, z + 3.05)) for i in range(int(w / 1.3)) if R.random() < .6]
    at(lathe('torre', smooth_prof([(1.0, 0), (.8, 1), (.7, 7.5), (1.5, 8.4), (1.7, 8.8)], 4), gr, 32), P(23, Y, -98)); at(lathe('tcr', [(1.7, 8.8), (2.0, 10.1)], mat('torre luz', '#bfe6ff', .3, emit=2.6), 32), P(23, Y, -98)); at(lathe('tt', [(2.1, 10.1), (2.1, 10.3), (0, 10.8)], gr, 32), P(23, Y, -98)); bola(.28, lz[3], P(23, Y + 11.3, -98), n=8)
    c = mesh('colinas', [P(x, Y + yy, -190) for x in range(-170, 171, 4) for yy in (-4, 6.2 + 3.2 * math.sin(x * .05) + 1.5 * math.sin(x * .13 + 1))], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(85)], mat('colina', '#0c1626', 1), True)
    for i in range(170): bola(R.uniform(.1, .2), lz[0], P(R.uniform(-110, 110), Y + R.uniform(.5, 5), -186), n=5)
    # cielo: degradado, estrellas y luna
    w = bpy.context.scene.world.node_tree; n, l = w.nodes, w.links; g = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); l.new(g.outputs['Generated'], s.inputs[0]); l.new(s.outputs['Z'], r.inputs[0]); e = r.color_ramp.elements; e[0].position = 0; e[0].color = lin('#3a5a86'); e[1].position = .22; e[1].color = lin('#0a1430'); l.new(r.outputs[0], n.get('Background').inputs[0]); n.get('Background').inputs[1].default_value = .8
    for i in range(420): x, y = R.uniform(-170, 170), R.uniform(18, 95); bola(R.choice((.09, .12, .2)), lz[0] if R.random() < .3 else bpy.data.materials.get('estrella') or mat('estrella', '#dfeaff', .5, emit=14), P(x, y, -260), n=4)
    bola(5.2, mat('luna', '#fff3d6', .9, emit=1.6), P(58, 66, -250), n=32); area(P(-30, 40, -30), P(0, 0, -70), 20, 9000, '#8fb6ff')
# ------------------------------------------------ los bultos: bueno (a) y barato (b) de cada clase, mirando a -Y, apoyados en z = 0
def objetos(m):
    g = lambda n, c, r=.4, me=0, **k: mat(n, c, r, me, **k); oro, laton, acero, cuero, rojo, negro, crema = g('oro', '#f2c04e', .18, 1), g('laton', '#d69a3c', .25, 1), g('acero', '#cfd5da', .25, 1), g('cuero', '#6b3418', .55), g('rojo', '#c62f22', .3), g('negro', '#15161a', .4), g('crema', '#f4ead2', .35); D = {}
    def aro(r, z, w, h, c, n=48): return lathe('aro', smooth_prof([(r - .02, z), (r + w, z + h * .15), (r + w * 1.2, z + h * .5), (r + w, z + h * .85), (r - .02, z + h)], 3), c, n)
    # catalejo / termo
    D['cil_a'] = [lathe('t1', [(0, 0), (.4, 0), (.4, .95)], cuero, 48), aro(.4, 0, .05, .14, laton), aro(.4, .84, .05, .12, laton), lathe('t1b', [(.4, .96), (.33, .98)], laton, 48), lathe('t2', [(.33, .9), (.33, 1.55), (.27, 1.57)], laton, 48), aro(.33, 1.46, .035, .09, laton), lathe('t3', [(.27, 1.5), (.27, 2.1), (.2, 2.13)], laton, 48), aro(.27, 2.02, .035, .09, laton), lathe('oc', smooth_prof([(.2, 2.1), (.19, 2.2), (.27, 2.34), (.26, 2.4), (.12, 2.38), (.1, 2.3), (0, 2.3)], 4), negro, 40)] + [lathe('cos', [(.402, .2 + i * .012), (.408, .205 + i * .012), (.402, .21 + i * .012)], crema, 40) for i in (0, 48)] + [tube('puntada', [(.41 * math.cos(-pi / 2 + .7), .41 * math.sin(-pi / 2 + .7), .24 + i * .06), (.41 * math.cos(-pi / 2 + .7), .41 * math.sin(-pi / 2 + .7), .27 + i * .06)], .008, crema, 4) for i in range(10)]
    ver = g('verde', '#1d6b50', .35); D['cil_b'] = [lathe('c', smooth_prof([(0, 0), (.38, 0), (.41, .06), (.41, 1.5), (.39, 1.62), (.3, 1.75)], 3), ver, 48), lathe('tapa', smooth_prof([(.34, 1.68), (.345, 1.72), (.33, 2.22), (.3, 2.3), (0, 2.32)], 4), acero, 48), aro(.39, .02, .03, .12, acero), aro(.38, 1.5, .03, .1, acero)] + [lathe('banda', [(.409, z), (.416, z + .01), (.416, z + h), (.409, z + h + .01)], c, 48) for z, h, c in ((.42, .1, crema), (.58, .3, rojo), (.94, .1, crema))] + [tube('asa', [(.38, 0, 1.35), (.66, 0, 1.3), (.68, 0, .75), (.4, 0, .6)], .05, negro, 10, kind='N')] + [lathe('ranura', [(.336, 1.86 + i * .09), (.345, 1.88 + i * .09), (.336, 1.9 + i * .09)], acero, 48) for i in range(3)]
    # reloj de bolsillo / cantimplora
    fr = lambda o, z=.68, y=0: at(o, (0, y, z), (pi / 2, 0, 0)); es = [fr(lathe('caja', smooth_prof([(0, -.16), (.4, -.15), (.6, -.06), (.64, .0), (.62, .08), (.55, .12), (.52, .1), (.52, .085)], 5), oro, 72)), fr(lathe('esfera', [(0, .088), (.525, .085)], crema, 64)), fr(lathe('bisel', smooth_prof([(.52, .08), (.545, .135), (.6, .125), (.63, .05)], 4), oro, 72, flute=(60, .012)))]
    for i in range(12): a = i * pi / 6; es.append(at(box('h', .03 if i % 3 else .045, .012, .1 if i % 3 else .15, negro, 0), (.43 * math.sin(a), -.092, .68 + .43 * math.cos(a)), (0, a, 0)))
    for a, l, w in ((-.95, .27, .045), (.95, .38, .03)): es.append(at(box('mano', w, .012, l, negro, .004), (l / 2 * math.sin(a), -.1, .68 + l / 2 * math.cos(a)), (0, a, 0)))
    es += [fr(lathe('ce', [(0, .115), (.03, .11), (.035, .09)], oro, 16)), fr(lathe('seg', [(.13, .09), (.135, .094), (.14, .09)], negro, 32), .48), at(lathe('cuello', smooth_prof([(.09, 0), (.08, .08), (.12, .12), (.13, .26), (.1, .3), (0, .31)], 3), oro, 28, flute=(14, .08)), (0, 0, 1.3)), at(lathe('anilla', [(.19 + .032 * math.cos(t), .032 * math.sin(t)) for t in np.linspace(0, 2 * pi, 13)], oro, 36), (0, 0, 1.68), (pi / 2, 0, 0))]
    D['disco_a'] = es; fie = g('fieltro', '#5d6b3c', .9); D['disco_b'] = [fr(lathe('c', smooth_prof([(0, -.24), (.38, -.22), (.58, -.1), (.63, 0), (.58, .1), (.38, .22), (0, .24)], 5), fie, 64)), fr(lathe('cos', smooth_prof([(.6, -.03), (.655, -.02), (.655, .02), (.6, .03)], 2), cuero, 64)), at(lathe('boca', smooth_prof([(.17, 0), (.15, .1), (.14, .22)], 3), acero, 28), (0, 0, 1.24)), at(lathe('tapon', smooth_prof([(.17, 0), (.18, .03), (.18, .22), (.15, .26), (0, .27)], 3), negro, 32, flute=(16, .06)), (0, 0, 1.42))] + [box('cor', .17, .02, 1.16, cuero, .008, loc=(0, -.245, .68)), at(lathe('anill', [(.1 + .02 * math.cos(t), .02 * math.sin(t)) for t in np.linspace(0, 2 * pi, 9)], acero, 24), (-.62, 0, 1.05), (pi / 2, 0, 0)), at(lathe('anill', [(.1 + .02 * math.cos(t), .02 * math.sin(t)) for t in np.linspace(0, 2 * pi, 9)], acero, 24), (.62, 0, 1.05), (pi / 2, 0, 0)), fr(lathe('bot', smooth_prof([(0, .03), (.04, .02), (.05, 0)], 3), laton, 16), .2, -.25)]
    # joyero / fiambrera: el mismo baúl redondeado
    def arca(c, t, W=1.3, Dp=.82, h=.72): n = 14; pr = [(Dp / 2 * math.cos(a), h + .42 * math.sin(a)) for a in np.linspace(0, pi, n)]; v = [(s * W / 2, y, z) for s in (-1, 1) for y, z in pr]; f = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]; tp = mesh('tapa', v, f, t, True, .5); mod(tp, 'BEVEL', width=.03, segments=2); return [box('cuerpo', W, Dp, h, c, .04, loc=(0, 0, h / 2)), apply(tp)], pr
    la = g('esmalte', '#5a1f8a', .16, coat=.9); A, pr = arca(la, la); perla = g('perla', '#fff4e2', .18, coat=.8); rubi = g('rubi', '#e0203a', .08, coat=1)
    for x in (-.61, 0, .61): A.append(tube('zuncho', [(x, -.42, .02)] + [(x, y * 1.03, z + .012) for y, z in pr[::-1]] + [(x, .42, .02)], .035, oro, 8))
    A += [box('fil', 1.34, .86, .05, oro, .015, loc=(0, 0, z)) for z in (.04, .7)] + [bola(.07, oro, (sx * .6, sy * .36, -.0), n=12) for sx in (-1, 1) for sy in (-1, 1)] + [at(shape('cerr', [[(0, .17), (.13, .1), (.11, -.1), (0, -.18), (-.11, -.1), (-.13, .1)]], .04, oro, .012), (0, -.45, .68), (pi / 2, 0, 0)), at(lathe('gema', [(0, .07), (.05, .06), (.075, .02), (.06, 0)], rubi, 8), (0, -.47, .7), (pi / 2, 0, 0))] + [bola(.045, perla, (x, -.435, .37), n=10) for x in (-.45, -.3, -.15, .15, .3, .45)] + [at(lathe('gema', [(0, .05), (.04, .045), (.06, .015), (.05, 0)], rubi, 8), (x, -.3, .96), (pi / 2 - .9, 0, 0)) for x in (-.3, .3)]
    D['caja_a'] = A; az = g('azul', '#2d7fb8', .32, .2); A, pr = arca(az, az, 1.3, .8); A += [box('borde', 1.33, .83, .035, acero, .01, loc=(0, 0, .71)), tube('asa', [(-.3, 0, 1.13), (-.28, 0, 1.3), (.28, 0, 1.3), (.3, 0, 1.13)], .045, rojo, 10)] + [q for x in (-.4, .4) for q in (box('cierre', .15, .04, .26, acero, .015, loc=(x, -.42, .7)), box('ci2', .09, .03, .1, acero, .01, loc=(x, -.45, .62)))] + [box('raya', 1.315, .815, .07, crema, .004, loc=(0, 0, z)) for z in (.2, .34)] + [at(shape('pegat', [[(.2 * math.cos(t), .15 * math.sin(t)) for t in np.linspace(0, 2 * pi, 30)[:-1]]], .01, crema, .002), (0, -.405, .48), (pi / 2, 0, 0))]; D['caja_b'] = A
    # perfume / champú
    vid = g('vidrio', '#e58aa8', .05, coat=1); cri = g('cristal', '#f3e4ff', .04, coat=1); fac = lambda n, p, c, s=1: at(lathe(n, p, c, 8, angle=.2), (0, 0, 0), (0, 0, pi / 8), (1.06, s, 1)); D['frasco_a'] = [fac('f', [(0, 0), (.42, 0), (.5, .08), (.53, .5), (.47, .95), (.2, 1.1), (.16, 1.12)], vid, .7), lathe('cuello', smooth_prof([(.17, 1.08), (.22, 1.12), (.2, 1.18), (.22, 1.25), (.15, 1.29)], 3), oro, 40), at(lathe('tapon', [(0, 0), (.1, .02), (.3, .28), (.3, .38), (.16, .55), (0, .6)], cri, 8, angle=.2), (0, 0, 1.27), (0, 0, pi / 8), (1, .7, 1)), de_frente(shape('et', [redondo(.46, .34, .05)], .03, oro, .008), (0, -.395, .52)), de_frente(shape('et2', [redondo(.38, .26, .04)], .03, crema, .006), (0, -.405, .52)), de_frente(shape('flor', [[((.1 if i % 2 else .045) * math.cos(i * pi / 6), (.1 if i % 2 else .045) * math.sin(i * pi / 6)) for i in range(12)]], .02, vid, .004), (0, -.42, .52))]
    men = g('menta', '#58c2ae', .3, coat=.3); D['frasco_b'] = [at(lathe('b', smooth_prof([(0, 0), (.44, 0), (.49, .06), (.5, .55), (.47, 1.0), (.3, 1.2), (.19, 1.25)], 5), men, 48), (0, 0, 0), (0, 0, 0), (1, .62, 1)), lathe('rosca', [(.19, 1.2), (.21, 1.23), (.21, 1.3), (.19, 1.32)], crema, 32), lathe('tap', smooth_prof([(.25, 1.3), (.26, 1.34), (.23, 1.72), (.2, 1.77), (0, 1.79)], 4), crema, 40, flute=(20, .03)), at(shape('et', [redondo(.6, .62, .1)], .03, crema, .006), (0, -.298, .55), (pi / 2 - .02, 0, 0))] + [at(bola(r, c, n=12), (x, -.32, z), (0, 0, 0), (1, .25, 1)) for x, z, r, c in ((-.1, .6, .12, men), (.1, .7, .08, rojo), (.08, .46, .09, men), (-.1, .38, .05, rojo))]
    # jarrón / bolo: el mismo perfil
    por = g('porcelana', '#f6f6f2', .1, coat=1); azu = g('cobalto', '#1f45a8', .15, coat=.9); pf = [(0, 0), (.24, 0), (.27, .05), (.25, .12), (.42, .42), (.5, .78), (.44, 1.12), (.25, 1.5), (.19, 1.72)]; J = [lathe('j', smooth_prof(pf + [(.22, 1.95), (.33, 2.2), (.35, 2.24), (.3, 2.24), (.18, 1.95), (.15, 1.8)], 5), por, 64)]; sp = smooth_prof(pf, 8); rad = lambda z: float(np.interp(z, [q[1] for q in sp], [q[0] for q in sp]))
    for z, h in ((.1, .05), (.3, .02), (1.18, .05), (1.27, .02), (1.66, .06)): J.append(lathe('b', [(rad(z + h * t) + .006 * math.sin(pi * t), z + h * t) for t in np.linspace(0, 1, 5)], azu, 64))
    for k in range(5):
        a0 = k * 2 * pi / 5 - pi / 2
        for i in range(6): t = i * pi / 3; z = .76 + .14 * math.sin(t); a = a0 + .14 * math.cos(t) / .5; r = rad(z) - .004; J.append(at(bola(.07, azu, n=10), (r * math.cos(a), r * math.sin(a), z), (0, 0, a), (.25, 1, 1)))
        J.append(at(bola(.06, oro, n=10), (.492 * math.cos(a0), .492 * math.sin(a0), .76), (0, 0, a0), (.35, 1, 1)))
        for s in (-1, 1): J.append(tube('hoja', [(rad(z) * 1.0 * math.cos(a0 + .63 + s * w), rad(z) * 1.0 * math.sin(a0 + .63 + s * w), z) for w, z in ((0, .42), (.1, .62), (.13, .85), (.03, 1.08))], .022, azu, 6, kind='N', rs=[.4, 1.1, 1, .3]))
    J.append(lathe('borde', [(.345, 2.2), (.362, 2.235), (.33, 2.262), (.295, 2.235)], oro, 64)); D['bolo_a'] = J
    bp = smooth_prof(pf + [(.2, 1.86), (.27, 2.06), (.26, 2.22), (.16, 2.33), (0, 2.36)], 5); D['bolo_b'] = [lathe('b', bp, por, 64)] + [lathe('r', [(rad(z) + .0, z), (rad(z) + .012, z + .02), (rad(z + .1) + .012, z + .09), (rad(z + .1), z + .11)], rojo, 64) for z in (1.44, 1.62)] + [lathe('pie', [(0, -.005), (.25, -.005), (.262, .03)], negro, 48)]
    # huevo esmaltado / ovillo
    tu = g('turquesa', '#0c8f8b', .12, coat=1); eg = lambda z, k=0: (.55 + k) * math.sin(math.acos(max(-1, min(1, (z - 1.0) / (.72 if z > 1 else .62))))) ; E = [lathe('h', [(eg(z), z) for z in 1.0 - .62 * np.cos(np.linspace(0, pi / 2, 22))] + [(eg(z), z) for z in 1.0 + .72 * np.sin(np.linspace(.05, pi / 2, 24))], tu, 64)]
    for k in range(8):
        for s in (-1, 1): E.append(tube('red', [((eg(z) + .008) * math.cos(k * pi / 4 + s * (z - .4) * .9), (eg(z) + .008) * math.sin(k * pi / 4 + s * (z - .4) * .9), z) for z in np.linspace(.42, 1.69, 26)], .017, oro, 6))
    E += [lathe('cint', smooth_prof([(.54, .94), (.575, .95), (.585, 1.0), (.575, 1.05), (.54, 1.06)], 3), oro, 64)] + [bola(.04, perla, (.585 * math.cos(a), .585 * math.sin(a), 1.0), n=10) for a in np.linspace(0, 2 * pi, 25)[:-1]] + [at(lathe('g', [(0, .07), (.05, .06), (.08, .02), (.07, 0)], rubi, 8), (0, -.535, z), (pi / 2 - q, 0, 0)) for z, q in ((1.0, 0),)] + [lathe('rem', smooth_prof([(.12, 1.69), (.1, 1.75), (.05, 1.78), (.08, 1.86), (0, 1.94)], 3), oro, 24), lathe('pie', smooth_prof([(0, 0), (.36, 0), (.37, .05), (.2, .1), (.1, .18), (.14, .28), (.27, .42), (.24, .44), (0, .36)], 4), oro, 48, flute=(10, .05))]
    D['huevo_a'] = E; lana = g('lana', '#d9603a', .9); O = [bola(.6, lana, (0, 0, .7), n=24)]; rr = random.Random(3)
    for k in range(15):
        ax = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized(); q = ax.orthogonal().normalized(); w = ax.cross(q)
        for j in range(5): d = (j - 2) * .062; r = math.sqrt(.625 ** 2 - d * d); O.append(tube('hebra', [tuple(Vector((0, 0, .7)) + ax * d + (q * math.cos(t) + w * math.sin(t)) * r) for t in np.linspace(0, 2 * pi, 30)[:-1]], .034, lana, 5, True))
    O.append(tube('cabo', [(.3, -.5, .3), (.5, -.55, .06), (.3, -.62, .03), (.62, -.4, .03)], .034, lana, 6, kind='N')); D['huevo_b'] = O
    return {k: join(k, v) for k, v in D.items()}
# ------------------------------------------------ maletas: cuerpo (z del juego 0 a .8) y tapa (.8 a 1.25). Se abren por abajo
W_, H_, B_, T_ = 4.7, 3.05, .8, .45
def caso(k, m):
    """devuelve cuerpo y tapa, tumbados en la cinta: x ancho, y alto, z hacia fuera"""
    ray = lambda o, x=0, y=0, z=0, rz=0: at(o, (x, y, z), (0, 0, rz)); cue = {'cuero': ramp_mat('piel', 'noise', 5, [(.3, '#743a1b'), (.5, '#87471f'), (.7, '#985226')], .42, coat=.3, distort=.25, detail=12, bump=.1), 'roja': ramp_mat('piel', 'noise', 9, [(.3, '#a3201a'), (.7, '#c43125')], .3, coat=.5), 'menta': ramp_mat('piel', 'noise', 9, [(.3, '#3f9a8a'), (.7, '#5bb8a6')], .3, coat=.5), 'metal': mat('chapa', '#c5ccd2', .3, 1), 'baul': ramp_mat('piel', 'noise', 6, [(.3, '#14304d'), (.7, '#1f4568')], .5, coat=.2)}[k]
    osc = mat('ribete', {'cuero': '#3a1a0b', 'roja': '#f0dfb8', 'menta': '#f5ead0', 'metal': '#1b1d21', 'baul': '#7d4a24'}[k], .45, coat=.2); met = mat('metal', '#d9a548' if k in ('cuero', 'baul') else '#d8dde2', .22, 1); forro = ramp_mat('forro', 'noise', 3, [(.3, {'cuero': '#8f2f2a', 'roja': '#d9b98a', 'menta': '#e08a7a', 'metal': '#2f6f8a', 'baul': '#b98a3c'}[k]), (.7, {'cuero': '#a83c34', 'roja': '#e8cb9f', 'menta': '#eb9f90', 'metal': '#3c86a5', 'baul': '#cc9c4a'}[k])], .8); r = .34 if k != 'baul' else .08; c = lambda o, y=0: at(o, (0, H_ / 2 + y, 0))
    def caja(h, fuera): return [c(anillos('fuera', redondo, W_, H_, r, [(0, h), (0, .14), (.035, .05), (.1, .0)], cue, True)), c(anillos('dentro', redondo, W_, H_, r, [(.0, h), (.07, h), (.08, h - .02), (.09, .1), (.16, .07)], forro, True)), c(anillos('ribete', redondo, W_, H_, r, [(-.02, h - .09), (-.045, h - .05), (-.045, h - .03), (-.01, h + .004), (.07, h + .004)], osc if k != 'metal' else met, False))]
    def voltea(o): o.data.transform(Matrix.Rotation(pi, 4, 'Y')); return o
    def normales(l):
        for o in l: b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
        return l
    cu = normales(caja(B_, 0)); ta = normales(caja(T_, 1))
    # lo de fuera de la tapa (mira hacia fuera: z positiva tras voltearla)
    def esq(l, d=.05): rr = max(.02, r - d); return [(-rr * (1 - math.sin(t)), -rr * (1 - math.cos(t))) for t in np.linspace(0, pi / 2, 9)] + l   # contorno de cantonera: la punta sigue la curva de la maleta
    f = [];  F = lambda o, x, y, h=0, rz=0: f.append(at(o, (x, y, h), (0, 0, rz)))
    if k == 'cuero':
        for s in (-1, 1): F(box('correa', .3, H_ + .02, .05, osc, .015), s * 1.35, H_ / 2, .02); F(shape('hebilla', [rect(-.23, -.17, .23, .17), rect(-.15, -.09, .15, .09)[::-1]], .05, met, .015), s * 1.35, 2.25, .06); F(box('pua', .035, .3, .035, met, .01), s * 1.35, 2.25, .085); [F(lathe('ojal', [(.02, .004), (.035, .012), (.045, 0)], met, 14), s * 1.35, 1.2 + i * .22, .045) for i in range(4)]
        for sx in (-1, 1):
            for sy in (-1, 1): F(shape('cantonera', [esq([(0, -.72), (-.2, -.62), (-.3, -.38), (-.6, -.22), (-.72, 0)])], .05, osc, .015), sx * 0, 0, 0); q = f[-1]; q.data.transform(Matrix.Translation((sx * (W_ / 2 - .05), H_ / 2 + sy * (H_ / 2 - .05), .012)) @ Matrix.Diagonal((sx, sy, 1, 1))); [F(lathe('rem', smooth_prof([(0, .035), (.03, .03), (.045, 0)], 3), met, 12), sx * (W_ / 2 - a), H_ / 2 + sy * (H_ / 2 - b), .03) for a, b in ((.2, .6), (.6, .2), (.28, .28))]
        peg = [mat('p%d' % i, x, .6) for i, x in enumerate(('#e8b23c', '#1f7a78', '#f2e7cc', '#c8382a', '#2a5a9a'))]; circ = lambda a, n=40: [(a * math.cos(t), a * math.sin(t)) for t in np.linspace(0, 2 * pi, n)[:-1]]
        F(shape('s', [circ(.42)], .008, peg[1], .002), .1, 1.0, .006); F(shape('s', [circ(.35), circ(.32)[::-1]], .012, peg[2], .002), .1, 1.0, .008); F(rotulo('SUR', 'limelight', .24, .5, 0, .01, peg[2], .001), .1, 1.0, .012, .15)
        F(shape('s', [redondo(.95, .55, .06)], .008, peg[0], .002), -.45, 2.0, .006, .2); F(rotulo('NORTE', 'limelight', .22, .78, 0, .01, peg[3], .001), -.45, 2.0, .014, .2); F(shape('s', [[(0, .4), (.38, -.25), (-.38, -.25)]], .008, peg[3], .002), .68, 2.15, .007, -.15); F(shape('s', [[(0, .2), (.2, -.14), (-.2, -.14)]], .008, peg[2], .002), .68, 2.13, .013, -.15)
    if k in ('roja', 'menta'):
        for x in (-1.9, -1.75, 1.75, 1.9): F(box('filete', .05, H_ - .1, .03, osc, .01), x, H_ / 2, .01)
        F(anillos('medallon', redondo, 1.3, .62, .3, [(0, 0), (.0, .03), (.03, .05), (.07, .05), (.09, .03)], met), 0, 1.5, 0); F(rotulo('B R', 'limelight', .3, .8, 0, .03, osc, .004), 0, 1.5, .045)
        for sx in (-1, 1):
            for sy in (-1, 1): q = shape('cant', [esq([(-.56 * math.cos(t), -.56 * math.sin(t)) for t in np.linspace(pi / 2, 0, 12)], .06)], .05, met, .015); q.data.transform(Matrix.Translation((sx * (W_ / 2 - .06), H_ / 2 + sy * (H_ / 2 - .06), .01)) @ Matrix.Diagonal((sx, sy, 1, 1))); f.append(q)
    if k == 'metal':
        for i in range(15): x = (i - 7) * .285; F(anillos('nervio', redondo, .13, H_ - .5, .06, [(0, 0), (.01, .03), (.04, .05)], cue), x, H_ / 2, 0)
        for sx in (-1, 1):
            for sy in (-1, 1): q = shape('cant', [esq([(0, -.5), (-.18, -.5), (-.5, -.18), (-.5, 0)], .03)], .07, osc, .025); q.data.transform(Matrix.Translation((sx * (W_ / 2 - .03), H_ / 2 + sy * (H_ / 2 - .03), .02)) @ Matrix.Diagonal((sx, sy, 1, 1))); f.append(q)
        am = mat('p0', '#e8b23c', .5); F(shape('s', [redondo(1.1, .5, .05)], .02, am, .004), 1.1, .75, .055, -.08); F(rotulo('FRÁGIL', 'limelight', .24, .9, 0, .012, mat('p3', '#a8271b', .5), .001), 1.1, .75, .07, -.08)
    if k == 'baul':
        for y in (.55, 1.52, 2.5): F(box('liston', W_ - .02, .24, .09, osc, .03), 0, y, .03); [F(lathe('rem', smooth_prof([(0, .035), (.03, .03), (.045, 0)], 3), met, 12), -2.1 + i * .6, y, .075) for i in range(8)]
        for x in (-1.15, 1.15): F(box('fleje', .2, H_, .05, met, .01), x, H_ / 2, .05)
        for sx in (-1, 1):
            for sy in (-1, 1): q = shape('cant', [esq([(0, -.55), (-.2, -.5), (-.5, -.2), (-.55, 0)], 0)], .06, met, .02); q.data.transform(Matrix.Translation((sx * W_ / 2, H_ / 2 + sy * H_ / 2, .05)) @ Matrix.Diagonal((sx, sy, 1, 1))); f.append(q)
    # interior de la tapa: bolsillo fruncido y cinta
    bp = mat('bolsillo', {'cuero': '#70211d', 'roja': '#b98f5e', 'menta': '#b9604f', 'metal': '#20526a', 'baul': '#8a6226'}[k], .85); nu, nv = 90, 12; v = []; 
    for j in range(nv + 1):
        for i in range(nu + 1): x = (i / nu - .5) * 3.9; y = .3 + 1.5 * j / nv; v.append((x, y, .13 + .05 * math.sin(i * .9) * (j / nv) ** 1.5 + .12 * math.sin(pi * i / nu) * (.4 + .6 * j / nv)))
    bo = mesh('bols', v, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], bp, True, None); go = tube('goma', [(x, 1.8, .15 + .12 * math.sin(pi * (x / 3.9 + .5))) for x in np.linspace(-1.97, 1.97, 24)], .05, osc, 8)
    ta += [bo, go]; bpy.context.view_layer.update(); t_in = join('ti', ta); t_in.data.transform(Matrix.Translation((0, 0, B_ + T_)) @ Matrix.Diagonal((1, 1, -1, 1))); t_in.data.flip_normals(); bpy.context.view_layer.update(); t_out = join('to', f); t_out.data.transform(Matrix.Translation((0, 0, B_ + T_))); tapa = [t_in, t_out]
    # cierres arriba, asa y bisagras
    asa = [tube('asa', [(-.55, H_ + .0, .5), (-.5, H_ + .3, .5), (-.2, H_ + .4, .5), (.2, H_ + .4, .5), (.5, H_ + .3, .5), (.55, H_ + .0, .5)], .09, osc, 12, kind='N')] + [box('pletina', .3, .06, .3, met, .02, loc=(s * .55, H_ + .02, .5)) for s in (-1, 1)]
    for s in (-1, 1): asa.append(box('cierre', .42, .05, .2, met, .02, loc=(s * 1.35, H_ + .03, B_ - .14))); tapa += [box('cierre2', .3, .05, .26, met, .02, loc=(s * 1.35, H_ + .035, B_ + .13)), box('tab', .2, .08, .1, met, .02, loc=(s * 1.35, H_ + .07, B_ + .05))]; asa.append(at(cil(.05, .5, met, n=14, b=.01), (s * 1.35 - .25, -.0, B_), (0, pi / 2, 0)))
    gira = Matrix.Rotation(pi / 2, 4, 'X'); cu = join('cuerpo', cu + asa); ta = join('tapa', tapa); cu.data.transform(gira); ta.data.transform(gira); return cu, ta
def hornea(nombre, o, S=1024, dist=.5, exp=1., q=88):
    """color y oclusión a una textura; los materiales se quedan para saber qué es metal"""
    for x in o.data.materials: x.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0   # el metal no tiene color difuso: saldría negro
    unwrap(o, .004); c = bake(o, S, 'DIFFUSE', 4, 5); bpy.context.scene.world.light_settings.distance = dist; ao = bake(o, S, 'AO', 40, 5)[..., :1]; c[..., :3] = c[..., :3] * (.2 + .8 * np.clip(ao, 0, 1)) * exp; save(c, OUT + nombre + '.webp', 1, q, tone=False)
def agrupa(o, regla):
    """junta materiales: regla(nombre) dice cómo se llama el de verdad"""
    ms = [x.name for x in o.data.materials]; de = [regla(n) for n in ms]; un = list(dict.fromkeys(de)); mi = np.empty(len(o.data.polygons), np.int32); o.data.polygons.foreach_get('material_index', mi); mi = np.array([un.index(d) for d in de])[mi]; o.data.materials.clear()
    for u in un: o.data.materials.append(bpy.data.materials.get(u + '_') or mat(u + '_'))
    o.data.polygons.foreach_set('material_index', mi)
# ------------------------------------------------ la gente, de espaldas: cuerpo, cabeza (con sombrero) y brazo con su paleta
def rival(k, m):
    pelo = mat('pelo', {'pamela': '#a8502a', 'bombin': '#2a2220', 'gorra': '#b9b4ac'}[k], .6, sheen=.4, bump=('wave', 9, .25)); piel = mat('carne', {'pamela': '#e2a582', 'bombin': '#8a5a3c', 'gorra': '#d9a183'}[k], .55); tela = {'pamela': ramp_mat('tela', 'noise', 30, [(.3, '#8a2f58'), (.7, '#a84470')], .85, bump=.15), 'bombin': ramp_mat('tela', 'noise', 90, [(.35, '#2c3646'), (.5, '#48566a'), (.65, '#38435a')], .9, distort=.2, bump=.2), 'gorra': ramp_mat('tela', 'noise', 80, [(.35, '#5c4a22'), (.5, '#8a7034'), (.65, '#6e5828')], .9, distort=.2, bump=.2)}[k]; osc = mat('osc', {'pamela': '#3a1028', 'bombin': '#14181f', 'gorra': '#2f2510'}[k], .6, sheen=.3); blanco = mat('blanco', '#f2ead8', .7)
    # espalda y hombros: secciones elípticas
    an = {'pamela': .86, 'bombin': 1.05, 'gorra': 1.0}[k]; sec = [(-2.6, .78 * an, .5), (-1.6, .8 * an, .5), (-.8, .9 * an, .5), (-.25, .97 * an, .46), (.05, .9 * an, .4), (.25, .62 * an, .33), (.36, .36, .27), (.42, .24, .23)]; ss = smooth_prof([(a, z) for z, a, b in sec], 5); sb = smooth_prof([(b, z) for z, a, b in sec], 5); n = 56; v = []
    for (a, z), (b, _) in zip(ss, sb): v += [(a * math.copysign(abs(math.cos(t)) ** .82, math.cos(t)), b * math.copysign(abs(math.sin(t)) ** .9, math.sin(t)) - .05 * math.exp(-((z + .5) / .6) ** 2) * (math.sin(t) < 0), z) for t in np.linspace(0, 2 * pi, n + 1)[:-1]]
    N = len(ss); cu = [mesh('torso', v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(N - 1) for i in range(n)], tela, True, None), tube('manga', [(-.56 * an, .0, .12), (-.94 * an, .02, -.2), (-1.03 * an, .03, -.55), (-1.07 * an, .12, -1.1), (-.95 * an, .4, -1.7)], .25, tela, 16, kind='N', rs=[.7, .95, 1, .92, .8]), tube('hombrera', [(-.5 * an, -.3, .26), (-.72 * an, -.34, .1), (-.84 * an, -.33, -.25), (-.86 * an, -.3, -.7)], .014, osc, 6, kind='N'), tube('hombrera', [(.5 * an, -.3, .26), (.72 * an, -.34, .1), (.84 * an, -.33, -.25), (.86 * an, -.3, -.7)], .014, osc, 6, kind='N')]
    if k == 'pamela': cu += [lathe('cuello', smooth_prof([(.25, .34), (.3, .42), (.27, .5), (.2, .52)], 3), osc, 40)] + [bola(.055, mat('perla', '#fff4e2', .2, coat=.8), (.3 * math.cos(a), .3 * math.sin(a) * .95, .46), n=10) for a in np.linspace(0, 2 * pi, 19)[:-1]]
    else: cu += [lathe('solapa', smooth_prof([(.42, .2), (.36, .36), (.3, .5), (.26, .5), (.28, .36)], 4), tela, 48), lathe('camisa', smooth_prof([(.25, .4), (.26, .52), (.23, .58), (.2, .55)], 3), blanco, 40)]
    ca = [lathe('cuello', [(.19, .3), (.18, .75)], piel, 32), at(bola(.42, piel, n=24), (0, 0, 1.02), (0, 0, 0), (.9, 1.02, 1.12))] + [at(bola(.1, piel, n=14), (s * .39, -.0, .98), (0, 0, 0), (.5, .9, 1.25)) for s in (-1, 1)]
    if k == 'pamela': ca += [at(bola(.44, pelo, n=24), (0, -.06, 1.08), (0, 0, 0), (.95, 1, 1.05)), at(bola(.27, pelo, n=20), (0, -.42, .84), (0, 0, 0), (1.1, .85, .9)), tube('rizo', [(.24 * math.cos(t) * (1 - t / 16), -.5 - .17 + t * .004, .84 + .2 * math.sin(t) * (1 - t / 16)) for t in np.linspace(0, 12, 60)], .045, pelo, 8)]; h = []; W = mat('paja', '#f0d9a4', .7, bump=('wave', 22, .35)); nn = 72; pr = smooth_prof([(0, .46), (.3, .45), (.42, .36), (.45, .12), (.47, .02), (.66, -.02), (.86, -.03), (.98, -.01), (.99, -.03), (.86, -.06), (.47, -.02)], 4); al = lathe('ala', pr, W, nn); al.data.update(); [setattr(q, 'co', Vector((q.co.x, q.co.y, q.co.z + .16 * (max(0, q.co.xy.length - .5)) * math.sin(2 * math.atan2(q.co.y, q.co.x) + .6) + .07 * max(0, q.co.xy.length - .5) * math.sin(5 * math.atan2(q.co.y, q.co.x))))) for q in al.data.vertices]; h = [al, lathe('cinta', smooth_prof([(.455, .03), (.475, .05), (.465, .2), (.45, .21)], 3), osc, 64)] + [at(shape('lazo', [[(0, .04), (.3, .16), (.34, 0), (.3, -.16), (0, -.04)]], .07, osc, .025), (s * .02, -.5, .12), (pi / 2, 0, pi * (s < 0))) for s in (-1, 1)] + [tube('pluma', [(-.25, -.42, .15), (-.45, -.45, .5), (-.72, -.35, .8), (-1.0, -.2, .78)], .05, mat('pluma', '#2aa39a', .8, sheen=.6), 8, kind='N', rs=[.4, 2.2, 2.0, .2])]; z = 1.28
    if k == 'bombin': ca += [at(bola(.43, pelo, n=24), (0, -.045, 1.02), (0, 0, 0), (.93, 1, 1.0))]; f = mat('fieltro', '#1c1a1d', .75, sheen=.6); h = [lathe('bombin', smooth_prof([(0, .58), (.24, .55), (.41, .4), (.455, .18), (.46, .05), (.5, .01), (.66, .03), (.73, .1), (.76, .09), (.68, -.01), (.5, -.04), (.44, -.02)], 5), f, 64), lathe('cinta', smooth_prof([(.46, .04), (.478, .06), (.472, .2), (.455, .215)], 3), mat('cinta', '#7a1f1f', .35, sheen=.5), 64), box('lazo', .2, .05, .17, mat('cinta2', '#8f2a28', .35), .02, loc=(.1, -.49, .125))]; z = 1.24
    if k == 'gorra': ca += [at(bola(.43, pelo, n=24), (0, -.04, .98), (0, 0, 0), (.94, 1, 1.0))]; gv = bola(.5, tela, n=24); h = [at(gv, (0, .04, .14), (.16, 0, 0), (1.08, 1.14, .5)), at(bola(.06, tela, n=12), (0, .0, .4), (0, 0, 0), (1, 1, .5)), lathe('banda', smooth_prof([(.43, -.08), (.455, -.05), (.455, .06), (.43, .08)], 3), osc, 48)] + [tube('gajo', [(.54 * math.cos(a) * math.cos(b) * 1.0, .04 + .57 * math.sin(a) * math.cos(b), .145 + .25 * math.sin(b)) for b in np.linspace(.1, 1.5, 12)], .012, osc, 5) for a in np.linspace(0, 2 * pi, 9)[:-1]]; z = 1.3
    for q in h: bpy.context.view_layer.update(); q.matrix_world = Matrix.Translation((0, -.02, z)) @ Matrix.Rotation(.1, 4, 'X') @ q.matrix_world
    ca += h
    # brazo derecho levantado, con el origen en el hombro; la paleta mira a la tribuna y a nosotros nos enseña el número por detrás también
    num = {'pamela': '7', 'bombin': '23', 'gorra': '41'}[k]; gu = piel if k != 'pamela' else osc; br = [tube('brazo', [(0, 0, -.1), (.12, .1, .38), (.1, .16, .78)], .2, tela, 14, kind='N', rs=[1.15, .95, .78]), lathe('puno', smooth_prof([(.15, .7), (.17, .74), (.16, .84), (.12, .85)], 3), blanco if k != 'pamela' else osc, 28), at(bola(.15, gu, n=16), (.1, .16, .98), (0, 0, 0), (.95, .8, 1.1))]; br[1].location = (.1, .16, 0)
    br += [tube('dedo', [(-.02 + .0, .03 + .0, .92 + i * .065), (.1, -.0, .93 + i * .065), (.22, .06, .92 + i * .065)], .04, gu, 8, kind='N') for i in range(4)]; mad = mat('madera', '#c98f4e', .45, coat=.3); br += [tube('mango', [(.1, .1, .78), (.1, .1, 1.5)], .05, mad, 12)]
    pal = anillos('pala', redondo, .98, .98, .44, [(.4, -.045), (.03, -.045), (0, -.02), (0, .02), (.03, .045), (.05, .045)], blanco); bo = anillos('borde', redondo, .98, .98, .44, [(.0, .035), (.0, .05), (.015, .058), (.06, .058), (.075, .045)], osc, False); nu = rotulo(num, 'rozha', .56, .7, .048, .02, mat('num', '#b3241a', .5), .004)
    for q in (pal, bo, nu): br.append(de_frente(q, (.1, .1, 1.86)))
    return join('cuerpo', cu), join('cabeza', ca), join('brazo', br)
REGLA_R = lambda n: 'tela'
if __name__ == '__main__':
    q = sys.argv[1]; N = int(os.environ.get('N', 24)); S = reset(N); G = globals()
    if q in ('prueba', 'fondo', 'frente', 'entorno'):
        m = Mat(); sala(m); montones(m); cinta(m); panel(m); lamparas(m); D = labio(m) + escaner(m) + banco(m); luces(m); print('escena lista', flush=True)
        if q == 'entorno': [setattr(o, 'hide_render', True) for o in D]; camera(P(0, 3.6, 5), P(0, 3.6, 0), pano=True); a = grab(1024, 512, 64); save(a, OUT + 'maletas_env.jpg', 1.2, 84)
        else:
            camera(P(*CAM), P(*TGT), FOV); bpy.context.scene.camera.data.shift_y = SUBE; k = float(os.environ.get('ESC', 1)); w, h = (760, 500) if q == 'prueba' else (round(3000 * k), round(1974 * k)); D = set(o.name for o in D)
            if q != 'frente': 
                if q == 'fondo':
                    for o in bpy.data.objects:
                        if o.name in D: o.visible_camera = False
                a = grab(w, h, alpha=q == 'fondo')
            else:
                for o in bpy.data.objects:
                    if o.type == 'MESH' and o.name not in D: o.visible_camera = False
                a = grab(w, h, alpha=True)
            np.save(TALLER + 'maletas_%s.npy' % q, a); save(a, TALLER + 'maletas_%s.jpg' % q, 1.15)
            if q != 'prueba': c = a.copy(); al = np.maximum(c[..., 3:], 1e-4); c[..., :3] = c[..., :3] / al * (al > .003); save(c, OUT + 'maletas_%s.webp' % q, 1.15, 86, alpha=True)
    elif q == 'noche': m = Mat(); noche(m); camera(P(*CAM), P(*TGT), FOV); bpy.context.scene.camera.data.shift_y = SUBE; a = grab(*((1800, 1184) if N > 30 else (900, 592))); np.save(TALLER + 'noche.npy', a); save(a, OUT + 'maletas_noche.jpg', 1.25, 84)
    elif q == 'avion': m = Mat(); pieza(OUT + 'maletas_avion.pza', avion(m, luz=False), dist=.6)
    elif q == 'objetos':
        for k, o in objetos(None).items():
            for o2 in bpy.data.objects: o2.hide_render = o2 != o
            pieza(OUT + 'maletas_%s.pza' % k, o, dist=.35, dec=min(1, 6500 / max(1, sum(len(p.vertices) - 2 for p in o.data.polygons))))
    elif q == 'casos':
        for k in sys.argv[2:] or ('cuero', 'roja', 'menta', 'metal', 'baul'):
            reset(8); cu, ta = caso(k, None)
            for n, o in (('cuerpo', cu), ('tapa', ta)):
                for o2 in bpy.data.objects: o2.hide_render = o2 != o
                hornea(f'maletas_{k}_{n}', o, 1024); agrupa(o, lambda x: 'metal' if x.startswith(('metal', 'chapa')) else 'tela' if x.startswith(('forro', 'bols')) else 'piel'); [setattr(x, 'name', x.name.strip('_')) for x in o.data.materials]; pieza(OUT + f'maletas_{k}_{n}.pza', o, ao=False, uv='UVMap', dec=min(1, 11000 / sum(len(p.vertices) - 2 for p in o.data.polygons)))
                for x in list(o.data.materials): x.name = 'usado'
    elif q == 'rivales':
        for k in ('pamela', 'bombin', 'gorra'):
            reset(8); l = rival(k, None)
            for n, o in zip(('cuerpo', 'cabeza', 'brazo'), l):
                for o2 in bpy.data.objects: o2.hide_render = o2 != o
                hornea(f'maletas_{k}_{n}', o, 512, .5); agrupa(o, REGLA_R); [setattr(x, 'name', x.name.strip('_')) for x in o.data.materials]; pieza(OUT + f'maletas_{k}_{n}.pza', o, ao=False, uv='UVMap', dec=min(1, 7000 / sum(len(p.vertices) - 2 for p in o.data.polygons)))
                for x in list(o.data.materials): x.name = 'usado'
    elif q == 'ver':
        w = sys.argv[2]; world('#8a93a0', .7); area((-5, -9, 9), (0, 0, 1.5), 4, 1300, '#fff0d8'); area((7, -6, 4), (0, 0, 1.5), 3, 500, '#9fc4ff')
        if w == 'objetos':
            for i, (k, o) in enumerate(objetos(None).items()): o.location = ((i // 2 - 2.5) * 1.7, 0, 2.9 * (i % 2 == 0))
            camera((0, -22, 4), (0, 0, 2.7), 17); shot(TALLER + 'v_objetos.jpg', 1500, 860, 32)
        if w == 'casos':
            for i, k in enumerate(('cuero', 'roja', 'metal', 'baul')):
                cu, ta = caso(k, None); g = Matrix.Translation(((i % 2 - .5) * 5.6, 0, 4.6 * (i < 2))); cu.matrix_world = g; ta.matrix_world = g @ (Matrix.Translation((0, -B_, 0)) @ Matrix.Rotation(math.radians(100), 4, 'X') @ Matrix.Translation((0, B_, 0)) if i == 3 else Matrix.Identity(4))
            camera((0, -28, 7), (0, 0, 3.6), 21); shot(TALLER + 'v_casos.jpg', 1400, 1100, 32)
        if w == 'rivales':
            for i, k in enumerate(('pamela', 'bombin', 'gorra')): c, h, b = rival(k, None); g = (i - 1) * 2.9; c.location = h.location = (g, 0, 0); b.location = (g + .78, 0, 0)
            camera((0, -18, 2.4), (0, 0, .6), 17); shot(TALLER + 'v_rivales.jpg', 1400, 900, 32)
