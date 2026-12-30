"""Pararrayos: diez edificios con sus azoteas, la antena y el gallo.  python3 pararrayos.py piezas|vista"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'juego', 'img', ''); R = random.Random(21)
COL = dict(piedra='#b9a88c', piedra2='#8f8474', ladrillo='#7a3a2a', ladrillo2='#94523a', cal='#d9d2c4', azul='#41586b', pizarra='#3a4250', zinc='#8c97a3', teja='#a5492c', madera='#6b4a30', cobre='#4f9c86', oro='#d8a33f', hierro='#22262c', gris='#5d636b', verde='#3f7a3a', verde2='#6aa24a', rojo='#b3261e', blanco='#eee9df', crema='#e6d2a4', vidrio='#1b2530', luzA='#ffb454', luzB='#ffd98a', luzC='#a9d2ff', neon='#ff3b2e', asfalto='#3b3d42', rosa='#c98b84')
g = {}; W = 1.12
def B(o, m, x, y, z, sx, sy, sz, ry=0, bev=0): o.append(box('b', sx, sz, sy, g[m], bev, 2, loc=P(x, y, z), rot=(0, 0, ry)))   # medidas en ejes del juego
def L(o, m, prof, x, y, z, n=14, rot=None): q = lathe('l', prof, g[m], n); at(q, P(x, y, z), rot or (0, 0, 0)); o.append(q)
def T(o, m, pts, r, n=6): o.append(tube('t', [P(*p) for p in pts], r, g[m], n))
def cara(k, u, y, d):   # punto de la fachada k (0 delante, 1 derecha, 2 detras, 3 izquierda), a d del centro
    return ((u, y, d), (d, y, -u), (-u, y, -d), (-d, y, u))[k]
def ventanas(o, nx, y0, y1, ny, w=.13, h=.2, d=W / 2, marco='blanco', lit=.5, ancho=None, balcon=0, arco=0, lados=(0, 1, 2, 3)):
    ancho = ancho or d * 2 - .16
    for k in lados:
        for j in range(ny):
            for i in range(nx):
                u = (i - (nx - 1) / 2) * ancho / nx; y = y0 + (j + .5) * (y1 - y0) / ny; x, _, z = cara(k, u, y, d); s = k % 2; on = R.random() < lit; m = R.choice(['luzA', 'luzA', 'luzB', 'luzB', 'luzC']) if on else 'vidrio'; f = lambda a, b, c: (c, b, a) if s else (a, b, c)
                q = lambda mm, yy, a, b, c, e=0: B(o, mm, *(cara(k, u, yy, d + e)), *f(a, b, c)); q(m, y, w, h, .02, .0); q(marco, y + h / 2 + .012, w + .05, .024, .05); q(marco, y - h / 2 - .012, w + .06, .024, .07)
                for a in (-1, 1): X = cara(k, u + a * (w / 2 + .01), y, d); B(o, marco, *X, *f(.02, h, .04))
                q(marco, y, .012, h, .034)
                if on and R.random() < .3: q('crema' if R.random() < .6 else 'rosa', y + h * .22, w * .96, h * .4, .028)
                if balcon and (j in balcon if hasattr(balcon, '__iter__') else j % balcon == 0):
                    q('piedra2', y - h / 2 - .03, w + .12, .03, .16, .05); q('hierro', y - h / 2 + .085, w + .12, .012, .012, .125); 
                    for a in range(5): X = cara(k, u + (a - 2) * (w + .1) / 4, y - h / 2 + .03, d + .125); B(o, 'hierro', *X, .01, .1, .01)
def cornisa(o, y, m, d=W / 2, e=.06, h=.05): B(o, m, 0, y, 0, d * 2 + e * 2, h, d * 2 + e * 2); B(o, m, 0, y - h * .8, 0, d * 2 + e, h * .6, d * 2 + e)
def pretil(o, y, m, d=W / 2, h=.11, t=.05):
    for k in range(4): x, _, z = cara(k, 0, 0, d - t / 2); B(o, m, x, y + h / 2, z, *((t, h, d * 2) if k % 2 else (d * 2, h, t)))
    for k in range(4): x, _, z = cara(k, 0, 0, d - t / 2); B(o, 'piedra', x, y + h + .008, z, *((t + .03, .018, d * 2 + .03) if k % 2 else (d * 2 + .03, .018, t + .03)))
def chimenea(o, x, y, z, m='ladrillo2', n=2, h=.26, ry=0):
    c, s = math.cos(ry), math.sin(ry); B(o, m, x, y + h / 2, z, .1 * n + .02, h, .11, ry); B(o, 'piedra2', x, y + h, z, .1 * n + .06, .025, .15, ry)
    for i in range(n): u = (i - (n - 1) / 2) * .1; L(o, 'teja', [(0, 0), (.032, 0), (.026, .08), (.034, .085), (.034, .1), (0, .1)], x + u * c, y + h + .01, z - u * s, 9)
def aire(o, x, y, z, ry=0): B(o, 'gris', x, y + .07, z, .2, .13, .15, ry); L(o, 'hierro', [(0, .0), (.055, .0), (.06, .012), (.045, .016), (0, .016)], x, y + .137, z, 12)
def tv(o, x, y, z, h=.34, a=0):
    T(o, 'hierro', [(x, y, z), (x, y + h, z)], .008, 4); c, s = math.cos(a), math.sin(a)
    for k in range(4): u = -.07 + k * .045; w = .09 - k * .014; T(o, 'hierro', [(x + u * c - w * s, y + h - .01, z + u * s + w * c), (x + u * c + w * s, y + h - .01, z + u * s - w * c)], .006, 4)
    T(o, 'hierro', [(x - .08 * c, y + h - .01, z - .08 * s), (x + .08 * c, y + h - .01, z + .08 * s)], .006, 4)
def maceta(o, x, y, z, r=.05): L(o, 'teja', [(0, 0), (r * .7, 0), (r, r * 1.3), (r * .85, r * 1.3), (0, r * 1.2)], x, y, z, 9); [L(o, 'verde' if k % 2 else 'verde2', [(0, 0), (r * .9, r * .5), (r * .7, r * 1.3), (0, r * 1.7)], x + R.uniform(-1, 1) * r * .5, y + r * (1 + .4 * k), z + R.uniform(-1, 1) * r * .5, 7) for k in range(3)]
def peana(o, y): L(o, 'gris', [(0, 0), (.2, 0), (.2, .03), (.17, .045), (0, .045)], 0, y, 0, 20)
def mansarda():
    o = []; H = 2.0; B(o, 'piedra', 0, H / 2, 0, W, H, W); B(o, 'piedra2', 0, .16, 0, W + .05, .32, W + .05); ventanas(o, 4, .4, H - .06, 4, .12, .25, balcon=(1, 3), lit=.5); cornisa(o, H, 'piedra')
    for y in (.38, 1.18): B(o, 'piedra2', 0, y, 0, W + .04, .03, W + .04)
    d = W / 2; v = [P(x * d, H + .02, z * d) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [P(x * d * .8, H + .42, z * d * .8) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o.append(mesh('m', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], g['pizarra'], False))
    for k in range(4):
        for u in (-.27, .27):
            x, y, z = cara(k, u, H + .2, d * .97); s = k % 2; f = lambda a, b, c: (c, b, a) if s else (a, b, c); B(o, 'piedra', x, y, z, *f(.2, .26, .16)); X = cara(k, u, H + .2, d * .97 + .082); B(o, R.choice(['luzA', 'luzB', 'vidrio']), *X, *f(.12, .18, .012)); X = cara(k, u, H + .345, d * .97); B(o, 'zinc', *X, *f(.24, .03, .2)); X = cara(k, u, H + .2, d * .97 + .086); B(o, 'blanco', *X, *f(.012, .18, .012))
    y = H + .42; B(o, 'zinc', 0, y + .015, 0, d * 1.66, .035, d * 1.66)
    for i in range(6): B(o, 'pizarra', (i - 2.5) * .15, y + .037, 0, .012, .012, d * 1.6)
    chimenea(o, -.32, y, -.28, n=3); chimenea(o, .3, y, .3, n=3); chimenea(o, .34, y, -.3, n=2, h=.2, ry=pi / 2); tv(o, -.3, y, .28, a=.6); peana(o, y + .03); return o, y + .075
def ladrillo():
    o = []; H = 2.45; B(o, 'ladrillo', 0, H / 2, 0, W, H, W); ventanas(o, 4, .36, H - .16, 5, .13, .23, marco='piedra2', lit=.42); cornisa(o, H - .03, 'ladrillo2', e=.09, h=.07)
    for i in range(12): [B(o, 'ladrillo2', *cara(k, (i - 5.5) * .092, H - .13, W / 2 + .02), .035, .07, .035) for k in range(4)]
    B(o, 'asfalto', 0, H + .01, 0, W, .03, W); pretil(o, H + .02, 'ladrillo')
    for j in range(4):  # escalera de incendios
        y = .5 + j * .45; B(o, 'hierro', .1, y, W / 2 + .1, .66, .014, .17); T(o, 'hierro', [(-.23, y + .12, W / 2 + .185), (.43, y + .12, W / 2 + .185)], .007, 4)
        for i in range(8): T(o, 'hierro', [(-.23 + i * .094, y, W / 2 + .185), (-.23 + i * .094, y + .12, W / 2 + .185)], .005, 3)
        if j < 3: a = 1 if j % 2 else -1; [T(o, 'hierro', [(.1 - a * .24, y, W / 2 + q), (.1 + a * .24, y + .45, W / 2 + q)], .009, 4) for q in (.06, .14)]; [B(o, 'hierro', .1 + a * (-.24 + .48 * (i + .5) / 8), y + .45 * (i + .5) / 8, W / 2 + .1, .045, .008, .08) for i in range(8)]
    y = H + .02; x, z = -.3, -.28   # deposito de agua
    for a in range(4): b = a * pi / 2 + .78; T(o, 'hierro', [(x + .17 * math.cos(b), y, z + .17 * math.sin(b)), (x + .14 * math.cos(b), y + .3, z + .14 * math.sin(b))], .014, 5)
    L(o, 'madera', [(0, .3), (.2, .3), (.205, .32), (.195, .7), (0, .7)], x, y, z, 20); [L(o, 'hierro', [(.2, h), (.21, h + .006), (.2, h + .012)], x, y, z, 20) for h in (.36, .47, .58, .66)]; L(o, 'zinc', [(.235, .69), (.12, .8), (0, .88)], x, y, z, 20)
    B(o, 'ladrillo2', .32, y + .15, -.3, .3, .3, .28); B(o, 'zinc', .32, y + .31, -.3, .36, .025, .34); B(o, 'madera', .32, y + .11, -.155, .12, .22, .012); B(o, 'luzB', .32, y + .26, -.15, .05, .03, .02); aire(o, .33, y, .3); aire(o, -.33, y, .32, .4); peana(o, y); return o, y + .045
def deco():
    o = []; H = 2.5; B(o, 'crema', 0, .95, 0, W, 1.9, W); B(o, 'crema', 0, 2.1, 0, W * .8, .5, W * .8); B(o, 'crema', 0, H + .1, 0, W * .6, .4, W * .6); ventanas(o, 5, .32, 1.84, 5, .1, .2, marco='piedra2', lit=.55); ventanas(o, 3, 1.95, 2.32, 1, .12, .24, d=W * .4, marco='piedra2', lit=.8)
    for k in range(4):
        for i in range(6): u = (i - 2.5) * W / 5.2; x, _, z = cara(k, u, 0, W / 2 + .025); B(o, 'piedra', x, .98, z, .05, 1.96, .05); L(o, 'oro', [(0, 0), (.03, .01), (.012, .07), (0, .1)], x, 1.96, z, 6)
        for i in range(4): u = (i - 1.5) * .24; x, _, z = cara(k, u, 0, W * .4 + .02); B(o, 'piedra', x, 2.14, z, .04, .56, .04)
        x, _, z = cara(k, 0, 0, W * .3 + .01); s = k % 2
        for i in range(5): h = .34 - abs(i - 2) * .08; X = cara(k, (i - 2) * .075, H + .1 + h / 2 - .1, W * .3 + .012); B(o, 'oro' if i % 2 == 0 else 'luzA', *X, *((.02, h, .05) if s else (.05, h, .02)))
    for x in (-1, 1):
        for z in (-1, 1): L(o, 'cobre', [(0, 0), (.08, 0), (.08, .04), (.05, .06), (.05, .16), (.07, .18), (0, .28)], x * W * .43, 1.9, z * W * .43, 10); L(o, 'luzB', [(.052, .07), (.052, .15)], x * W * .43, 1.9, z * W * .43, 10)
    y = H + .3; B(o, 'cobre', 0, y + .02, 0, W * .5, .04, W * .5); B(o, 'cobre', 0, y + .07, 0, W * .38, .06, W * .38); peana(o, y + .1); return o, y + .145
def azotea():
    o = []; H = 1.75; B(o, 'cal', 0, H / 2, 0, W, H, W); B(o, 'azul', 0, .14, 0, W + .02, .28, W + .02); ventanas(o, 3, .34, H - .05, 3, .15, .24, marco='azul', lit=.5, balcon=2); B(o, 'teja', 0, H + .01, 0, W, .03, W); y = H + .025; pretil(o, y, 'cal', h=.13)
    for i in range(9): [B(o, 'rosa' if (i + j) % 2 else 'teja', (i - 4) * .11, y + .004, (j - 4) * .11, .105, .006, .105) for j in range(9)]
    for z in (-.36, -.24):   # tendedero
        T(o, 'hierro', [(-.46, y, z), (-.46, y + .34, z)], .009, 4); T(o, 'hierro', [(.12, y, z), (.12, y + .34, z)], .009, 4); T(o, 'blanco', [(-.46 + .058 * i, y + .33 - .03 * math.sin(i / 10 * pi), z) for i in range(11)], .004, 3)
        x = -.42
        while x < .02: w = R.uniform(.07, .14); h = R.uniform(.12, .22); m = R.choice(['blanco', 'rosa', 'crema', 'azul', 'rojo']); o.append(mesh('ropa', [P(x + w * a, y + .315 - .03 * math.sin((x + w * a + .46) / .58 * pi) - h * b, z + .018 * math.sin(a * 9 + b * 3) * (b > 0)) for b in (0, .5, 1) for a in (0, .33, .66, 1)], [(4 * j + i, 4 * j + i + 1, 4 * j + i + 5, 4 * j + i + 4) for j in range(2) for i in range(3)], g[m], True, None)); x += w + .02
    for x, z in ((.44, .44), (.3, .46), (.46, .3), (-.46, .46), (-.46, .32), (.46, -.44)): maceta(o, x, y, z, R.uniform(.04, .06))
    T(o, 'madera', [(.3, y, -.02), (.3, y + .36, -.02)], .012, 5); L(o, 'rojo', [(.21, 0), (.12, .07), (0, .11)], .3, y + .28, -.02, 8); L(o, 'blanco', [(0, .15), (.1, .15), (.1, .165), (0, .165)], .3, y, -.02, 14); B(o, 'cal', -.33, y + .13, .3, .26, .26, .24); B(o, 'teja', -.33, y + .27, .3, .31, .025, .29); B(o, 'azul', -.195, y + .1, .3, .012, .19, .1); tv(o, -.33, y + .27, .3, .3, 1.1); peana(o, y); return o, y + .045
def cupula():
    o = []; H = 2.05; B(o, 'piedra', 0, H / 2, 0, W, H, W); B(o, 'piedra2', 0, .18, 0, W + .06, .36, W + .06); ventanas(o, 3, .42, H - .08, 3, .15, .32, marco='piedra2', lit=.55, balcon=(1,)); cornisa(o, H, 'piedra', e=.08); y = H + .02; B(o, 'zinc', 0, y + .01, 0, W, .03, W)
    for k in range(4):
        for i in range(9): X = cara(k, (i - 4) * .125, y + .05, W / 2 - .02); L(o, 'piedra', [(0, 0), (.022, 0), (.012, .03), (.024, .06), (.012, .09), (.022, .1), (0, .1)], X[0], y + .02, X[2], 7)
        X = cara(k, 0, 0, W / 2 - .02); B(o, 'piedra', X[0], y + .13, X[2], *((.05, .025, W) if k % 2 else (W, .025, .05)))
    L(o, 'piedra', [(0, 0), (.42, 0), (.42, .05), (.38, .07), (.38, .32), (.43, .34), (.43, .38), (0, .38)], 0, y, 0, 32)
    for i in range(12): a = i / 12 * 2 * pi; B(o, 'luzA' if i % 3 else 'vidrio', .383 * math.cos(a), y + .19, -.383 * math.sin(a), .012, .17, .08, a); b = a + pi / 12; L(o, 'piedra', [(0, .06), (.022, .06), (.018, .3), (.026, .33), (0, .33)], .4 * math.cos(b), y, -.4 * math.sin(b), 7)
    q = lathe('cup', smooth_prof([(.42, .38), (.415, .46), (.38, .58), (.3, .7), (.18, .78), (.09, .81), (0, .81)], 3), g['cobre'], 48, flute=(16, .05)); at(q, P(0, y, 0)); o.append(q)
    for i in range(8): a = i / 8 * 2 * pi; T(o, 'oro', [(r * 1.015 * math.cos(a), y + z + .004, r * 1.015 * math.sin(a)) for r, z in ((.418, .4), (.4, .52), (.33, .66), (.2, .77), (.1, .81))], .009, 5)
    L(o, 'piedra', [(0, .79), (.11, .79), (.11, .83), (.08, .84), (.08, .97), (.12, .985), (.12, 1.0), (0, 1.0)], 0, y, 0, 16); [L(o, 'luzB', [(0, .85), (.014, .85), (.014, .96), (0, .96)], .078 * math.cos(a), y, .078 * math.sin(a), 6) for a in np.linspace(0, 2 * pi, 7)[:-1]]; L(o, 'cobre', [(.12, 1.0), (.1, 1.06), (.05, 1.1), (0, 1.11)], 0, y, 0, 16); return o, y + 1.1
def hotel():
    o = []; H = 2.25; B(o, 'azul', 0, H / 2, 0, W, H, W); ventanas(o, 4, .42, H - .06, 5, .14, .2, marco='crema', lit=.62); B(o, 'crema', 0, .36, 0, W + .06, .04, W + .06); cornisa(o, H, 'crema', e=.05); B(o, 'rojo', 0, .3, W / 2 + .12, .5, .03, .24); [T(o, 'oro', [(x, 0, W / 2 + .22), (x, .3, W / 2 + .22)], .012, 6) for x in (-.22, .22)]; B(o, 'luzB', 0, .13, W / 2 + .005, .26, .24, .02); y = H + .025; B(o, 'asfalto', 0, y, 0, W, .02, W); pretil(o, y, 'azul', h=.08)
    for x in np.linspace(-.44, .44, 6): T(o, 'hierro', [(x, y, .42), (x, y + .5, .42)], .01, 4); T(o, 'hierro', [(x, y + .42, .42), (x, y, .24)], .008, 4)
    for h in (.12, .46): T(o, 'hierro', [(-.46, y + h, .42), (.46, y + h, .42)], .01, 4)
    for i, c in enumerate('HOTEL'):
        for m, d, s in (('hierro', .0, .30), ('neon', .02, .255)): t = text('n', c, s, .02, g[m], .004, font(), 1); t.matrix_world = Matrix.Translation(P((i - 2) * .175, y + .29, .45 + d)) @ Matrix.Rotation(pi / 2, 4, 'X'); o.append(t)
        t = text('n', c, .255, .02, g['neon'], .004, font(), 1); t.matrix_world = Matrix.Translation(P((i - 2) * .175, y + .29, .40)) @ Matrix.Rotation(pi, 4, 'Z') @ Matrix.Rotation(pi / 2, 4, 'X'); o.append(t)
    aire(o, -.36, y, -.36); aire(o, -.36, y, -.12, pi / 2); T(o, 'zinc', [(.38, y + .06, -.42), (.38, y + .06, .1), (.38, y + .22, .14)], .045, 8); L(o, 'zinc', [(0, 0), (.07, .0), (.07, .1), (.09, .12), (0, .17)], .38, y + .2, .14, 12); B(o, 'cal', .02, y + .11, -.38, .3, .22, .2); B(o, 'madera', .02, y + .09, -.275, .1, .17, .012); tv(o, .1, y + .22, -.38, .3, .3); peana(o, y); return o, y + .045
def invernadero():
    o = []; H = 1.9; B(o, 'ladrillo2', 0, H / 2, 0, W, H, W); ventanas(o, 3, .2, H - .08, 3, .2, .32, marco='hierro', lit=.55); [B(o, 'piedra2', *cara(k, (i - 1.5) * .36, H / 2, W / 2 + .015), .06, H, .06) for k in range(4) for i in range(4)]; cornisa(o, H, 'piedra2', e=.05); y = H + .025; B(o, 'gris', 0, y, 0, W, .02, W); pretil(o, y, 'ladrillo2', h=.07); d = .43
    for x in np.linspace(-d, d, 7):
        for z in (-d, d): T(o, 'blanco', [(x, y, z), (x, y + .26, z), (x, y + .48, 0)], .011, 4)
    for z in np.linspace(-d, d, 6):
        for x in (-d, d): T(o, 'blanco', [(x, y, z), (x, y + .26 + .22 * (1 - abs(z) / d), z)], .01, 4)
    for h, q in ((.26, d), (.13, d), (.37, d / 2)): [T(o, 'blanco', [(-d, y + h, s * q), (d, y + h, s * q)], .009, 4) for s in (-1, 1)]
    T(o, 'blanco', [(-d, y + .485, 0), (d, y + .485, 0)], .016, 5); B(o, 'luzB', 0, y + .02, 0, d * 1.9, .015, d * 1.9)
    for i in range(26): x, z = R.uniform(-.38, .38), R.uniform(-.37, .37); h = R.uniform(.08, .2) + .1 * (1 - abs(z) / d); [L(o, R.choice(['verde', 'verde2', 'verde2']), [(0, 0), (.05, .03), (.03, h * .7), (0, h)], x + R.uniform(-.03, .03), y + .02, z + R.uniform(-.03, .03), 6) for _ in range(2)]
    B(o, 'hierro', 0, y + .5, 0, .16, .03, .16); L(o, 'gris', [(0, 0), (.1, 0), (.08, .03), (0, .03)], 0, y + .51, 0, 14); return o, y + .54
def teja():
    o = []; H = 1.65; B(o, 'cal', 0, H / 2, 0, W, H, W); [B(o, 'madera', *cara(k, u, H / 2, W / 2 + .008), *((.03, H, .06) if k % 2 else (.06, H, .03))) for k in range(4) for u in (-.53, .53)]; [B(o, 'madera', 0, y, 0, W + .03, .05, W + .03) for y in (.55, 1.1, H - .02)]; ventanas(o, 3, .05, H - .05, 3, .15, .2, marco='madera', lit=.6); y = H; d = W / 2 + .09; hh = .62
    for s in (-1, 1): [B(o, 'cal', s * (W / 2 - .02), y + (j + .5) * hh / 6 * .9, 0, .05, hh / 6 * .92, W * (1 - (j + .7) / 6)) for j in range(6)]; B(o, 'luzB', s * (W / 2 + .008), y + .2, 0, .014, .16, .13); B(o, 'madera', s * (W / 2 + .014), y + .2, 0, .014, .17, .014)
    n = 9
    for s in (-1, 1):
        for j in range(n):
            t = (j + .5) / n; q = box('t', d * 2, .115, .02, g['teja'], 0, loc=P(0, y - .06 + t * hh + .02, s * d * (1 - t) * .97), rot=(s * (math.atan2(hh, d) + .16) * 1, 0, 0)); o.append(q)
            for i in range(14): o.append(at(lathe('c', [(0, -.055), (.03, -.055), (.027, .055), (0, .055)], g['teja'], 6), P((i - 6.5) * d * 2 / 14.2 + .02 * (j % 2), y - .055 + t * hh + .035, s * d * (1 - t) * .97), (s * (math.atan2(hh, d) + .1) + pi / 2, 0, 0)))
    for i in range(12): o.append(at(lathe('c', [(0, -.055), (.045, -.055), (.04, .055), (0, .055)], g['teja'], 8), P((i - 5.5) * .11, y + hh - .02, 0), (0, pi / 2, 0)))
    chimenea(o, .34, y + .3, -.2, 'ladrillo2', 2, .42, pi / 2)   # y un gato en el caballete
    cx, cy = -.36, y + hh + .02; L(o, 'hierro', [(0, 0), (.045, 0), (.05, .03), (.03, .09), (.02, .11), (0, .11)], cx, cy, 0, 10); L(o, 'hierro', [(0, -.026), (.022, -.016), (.028, 0), (.022, .018), (0, .026)], cx + .012, cy + .125, 0, 10); [L(o, 'hierro', [(.009, 0), (0, .024)], cx + .012, cy + .143, s * .016, 4) for s in (-1, 1)]; T(o, 'hierro', [(cx - .03, cy + .015, 0), (cx - .09, cy + .01, .02), (cx - .12, cy - .05, .04), (cx - .11, cy - .12, .06)], .009, 5)
    B(o, 'gris', 0, y + hh + .02, 0, .22, .05, .22); L(o, 'gris', [(0, 0), (.1, 0), (.08, .03), (0, .03)], 0, y + hh + .045, 0, 14); return o, y + hh + .075
def oficina():
    o = []; H = 2.9; B(o, 'vidrio', 0, H / 2, 0, W * .92, H, W * .92); d = W * .46
    for k in range(4):
        for i in range(8): X = cara(k, (i - 3.5) * d * 2 / 7, H / 2, d + .02); B(o, 'zinc', *X, .022, H, .022) if k % 2 == 0 else B(o, 'zinc', *X, .022, H, .022)
        for j in range(12):
            y = .12 + j * (H - .1) / 12; X = cara(k, 0, y, d + .008); B(o, 'gris', *X, *((.02, .03, d * 2) if k % 2 else (d * 2, .03, .02)))
            for i in range(7):
                if R.random() < .36: X = cara(k, (i - 3) * d * 2 / 7, y + .115, d + .004); B(o, R.choice(['luzC', 'luzC', 'luzB']), *X, *((.01, .17, d * .24) if k % 2 else (d * .24, .17, .01)))
    B(o, 'gris', 0, H + .03, 0, W, .08, W); y = H + .07; B(o, 'asfalto', 0, y, 0, W * .95, .02, W * .95); L(o, 'blanco', [(.36, 0), (.36, .012), (.4, .012), (.4, 0)], 0, y, 0, 36); [B(o, 'blanco', x, y + .012, 0, .05, .008, .34) for x in (-.27, .27)]
    for a in np.linspace(0, 2 * pi, 9)[:-1]: L(o, 'neon' if round(a / .785) % 2 else 'luzC', [(0, 0), (.018, 0), (.014, .03), (0, .034)], .48 * math.cos(a), y + .01, .48 * math.sin(a), 7)
    aire(o, .4, y, -.42); aire(o, -.4, y, .42); peana(o, y); return o, y + .045
def reloj():
    o = []; H = 2.3; w = W * .84; B(o, 'ladrillo', 0, .5, 0, W, 1.0, W); cornisa(o, 1.0, 'piedra'); B(o, 'ladrillo', 0, 1.0 + (H - 1) / 2, 0, w, H - 1, w); ventanas(o, 3, .1, .94, 2, .16, .26, marco='piedra', lit=.55); ventanas(o, 2, 1.06, 1.5, 1, .14, .26, d=w / 2, marco='piedra', lit=.6); [B(o, 'piedra', s * w / 2, 1.0 + (H - 1) / 2, t * w / 2, .08, H - 1, .08) for s in (-1, 1) for t in (-1, 1)]
    for k in range(4):
        X = cara(k, 0, 1.88, w / 2 + .005); r = (pi / 2, 0, (0, pi / 2, pi, -pi / 2)[k]); L(o, 'oro', [(0, 0), (.27, 0), (.27, .03), (.24, .035), (0, .02)], *X, 28, r); L(o, 'luzB', [(0, .028), (.225, .028)], *X, 28, r)
        for a in range(12): b = a * pi / 6; Y = cara(k, .19 * math.sin(b), 1.88 + .19 * math.cos(b), w / 2 + .037); B(o, 'hierro', *Y, .014, .03 if a % 3 else .045, .014)
        for b, l, t in ((5.4, .11, .018), (5.85, .17, .012)): q = [cara(k, l * z * math.sin(b), 1.88 + l * z * math.cos(b), w / 2 + .042) for z in (-.15, 1)]; T(o, 'hierro', q, t * .6, 4)
    cornisa(o, H, 'piedra', d=w / 2, e=.07); y = H + .02; h = .62; v = [P(x * w * .54, y, z * w * .54) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [P(x * .09, y + h, z * .09) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o.append(mesh('p', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], g['cobre'], False)); [T(o, 'oro', [(s * w * .54, y, t * w * .54), (s * .09, y + h, t * .09)], .014, 5) for s in (-1, 1) for t in (-1, 1)]; [T(o, 'cobre', [(-w * .54 * (1 - q) - .09 * q, y + h * q + .004, s * (w * .54 * (1 - q) + .09 * q)), (w * .54 * (1 - q) + .09 * q, y + h * q + .004, s * (w * .54 * (1 - q) + .09 * q))], .008, 4) for q in (.2, .4, .6, .8) for s in (-1, 1)]
    for x in (-1, 1): [L(o, 'piedra', [(0, 0), (.05, 0), (.05, .05), (.02, .08), (.035, .12), (0, .2)], x * w / 2, y, z * w / 2, 8) for z in (-1, 1)]
    B(o, 'oro', 0, y + h + .015, 0, .2, .03, .2); return o, y + h + .03
def antena():
    o = [lathe('b', smooth_prof([(0, 0), (.16, 0), (.17, .02), (.12, .05), (.06, .07), (.045, .12)], 3), g['hierro'], 24), lathe('v', smooth_prof([(.03, .1), (.022, .3), (.034, .33), (.022, .36), (.016, .7), (.026, .73), (.012, .77), (.008, .9)], 3), g['oro'], 14)]
    for y, r in ((.34, .1), (.47, .078), (.58, .06)): o.append(at(lathe('d', smooth_prof([(.018, -.016), (r * .7, -.012), (r, .004), (r * .72, .014), (.018, .022)], 2), g['blanco'], 22), (0, 0, y)))
    o.append(at(lathe('bo', [(.055 * math.sin(a), -.055 * math.cos(a)) for a in np.linspace(0, pi, 11)], g['luzB'], 18), (0, 0, .82)))
    for a in range(3): b = a * 2 * pi / 3; o.append(tube('t', [(.15 * math.cos(b), .15 * math.sin(b), .03), (.02 * math.cos(b), .02 * math.sin(b), .3)], .007, g['hierro'], 5))
    for a in range(4): b = a * pi / 2; o.append(tube('p', [(0, 0, .9), (.03 * math.cos(b), .03 * math.sin(b), .95), (.055 * math.cos(b), .055 * math.sin(b), 1.02)], .006, g['oro'], 5, rs=[1.2, 1, .2]))
    o.append(tube('p', [(0, 0, .88), (0, 0, 1.12)], .008, g['oro'], 6, rs=[1.2, .15])); return o
TIPOS = [mansarda, ladrillo, deco, azotea, cupula, hotel, invernadero, teja, oficina, reloj]
if __name__ == '__main__':
    q = sys.argv[1]; reset(24)
    for k, c in COL.items(): e = k[:3] in ('luz', 'neo'); g[k] = mat(k, c, .15 if k == 'vidrio' else .7, k in ('oro',) and .9 or 0, emit=2.2 if e else 0)
    alt = {}
    for i, f in enumerate(TIPOS):
        o, h = f(); j = join(f.__name__, o); alt[f.__name__] = round(h, 3)
        if q == 'piezas': pieza(OUT + f'rayo_{f.__name__}.pza', j, samples=32, dist=.5); bpy.data.objects.remove(j)
        else: j.location = P((i % 5 - 2) * 1.75, 0, (i // 5) * 2.2 - 1.1)
    j = join('antena', antena())
    if q == 'piezas': pieza(OUT + 'rayo_antena.pza', j, dist=.2)
    else: j.location = P(0, 0, 3); box('s', 30, 30, .1, mat('s', '#26282e', .4), 0, loc=(0, 0, -.05)); area((-6, -8, 12), (0, 0, 1), 5, 900, '#b9d0ff'); area((8, -6, 5), (0, 0, 1), 4, 300, '#ffb877'); world('#26324a', .8); camera(P(0, 7.5, 11.5), P(0, 1.3, .2), 34); shot(TALLER + 'rayo_vista.jpg', 1300, 760, 32, 1.3)
    print('ALTURAS', alt)
