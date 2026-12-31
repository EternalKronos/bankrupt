#!/usr/bin/env python3
"""El casino de la entrada: puertas, nave repetida cinco veces y la tragaperras del fondo, que es el menú. Lo mueve juego/entrada.js.
  prueba CAMARA [muestras] [ancho] [alto]   foto rápida del conjunto (puerta, nave, medio, fondo)
  luz        mapas de luz del tramo: rojo su lámpara, verde la del tramo anterior, azul la del siguiente; y otro para el último, con la luz de la máquina
  fondo / puerta   fotos del fondo y de la fachada, en dos luces cada una, para proyectarlas
  env        panorámica para los reflejos      piezas   geometría que se mueve
Blender: X derecha, Y hacia dentro, Z arriba. Un tramo va de y=-4 a y=4 y el k-ésimo está en y=8k. La máquina tiene el frente en y=34.4 y la pared del fondo está en y=36."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'juego', 'img', '')
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', 'texturas', '')
L = 8.; NB = 5; W = 5.2; ZV = 10.4; YM = 34.4
CAMS = {'puerta': ((0, -13.2, 1.5), (0, -4, 4.1), 62), 'nave': ((.2, -2.5, 1.5), (0, 20, 3.6), 66), 'medio': ((0, 11, 1.4), (0, 40, 5.), 66), 'fondo': ((0, 21, 6.4), (0, 34.4, 6.9), 66), 'lado': ((-1.2, -5, 2.2), (4.2, 2, 2.0), 60), 'lado2': ((1.2, -5, 2.6), (-4.2, 1.5, 1.6), 60), 'arriba': ((0, -6, 3), (0, 6, 11), 66)}
random.seed(7)
def textura(m, f, esc, plano=None, k=1.):
    """imagen de casino_arte.py por coordenadas del mundo; sin plano, proyección de caja"""
    n = m.node_tree.nodes; l = m.node_tree.links; g = n.new('ShaderNodeNewGeometry'); mp = n.new('ShaderNodeMapping'); t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEX + f + '.webp', check_existing=True); mp.inputs['Scale'].default_value = esc; l.new(g.outputs['Position'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], t.inputs['Vector'])
    if plano: mp.inputs['Location'].default_value = plano
    else: t.projection = 'BOX'; t.projection_blend = .05
    b = n.get('Principled BSDF'); l.new(t.outputs['Color'], b.inputs['Base Color']); return m
def mats():
    M = {}
    M['alfombra'] = mat('alfombra', '#6d1220', .95, sheen=.3); M['marmol'] = ramp_mat('marmol', 'noise', .55, [(.0, '#0b1110'), (.47, '#16221f'), (.489, '#4e4630'), (.5, '#8f7a4c'), (.511, '#463f2c'), (.53, '#18241f'), (.8, '#0d1413')], .12, distort=2.6, detail=12); M['papel'] = mat('papel', '#0f3f49', .7); M['madera'] = ramp_mat('madera', 'noise', 1.2, [(.25, '#2a120a'), (.6, '#4d2413'), (.8, '#331609')], .28, coat=.4, stretch=(1, 1, .12))
    textura(M['alfombra'], 'casino_alfombra', (1 / 3.5, 1 / 8, 1), (.5, .5, 0)); M['losa'] = textura(mat('losa', '#223030', .1), 'casino_marmol', (.25, .25, .25), (0, 0, 0)); textura(M['papel'], 'casino_papel', (.5, .5, .5)); textura(M['madera'], 'casino_madera', (.5, .5, .25))
    M['oro'] = mat('oro', '#e0a24a', .24, 1); M['oro2'] = mat('oro2', '#e6ad56', .4, 1, bump=('noise', 26, .12)); M['yeso'] = mat('yeso', '#14505a', .6); M['tela'] = mat('tela', '#7c0f1e', .85, sheen=.6); M['tapete'] = mat('tapete', '#0d5a46', .95); M['laca'] = mat('laca', '#a01322', .16, coat=.8); M['negro'] = mat('negro', '#101318', .2, coat=.5); M['cuero'] = mat('cuero', '#8a1a26', .45); M['crema'] = mat('crema', '#ead9b4', .4)
    M['bombilla'] = mat('bombilla', '#ffd08a', .2, emit=0); M['luz'] = mat('luz', '#ffdfa8', .3, emit=0); M['pantalla'] = mat('pantalla', '#fff0cf', .2, emit=0); return M
M = {}
# ------------------------------------------------------------------ piezas sueltas que se repiten
def perfil_x(pts, y0, y1, m, name='moldura'):
    """moldura recta a lo largo de y: pts (x,z) del perfil"""
    v = [(x, y, z) for y in (y0, y1) for x, z in pts]; n = len(pts); f = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; return mesh(name, v, f, m, True, .5)
def bolas(name, ps, r, m, u=8, v=5):
    vs, fs = [], []
    for p in ps:
        o = len(vs)
        for j in range(v + 1):
            for i in range(u): a = 2 * pi * i / u; b = pi * j / v; vs.append((p[0] + r * math.sin(b) * math.cos(a), p[1] + r * math.sin(b) * math.sin(a), p[2] + r * math.cos(b)))
        for j in range(v):
            for i in range(u): k = (i + 1) % u; fs.append((o + j * u + i, o + (j + 1) * u + i, o + (j + 1) * u + k, o + j * u + k))
    return mesh(name, vs, fs, m, True, None)
def arco(r, z0, a0=0, a1=pi, n=24): return [(r * math.cos(a0 + (a1 - a0) * i / n), z0 + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def en_x(o, x, lado):
    """de plano xy a pared: lo dibujado en (a,b) queda en y=a, z=b, mirando al pasillo"""
    o.rotation_euler = (pi / 2, 0, -lado * pi / 2); o.location = (x, 0, 0); return o
def tragaperras(M, k=0):
    """una máquina de la sala, mirando a -y, centrada en x"""
    o = []; w = 1.22; perf = [(-w / 2, 0), (w / 2, 0), (w / 2, 2.35)] + [(w / 2 * math.cos(a), 2.35 + .52 * math.sin(a)) for a in np.linspace(0, pi, 13)[1:-1]] + [(-w / 2, 2.35)]
    c = shape('cab', [perf], .86, M['laca'], .05, 2); c.rotation_euler = (pi / 2, 0, 0); c.location = (0, .43, 0); o.append(c)
    fr = lambda x0, x1, z0, z1, y, g=.05, m='oro': [box('m', x1 - x0 + g, .07, g, M[m], .015, 1, ((x0 + x1) / 2, y, z)) for z in (z0, z1)] + [box('m', g, .07, z1 - z0 + g, M[m], .015, 1, (x, y, (z0 + z1) / 2)) for x in (x0, x1)]
    o.append(box('zoc', w + .1, .96, .16, M['negro'], .03, 2, (0, .43, .08)))
    o += [box('pan', .96, .03, .66, M['pantalla'], 0, 1, (0, -.015, 1.62))]; o += fr(-.5, .5, 1.27, 1.97, -.03, .06)
    v = shape('cop', [[(-.5, 2.12), (.5, 2.12), (.5, 2.36)] + [(.5 * math.cos(a), 2.36 + .4 * math.sin(a)) for a in np.linspace(0, pi, 11)[1:-1]] + [(-.5, 2.36)]], .04, M['luz'], .008, 1); v.rotation_euler = (pi / 2, 0, 0); v.location = (0, -.02, 0); o.append(v)
    o.append(tube('mc', [(-.52, -.03, 2.1), (.52, -.03, 2.1), (.52, -.03, 2.36)] + [(.52 * math.cos(a), -.03, 2.36 + .42 * math.sin(a)) for a in np.linspace(0, pi, 13)[1:-1]] + [(-.52, -.03, 2.36)], .026, M['oro'], 4, True))
    o.append(box('rep', 1.06, .34, .08, M['oro'], .02, 1, (0, -.13, 1.1))); o += [at(lathe('bt', [(0, .05), (.06, .045), (.075, 0)], M['pantalla'], 10), (x, -.18, 1.14)) for x in (-.3, 0, .3)]
    b = shape('ban', [[(-.4, .42), (.4, .42), (.46, .72), (-.46, .72)]], .05, M['negro'], .01, 1); b.rotation_euler = (pi / 2, 0, 0); b.location = (0, -.03, 0); o.append(b); o += fr(-.44, .44, .4, .74, -.03, .05); o.append(box('ban2', .84, .2, .05, M['oro'], .015, 1, (0, -.1, .42)))
    o.append(tube('br', [(w / 2 + .02, .3, 1.35), (w / 2 + .14, .3, 1.35), (w / 2 + .16, .1, 1.9)], .028, M['oro'], 6)); o.append(at(lathe('bo', [(.075 * math.sin(a), .075 - .075 * math.cos(a)) for a in np.linspace(0, pi, 8)], M['laca'], 12), (w / 2 + .16, .1, 1.88)))
    o.append(bolas('bb', [(.585 * math.cos(a), -.03, 2.36 + .49 * math.sin(a)) for a in np.linspace(0, pi, 13)], .03, M['bombilla'], 6, 4)); return join('slot', o)
def taburete(M):
    return join('tab', [lathe('p', [(0, 0), (.27, 0), (.28, .03), (.08, .09), (.045, .16), (.04, .86), (.09, .93), (0, .94)], M['oro'], 14), at(lathe('a', smooth_prof([(0, .93), (.24, .93), (.29, .98), (.29, 1.05), (.22, 1.1), (0, 1.11)], 3), M['cuero'], 16)), lathe('r', [(.19, .36), (.205, .375), (.19, .39), (.175, .375), (.19, .36)], M['oro'], 14)])
def ruleta_mesa(M):
    """mesa a lo largo de y, 4.8 x 2.1, con el hueco del plato en y=-1.35"""
    o = []; R = 1.05; n = 14; sil = [(R * math.cos(a), -1.35 + R * math.sin(a)) for a in np.linspace(pi, 2 * pi, n)] + [(R, 2.3), (R - .1, 2.4), (-R + .1, 2.4), (-R, 2.3)]; hue = [(.83 * math.cos(a), -1.35 + .83 * math.sin(a)) for a in np.linspace(0, 2 * pi, 28)[:-1]]
    o.append(at(shape('tap', [[(x * .92, (y + 1.35) * .94 - 1.35 + .06) for x, y in sil], hue], .05, M['tapete'], .005, 1), (0, 0, 1.33))); f = shape('fal', [sil], .3, M['madera'], .04, 2); f.location = (0, 0, 1.17); o.append(f)
    c = [(x * 1.0, y, 1.36) for x, y in sil]; o.append(tube('rim', c, .085, M['cuero'], 6, True)); o.append(tube('rim2', [(x * 1.03, y * 1.0, 1.22) for x, y in sil], .022, M['oro'], 4, True)); o.append(tube('rim3', [(x * 1.02, y, 1.06) for x, y in sil], .022, M['oro'], 4, True))
    o.append(at(lathe('bol', [(.86, .06), (.93, .1), (.98, .08), (1.0, 0), (.86, 0)], M['madera'], 36), (0, -1.35, 1.35)))
    pat = [(0, 0), (.2, 0), (.21, .06), (.13, .1), (.1, .2), (.17, .32), (.2, .5), (.12, .68), (.09, .8), (.16, .9), (.18, 1.03)]
    for x, y in ((-.7, -1.5), (.7, -1.5), (-.75, 2.), (.75, 2.)): o.append(at(lathe('pat', pat, M['madera'], 12), (x, y, 0))); o.append(at(lathe('pa2', [(.215, 0), (.225, .03), (.215, .06)], M['oro'], 12), (x, y, 0)))
    for i in range(16):
        x, y = random.uniform(-.75, .75), random.uniform(-.1, 2.1); h = random.randint(2, 9) * .032; m = M[random.choice(['laca', 'crema', 'negro', 'laca', 'oro'])]; o.append(at(lathe('fi', [(0, 0), (.085, 0), (.085, h), (0, h)], m, 12), (x, y, 1.357)))
    return join('mesa', o)
def poste(M): return lathe('poste', [(0, 0), (.2, 0), (.2, .03), (.05, .08), (.035, .14), (.035, .92), (.055, .95), (.035, .98), (.07, 1.04), (.06, 1.11), (0, 1.14)], M['oro'], 14)
def balaustre(M): return lathe('bal', [(.05, 0), (.05, .05), (.022, .09), (.06, .28), (.062, .36), (.022, .58), (.022, .66), (.05, .7), (.05, .76)], M['oro'], 8)
# ------------------------------------------------------------------ el tramo
def tramo(M):
    """devuelve (grandes, menudos): lo grande lleva mapa de luz y lo menudo la luz en los vértices"""
    g, v = [], []; q = L / 2; quad = lambda a, b, c, d, m, nx=1, ny=1, name='p': mesh(name, [tuple(np.array(a) * (1 - i / nx) * (1 - j / ny) + np.array(b) * (i / nx) * (1 - j / ny) + np.array(c) * (i / nx) * (j / ny) + np.array(d) * (1 - i / nx) * (j / ny)) for j in range(ny + 1) for i in range(nx + 1)], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], m, False)
    g.append(quad((-1.75, -q, .02), (1.75, -q, .02), (1.75, q, .02), (-1.75, q, .02), M['alfombra']))
    for s in (-1, 1):
        a, b = sorted((s * 1.75, s * W)); g.append(quad((a, -q, 0), (b, -q, 0), (b, q, 0), (a, q, 0), M['losa'])); g.append(perfil_x([(s * 1.73, .0), (s * 1.73, .035), (s * 1.82, .035), (s * 1.84, 0)][::s], -q, q, M['oro']))
        X = s * W; F = lambda y0, z0, y1, z1, m, d=0., nx=1, ny=1: quad(*((((X - s * d, y0, z0), (X - s * d, y1, z0), (X - s * d, y1, z1), (X - s * d, y0, z1))) if s < 0 else ((X - d, y1, z0), (X - d, y0, z0), (X - d, y0, z1), (X - d, y1, z1))), m, nx, ny)
        # zócalo de madera con cuarterones
        g.append(F(-q, 0, q, 1.75, M['madera'], .06))
        for y in (-2.45, 0, 2.45):
            c = [(y - 1., .32), (y + 1., .32), (y + 1., 1.45), (y - 1., 1.45)]; i = [(y - .86, .46), (y - .86, 1.31), (y + .86, 1.31), (y + .86, .46)]
            o = shape('cu', [c, i], .08, M['madera'], .025, 1); g.append(en_x(o, X - s * .09, s)); v.append(tube('cu2', [(X - s * .12, a, b) for a, b in i], .013, M['oro'], 3, True))
        g.append(perfil_x([(X, 0), (X - s * .16, 0), (X - s * .16, .16), (X - s * .1, .2), (X - s * .06, .2)][::s], -q, q, M['madera'])); g.append(perfil_x([(X - s * .06, 1.72), (X - s * .16, 1.74), (X - s * .18, 1.79), (X - s * .16, 1.84), (X, 1.86)][::s], -q, q, M['oro']))
        # papel y panel de luz escalonado
        g.append(F(-q, 1.75, q, 5.35, M['papel']))
        p = [(-.55, 2.2), (.55, 2.2), (.55, 4.1), (.38, 4.1), (.38, 4.45), (.2, 4.45), (.2, 4.75), (-.2, 4.75), (-.2, 4.45), (-.38, 4.45), (-.38, 4.1), (-.55, 4.1)]; e = lambda k, l: [(a * k + (0 if abs(a) < .01 else math.copysign(l, a)), (b - 3.4) * k + 3.4 + math.copysign(l, b - 3.4)) for a, b in p]
        for y in (-1.9, 1.9):
            o = shape('pl', [[(a + y, b) for a, b in p]], .06, M['luz'], .01, 1); g.append(en_x(o, X - s * .06, s)); o = shape('pm', [[(a + y, b) for a, b in e(1, .09)], [(a + y, b) for a, b in p][::-1]], .16, M['oro'], .02, 1); v.append(en_x(o, X - s * .06, s))
            for a in (-.28, 0, .28): v.append(box('ba', .05, .035, 1.95 if a else 2.5, M['oro'], .008, 1, (X - s * .13, y + a, 3.17 if a else 3.45)))
        # entablamento con bombillas
        g.append(perfil_x([(X, 5.3), (X - s * .12, 5.32), (X - s * .14, 5.42), (X - s * .3, 5.46), (X - s * .3, 5.86), (X - s * .42, 5.9), (X - s * .5, 6.0), (X - s * .5, 6.1), (X, 6.1)][::s], -q, q, M['oro'])); g.append(F(-q, 5.5, q, 5.82, M['laca'], .305)); v.append(bolas('bb', [(X - s * .33, -q + .2 + i * .4, 5.66) for i in range(20)], .062, M['bombilla']))
        # palco: pared con arco, balaustrada, cortinas y fondo encendido
        ar = [(-2.5, 6.1), (-2.5, 8.0)] + [(2.5 * math.cos(a), 8.0 + 1.7 * math.sin(a)) for a in np.linspace(pi, 0, 21)[1:-1]] + [(2.5, 8.0), (2.5, 6.1)]; o = shape('pa', [[(-q, 6.09), (q, 6.09), (q, ZV), (-q, ZV)], ar[::-1]], .1, M['papel'], 0, 1); g.append(en_x(o, X + s * .05, s)); v.append(tube('am', [(X - s * .04, a, b) for a, b in ar], .07, M['oro'], 6)); v.append(tube('am2', [(X - s * .03, a * 1.07, 6.1 + (b - 6.1) * 1.055) for a, b in ar], .025, M['oro'], 4))
        X2 = X + s * 1.5; b0 = [(X, a, b) for a, b in ar]; b1 = [(X2, a, b) for a, b in ar]; n = len(ar); g.append(mesh('in', b0 + b1, [(i, i + 1, n + i + 1, n + i)[::-s] for i in range(n - 1)], M['yeso'])); g.append(mesh('in2', b1, [tuple(range(n))[::s]], M['papel'], False)); g.append(quad((min(X, X2), -2.5, 6.1), (max(X, X2), -2.5, 6.1), (max(X, X2), 2.5, 6.1), (min(X, X2), 2.5, 6.1), M['marmol']))
        for t in (-1, 1):   # cortina recogida
            vs, fs = [], []; nu, nv = 30, 16
            for j in range(nv + 1):
                z = j / nv; Z = 9.55 - 3.4 * z; amp = 1.9 * (1 - .74 * math.sin(min(1, z / .62) * pi / 2) ** 1.6) + (.32 * max(0, z - .62) / .38)
                for i in range(nu + 1): u = i / nu; yy = t * (2.5 - amp * u); vs.append((X + s * (.42 + .1 * math.sin(u * 30) * (.5 + .5 * (1 - abs(z - .62))) + .06 * math.sin(u * 13 + 1)), yy, min(Z, 8.0 + 1.68 * math.sqrt(max(0, 1 - (yy / 2.5) ** 2))) if j < 5 else Z))
            for j in range(nv):
                for i in range(nu): a = j * (nu + 1) + i; fs.append((a, a + 1, a + nu + 2, a + nu + 1))
            g.append(mesh('cor', vs, fs, M['tela'], True, None)); v.append(tube('al', [(X + s * .3, t * 2.5, 7.5), (X + s * .25, t * 2.2, 7.42), (X + s * .3, t * 1.95, 7.46)], .035, M['oro'], 5))
        for y in np.linspace(-2.25, 2.25, 9): v.append(at(balaustre(M), (X - s * .28, y, 6.1), sc=(1.25, 1.25, 1.05)))
        g.append(perfil_x([(X - s * .16, 6.9), (X - s * .16, 7.0), (X - s * .4, 7.0), (X - s * .4, 6.9)][::s], -2.6, 2.6, M['oro'])); g.append(perfil_x([(X, 9.95), (X - s * .14, 10.0), (X - s * .2, 10.12), (X - s * .36, 10.2), (X - s * .42, 10.36), (X, 10.42)][::s], -q, q, M['oro']))
        # columna gigante
        c = [lathe('fus', [(.44, .95), (.43, 1.1), (.4, 8.7), (.42, 8.8)], M['negro'], 96, flute=(8, .09), angle=None), lathe('bas', [(.62, 0), (.62, .5), (.56, .55), (.56, .72), (.52, .76), (.55, .84), (.5, .92), (.44, .97)], M['marmol'], 28), lathe('ani', smooth_prof([(.45, .94), (.5, .98), (.45, 1.03)], 3), M['oro'], 28), lathe('cap', smooth_prof([(.42, 8.7), (.48, 8.78), (.44, 8.86), (.45, 9.1), (.55, 9.55), (.72, 9.85), (.74, 9.95), (.62, 9.97)], 4), M['oro'], 48, flute=(12, .12), angle=None), at(box('aba', 1.5, 1.5, .4, M['oro'], .05, 2), (0, 0, 10.18))]
        for i in range(8): a = 2 * pi * (i + .5) / 8; c.append(tube('fil', [(.418 * math.cos(a), .418 * math.sin(a), 1.2), (.392 * math.cos(a), .392 * math.sin(a), 8.6)], .02, M['oro'], 4))
        c = join('col', c); c.location = (s * 4.62, -q, 0); v.append(c)
        # bolardos y cordón
        for y in (-2, 2): v.append(at(poste(M), (s * 2.02, y, 0)))
        for y0 in (-6, -2, 2): 
            if y0 == -6: continue
            v.append(tube('cor2', [(s * 2.02, y0 + 4 * t, 1.0 - .34 * (1 - (2 * t - 1) ** 2)) for t in np.linspace(0, 1, 13)], .04, M['tela'], 6))
    # bóveda de casetones
    vs, fs, fg = [], [], []; na, ny = 9, 3; R0 = W + .02
    def P3(a, y, d): r = R0 + d; return (r * math.cos(a), y, ZV + r * math.sin(a))
    ros = []
    for i in range(na):
        for j in range(ny):
            a0, a1 = pi * i / na, pi * (i + 1) / na; y0, y1 = -q + L * j / ny, -q + L * (j + 1) / ny; da, dy = (a1 - a0), (y1 - y0); k = lambda e, d: [P3(a0 + da * e, y0 + dy * e, d), P3(a1 - da * e, y0 + dy * e, d), P3(a1 - da * e, y1 - dy * e, d), P3(a0 + da * e, y1 - dy * e, d)]
            rs = [k(0, 0), k(.1, 0), k(.13, .14), k(.2, .14), k(.23, .3)]; o = len(vs); [vs.extend(r) for r in rs]
            for r in range(4):
                for t in range(4): u = (t + 1) % 4; (fg if r == 2 else fs).append((o + r * 4 + t, o + r * 4 + u, o + r * 4 + 4 + u, o + r * 4 + 4 + t))
            fs.append((o + 16, o + 17, o + 18, o + 19)); ros.append(((a0 + a1) / 2, (y0 + y1) / 2))
    g.append(mesh('bov', vs, fs, M['yeso'], False)); g.append(mesh('bov2', vs, fg, M['oro'], False))
    for a, y in ros: r = lathe('ros', [(0, .1), (.06, .09), (.09, .05), (.3, .03), (.33, 0)], M['oro'], 24, flute=(8, .3), angle=None); r.rotation_euler = Matrix(((0, 1, 0), (-math.sin(a), 0, -math.cos(a)), (0, 0, 0))).to_euler() if 0 else (Vector((-math.cos(a), 0, -math.sin(a)))).to_track_quat('Z', 'Y').to_euler(); r.location = P3(a, y, .29); v.append(r)
    # arco fajón con bombillas, sobre las columnas
    for (r0, r1, y0, y1, m) in ((4.55, 5.25, -q - .45, -q + .45, 'laca'), (4.5, 4.75, -q - .55, -q - .42, 'oro'), (4.5, 4.75, -q + .42, -q + .55, 'oro')):
        n = 40; vs = []; [vs.extend([(r0 * math.cos(a), y0, ZV + r0 * math.sin(a)), (r0 * math.cos(a), y1, ZV + r0 * math.sin(a)), (r1 * math.cos(a), y1, ZV + r1 * math.sin(a)), (r1 * math.cos(a), y0, ZV + r1 * math.sin(a))]) for a in np.linspace(0, pi, n + 1)]; fs = [(4 * i + t, 4 * i + (t + 1) % 4, 4 * i + 4 + (t + 1) % 4, 4 * i + 4 + t) for i in range(n) for t in range(4)]; g.append(mesh('faj', vs, fs, M[m], True, .5))
    v.append(bolas('bb', [(4.5 * math.cos(a), -q, ZV + 4.5 * math.sin(a)) for a in np.linspace(.04, pi - .04, 33)], .075, M['bombilla']))
    # juego: máquinas a la derecha, ruleta a la izquierda
    v2 = []; s0 = tragaperras(M); t0 = taburete(M)
    for i, y in enumerate((-2.05, .35, 2.75)): v2.append(dup(s0, (3.75, y, 0), (0, 0, -.72))); v2.append(dup(t0, (2.95, y - .72, 0)))
    bpy.data.objects.remove(s0); v2.append(at(ruleta_mesa(M), (-3.55, .2, 0)))
    for x, y in ((-2.2, .6), (-2.2, 1.7), (-3.0, 2.95)): v2.append(dup(t0, (x, y, 0)))
    bpy.data.objects.remove(t0); return join('grande', g), join('menudo', v), join('juego', v2)
def plato(M):
    """el plato de la ruleta, que gira"""
    o = [lathe('b', [(.84, .1), (.8, .04), (.62, -.02), (.6, .0), (.46, .0), (.44, .03), (.3, .06), (.12, .1), (.1, .16), (.05, .2), (.045, .3), (.07, .34), (0, .37)], M['madera'], 40), lathe('b2', [(.62, -.015), (.605, .012), (.59, .012)], M['oro'], 40), lathe('b3', [(.1, .1), (.105, .165), (.055, .205), (.05, .3), (.075, .34), (0, .375)], M['oro'], 20)]
    for i in range(38): a = 2 * pi * i / 38; m = M['crema'] if i == 0 else M['laca'] if i % 2 else M['negro']; b = 2 * pi / 38; p = lambda r, t, z: (r * math.cos(t), r * math.sin(t), z); o.append(mesh('n', [p(.47, a, .006), p(.59, a, .006), p(.59, a + b * .92, .006), p(.47, a + b * .92, .006)], [(0, 1, 2, 3)], m, False))
    for i in range(4): a = pi / 2 * i; o.append(tube('br', [(.05 * math.cos(a), .05 * math.sin(a), .26), (.2 * math.cos(a), .2 * math.sin(a), .25)], .016, M['oro'], 5)); o += [at(lathe('bo', [(.032 * math.sin(t), .032 - .032 * math.cos(t)) for t in np.linspace(0, pi, 7)], M['oro'], 8), (.21 * math.cos(a), .21 * math.sin(a), .22))]
    return join('plato', o)
def arana(M):
    """lámpara de araña: aros de oro, brazos con velas y cristales; cuelga de z=0"""
    o = [lathe('ej', [(.0, 0), (.16, 0), (.18, -.06), (.03, -.12), (.03, -1.3), (.1, -1.36), (.16, -1.5), (.07, -1.66), (.05, -1.9), (.2, -2.06), (.26, -2.2), (.12, -2.4), (.05, -2.5), (.09, -2.6), (0, -2.7)], M['oro'], 20), tube('cd', [(0, 0, 0), (0, 0, 4.4)], .035, M['oro'], 6)] + [at(lathe('es', [(.06, 0), (.1, .05), (.06, .1)], M['oro'], 10), (0, 0, z)) for z in (.5, 1.1, 1.7, 2.3, 2.9, 3.5)]
    for r, z, n in ((1.35, -2.05, 12), (.8, -1.45, 8)):
        o.append(tube('ar', [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * pi, 49)[:-1]], .035, M['oro'], 5, True))
        for i in range(n):
            a = 2 * pi * i / n; c, s = math.cos(a), math.sin(a); o.append(tube('bz', [(.08 * c, .08 * s, z + .1), (r * .4 * c, r * .4 * s, z - .16), (r * .8 * c, r * .8 * s, z - .1), (r * c, r * s, z)], .02, M['oro'], 4, kind='N')); o.append(at(lathe('co', [(.02, 0), (.09, .05), (.1, .08), (.03, .08), (.03, .22), (0, .22)], M['crema'], 8), (r * c, r * s, z + .02))); o.append(at(lathe('ll', [(0, 0), (.045, .06), (.035, .13), (0, .24)], M['bombilla'], 7), (r * c, r * s, z + .24)))
    def gota(p, h, w): x, y, z = p; return [(x, y, z), (x + w, y, z - h * .6), (x, y + w, z - h * .6), (x - w, y, z - h * .6), (x, y - w, z - h * .6), (x, y, z - h)]
    vs, fs = [], []
    def pon(p, h, w): o_ = len(vs); vs.extend(gota(p, h, w)); [fs.extend([(o_, o_ + 1 + i, o_ + 1 + (i + 1) % 4), (o_ + 5, o_ + 1 + (i + 1) % 4, o_ + 1 + i)]) for i in range(4)]
    for i in range(36): a = 2 * pi * i / 36; pon((1.35 * math.cos(a), 1.35 * math.sin(a), -2.07), .3 if i % 3 else .46, .04)
    for i in range(24): a = 2 * pi * i / 24; pon((.8 * math.cos(a), .8 * math.sin(a), -1.47), .3 if i % 3 else .42, .035)
    for i in range(12):   # guirnaldas
        a = 2 * pi * i / 12
        for t in np.linspace(.08, .95, 9): r = 1.35 * t; z = -1.25 - .85 * t - .28 * math.sin(pi * t); pon((r * math.cos(a), r * math.sin(a), z), .1, .035)
    for i in range(14): a = 2 * pi * i / 14; r = .5 - .1 * (i % 2); pon((r * math.cos(a), r * math.sin(a), -2.3 - .2 * (i % 2)), .36, .045)
    pon((0, 0, -2.72), .5, .09); o.append(mesh('cr', vs, fs, M['cristal'], False)); return join('arana', o)
# ------------------------------------------------------------------ la máquina del fondo. Local: frente en y=0 mirando a -y
VENT = [(7.98, 10.42), (6.66, 7.74), (5.36, 6.44), (4.06, 5.14), (2.76, 3.84)]; VX = 2.3; MX = 3.12; RANURA = 2.02   # ventanas de los rodillos (z), media anchura, media anchura de la máquina y altura de la ranura
def silueta(d=0., z0=.44, n=36):
    x = MX - d; return [(x, z0), (x, 10.4)] + [(x * math.cos(a), 10.4 + (3.0 - d) * math.sin(a)) for a in np.linspace(0, pi, n)[1:-1]] + [(-x, 10.4), (-x, z0)]
def frente(o, y=0.): o.rotation_euler = (pi / 2, 0, 0); o.location = (0, y, 0); return o
def moneda(M, r=.34, g=.075, det=1):
    """la moneda del juego: canto estriado y el emblema partido; eje en y"""
    n = 72; can = [(r * (1 - .012 * (i % 2)) * math.cos(2 * pi * i / n), r * (1 - .012 * (i % 2)) * math.sin(2 * pi * i / n)) for i in range(n)]; o = [frente(shape('c', [can], g * .72, M['oro'], .004, 1), 0)]
    for s in (-1, 1):
        o.append(tube('b', [(r * .93 * math.cos(a), s * g * .4, r * .93 * math.sin(a)) for a in np.linspace(0, 2 * pi, 49)[:-1]], g * .2, M['oro'], 5, True)); o.append(tube('b2', [(r * .74 * math.cos(a), s * g * .36, r * .74 * math.sin(a)) for a in np.linspace(0, 2 * pi, 49)[:-1]], g * .07, M['oro'], 4, True))
        z = [(.1, .7), (-.12, .26), (.12, .1), (-.14, -.28), (.02, -.7)]; w = .055; ray = [(x + w, y) for x, y in z] + [(x - w, y) for x, y in z[::-1]]; o.append(frente(shape('r', [[(x * r * s, y * r) for x, y in ray]], g * .3, M['negro'], .003, 1), s * g * .33))
        for i in range(24): a = 2 * pi * i / 24; o.append(tube('p', [(r * .79 * math.cos(a), s * g * .37, r * .79 * math.sin(a)), (r * .86 * math.cos(a), s * g * .37, r * .86 * math.sin(a))], g * .055, M['oro'], 3))
    return join('moneda', o)
def maquina(M):
    """(cuerpo que se fotografía, luces que se pintan en directo)"""
    o, l = [], []; win = lambda d=0.: [[(-VX - d, a - d), (VX + d, a - d), (VX + d, b + d), (-VX - d, b + d)] for a, b in VENT]
    o.append(frente(shape('cue', [silueta()] + [w[::-1] for w in win()], .36, M['laca'], .05, 3), .2)); sil = silueta(); n = len(sil)
    o.append(mesh('lat', [(x, .3, z) for x, z in sil] + [(x, 1.6, z) for x, z in sil], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], M['laca'])); o.append(mesh('hue', [(-VX - .2, .36, 2.6), (VX + .2, .36, 2.6), (VX + .2, .36, 10.6), (-VX - .2, .36, 10.6), (-VX - .2, 1.55, 2.6), (VX + .2, 1.55, 2.6), (VX + .2, 1.55, 10.6), (-VX - .2, 1.55, 10.6)], [(4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (3, 7, 6, 2), (0, 1, 5, 4)], M['negro'], False))
    # marcos de las ventanas, escalonados
    for (a, b), g in zip(VENT, (.1, .06, .06, .06, .06)):
        for d, r, y, m in ((.03, g * .55, -.02, 'oro'), (.03 + g * 1.5, g * .4, .0, 'oro')):
            c = [(-VX - d, y, a - d), (VX + d, y, a - d), (VX + d, y, b + d), (-VX - d, y, b + d)]; o.append(tube('ma', c, r, M[m], 6, True))
    a, b = VENT[0]; d = .2; P1 = [(-VX - d + (2 * VX + 2 * d) * i / 17, -.05, z) for z in (a - d + .06, b + d) for i in range(18)] + [(x, -.05, a - d + (b - a + 2 * d) * i / 10) for x in (-VX - d, VX + d) for i in range(1, 10)]; l.append(bolas('bb', P1, .05, M['bombilla'], 8, 5))
    # tubos de luz que suben por los lados y pasan por encima
    for d, r in ((.17, .075), (.44, .055)):
        c = [(x, -.1, z) for x, z in silueta(d, 1.0, 40)]; l.append(tube('neon', c, r, M['neon'], 8)); 
        for e in (-.12, .12): o.append(tube('jn', [(x, -.02, z) for x, z in silueta(d + e, 1.0, 40)], .024, M['oro'], 4))
        for z in np.linspace(1.6, 9.8, 6):
            for s in (-1, 1): o.append(at(box('ab', .2, .2, .1, M['oro'], .02, 1), (s * (MX - d), -.06, z)))
        for s in (-1, 1): o.append(at(lathe('tp', [(0, 0), (.12, 0), (.13, .06), (.1, .16), (0, .17)], M['oro'], 16), (s * (MX - d), -.1, .86)))
    # corona: rayos en abanico
    cz = 10.72; N = 25
    for i in range(N):
        a = pi * (i + .5) / N; r0, r1 = .5, min(2.42, 2.42) ; w0, w1 = .02, .115; c, s = math.cos(a), math.sin(a); p = lambda r, w, y: (r * c - w * s, y, cz + r * s * .95 + w * c); y = -.1 - .05 * (i % 2); m = M['oro'] if i % 2 == 0 else M['crema']; o.append(mesh('ry', [p(r0, -w0, 0), p(r0, w0, 0), p(r1, w1, 0), p(r1, -w1, 0), p(r0, 0, y), p(r1 * .985, 0, y)], [(0, 3, 5, 4), (1, 4, 5, 2), (3, 2, 5), (0, 4, 1)], m, False))
    # medallón de remate, la moneda partida
    k = moneda(M, .62, .16); k.location = (0, -.2, 13.42); o.append(k); o += [tube('lau', [(s * (.3 + .55 * math.sin(t)), -.12, 12.75 + 1.1 * (1 - math.cos(t)) * .9) for t in np.linspace(0, 1.9, 14)], .05, M['oro'], 5, rs=[1 + .8 * math.sin(3 * t) for t in np.linspace(0, 1, 14)]) for s in (-1, 1)]
    # base: rejilla de abanico, plato de cobro y ranura
    o.append(box('bas', 6.7, 1.9, .5, M['marmol'], .06, 3, (0, .75, .68))); o.append(box('ba2', 6.5, 1.78, .12, M['oro'], .03, 2, (0, .75, .98)))
    for s in (-1, 1):
        for i in range(9): x = s * (1.05 + i * .165); h = 1.3 - .035 * i ** 1.3; o.append(box('re', .07, .1, h, M['oro'], .02, 2, (x, -.03, 1.12 + h / 2)))
        o.append(box('rf', 1.62, .03, 1.36, M['negro'], 0, 1, (s * 1.72, -.005, 1.78))); o.append(tube('rm', [(s * .93, -.03, 1.1), (s * .93, -.03, 2.5), (s * 2.5, -.03, 2.5), (s * 2.5, -.03, 1.1)], .035, M['oro'], 5))
    pl = shape('pr', [[(-.36, 1.5), (.36, 1.5)] + [(.36 * math.cos(a) , 2.2 + .3 * math.sin(a)) for a in np.linspace(0, pi, 15)] ], .1, M['oro'], .03, 2); o.append(frente(pl, -.05)); o.append(box('rn', .1, .06, .8, M['negro'], .02, 2, (0, -.13, RANURA))); o.append(tube('rr', [(.1 * s, -.13, z) for s, z in ((-1, 1.6), (1, 1.6), (1, 2.44), (-1, 2.44))], .028, M['oro'], 5, True))
    l.append(bolas('bb', [(.27 * s, -.11, 1.62 + .15 * i) for s in (-1, 1) for i in range(5)], .034, M['bombilla'], 8, 5))
    t = lathe('pla', smooth_prof([(0, -.42), (.5, -.4), (.86, -.22), (1.0, .04), (1.05, .06), (1.04, .0)], 4), M['oro'], 40, a=pi); t.rotation_euler = (0, 0, pi); t.location = (0, -.04, 1.36); t.scale = (.86, .8, .8); o.append(t)
    mo = moneda(M, .2, .05); random.seed(3)
    for i in range(34): a = random.uniform(pi, 2 * pi); r = random.uniform(0, .62) ** .8 * .8; o.append(dup(mo, (r * math.cos(a) * .95, -.1 + r * math.sin(a) * .62, 1.12 + .2 * (1 - r) + random.uniform(0, .12)), (random.uniform(1., 2.1), random.uniform(-.5, .5), random.uniform(0, 6))))
    bpy.data.objects.remove(mo)
    # soporte de la palanca
    o.append(at(lathe('sp', [(0, 0), (.42, 0), (.42, .1), (.3, .16), (.22, .3), (0, .3)], M['oro'], 28), (MX - .02, .62, 5.2), (0, pi / 2, 0)))
    # escalones redondos
    for r, z in ((4.9, 0), (4.3, .22)):
        c = [(r * math.cos(a), -1.75 * (r / 4.3) * math.sin(a) ** .8) for a in np.linspace(0, pi, 41)] + [(-r, 1.6), (r, 1.6)]; q = shape('es', [c], .22, M['marmol'], .03, 2); q.location = (0, 0, z + .11); o.append(q); o.append(tube('en', [(x, y - .01, z + .2) for x, y in c[:41]], .028, M['oro'], 5))
    # pared del fondo con ventanal en abanico y telones
    Y = 1.6; o.append(mesh('pf', [(x, Y, z) for x, z in [(-W, 0), (W, 0)] + arco(W, ZV)], [tuple(range(27))], M['papel'], False)); cz = ZV + .1
    for i in range(12):
        a0, a1 = pi * i / 12 + .035, pi * (i + 1) / 12 - .035
        for r0, r1 in ((3.2, 3.95), (4.02, 4.72)): c = [(r1 * math.cos(a), r1 * math.sin(a)) for a in np.linspace(a0, a1, 6)] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in np.linspace(a1, a0, 6)]; q = frente(shape('vf', [c], .05, M['luz'], .01, 1), Y - .04); q.location.z = cz; l.append(q)
        o.append(tube('vm', [(r * math.cos(a0 - .035), Y - .08, cz + r * math.sin(a0 - .035)) for r in (3.1, 4.78)], .04, M['oro'], 5))
    for r in (3.985, 4.8): o.append(tube('va', [(r * math.cos(a), Y - .08, cz + r * math.sin(a)) for a in np.linspace(0, pi, 41)], .05, M['oro'], 6))
    for s in (-1, 1):
        nu, nv = 70, 14; vs, fs = [], []
        for j in range(nv + 1):
            for i in range(nu + 1): u = i / nu; z = 10.1 * (1 - j / nv); x = s * (2.7 + 2.5 * u * (1 - .0 * j)); vs.append((x, Y - .32 + .13 * math.sin(u * 62 + .6 * math.sin(j * .5)) + .05 * math.sin(u * 23), z))
        for j in range(nv):
            for i in range(nu): a = j * (nu + 1) + i; fs.append((a, a + 1, a + nu + 2, a + nu + 1)[::s])
        o.append(mesh('tel', vs, fs, M['tela'], True, None))
        for q in range(3):   # bambalina
            vs, fs = [], []; x0 = s * (2.6 + q * .9)
            for j in range(9):
                for i in range(17): u = i / 16; d = math.sin(pi * u); vs.append((x0 + s * .95 * u, Y - .5 - .14 * d * math.sin(j * 1.9) - .05, 10.2 - (.35 + .75 * d) * j / 8))
            for j in range(8):
                for i in range(16): a = j * 17 + i; fs.append((a, a + 1, a + 18, a + 17)[::s])
            o.append(mesh('bam', vs, fs, M['tela'], True, None)); o.append(tube('fle', [(x0 + s * .95 * u, Y - .58 - .05, 9.85 - .75 * math.sin(pi * u)) for u in np.linspace(0, 1, 17)], .045, M['oro'], 5))
    return join('maquina', o), join('maq_luz', l)
def palanca(M):
    """brazo en vertical desde el eje"""
    return join('palanca', [tube('b', [(0, 0, 0), (.2, -.05, .0), (.26, -.15, .3), (.26, -.3, 1.9)], .075, M['oro'], 10, rs=[1.2, 1.2, 1, .8]), at(lathe('a', [(0, 0), (.12, 0), (.13, .05), (.09, .12), (0, .12)], M['oro'], 20), (.26, -.3, 1.86)), at(lathe('bo', [(.27 * math.sin(a), .27 - .27 * math.cos(a)) for a in np.linspace(0, pi, 18)], M['laca'], 32), (.26, -.32, 1.92))])
def hoja(M, s):
    """hoja de la puerta: s=-1 izquierda, 1 derecha. Origen en la bisagra, abajo; frente a -y"""
    w, h = 1.69, 6.18; o = [box('h', w, .16, h, M['laca'], .02, 2, (-s * w / 2, 0, h / 2))]; X = lambda x: x - s * 1.7; cz = 3.35; R = .98   # x absoluta (0 es la junta)
    zz = [(0, 1.), (.17, .52), (-.13, .2), (.16, -.12), (-.15, -.5), (0, -1.)]; bor = [(X(x * R), cz + z * R) for x, z in zz]
    arc = lambda rad, n=26: [(X(s * rad * math.sin(t)), cz - rad * math.cos(t)) for t in np.linspace(0, pi, n)]
    # rayos de latón que salen del medallón
    for i in range(11):
        t = pi * (i + .5) / 11; dx, dz = s * math.sin(t), -math.cos(t); k = min((1.58 / abs(dx)) if abs(dx) > 1e-3 else 9, ((h - .5 - cz) if dz > 0 else (cz - 1.05)) / abs(dz) if abs(dz) > 1e-3 else 9); 
        if k > 1.2: o.append(tube('ry', [(X(dx * 1.12), -.085, cz + dz * 1.12), (X(dx * k), -.085, cz + dz * k)], .022, M['oro'], 4))
    for d, rr in ((.1, .03), (.17, .014)): o.append(tube('mr', [(X(s * d), -.085, d + .82), (X(s * (1.69 - d)), -.085, d + .82), (X(s * (1.69 - d)), -.085, h - d), (X(s * d), -.085, h - d)], rr, M['oro'], 5, True))
    o.append(box('zc', w - .12, .02, .66, M['oro'], .01, 1, (-s * w / 2, -.085, .42)))
    # media moneda
    m = shape('md', [bor + arc(R)[1:-1][::1]], .1, M['oro2'], .015, 2); o.append(frente(m, -.12)); a = arc(R * .93); o.append(tube('m1', [(x, -.18, z) for x, z in a], .035, M['oro'], 6)); a = arc(R * .74); o.append(tube('m2', [(x, -.175, z) for x, z in a], .014, M['oro'], 4)); o.append(tube('m3', [(x, -.18, z) for x, z in bor], .02, M['negro'], 4))
    for i in range(17): t = pi * (i + .5) / 17; o.append(tube('m4', [(X(s * R * q * math.sin(t)), -.175, cz - R * q * math.cos(t)) for q in (.79, .88)], .016, M['oro'], 3))
    # tirador
    o.append(tube('ti', [(X(s * .3), -.1, 1.25), (X(s * .3), -.3, 1.3), (X(s * .3), -.3, 2.1), (X(s * .3), -.1, 2.15)], .04, M['oro'], 8)); return join('hoja', o)
def fachada(M):
    """(lo que se fotografía, luces en directo). Coordenadas del mundo: pared en y=-4 mirando a -y"""
    o, l = [], []; Y = -4.; ar = lambda d=0., n=25: [(-1.7 - d, 0), (-1.7 - d, 6.2)] + [((1.7 + d) * math.cos(a), 6.2 + (1.7 + d) * math.sin(a)) for a in np.linspace(pi, 0, n)[1:-1]] + [(1.7 + d, 6.2), (1.7 + d, 0)]
    q = shape('par', [[(-7, 0), (7, 0), (7, 14), (-7, 14)], ar()[::-1]], .5, M['marmol'], .02, 1); o.append(frente(q, Y + .0))
    for d, rr in ((.05, .06), (.24, .03), (.5, .045), (.62, .02)): o.append(tube('ab', [(x, Y - .27, z) for x, z in ar(d, 41)], rr, M['oro'], 6))
    o.append(box('din', 3.4, .3, .16, M['oro'], .03, 2, (0, Y, 6.26)))
    for i in range(9):   # abanico de cristal
        a0, a1 = pi * i / 9 + .03, pi * (i + 1) / 9 - .03; c = [(1.6 * math.cos(a), 1.6 * math.sin(a)) for a in np.linspace(a0, a1, 6)] + [(.5 * math.cos(a), .5 * math.sin(a)) for a in np.linspace(a1, a0, 4)]; q = frente(shape('vf', [c], .04, M['luz'], .008, 1), Y + .05); q.location.z = 6.34; l.append(q); o.append(tube('vm', [(r * math.cos(a0 - .03), Y, 6.34 + r * math.sin(a0 - .03)) for r in (.45, 1.68)], .03, M['oro'], 5))
    o.append(tube('va', [(.47 * math.cos(a), Y, 6.34 + .47 * math.sin(a)) for a in np.linspace(0, pi, 20)], .035, M['oro'], 5)); o.append(frente(shape('ce', [[(.4 * math.cos(a), .4 * math.sin(a)) for a in np.linspace(0, pi, 16)]], .06, M['oro'], .02, 1), Y)); o[-1].location.z = 6.34
    for s in (-1, 1):
        for i, x in enumerate((2.9, 3.12, 3.34)):   # apliques de tres tubos
            h = (2.2, 3., 2.2)[i]; l.append(at(lathe('tl', [(0, -h / 2), (.075, -h / 2), (.075, h / 2), (0, h / 2)], M['luz'], 14), (s * x, Y - .4, 4.3)))
            for z in (-1, 1): o.append(at(lathe('tc', [(0, -.1), (.1, -.1), (.1, .1), (0, .1)], M['oro'], 14), (s * x, Y - .4, 4.3 + z * (h / 2 + .06))))
        o.append(box('tb', .8, .2, .16, M['oro'], .03, 2, (s * 3.12, Y - .3, 4.3))); o.append(box('jam', 1.3, .5, .9, M['marmol'], .04, 2, (s * 2.55, Y - .2, .45))); o.append(box('jm2', 1.34, .54, .06, M['oro'], .02, 1, (s * 2.55, Y - .2, .92)))
        for y in (-5.2, -7.4, -9.6): o.append(at(poste(M), (s * 2.3, y, 0), sc=1.15))
        for y in (-5.2, -7.4): o.append(tube('cr', [(s * 2.3, y - 2.2 * t, 1.15 - .36 * (1 - (2 * t - 1) ** 2)) for t in np.linspace(0, 1, 15)], .05, M['tela'], 6))
        o.append(tube('su', [(s * 1.5, Y - .3, .005), (s * 1.5, -16, .005)], .03, M['oro'], 3)); o.append(tube('su', [(s * 1.66, Y - .3, .005), (s * 1.66, -16, .005)], .014, M['oro'], 3))
    o.append(mesh('sue', [(-7, -17, 0), (7, -17, 0), (7, Y + .3, 0), (-7, Y + .3, 0)], [(0, 1, 2, 3)], M['losa'], False))
    # marquesina con bombillas
    z = 9.1; o.append(box('mq', 9.4, 7, .3, M['negro'], .03, 1, (0, Y - 3.5, z + .15)))
    for i in range(8): o.append(box('mv', .07, 7, .12, M['oro'], .01, 1, (-4.2 + 1.2 * i, Y - 3.5, z)))
    for j in range(7): o.append(box('mh', 9.4, .07, .12, M['oro'], .01, 1, (0, Y - .4 - 1.1 * j, z)))
    l.append(bolas('bb', [(-3.6 + 1.2 * i, Y - .95 - 1.1 * j, z - .08) for i in range(7) for j in range(6)], .12, M['bombilla'], 10, 6)); o.append(join('ap', [at(lathe('a', [(.12, 0), (.26, -.05), (.3, .0)], M['oro'], 16), (-3.6 + 1.2 * i, Y - .95 - 1.1 * j, z + .0)) for i in range(7) for j in range(6)]))
    return join('fachada', o), join('fac_luz', l)
def luces_fachada(f=1.):
    r = [area((-3.6 + 2.4 * i, -5.5 - 2.2 * j, 9.), (-3.6 + 2.4 * i, -5.5 - 2.2 * j, 0), .5, 130 * f, '#ffc680') for i in range(4) for j in range(3)] + [area((s * 3.12, -4.6, 4.3), (s * 2.6, -9, 3.), .7, 60 * f, '#ffc27a', 2.6) for s in (-1, 1)] + [area((0, -4.1, 7), (0, -9, 1), 2.6, 90 * f, '#ffce8c', 1.3)]; return r
def cartel(M, t, w, h, F, pend=False):
    """media marquesina con sus letras; origen en la esquina de arriba (de dentro). Bombillas aparte por material"""
    s = 1 if pend else -1; x0, x1 = (0, w) if pend else (-w, 0); r = .16; rr = lambda d: [(x + cx * (math.cos(a) - 1) * -0 + 0, z) for x, z, cx, a in ()]
    def rect(d): a0, a1, b0, b1, q = x0 - d, x1 + d, -h - d, d, r + d; return [(cx + q * math.cos(a), cz + q * math.sin(a)) for cx, cz, st in ((a1 - q, b1 - q, 0), (a0 + q, b1 - q, 1), (a0 + q, b0 + q, 2), (a1 - q, b0 + q, 3)) for a in np.linspace(st * pi / 2, st * pi / 2 + pi / 2, 7)]
    o = [frente(shape('pl', [rect(0)], .2, M['negro'], .02, 2), 0), tube('m1', [(x, -.1, z) for x, z in rect(-.0)], .05, M['oro'], 6, True), tube('m2', [(x, -.1, z) for x, z in rect(-.27)], .028, M['oro'], 5, True)]
    c = rect(-.135); d = [0]; [d.append(d[-1] + math.dist(c[i], c[(i + 1) % len(c)])) for i in range(len(c))]; n = round(d[-1] / .24); P2 = []
    for i in range(n):
        q = d[-1] * i / n; k = next(j for j in range(len(c)) if d[j + 1] >= q); u = (q - d[k]) / max(1e-6, d[k + 1] - d[k]); a, b = c[k], c[(k + 1) % len(c)]; P2.append((a[0] + (b[0] - a[0]) * u, -.13, a[1] + (b[1] - a[1]) * u))
    o.append(bolas('bb', P2, .058, M['bombilla'], 8, 5)); L_ = text('l', t, F, .16, M['letra'], .018, font(), 2); bpy.context.view_layer.update(); L_.data.materials.append(M['oro'])
    for p in L_.data.polygons: p.material_index = 0 if p.normal.z > .9 else 1
    xs = [v.co.x for v in L_.data.vertices]; ys = [v.co.y for v in L_.data.vertices]; L_.rotation_euler = (pi / 2, 0, 0); L_.location = ((x0 + x1) / 2 - (min(xs) + max(xs)) / 2, -.2, -h / 2 - (min(ys) + max(ys)) / 2 + (0 if not pend else .0)); print(t, 'ancho', max(xs) - min(xs), 'alto', max(ys) - min(ys)); o.append(L_)
    for x in (x0 + .5, x1 - .5): o.append(tube('cad', [(x, .0, -.02), (x, .0, .34)], .03, M['oro'], 5))
    return join('cartel', o)
# ------------------------------------------------------------------ luces por tramo
def luces(k, esp, f=1.):
    """las de un tramo; esp=-1 si va reflejado. Devuelve los objetos para encenderlos por capas"""
    o = []; y = 8 * k; o.append(point((0, y, 8.3), 950 * f, '#ffd6a0', .9)); o.append(point((0, y, 9.6), 500 * f, '#ffd6a0', .5))
    for s in (-1, 1):
        for d in (-1.9, 1.9): o.append(area((s * (W - .36), y + d, 3.5), (0, y + d, 3.0), .8, 120 * f, '#ffc684', 2.2))
        o.append(area((s * (W + 1.1), y, 9.3), (s * (W - .5), y, 7.2), 1.2, 280 * f, '#ffb06a')); o.append(area((s * (W - .42), y, 5.62), (0, y, 5.2), .12, 85 * f, '#ffcf90', 7.6))
    for a in (.35, .95, pi / 2, pi - .95, pi - .35): o.append(point((4.25 * math.cos(a), y - 4, ZV + 4.25 * math.sin(a)), 85 * f, '#ffcf90', .15))
    for d in (-2.05, .35, 2.75) if k < NB - 1 else (): o.append(area((esp * 3.3, y + d - .35, 1.9), (esp * 1.6, y + d - 1.8, 1.2), .8, 26 * f, '#ffe2b8'))
    return o
def emite(M, k):
    for n, e in (('bombilla', 14), ('luz', 3.2), ('pantalla', 2.5), ('neon', 8), ('letra', 1.6)): b = M[n].node_tree.nodes.get('Principled BSDF'); b.inputs['Emission Color'].default_value = b.inputs['Base Color'].default_value; b.inputs['Emission Strength'].default_value = e * k
def repite(o, ks):
    r = []
    for k in ks: q = bpy.data.objects.new(o.name, o.data); bpy.context.scene.collection.objects.link(q); q.location = (0, 8 * k, 0); q.scale = (-1 if k % 2 else 1, 1, 1); r.append(q)
    return r
def monta(M, ks=range(NB), ar=True):
    G, V, J = tramo(M); print('grande', len(G.data.polygons), 'menudo', len(V.data.polygons), 'juego', len(J.data.polygons)); repite(G, [k for k in ks if k]); repite(V, [k for k in ks if k]); repite(J, [k for k in ks if 0 < k < NB - 1]); p = plato(M); A = arana(M) if ar else None
    for k in ks:
        e = -1 if k % 2 else 1; luces(k, e)
        if k < NB - 1: dup(p, (-3.55 * e, 8 * k - 1.15, 1.36))
        if ar and k < NB - 1: dup(A, (0, 8 * k, 11.2))
    bpy.data.objects.remove(p); ar and bpy.data.objects.remove(A); return G, V, J
# ------------------------------------------------------------------ cocer la luz
def orienta(o):
    """las superficies abiertas miran al pasillo; las cerradas, hacia fuera. Se decide sobre una copia soldada, porque las curvas convertidas traen las tapas sueltas"""
    b = bmesh.new(); b.from_mesh(o.data); k = b.faces.layers.int.new('k'); b.faces.ensure_lookup_table(); M = o.matrix_world; R = M.to_3x3(); fl = R.determinant() < 0
    for i, f in enumerate(b.faces): f[k] = i
    c = b.copy(); bmesh.ops.remove_doubles(c, verts=c.verts, dist=2e-4); bmesh.ops.recalc_face_normals(c, faces=c.faces); c.normal_update(); k2 = c.faces.layers.int['k']; ve = set(); bien = {}
    for f0 in c.faces:
        if f0 in ve: continue
        st, isla = [f0], []; ve.add(f0)
        while st:
            f = st.pop(); isla.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in ve: ve.add(g); st.append(g)
        ab = any(e.is_boundary for f in isla for e in f.edges); A = sum(f.calc_area() for f in isla) or 1; c0 = sum((f.calc_center_median() * f.calc_area() for f in isla), Vector()) / A; t = 0
        for f in isla:
            m = f.calc_center_median()
            if ab: w = M @ m; t += f.calc_area() * (R @ f.normal).normalized().dot((Vector((0, w.y, min(max(w.z, 1.2), ZV))) - w).normalized())
            else: t += f.calc_area() * f.normal.dot(m - c0)
        for f in isla: bien[f[k2]] = f.normal.copy() * (1 if t >= 0 else -1)
    b.normal_update(); bmesh.ops.reverse_faces(b, faces=[f for i, f in enumerate(b.faces) if i in bien and f.normal.dot(bien[i]) < 0]); b.faces.layers.int.remove(b.faces.layers.int['k']); b.to_mesh(o.data); b.free(); c.free(); return o
_join = join
def join(name, obs, keep=False):
    if name in ('grande', 'menudo', 'juego', 'maquina'): bpy.context.view_layer.update(); [orienta(q) for q in {id(q.data): q for q in obs}.values() if q.data.users == 1]
    return _join(name, obs, keep)
def difuso(M):
    for m in M.values(): b = m.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = 0; b.inputs['Coat Weight'].default_value = 0; b.inputs['Sheen Weight'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .2; b.inputs['Emission Strength'].default_value = 0
def cuece(o, n, mapa=None):
    """luz sin color. mapa=tamaño para el mapa en imagen; si no, en las esquinas"""
    s = bpy.context.scene; s.cycles.samples = n; s.cycles.max_bounces = 5; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    if mapa: return bake(o, mapa, 'DIFFUSE', n, 10, 'LM', pass_filter={'DIRECT', 'INDIRECT'})[..., :3]
    d = o.data; [d.color_attributes.remove(c) for c in list(d.color_attributes)]; c = d.color_attributes.new('L', 'FLOAT_COLOR', 'CORNER'); d.color_attributes.active_color = c; bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS', pass_filter={'DIRECT', 'INDIRECT'}); a = np.empty(len(d.loops) * 4, np.float32); d.color_attributes['L'].data.foreach_get('color', a); return a.reshape(-1, 4)[:, :3].copy()
def capa(todas, on):
    for q in todas: q.hide_render = q not in on
def luces_maquina(f=1.):
    """lo que alumbra la máquina a la sala"""
    r = [area((0, YM - .2, (a + b) / 2), (0, YM - 8, (a + b) / 2 - 2.5), 4.4, (150 if i == 0 else 62) * f, '#ffdca6', b - a) for i, (a, b) in enumerate(VENT)]; r += [area((s * 2.85, YM - .3, 5.6), (s * 2.2, YM - 9, 3.5), .3, 210 * f, '#ff9a4a', 9) for s in (-1, 1)]; r.append(area((0, YM - .8, 11.8), (0, YM - 9, 7), 6.4, 330 * f, '#ffd79a', 1.4)); return r
def ventanal(f=1.): return [area((0, YM + 1.35, 13.2), (0, YM - 6, 9), 8, 900 * f, '#ffcf8c', 3.4), area((0, YM - 3, 10.6), (0, YM - 1, 0), 3, 260 * f, '#ffd6a0')]
if __name__ == '__main__':
    modo = sys.argv[1]; s = reset(24); world('#0a1420', .25); M = mats(); M['cristal'] = mat('cristal', '#fff4e0', .03, 0, spec=1.); M['cristal'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .4; M['neon'] = mat('neon', '#ff7a3a', .2); M['letra'] = mat('letra', '#fff3da', .3)
    def fin():
        a, b = maquina(M); a.location.y = b.location.y = YM; q = palanca(M); q.location = (MX + .18, YM + .62, 5.2); c = cartel(M, 'Bank', 3.35, 1.62, 1.74); c.location = (0.0, YM - .42, 12.55); d = cartel(M, 'Rupt', 3.35, 1.62, 1.74, True); d.location = (0.06, YM - .42, 12.55); d.rotation_euler = (0, .13, 0); print('maquina', len(a.data.polygons), len(b.data.polygons)); return a, b, q, c, d
    if modo == 'prueba':
        cam = sys.argv[2]; cam == 'puerta' and (setattr(sys.modules[__name__], 'NB', 1)); n = int(sys.argv[3]) if len(sys.argv) > 3 else 16; w, h = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (430, 840); monta(M, (2, 3, 4) if cam == 'fondo' else range(NB))
        if cam == 'puerta': fachada(M); at(hoja(M, -1), (-1.7, -4, 0)); at(hoja(M, 1), (1.7, -4, 0)); luces_fachada()
        else: fin()
        emite(M, .6); p, t, f = CAMS[cam]; camera(p, t, f); shot(TALLER + f'cas_{cam}.jpg', w, h, n, 1.0)
    if modo == 'luz':   # luz [muestras] [tamaño]
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 48; T = int(sys.argv[3]) if len(sys.argv) > 3 else 1024; world('#000000', 0); G, V, J = tramo(M); difuso(M); unwrap(G, .004, 60, 'LM'); np.save(TALLER + 'cas_uv.npy', np.array([tuple(u.uv) for u in G.data.uv_layers['LM'].data], np.float32))
        ks = (-2, -1, 1, 2); repite(G, ks); repite(V, ks); R = repite(J, ks); LS = {k: luces(k, -1 if k % 2 else 1) for k in (-1, 0, 1)}; todas = sum(LS.values(), []); out = {}
        for c, k in enumerate((0, -1, 1)):   # suya, la de atrás, la de delante
            capa(todas, LS[k]); t = n if c == 0 else n * 2 // 3
            for nm, o, mp in (('g', G, T), ('v', V, 0), ('j', J, 0)): out[f'{nm}{c}'] = cuece(o, t, mp); print('cocido', nm, c, out[f'{nm}{c}'].max(), out[f'{nm}{c}'].mean(), flush=True)
        # último tramo: sin mesas, con la pared del fondo y la máquina
        for q in R[2:] + [J]: q.hide_render = True
        for q in todas: bpy.data.objects.remove(q)
        for q in list(bpy.context.scene.objects):
            if q.name.startswith(('grande', 'menudo')) and q.location.y > 1: q.hide_render = True
        a, b = maquina(M); difuso(M); a.location.y = b.location.y = YM - 32; b.hide_render = True; L4 = luces(0, 1)[2:]; [bpy.data.objects.remove(q) for q in L4[-3:]]; L4 = L4[:-3]; Lm, Lv = luces_maquina(), ventanal()
        for q in Lm + Lv: q.location.y -= 32
        L3 = luces(-1, -1); todas = L4 + Lm + Lv + L3
        for c, on in enumerate((L4 + Lv, L3, Lm)):
            capa(todas, on); t = n if c != 1 else n * 2 // 3
            for nm, o, mp in (('gf', G, T), ('vf', V, 0)): out[f'{nm}{c}'] = cuece(o, t, mp); print('cocido', nm, c, out[f'{nm}{c}'].max(), out[f'{nm}{c}'].mean(), flush=True)
        np.savez(TALLER + 'cas_luz.npz', **out)
    if modo == 'fondo':   # fondo [muestras] [ancho]: dos luces
        n = int(sys.argv[2]); w = int(sys.argv[3]); monta(M, (2, 3, 4), False); [bpy.data.objects.remove(q) for q in list(bpy.context.scene.objects) if q.type == 'LIGHT']; a, b = maquina(M); a.location.y = b.location.y = YM; b.visible_camera = False; c = cartel(M, 'Bank', 3.35, 1.62, 1.74); c.location = (0, YM - .42, 12.55); d = cartel(M, 'Rupt', 3.35, 1.62, 1.74, True); d.location = (.06, YM - .42, 12.55); c.visible_camera = d.visible_camera = False; c.visible_shadow = d.visible_shadow = False
        A = luces(2, 1) + luces(3, -1) + luces(4, 1)[2:] + ventanal(); B = luces_maquina(); world('#000000', 0); p, t, f = CAMS['fondo']; camera(p, t, f)
        for i, (on, e) in enumerate(((A, dict(bombilla=0, luz=1.2, neon=0, letra=0, pantalla=1.)), (B, dict(bombilla=9, luz=0, neon=6, letra=1.2, pantalla=0)))):
            capa(A + B, on)
            for k, v in e.items(): q = M[k].node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = q.inputs['Base Color'].default_value; q.inputs['Emission Strength'].default_value = v
            np.save(TALLER + f'cas_fondo{i}.npy', grab(w, round(w * 1.6), n)); print('fondo', i, flush=True)
    if modo == 'puerta':
        n = int(sys.argv[2]); w = int(sys.argv[3]); world('#0a1420', .12); a, b = fachada(M); q = [at(hoja(M, -1), (-1.7, -4, 0)), at(hoja(M, 1), (1.7, -4, 0))]; luces_fachada(); area((-3.5, -13, 7.5), (0, -4, 3.3), 3.2, 420, '#ffd9a0'); area((4, -12.5, 1.6), (0, -4, 3.3), 2.4, 110, '#6f97c8'); b.visible_camera = False
        for k, v in dict(bombilla=9, luz=2.4).items(): z = M[k].node_tree.nodes['Principled BSDF']; z.inputs['Emission Color'].default_value = z.inputs['Base Color'].default_value; z.inputs['Emission Strength'].default_value = v
        camera((0, -13.2, 1.5), (0, -4, 2.9), 84); np.save(TALLER + 'cas_puerta0.npy', grab(w, round(w * 1.6), n)); print('fachada', flush=True); camera((0, -13.2, 1.5), (0, -4, 3.1), 40); np.save(TALLER + 'cas_puerta1.npy', grab(round(w * .9), round(w * 1.5), n))
    if modo == 'env':
        monta(M, (-1, 0, 1, 2, 3), False); emite(M, .8)
        for y in (-12.3, 28.3): q = mesh('tapa', [(x, y, z) for x, z in [(-W, 0), (W, 0)] + arco(W, ZV)], [tuple(range(27))], M['papel'], False); area((0, y + (2 if y < 0 else -2), 7), (0, y, 5), 5, 420, '#ffc27a', 9)
        bpy.context.scene.cycles.max_bounces = 4; camera(P(0, 2.4, -8), P(0, 2.4, -9), pano=True); a = grab(1024, 512, 48); save(a, IMG + 'casino_env.jpg', .55, q=90)
    if modo == 'piezas':
        KL = 3.; z = np.load(TALLER + 'cas_luz.npz'); lum = lambda a: a[..., 0] * .3 + a[..., 1] * .5 + a[..., 2] * .2; enc = lambda a: np.sqrt(np.clip(a / KL, 0, 1)); from PIL import Image; import pyoidn
        for f, nm in (('g', 'casino_luz'), ('gf', 'casino_luzf')):
            t = [pyoidn.denoise(np.ascontiguousarray(z[f'{f}{c}'], np.float32), hdr=True, filter_type='RTLightmap') for c in range(3)]; im = Image.fromarray((np.concatenate([enc(lum(a)) for a in t], 1) * 255 + .5 + np.random.rand(t[0].shape[0], t[0].shape[1] * 3) * .6 - .3).clip(0, 255).astype(np.uint8)).convert('RGB'); im.save(IMG + nm + '.webp', quality=86, method=6); print(nm, im.size, os.path.getsize(IMG + nm + '.webp') // 1024, 'KB')
        G, V, J = tramo(M); G.data.uv_layers.new(name='LM'); G.data.uv_layers['LM'].data.foreach_set('uv', np.load(TALLER + 'cas_uv.npy').ravel()); pk = lambda f: np.stack([enc(lum(z[f'{f}{c}'])) for c in range(3)], 1)
        pieza(IMG + 'casino_g.pza', G, False, uv='LM'); pieza(IMG + 'casino_v.pza', V, False, luz=[pk('v'), pk('vf')]); pieza(IMG + 'casino_j.pza', J, False, luz=[pk('j')])
        world('#ffffff', 1); pieza(IMG + 'casino_plato.pza', plato(M), True, 24, .6); pieza(IMG + 'casino_arana.pza', arana(M), False); pieza(IMG + 'casino_moneda.pza', moneda(M), True, 32, .1); a, b, q, c, d = fin(); a.location.y = b.location.y = 0; pieza(IMG + 'casino_maquina.pza', a, False, dec=.22); pieza(IMG + 'casino_maqluz.pza', b, False)
        for o, nm in ((q, 'palanca'), (c, 'bank'), (d, 'rupt')): o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); bpy.context.view_layer.update(); pieza(IMG + f'casino_{nm}.pza', o, True, 32, .4)
        a, b = fachada(M); pieza(IMG + 'casino_fachada.pza', a, False, dec=.35); pieza(IMG + 'casino_facluz.pza', b, False); [pieza(IMG + f'casino_hoja{i}.pza', hoja(M, k), False) for i, k in enumerate((-1, 1))]
    if modo == 'pega':
        from PIL import Image
        for a, n in (('cas_fondo0', 'casino_fondo'), ('cas_fondo1', 'casino_fondo2'), ('cas_puerta0', 'casino_puerta'), ('cas_puerta1', 'casino_hojas')):
            if os.path.exists(TALLER + a + '.npy'): q = np.sqrt(np.clip(np.load(TALLER + a + '.npy')[..., :3] / 4., 0, 1)); im = Image.fromarray((q * 255 + .5 + (np.random.rand(*q.shape) - .5) * .8).clip(0, 255).astype(np.uint8)); im.save(IMG + n + '.webp', quality=84, method=6); print(n, im.size, os.path.getsize(IMG + n + '.webp') // 1024, 'KB')
