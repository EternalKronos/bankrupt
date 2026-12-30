"""El cartel de manana: telon echado con cenefa, fleco y candado de laton.  python3 telon.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
import gota
OUT = gota.OUT; reset(int(os.environ.get('N', 48)))
t = ramp_mat('terciopelo', 'noise', 5, [(.3, '#4d0a19'), (.7, '#7c1429')], .82, distort=.5); t.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .5; l = mat('laton', '#d8a24a', .24, 1); v = mat('viejo', '#a87430', .4, 1); n = mat('negro', '#0b0a0c', .6)
for s in (-1, 1):
    V, F = [], []; nu, nv = 260, 40
    for j in range(nv + 1):
        for i in range(nu + 1): u = i / nu; y = -8 + 16 * j / nv; ph = u * 8 * 2 * pi + .5 * math.sin(y * .35 + s) + math.sin(u * 7) * .7; V.append(P(s * (5.4 * u - .12), y, .5 * math.sin(ph) + .14 * math.sin(2.3 * ph + y * .5) + (.1 if s > 0 else 0)))
    for j in range(nv):
        for i in range(nu): k = j * (nu + 1) + i; F.append((k, k + 1, k + nu + 2, k + nu + 1))
    mesh('t', V, F, t, True, None)
for i in range(-60, 61): x = i * .085; y = -5.9; tube('f', [P(x, y, .95), P(x + .01, y - .75, 1.0)], .04, v, 4)
tube('g', [P(x * .1, -5.85, .95 + .0) for x in range(-55, 56)], .1, l, 8)
for y0, k in ((6.6, 3), (7.6, 2)):
    for q in range(-k, k + 1):
        V, F = [], []; nu, nv = 50, 20; w = 11 / (2 * k + 1)
        for j in range(nv + 1):
            for i in range(nu + 1): u, a = i / nu, j / nv; g = 4 * u * (1 - u); V.append(P(q * w + (u - .5) * w * 1.06, y0 - a * (.5 + 1.7 * g), 1.2 + .3 * math.sin(a * 16) * (.25 + g) * .5 + .4 * g))
        for j in range(nv):
            for i in range(nu): z = j * (nu + 1) + i; F.append((z, z + 1, z + nu + 2, z + nu + 1))
        mesh('o', V, F, t, True, None)
        for i in range(nu + 1): p = V[nv * (nu + 1) + i]; tube('f', [p, p + Vector((0, 0, -.32))], .03, v, 4)
# candado
c = [box('cuerpo', 1.9, .7, 1.6, l, .16, 5, P(0, -.55, 1.7)), box('chapa', 1.55, .1, 1.26, v, .08, 4, P(0, -.55, 2.06))]; c.append(tube('arco', [P(-.62, .1, 1.7), P(-.62, .9, 1.7)] + [P(.62 * math.cos(a), .9 + .62 * math.sin(a), 1.7) for a in np.linspace(pi, 0, 18)] + [P(.62, .9, 1.7), P(.62, .1, 1.7)], .15, mat('acero', '#d6dade', .16, 1), 14))
o = lathe('boca', [(0, .05), (.2, .05), (.27, .02), (.28, 0)], l, 40); at(o, P(0, -.45, 2.11), (pi / 2, 0, 0)); o = shape('ojo', [[(.075 * math.cos(a), .06 + .075 * math.sin(a)) for a in np.linspace(-.9, pi + .9, 20)] + [(-.07, -.2), (.07, -.2)]], .02, n, .002); o.matrix_world = Matrix.Translation(P(0, -.45, 2.17)) @ Matrix.Rotation(pi / 2, 4, 'X')
for x in (-.65, .65):
    for y in (-1.05, -.05): at(lathe('p', [(0, .05), (.05, .04), (.07, 0)], l, 16), P(x, y, 2.1), (pi / 2, 0, 0))
area(P(-6, 8, 12), P(0, 0, 0), 4, 1100, '#ffd4a0'); area(P(7, 2, 10), P(0, -1, 0), 3, 420, '#ff9b86'); area(P(0, -8, 8), P(0, -4, 0), 4, 160, '#ffb060'); world('#0c0809', .4); camera(P(0, 0, 26), P(0, 0, 0), 33.5); save(grab(600, 840), OUT + 'telon.webp', 1.1, q=84)
