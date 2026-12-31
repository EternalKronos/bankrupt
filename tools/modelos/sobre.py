"""El sobre diario: la estafeta del banco, donde cae cada dia, y los sellos de lacre.  python3 sobre.py prueba|fondo|sellos|mira
El fondo sale en dos fotos, como en racha.py: una con la luz de la sala y otra solo con la que da el sobre, en blanco. Los dibujos de los sobres son cosa de sobre_arte.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'juego', 'img', ''); R = random.Random(21)
CAM, TGT, FOV, SUBE = (0, 3.9, 18), (0, 3.9, 0), 44, .02   # la misma camara que sobre.js. El mostrador esta a y = 0 y el sobre flota con el centro en y = 3.5
def esfera(r, m, loc, sc=(1, 1, 1), n=20): o = lathe('e', [(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, pi, n // 2 + 1)], m, n); return at(o, loc, (0, 0, 0), sc)
def frente(o, x, y, z, rot=0): o.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Y') @ Matrix.Rotation(pi / 2, 4, 'X') @ o.matrix_world; return o   # de tumbado a mirar a camara
def rect(w, h, x=0, y=0, r=0, n=5):
    if not r: return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
    return [(x + sx * (w / 2 - r) + r * math.cos(a), y + sy * (h / 2 - r) + r * math.sin(a)) for sx, sy, a0 in ((1, -1, -pi / 2), (1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi)) for a in np.linspace(a0, a0 + pi / 2, n)]
def cara(g, abierto=0):
    """puerta de un apartado de correos, de frente y centrada en el origen"""
    o = [shape('marco', [rect(1.62, 1.18, r=.05), rect(1.44, 1.0, r=.06)], .16, g['laton'], .03), shape('puerta', [rect(1.42, .98, r=.06)] + ([rect(.62, .34, 0, .14, .05)] if abierto else []), .1, g['viejo'], .03), shape('filo', [rect(1.26, .82, r=.05), rect(1.2, .76, r=.04)], .05, g['laton'], .012)]
    at(o[2], (0, 0, .06))
    if abierto: o += [at(box('cristal', .62, .34, .02, g['cristal'], 0), (0, .14, .0)), shape('ventana', [rect(.7, .42, 0, .14, .06), rect(.6, .32, 0, .14, .04)], .06, g['laton'], .015)]; at(o[-1], (0, 0, .06)); o += [at(box('carta', .5 + R.random() * .06, .02, .3, g['papel'], .003), (R.uniform(-.03, .03), .02 + i * .045, -.18), (R.uniform(-.1, .1), 0, R.uniform(-.06, .06))) for i in range(4)]
    o += [at(lathe('cerr', [(0, .05), (.075, .05), (.1, .03), (.105, 0)], g['laton'], 24), (.42, -.24, .05)), at(shape('ojo', [[(.02 * math.cos(a), .016 + .02 * math.sin(a)) for a in np.linspace(-.9, pi + .9, 12)] + [(-.018, -.05), (.018, -.05)]], .02, g['negro'], .002), (.42, -.24, .1)), at(shape('chapa', [rect(.5, .2, r=.04)], .03, g['laton'], .01), (-.12, -.26, .065))]
    for s in (-1, 1): o.append(at(lathe('bis', [(0, -.1), (.035, -.1), (.045, -.08), (.045, .08), (.035, .1), (0, .1)], g['laton'], 14), (-.71, s * .3, .08), (pi / 2, 0, 0)))
    return join('caja', o)
def mats():
    g = {'laton': mat('laton', '#c8923f', .26, 1, bump=('noise', 30, .03)), 'viejo': mat('viejo', '#8d6430', .4, 1, bump=('noise', 14, .06)), 'oro': mat('oro', '#e5ad4c', .18, 1), 'negro': mat('negro', '#0d0b0a', .5), 'cristal': mat('cristal', '#2b2620', .06, 0, coat=1), 'papel': mat('papel', '#e4d6b8', .8), 'papel2': mat('papel2', '#c9a878', .85), 'cera': mat('cera', '#efe3c8', .45, sheen=.2), 'lacre': mat('lacre', '#9c1420', .28, coat=.5), 'cuerda': mat('cuerda', '#8a6a42', .9), 'fieltro': mat('fieltro', '#16100d', .95, sheen=.3), 'acero': mat('acero', '#b9bec4', .2, 1), 'tinta': mat('tinta', '#10161f', .05, coat=1), 'goma': mat('goma', '#4a1418', .8)}
    g['nogal'] = ramp_mat('nogal', 'wave', 1.1, [(.1, '#2a170d'), (.5, '#4a2a17'), (.8, '#351d10')], .32, distort=5, detail=6, stretch=(1, 1, .18), coat=.45, bump=.03); g['nogal2'] = ramp_mat('nogal2', 'noise', 2.4, [(.3, '#24130b'), (.55, '#3c2113'), (.75, '#2a170e')], .34, distort=1.2, detail=8, stretch=(5, 5, .6), coat=.4, bump=.03)
    g['verde'] = ramp_mat('verde', 'noise', .55, [(0, '#0c1f19'), (.45, '#12302a'), (.5, '#5f8a78'), (.53, '#143329'), (.75, '#0b1c17')], .14, distort=2.4, detail=10, coat=.6); g['crema'] = ramp_mat('crema', 'noise', .6, [(0, '#b7a98e'), (.46, '#cdbfa4'), (.5, '#8b7a5e'), (.54, '#cfc1a7'), (.8, '#b3a488')], .24, distort=2.6, detail=10, coat=.4); g['pantalla'] = mat('pantalla', '#0f6b4a', .12, 0, emit=.55, coat=1); g['luz'] = mat('luz', '#ffc478', .5, emit=9); g['llama'] = mat('llama', '#ffb14d', .5, emit=26); g['esmalte'] = mat('esmalte', '#f1e8d4', .15, coat=1); g['mate'] = mat('mate', '#1c120c', .7)
    return g
VELA = (2.42, 1.15)
def estafeta(g):
    # muro de apartados
    prot = [cara(g, 0), cara(g, 1), cara(g, 1)]; n = 100
    for j in range(10):
        for i in range(14):
            x, y = (i - 6.5) * 1.66, .62 + j * 1.22; rr = math.hypot(x, max(0, y - 4.6)); n += 1
            if (abs(x) < 3.75 and y < 5) or (y >= 4.4 and rr < 3.75) or (abs(x) < 2.75 and y > 7): continue
            o = dup(prot[R.choice((0, 1, 2))], P(x, y, -3.1), (pi / 2, 0, 0)); t = text('n', str(n), .16, .012, g['negro'], 0, font(), res=2); frente(t, x - .12, y - .32, -3.0)
    for q in prot: bpy.data.objects.remove(q)
    # hueco de nogal con un sol de estrias alrededor del sobre
    v, f, m2 = [], [], []; K = 56; cy = 3.5
    for i in range(K):
        a0, a1 = [(i + q) / K * 2 * pi for q in (0, 1)]; am = (a0 + a1) / 2; b = len(v)
        for r in (.4, 9): v += [P(r * math.cos(a0), cy + r * math.sin(a0), -4.75), P(r * math.cos(am), cy + r * math.sin(am), -4.75 + (.02 if r < 1 else .34)), P(r * math.cos(a1), cy + r * math.sin(a1), -4.75)]
        f += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4)]
    mesh('sol', v, f, g['nogal2'], False)
    for i in range(K): a = i / K * 2 * pi; tube('hilo', [P(.5 * math.cos(a), cy + .5 * math.sin(a), -4.72), P(7 * math.cos(a), cy + 7 * math.sin(a), -4.72)], .018, g['laton'], 5)
    frente(lathe('boton', smooth_prof([(0, .3), (.12, .28), (.2, .2), (.34, .16), (.46, .12), (.5, .04), (.62, .0)], 4), g['laton'], 64), 0, cy, -4.72)
    for i in range(9):   # paneles de nogal a los lados de la rampa
        for s in (-1, 1): tube('caña', [P(s * (2.32 + i * .16), 7.6, -3.05), P(s * (2.32 + i * .16), 15, -3.05)], .08, g['nogal'], 10)
    arco = lambda r, k=40: [(r * math.cos(a), 4.6 + r * math.sin(a)) for a in np.linspace(0, pi, k)]
    hueco = arco(2.75) + [(-2.75, -.2), (2.75, -.2)]; frente(shape('frontal', [[(-13, -.4), (13, -.4), (13, 15), (-13, 15)], hueco], .3, g['nogal2'], .02), 0, 0, -3.36); frente(shape('jamba', [arco(2.86) + [(-2.86, -.2), (2.86, -.2)], hueco], 1.4, g['nogal'], .01), 0, 0, -4.0)
    # arco de molduras y pilastras
    for r, w, z, m in ((3.0, .13, -3.05, 'laton'), (3.28, .2, -2.98, 'nogal'), (3.55, .1, -3.0, 'laton'), (2.82, .055, -3.1, 'oro')): tube('arq', [P(x, y, z) for x, y in arco(r, 60)], w, g[m], 14); [tube('jam', [P(s * r, 4.6, z), P(s * r, .0, z)], w, g[m], 14) for s in (-1, 1)]
    for i in range(33):
        a = pi * i / 32; x, y = 3.28 * math.cos(a), 4.6 + 3.28 * math.sin(a); o = lathe('perla', [(0, .075), (.05, .06), (.075, 0)], g['oro'], 14); frente(o, x, y, -2.8)
    for s in (-1, 1):
        for k in range(12): frente(lathe('perla', [(0, .075), (.05, .06), (.075, 0)], g['oro'], 14), s * 3.28, .5 + k * .34, -2.8)
        frente(shape('capitel', [rect(1.05, .34, r=.04)], .5, g['laton'], .05), s * 3.28, 4.55, -2.95); frente(shape('basa', [rect(1.05, .5, r=.04)], .5, g['laton'], .05), s * 3.28, .24, -2.95)
    # rampa de correo: caja de laton con cristal esmerilado que baja del techo y termina en una boca ancha
    y0 = 7.45
    for s in (-1, 1): box('lado', .16, 1.5, 8, g['laton'], .04, loc=P(s * 2.02, y0 + 4.2, 0)); tube('canto', [P(s * 2.02, y0 + .1, .82), P(s * 2.02, y0 + 8, .82)], .07, g['oro'], 12)
    box('tras', 4.0, .1, 8, g['viejo'], .02, loc=P(0, y0 + 4.2, -.7)); box('cristal', 3.9, .06, 8, mat('esmeril', '#2e2417', .55, 0, emit=.1), .01, loc=P(0, y0 + 4.5, .72))
    for k in range(5): box('trav', 4.1, .16, .13, g['laton'], .03, loc=P(0, y0 + .95 + k * 1.3, .78)); [frente(lathe('t', [(0, .05), (.05, .04), (.07, 0)], g['oro'], 14), x, y0 + .95 + k * 1.3, .87) for x in (-1.8, -.9, 0, .9, 1.8)]
    prof = [(-.1, .72), (0, .8), (.25, .86), (.42, .98), (.5, 1.12), (.46, 1.22), (.36, 1.2)]   # labio de la boca: cuanto baja y cuanto sale
    for s in (-1, 1):
        v = [P(x, y0 + .45 - d, s * z) for d, z in prof for x in (-2.12, 2.12)]; mesh('labio', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], g['laton'], True, .8)
        tube('borde', [P(-2.14, y0 + .06, s * 1.2), P(2.14, y0 + .06, s * 1.2)], .075, g['oro'], 12); v = [P(s * (2.1 + (z - .72) * .35), y0 + .45 - d, q * z) for d, z in prof for q in (-1, 1)]; mesh('labio2', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], g['laton'], True, .8)
    box('dentro', 3.9, 1.3, .05, g['negro'], 0, loc=P(0, y0 + .5, 0)); frente(shape('placa', [[(1.0 * math.cos(a), .3 * math.sin(a)) for a in np.linspace(0, 2 * pi, 60)[:-1]]], .08, g['esmalte'], .03), 0, y0 + .56, 1.0); frente(shape('placab', [[(1.07 * math.cos(a), .36 * math.sin(a)) for a in np.linspace(0, 2 * pi, 60)[:-1]]], .06, g['laton'], .02), 0, y0 + .56, .97); frente(text('c', 'CORREO', .3, .02, g['tinta'], 0, font(), res=3), 0, y0 + .555, 1.05)
    # mostrador
    box('mostrador', 26, 7.0, .3, g['verde'], .05, 4, loc=P(0, -.15, -.4)); tube('filo', [P(-13, -.15, 3.12), P(13, -.15, 3.12)], .12, g['laton'], 14); box('friso', 26, .2, .5, g['nogal'], .04, loc=P(0, -.62, 2.9)); tube('filo2', [P(-13, -.95, 3.02), P(13, -.95, 3.02)], .05, g['oro'], 10); box('faldon', 26, .2, 5, g['nogal'], .02, loc=P(0, -3.4, 2.72))
    for i in range(27): x = (i - 13) * .92; tube('estria', [P(x, -1.25, 2.86), P(x, -5, 2.86)], .17, g['nogal'], 14); tube('estriab', [P(x + .46, -1.2, 2.86), P(x + .46, -5, 2.86)], .035, g['laton'], 8)
    # plato giratorio con fieltro
    lathe('plato', smooth_prof([(0, .0), (1.5, 0), (1.6, .04), (1.62, .12), (1.78, .16), (1.86, .24), (1.84, .32), (1.74, .35), (1.66, .32), (1.62, .28), (0, .28)], 4), g['laton'], 96); lathe('fieltro', [(0, .3), (1.55, .3), (1.6, .28)], g['fieltro'], 80); lathe('anillo', [(1.28, .3), (1.29, .315), (1.33, .315), (1.34, .3)], g['oro'], 80)
    for i in range(48): a = i / 48 * 2 * pi; at(lathe('m', [(0, .03), (.02, .025), (.03, 0)], g['oro'], 8), (1.8 * math.cos(a), 1.8 * math.sin(a), .33))
    # palmatoria con vela
    x, z = VELA; at(lathe('palm', smooth_prof([(0, .02), (.5, .02), (.58, .05), (.64, .16), (.6, .18), (.54, .1), (.2, .09), (.14, .16), (.12, .34), (.2, .42), (.2, .5), (.15, .52), (0, .52)], 4), g['laton'], 56), P(x, 0, z)); o = lathe('asa', [(.17 + .035 * math.cos(t), .035 * math.sin(t)) for t in np.linspace(0, 2 * pi, 11)], g['laton'], 30); at(o, P(x + .74, .22, z), (pi / 2, 0, .3))
    c = lathe('vela', smooth_prof([(0, .45), (.135, .45), (.135, 1.9), (.12, 1.98), (.07, 1.94), (0, 1.93)], 3), g['cera'], 32)
    for q in c.data.vertices: a = math.atan2(q.co.y, q.co.x); k = max(0, min(1, (q.co.z - .5) / 1.4)); w = 1 + .16 * k * max(0, math.sin(a * 2 + 1)) ** 3 + .05 * math.sin(a * 5 + q.co.z * 2) * k; q.co.x *= w; q.co.y *= w; q.co.z -= .1 * max(0, math.sin(a * 2 + 1)) ** 2 * (1 if q.co.z > 1.85 else 0)
    at(c, P(x, 0, z)); [tube('gota', [P(x + .14 * math.cos(a), 1.85, z + .14 * math.sin(a)), P(x + .155 * math.cos(a), 1.85 - l, z + .155 * math.sin(a))], .028, g['cera'], 8, rs=[.8, 1.4]) for a, l in ((.6, .5), (1.7, .85), (2.6, .35), (4.2, .6))]; tube('mecha', [P(x, 1.92, z), P(x + .02, 2.08, z)], .014, g['negro'], 6)
    # sellos de caucho, barra de lacre y tintero
    def sello(x, z, rot, h, col, w=.42): o = join('sello', [box('goma', w, .3, .1, g['goma'], .01, loc=(0, 0, .05)), box('base', w + .06, .36, .16, g['nogal'], .03, loc=(0, 0, .17)), lathe('m', smooth_prof([(0, .24), (.11, .25), (.13, .32), (.06, .42), (.055, .5), (.1, .62), (.17, .8), (.18, .96), (.12, 1.1), (0, 1.13)], 5), col, 28), lathe('v', [(.075, .4), (.09, .41), (.09, .45), (.075, .46)], g['oro'], 24)]); at(o, P(x, 0, z), (0, 0, rot), h)
    rojo = mat('mango', '#5d1716', .2, coat=1); sello(-2.5, .75, .4, 1.15, rojo); sello(-3.05, -.1, -.3, 1.35, g['nogal'], .55)
    o = join('barra', [box('b', 1.25, .15, .15, g['lacre'], .025, loc=(0, 0, .075)), at(lathe('q', smooth_prof([(0, .1), (.07, .09), (.095, .03), (.08, -.06), (0, -.06)], 3), g['lacre'], 16), (.66, 0, .07), (0, pi / 2, 0)), box('et', .3, .157, .157, g['oro'], .004, loc=(-.2, 0, .076))]); at(o, P(-2.15, 0, 1.75), (0, 0, .38))
    at(lathe('tint', smooth_prof([(0, .0), (.32, 0), (.36, .06), (.36, .4), (.3, .5), (.15, .54), (.15, .62), (.19, .65), (.19, .7), (0, .7)], 3), g['tinta'], 40), P(-3.75, 0, 1.2)); at(lathe('tapa', smooth_prof([(.2, .68), (.21, .75), (.12, .84), (.04, .86), (.05, .93), (0, .97)], 3), g['laton'], 28), P(-3.75, 0, 1.2))
    # cartas atadas, de pie en un separador
    for i in range(9): box('carta', .06, 1.5, 1.05 + R.random() * .25, g[R.choice(('papel', 'papel', 'papel2'))], .008, loc=P(-4.9 + i * .13, .66, -1.5), rot=(0, R.uniform(-.05, .09), R.uniform(-.03, .03)))
    for x in (-5.05, -3.75): tube('sep', [P(x, 0, -.8), P(x, .9, -.8), P(x, 1.05, -.95), P(x, 1.05, -2.05), P(x, .9, -2.2), P(x, 0, -2.2)], .045, g['laton'], 10, kind='POLY')
    # balanza de cartas
    x, z = 3.95, -.9; at(lathe('b1', smooth_prof([(0, 0), (.75, 0), (.8, .06), (.72, .14), (.2, .22), (.1, .34), (.08, 1.5), (0, 1.52)], 4), g['laton'], 48), P(x, 0, z)); frente(shape('arco', [[(1.0 * math.cos(a), 1.0 * math.sin(a)) for a in np.linspace(.25, 1.45, 24)] + [(.72 * math.cos(a), .72 * math.sin(a)) for a in np.linspace(1.45, .25, 24)]], .04, g['esmalte'], .01), x - .1, .95, z + .1); [frente(box('ra', .16 if i % 4 == 0 else .09, .012, .012, g['negro'], 0), x - .1 + .92 * math.cos(a), .95 + .92 * math.sin(a), z + .14, -a) for i, a in enumerate(np.linspace(.35, 1.35, 17))]; tube('aguja', [P(x - .1, .95, z + .16), P(x - .1 + .9 * math.cos(1.0), .95 + .9 * math.sin(1.0), z + .16)], .018, g['negro'], 6); at(lathe('plat', smooth_prof([(0, 1.62), (.7, 1.62), (.78, 1.66), (.76, 1.7), (.68, 1.66), (0, 1.66)], 3), g['oro'], 48), P(x, 0, z)); box('c1', 1.0, .7, .05, g['papel'], .008, loc=P(x, 1.7, z), rot=(0, 0, .3)); box('c2', .9, .62, .05, g['papel2'], .008, loc=P(x + .05, 1.75, z), rot=(0, 0, -.2))
    # lampara de banquero y paquetes
    x, z = -6.5, .0; at(lathe('l1', smooth_prof([(0, 0), (.95, 0), (1.0, .08), (.9, .18), (.3, .26), (.12, .4), (.1, 1.2), (.17, 1.32), (.1, 1.45), (.09, 3.3), (0, 3.32)], 4), g['laton'], 56), P(x, 0, z)); ps = [(.62 * math.cos(a), .62 * math.sin(a)) for a in np.linspace(-.15, pi + .15, 22)]; v, f = [], []; L = np.linspace(-1.55, 1.55, 14)
    for q in L: k = max(0, 1 - (abs(q) / 1.62) ** 6); v += [P(x + q, 3.35 + b * (.6 + .4 * k), z + a * (.6 + .4 * k)) for a, b in ps]
    n = len(ps); f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(L) - 1) for j in range(n - 1)]; pt = mesh('pantalla', v, f, g['pantalla'], True, 1); mod(pt, 'SOLIDIFY', thickness=.05); tube('bomb', [P(x - 1.1, 3.42, z), P(x + 1.1, 3.42, z)], .13, g['luz'], 14); tube('cad', [P(x + .8, 3.3, z + .3), P(x + .8, 2.5, z + .3)], .02, g['oro'], 6); esfera(.06, g['oro'], P(x + .8, 2.47, z + .3), n=12)
    for x, y, z, w, h, d, r in ((6.3, 0, -.6, 2.3, 1.1, 1.7, .12), (6.1, 1.12, -.6, 1.7, .8, 1.3, -.15), (8.3, 0, .1, 1.5, 1.5, 1.4, .3)):
        box('paq', w, d, h, g['papel2'], .04, 3, loc=P(x, y + h / 2, z), rot=(0, 0, r)); box('cu1', w + .03, .04, h + .03, g['cuerda'], .015, 2, loc=P(x, y + h / 2, z), rot=(0, 0, r)); box('cu2', .04, d + .03, h + .03, g['cuerda'], .015, 2, loc=P(x, y + h / 2, z), rot=(0, 0, r))
def luces(sobre):
    if sobre:
        world('#000000', 0); m = mat('sobre', '#ffffff', emit=16)
        for z, s in ((.12, 1), (-.12, -1)): o = shape('luzs', [rect(3.1, 4.4, r=.2)], .02, m, 0); frente(o, 0, 3.5, z); o.visible_camera = False
    else:
        world('#2a3350', .16); area(P(-2, 13, 9), P(0, 2, -2), 6, 520, '#ffd9a6'); area(P(9, 9, 10), P(0, 3, -3), 5, 210, '#8fa6e8'); point(P(-6.5, 3.1, .3), 95, '#ffc277', .25); point(P(VELA[0], 2.3, VELA[1]), 26, '#ffab52', .05); [point(P(s * 2.2, 6.2, -3.9), 9, '#ffbf73', .1) for s in (-1, 1)]; point(P(0, .7, -4.0), 10, '#ffbf73', .2)
# ---- sellos: cera aplastada con la moneda partida del banco, y una gema engastada para los niveles altos. Tumbados, de cara a +Z, radio 0.62
def cera(m, dib):
    N, K = 150, 26; v, f = [(0, 0, .1)], []; r0 = [.62 * (1 + .05 * math.sin(3 * a + 1) + .035 * math.sin(5 * a + 2.2) + .025 * math.sin(9 * a) + .05 * max(0, math.sin(2 * a - .6)) ** 4) for a in np.linspace(0, 2 * pi, N, endpoint=False)]
    for k in range(1, K + 1):
        t = k / K
        for i in range(N): a = i / N * 2 * pi; r = r0[i] * t; q = r / r0[i]; h = .1 if r < .43 else .1 + .1 * math.sin(min(1, (r - .43) / .07) * pi / 2) if q < .82 else .2 * math.sqrt(max(0, 1 - ((q - .82) / .18) ** 2)); v.append((r * math.cos(a), r * math.sin(a), h + .006 * math.sin(a * 4 + r * 20)))
    f = [(0, 1 + i, 1 + (i + 1) % N) for i in range(N)] + [(1 + (k - 1) * N + i, 1 + k * N + i, 1 + k * N + (i + 1) % N, 1 + (k - 1) * N + (i + 1) % N) for k in range(1, K) for i in range(N)]; o = [mesh('cera', v, f, m, True, 1.2)]
    o += [lathe('cord', [(.36 + .018 * math.cos(t), .11 + .02 * math.sin(t)) for t in np.linspace(0, pi, 7)], dib, 64)]
    for s in (-1, 1):   # la moneda partida en dos
        z = [(0.03 * s, -.27), (.075 * s, -.13), (-.03 * s if s > 0 else -.03, -.03), (.07 * s if s > 0 else -.0, .08), (.0, .16), (.05 * s, .27)]; L = [(x + s * .024, y) for x, y in z]; ang = [math.atan2(y, x) for x, y in (L[-1], L[0])]; a0, a1 = ang; a1 = a1 if s > 0 else a1; b = np.linspace(a0, a1 if s > 0 else a1 - 2 * pi if a1 > a0 else a1 + (0 if a1 < a0 else 0), 24); b = np.linspace(pi / 2 - s * .17, -pi / 2 + s * .12, 24) if s > 0 else np.linspace(pi / 2 + .17, 3 * pi / 2 - .12, 24); o.append(at(shape('mon', [L + [(.285 * math.cos(a), .285 * math.sin(a)) for a in b]], .07, dib, .016), (0, 0, .125)))
    return join('sello', o)
def gema(oro, gem):
    o = [lathe('eng', smooth_prof([(0, .1), (.5, .1), (.56, .12), (.58, .2), (.52, .27), (.46, .25), (.44, .2), (0, .2)], 4), oro, 72)]; n = 8; r = lambda k, q, z, d=0: [(q * math.cos((k0 + d) / n * 2 * pi), q * math.sin((k0 + d) / n * 2 * pi), z) for k0 in range(k)]
    A, B, C = r(n, .43, .22), r(n, .34, .36, .5), r(n, .2, .43); v = A + B + C + [(0, 0, .43)]; f = [(i, (i + 1) % n, n + i) for i in range(n)] + [((i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n) for i in range(n)] + [(n + i, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]; o.append(mesh('gema', v, f, gem, False))
    for i in range(8): a = i / 8 * 2 * pi; o.append(at(lathe('garra', smooth_prof([(0, .12), (.03, .1), (.045, .04), (.04, -.05), (0, -.05)], 3), oro, 12), (.45 * math.cos(a), .45 * math.sin(a), .27), (0, -.5 * 0, 0)))
    for i in range(28): a = i / 28 * 2 * pi; o.append(esfera(.03, oro, (.555 * math.cos(a), .555 * math.sin(a), .2), n=10))
    return join('gema', o)
if __name__ == '__main__':
    q = sys.argv[1]; N = int(os.environ.get('N', 24))
    if q in ('prueba', 'fondo'):
        w, h = (800, 620) if q == 'prueba' else (2000, 1550); r = []
        for f in (0, 1):
            reset(N); R.seed(21); g = mats(); estafeta(g); luces(f); camera(P(*CAM), P(*TGT), FOV); bpy.context.scene.camera.data.shift_y = SUBE; r.append(grab(w, h)); np.save(TALLER + f'sobre_{q}{f}.npy', r[-1])
        a, b = r
        if q == 'prueba': save(np.concatenate([a[..., :3]] + [a[..., :3] + b[..., :3] * np.array(c) for c in ([1, .85, .6], [.1, .3, 1.])], 1), TALLER + 'sobre_prueba.jpg', 1.2)
        else: save(a, OUT + 'sobre_fondo.webp', 1.6, q=88, tone=False); save(b, OUT + 'sobre_luz.webp', .5, q=86, tone=False)
    elif q == 'sellos':
        reset(8); c = cera(mat('cera', '#a01522', .3), mat('dibujo', '#a01522', .3)); pieza(OUT + 'sello_cera.pza', c, dist=.12); reset(8); c = gema(mat('oro', '#e5ad4c', .2, 1), mat('gema', '#8030d0', .05)); pieza(OUT + 'sello_gema.pza', c, dist=.12)
    elif q == 'mira':
        reset(40); a = cera(mat('cera', '#a01522', .3, coat=.4), mat('dibujo', '#a01522', .3, coat=.4)); a.location.x = -.75; b = gema(mat('oro', '#e5ad4c', .2, 1), mat('gema', '#8030d0', .05, .2, coat=1)); b.location.x = .75; area((-2, -2, 4), (0, 0, 0), 1.5, 90); area((3, 2, 3), (0, 0, 0), 1, 40, '#ffb070'); world('#404455', .7); camera((0, -1.2, 5), (0, 0, 0), 32); shot(TALLER + 'sellos.jpg', 900, 500, 40)
