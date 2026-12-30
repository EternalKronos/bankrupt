"""La gota: salon de Nochevieja, copa y jarra.  python3 gota.py prueba|fondo|entorno|jarra"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
CAM, TGT, FOV, SUBE = (0, 5.4, 24), (0, 4.0, 0), 47.2, .095   # la misma camara que gota.js
COPA = [(0, 0), (.40, 0), (.412, .012), (.40, .03), (.24, .06), (.1, .1), (.058, .17), (.046, .3), (.043, .46), (.062, .53), (.072, .565), (.062, .6), (.045, .67), (.05, .8), (.085, .88), (.2, .945), (.36, 1.02), (.5, 1.13), (.585, 1.26), (.625, 1.38), (.64, 1.45)]
DENTRO = [(.626, 1.45), (.608, 1.38), (.565, 1.26), (.478, 1.145), (.34, 1.045), (.18, .975), (.05, .95), (0, .948)]
R = random.Random(27); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'juego', 'img', '')
def copas(m, n=5):
    c = lathe('copa', smooth_prof(COPA, 3) + smooth_prof(DENTRO, 3), m, 48); o = []
    for r in range(n):
        for k in range(r + 1): o.append(dup(c, P((k - r / 2) * 1.3, (n - 1 - r) * 1.45, 0)))
    bpy.data.objects.remove(c); return o
def cortina(x0, x1, side, m, y0=-3, y1=13.5, z=-5.2, folds=9):
    """tela con pliegues, recogida con un cordon a media altura"""
    nu, nv = 220, 90; v, f = [], []; ty = 3.4
    for j in range(nv + 1):
        t = j / nv; y = y0 + (y1 - y0) * t; g = math.exp(-((y - ty) / 2.1) ** 2) if y > ty else math.exp(-((y - ty) / 1.2) ** 2) * .9 + .1 * 0
        w = 1 - .62 * g; hang = .35 * (1 - g)
        for i in range(nu + 1):
            u = i / nu; a = u if side > 0 else 1 - u; X = (x0 if side > 0 else x1) + side * abs(x1 - x0) * a * w
            ph = u * folds * 2 * pi + math.sin(y * .5 + side) * .5 + math.sin(u * 5) * .8; d = (.3 + .16 * math.sin(u * 13 + y * .13)) * (1 - .35 * g)
            v.append(P(X, y + .12 * math.sin(ph) * (1 - t) * (j == 0), z + d * math.sin(ph) + .1 * math.sin(2.3 * ph + y * .7) * hang + g * .45 * math.sin(a * pi)))
    for j in range(nv):
        for i in range(nu): k = j * (nu + 1) + i; f.append((k, k + 1, k + nu + 2, k + nu + 1))
    return mesh('cortina', v, f, m, True, None)
def moldura(name, pts, prof, m, closed=False):
    """barre un perfil (n,z) a lo largo de un camino en el plano XY del juego"""
    v, f, N, K = [], [], len(pts), len(prof)
    for i, (x, y) in enumerate(pts):
        a = pts[(i - 1) % N] if closed or i else pts[i]; b = pts[(i + 1) % N] if closed or i < N - 1 else pts[i]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        for n, z in prof: v.append((x + nx * n, y + ny * n, z))
    for i in range(N if closed else N - 1):
        for k in range(K - 1): a, b = i * K + k, ((i + 1) % N) * K + k; f.append((a, b, b + 1, a + 1))
    return mesh(name, [P(*q) for q in v], f, m, True, .5)
def arco(hw, y0, y1, n=40): return [(hw, y0)] + [(hw * math.cos(pi * i / n), y1 + hw * math.sin(pi * i / n)) for i in range(n + 1)] + [(-hw, y0)]
def vela(x, y, z, h, cera, llama, r=.17):
    p = [(0, 0), (r, 0), (r, h * .94), (r * 1.06, h * .97), (r * .98, h), (r * .7, h - .02), (r * .3, h - .06), (0, h - .07)]; o = [at(lathe('vela', p, cera, 24), P(x, y, z))]
    for k in range(4): a = R.random() * 6.28; L = h * (.2 + .5 * R.random()); o.append(tube('goteo', [P(x + r * 1.01 * math.cos(a), y + h - .02 - L * t, z + r * 1.01 * math.sin(a)) for t in (0, .3, .7, 1)], .028, cera, 6, rs=[1, .8, .9, 1.4]))
    o.append(tube('mecha', [P(x, y + h - .07, z), P(x + .01, y + h + .08, z)], .012, mat('mecha', '#1a0f08', .9))); FL.append((x, y + h + .22, z)); point(P(x, y + h + .3, z), 26, '#ff9a3c', .07); return o
FL = []
def salon():
    laton = mat('laton', '#d8a24a', .22, 1); laton2 = mat('laton viejo', '#a87430', .38, 1, bump=('noise', 9, .08)); plata = mat('plata', '#dfe2e6', .16, 1); tercio = ramp_mat('terciopelo', 'noise', 5, [(.3, '#4a0a18'), (.7, '#6f1226')], .82, distort=.5); tercio.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .9; tercio.node_tree.nodes['Principled BSDF'].inputs['Sheen Tint'].default_value = lin('#ff7f8c')
    nogal = ramp_mat('nogal', 'noise', 1.6, [(.3, '#2a140b'), (.5, '#4b2614'), (.62, '#6b3a1e'), (.75, '#3a1c0f')], .32, coat=.5, distort=1.2, stretch=(6, 6, .7), bump=.12); marmol = ramp_mat('marmol', 'noise', .55, [(.0, '#0b0f0e'), (.47, '#101715'), (.5, '#8f8a78'), (.515, '#141b19'), (.62, '#0c1110'), (.68, '#3a4340'), (.7, '#0e1412')], .07, distort=4.5, detail=9)
    papel = mat('papel', '#133a35', .55, sheen=.3); lacre = mat('laca', '#12302c', .28, coat=.6); oro = mat('dorado', '#c98f36', .3, 1)
    # pared con friso y papel pintado
    W = [shape('pared', [[(-30, -8), (30, -8), (30, 26), (-30, 26)], arco(5.15, -1.2, 7.4)], .3, papel, .001)]; W[0].matrix_world = Matrix.Translation(P(0, 0, -7)) @ Matrix.Rotation(pi / 2, 4, 'X')
    # dibujo del papel: abanicos en relieve dorados
    fan = join('abanico', [moldura('f', [(q * math.cos(a), q * math.sin(a)) for a in np.linspace(.18, pi - .18, 22)], [(-.012, 0), (-.008, .02), (.008, .02), (.012, 0)], oro) for q in (.28, .46, .64)] + [moldura('r', [(.1 * math.cos(a), .1 * math.sin(a)), (.62 * math.cos(a), .62 * math.sin(a))], [(-.008, 0), (0, .016), (.008, 0)], oro) for a in np.linspace(.35, pi - .35, 7)])
    for i in range(-14, 15):
        for j in range(0, 22):
            x, y = i * 1.36 + (j % 2) * .68, 1.7 + j * .72
            if abs(x) > 5.9 and abs(x) < 15.5 and y < 17: dup(fan, P(x, y, -6.84))
    bpy.data.objects.remove(fan)
    # zocalo de nogal con cuarterones
    for s in (-1, 1):
        box('zocalo', 10.2, .22, 5.2, nogal, .02, loc=P(s * 10.9, -1.4, -6.9)); moldura('cornisa', [(s * 5.8, 1.32), (s * 16, 1.32)][::s], [(-.22, .1), (-.2, .2), (-.12, .24), (-.08, .34), (.02, .4), (.08, .4), (.1, .3), (.16, .24), (.18, .1)], nogal)
        for k in range(3): x = s * (7.4 + k * 3); moldura('cuarteron', [(x - 1.2, -3.2), (x + 1.2, -3.2), (x + 1.2, .75), (x - 1.2, .75)], [(-.1, .1), (-.07, .2), (0, .22), (.05, .14), (.1, .1)], nogal, True); moldura('filete', [(x - 1.02, -3.0), (x + 1.02, -3.0), (x + 1.02, .57), (x - 1.02, .57)], [(-.02, .1), (0, .14), (.02, .1)], laton, True)
    # ventana: marco, cruceros y alfeizar
    marco = [(-.62, 0), (-.6, .3), (-.5, .42), (-.4, .42), (-.34, .3), (-.24, .28), (-.16, .4), (-.04, .4), (.04, .26), (.1, .1), (.12, -.3)]
    moldura('marco', arco(5.2, -1.2, 7.4), [(-a, b - 6.8) for a, b in marco], nogal); moldura('filo', arco(5.02, -1.2, 7.4), [(-.03, -6.75), (-.02, -6.45), (.02, -6.45), (.03, -6.75)], laton)
    for x in (-2.6, 0, 2.6): h = 7.4 + math.sqrt(5.1 ** 2 - x * x) if x else 12.5; box('montante', .2, .24, h + 1.2, nogal, .05, loc=P(x, (h - 1.2) / 2, -6.85)); box('junquillo', .06, .3, h + 1.2, laton, .02, loc=P(x, (h - 1.2) / 2, -6.82))
    for y in (1.7, 4.6, 7.4): box('travesano', 10.2, .24, .2 if y < 7 else .34, nogal, .05, loc=P(0, y, -6.85))
    moldura('radio', [(2.6 * math.cos(a), 7.4 + 2.6 * math.sin(a)) for a in np.linspace(0, pi, 40)], [(-.09, -6.95), (-.08, -6.75), (.08, -6.75), (.09, -6.95)], nogal)
    for a in (.25, .75): tube('rayo', [P(2.6 * math.cos(a * pi), 7.4 + 2.6 * math.sin(a * pi), -6.85), P(5.1 * math.cos(a * pi), 7.4 + 5.1 * math.sin(a * pi), -6.85)], .09, nogal, 8)
    box('alfeizar', 12, 1.2, .24, nogal, .06, loc=P(0, -1.3, -6.4))
    # cortinas, bastidor y borlas
    for s in (-1, 1):
        cortina(3.7 if s > 0 else -8.6, 8.6 if s > 0 else -3.7, -s, tercio); c = [P(s * (8.8 - 2.25 * t), 3.75 - .45 * math.sin(t * pi * .55), -5.3 + 1.35 * math.sin(t * pi)) for t in np.linspace(0, 1, 26)]
        for w in range(3): tube('cordon', [p + Vector((.05 * math.cos(i * 1.1 + w * 2.09), .05 * math.sin(i * 1.1 + w * 2.09), .05 * math.sin(i * 1.1 + w * 2.09))) for i, p in enumerate(c)], .06, laton2, 6)
        for q, (dx, L) in enumerate(((0, 1.5), (.32, 1.15))):
            x, y, z = s * (8.15 - dx), 3.42, -3.9; tube('hilo', [P(x, y, z), P(x + .03, y - L * .5, z), P(x, y - L, z)], .035, laton2, 6); at(lathe('borla', smooth_prof([(0, .5), (.09, .46), (.14, .34), (.1, .24), (.17, .2), (.2, .1), (.15, .02), (.0, .02)], 4), laton2, 20), P(x, y - L - .5, z))
            for k in range(26): a = k / 26 * 6.283; tube('fleco', [P(x + .13 * math.cos(a), y - L - .46, z + .13 * math.sin(a)), P(x + .19 * math.cos(a), y - L - 1.05 - .06 * R.random(), z + .19 * math.sin(a))], .018, laton2, 4)
    # guardamalleta en ondas, con fleco
    for k in range(-2, 3):
        v, f = [], []; nu, nv = 60, 24
        for j in range(nv + 1):
            for i in range(nu + 1): u, t = i / nu, j / nv; sag = 4 * u * (1 - u); x = k * 3.55 + (u - .5) * 3.75; v.append(P(x, 13.4 - t * (.55 + 1.75 * sag) - .0, -4.6 + .32 * math.sin(t * 17 - .6) * (.25 + sag) * .55 + .5 * sag * (1 - t * .3)))
        for j in range(nv):
            for i in range(nu): q = j * (nu + 1) + i; f.append((q, q + 1, q + nu + 2, q + nu + 1))
        mesh('onda', v, f, tercio, True, None)
        for i in range(0, nu + 1): p = v[nv * (nu + 1) + i]; tube('fleco', [p, p + Vector((0, .01, -.3))], .03, laton2, 4)
    tube('barra', [P(-10, 13.55, -4.6), P(10, 13.55, -4.6)], .16, laton, 16)
    # cornisa, techo y globos
    moldura('techo', [(-24, 17.2), (24, 17.2)], [(0, -6.95), (-.1, -6.6), (.1, -6.5), (.25, -6.45), (.35, -6.1), (.7, -5.85), (.95, -5.8), (1.0, -5.5), (1.25, -5.4), (1.3, -4.9)], lacre); moldura('vivo', [(-24, 17.4), (24, 17.4)], [(-.05, -6.4), (0, -6.3), (.06, -6.4)], laton)
    for k in range(-30, 31): box('dentellon', .34, .3, .3, lacre, .04, loc=P(k * .62, 17.95, -5.75))
    box('cielo', 60, 14, .3, lacre, 0, loc=P(0, 18.7, 0))
    GL = [mat('globo%d' % i, c, .14, m, coat=.9, trans=t) for i, (c, m, t) in enumerate((('#d9a13c', .85, 0), ('#8a1228', .1, .15), ('#f1e2c4', .05, .2), ('#0f5a52', .1, .15)))]; gb = smooth_prof([(0, -1.22), (.06, -1.2), (.05, -1.12), (.3, -.92), (.72, -.45), (.92, .12), (.84, .62), (.5, .98), (0, 1.1)], 6)
    for s in (-1, 1):
        for i, (dx, y, z, r) in enumerate(((6.9, 15.2, -4.0, 1), (8.7, 16.1, -4.4, 1.05), (8.4, 14.2, -3.6, .9), (10.4, 15.4, -4.2, 1), (5.4, 16.3, -4.5, .95), (10.0, 13.5, -4.6, .85))):
            x = s * dx + R.uniform(-.2, .2); at(lathe('globo', gb, GL[(i + (s > 0)) % 4], 48), P(x, y + R.uniform(-.2, .2), z), (R.uniform(-.15, .15), R.uniform(-.2, .2), 0), r); tube('cinta', [P(x + .12 * math.sin(k * .9 + i) * min(1, k / 3), y - 1.2 * r - k * .42, z + .1 * math.cos(k * .9)) for k in range(12 + 3 * (i % 3))], .014, laton2, 4)
    # apliques: concha de alabastro con brazo de laton
    alab = mat('alabastro', '#ffb868', .5, emit=2.6)
    for s in (-1, 1):
        x, y, z = s * 11.2, 6.6, -6.2; at(lathe('concha', smooth_prof([(.08, 0), (.5, .16), (.95, .62), (1.12, 1.15), (1.07, 1.17), (.9, .7), (.45, .26), (0, .14)], 5), alab, 72, flute=(18, .07)), P(x, y, z)); at(lathe('pie', smooth_prof([(0, -.7), (.1, -.62), (.06, -.5), (.2, -.36), (.12, -.2), (.3, -.02), (.36, .05), (.1, .08)], 4), laton, 32), P(x, y, z)); box('placa', .5, .1, 2.3, laton, .05, loc=P(x, y - .3, -6.8)); tube('brazo', [P(x, y - 1.1, -6.75), P(x, y - 1.35, -6.4), P(x, y - 1.1, -6.15), P(x, y - .6, -6.2)], .07, laton, 10, kind='N'); point(P(x, y + 1.3, z + .1), 900, '#ffb060', .35)
    # encimera de marmol con canto de media cana y barandilla
    e = moldura('encimera', [(-24, 0), (24, 0)], [(-.38, -3.3), (-.38, 4.75), (-.8, 4.75), (-.8, 4.9), (-.76, 5.0), (-.68, 5.08), (-.56, 5.11), (-.44, 5.08), (-.37, 4.98), (-.345, 4.85), (-.345, -3.3)], marmol); box('frente', 48, .3, 5, nogal, .02, loc=P(0, -3.4, 4.5)); tube('pasamanos', [P(-24, -1.5, 5.15), P(24, -1.5, 5.15)], .13, laton, 16)
    for x in range(-18, 19, 6): at(lathe('soporte', smooth_prof([(.0, 0), (.24, 0), (.24, .06), (.1, .12), (.08, .4), (.16, .5), (0, .56)], 4), laton, 24), P(x, -1.5, 4.65), (pi / 2, 0, 0))
    # bandeja de plata con borde de gallones y asas
    b = lathe('bandeja', [(0, 0), (3.72, 0), (3.78, .02), (3.86, .1), (3.98, .16), (4.12, .17), (4.16, .13), (4.1, .07), (3.95, .02), (3.86, -.1), (3.6, -.16), (0, -.16)], plata, 160); b.scale = (1, .44, 1)
    for i in range(110): a = i / 110 * 6.2832; o = at(lathe('gallon', [(0, -.05), (.05, -.035), (.07, 0), (.05, .035), (0, .05)], plata, 10), (4.13 * math.cos(a), 4.13 * .44 * math.sin(a), .165))
    for s in (-1, 1): tube('asa', [P(s * 4.05, .14, -.62), P(s * 4.6, .3, -.55), P(s * 4.86, .34, 0), P(s * 4.6, .3, .55), P(s * 4.05, .14, .62)], .1, plata, 12, kind='N')
    for x, z in ((-2.8, 1.1), (2.8, 1.1), (-2.8, -1.1), (2.8, -1.1)): at(lathe('pata', smooth_prof([(0, -.36), (.12, -.34), (.14, -.24), (.08, -.16), (.16, -.08), (0, -.06)], 4), plata, 18), P(x, 0, z))
    Y = -.345
    # doce uvas en un plato de postre
    uva = ramp_mat('uva', 'noise', 3, [(.3, '#7d9a2c'), (.7, '#b9cf5a')], .24, distort=.3); uva.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .5; uva.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value = (.3, .35, .1); loza = mat('loza', '#f3ece0', .16, coat=.8); gx, gz = -3.75, 3.0
    at(lathe('plato', smooth_prof([(0, .05), (.62, .05), (.78, .09), (1.08, .2), (1.2, .23), (1.22, .2), (1.08, .15), (.7, .02), (.62, 0), (0, 0)], 5), loza, 72), P(gx, Y, gz)); at(lathe('filo', [(1.15, .222), (1.19, .236), (1.215, .226), (1.18, .222), (1.15, .222)], laton, 72), P(gx, Y, gz)); at(lathe('filo2', [(.79, .096), (.81, .108), (.83, .11), (.79, .096)], laton, 72), P(gx, Y, gz))
    u0 = lathe('uva', smooth_prof([(0, -.2), (.11, -.16), (.165, -.04), (.16, .08), (.09, .19), (0, .215)], 5), uva, 24); palo = mat('palito', '#7a5a2c', .8)
    for i, (dx, dz, dy) in enumerate([(-.42, -.2, 0), (-.12, -.42, 0), (.24, -.38, 0), (.46, -.1, 0), (.38, .26, 0), (.06, .42, 0), (-.3, .3, 0), (.0, .02, 0), (-.18, -.04, .29), (.2, -.12, .28), (.12, .2, .28), (-.02, .06, .54)]): p = P(gx + dx, Y + .24 + dy, gz + dz); g = dup(u0, p, (R.random() * 2 - 1, R.random() * 2 - 1 + 1.2 * (dy == 0), R.random() * 6)); q = g.matrix_world; tube('palito', [p + Euler(g.rotation_euler).to_matrix() @ Vector((0, 0, z)) for z in (.205, .26)], .022, palo, 6)
    bpy.data.objects.remove(u0)
    # candelabro de tres brazos y dos velas bajas
    cera = mat('cera', '#fff0d2', .45); cera.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .6; cera.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value = (.5, .3, .15); cx, cz = 4.75, -2.45
    at(lathe('pie', smooth_prof([(0, 0), (.95, 0), (1, .08), (.86, .16), (.6, .24), (.3, .34), (.16, .55), (.24, .72), (.13, .9), (.1, 1.6), (.2, 1.78), (.12, 1.95), (.09, 2.6), (.22, 2.78), (.14, 2.95), (.1, 3.3), (0, 3.3)], 5), laton, 56), P(cx, Y, cz))
    for s in (-1, 0, 1):
        if s: tube('brazo', [P(cx, Y + 2.6, cz), P(cx + s * .5, Y + 2.1, cz + .1), P(cx + s * 1.25, Y + 2.25, cz + .2), P(cx + s * 1.4, Y + 2.95, cz + .2)], .085, laton, 12, kind='N')
        x, y = cx + s * 1.4, Y + (2.95 if s else 3.3); at(lathe('arandela', smooth_prof([(0, 0), (.12, 0), (.14, .06), (.4, .12), (.46, .18), (.4, .17), (.2, .12), (.2, .34), (.24, .38), (.17, .38), (.17, .14), (0, .14)], 4), laton, 40), P(x, y, cz + (.2 if s else 0))); vela(x, y + .15, cz + (.2 if s else 0), 1.35 - .3 * abs(s) * (s > 0) + .15 * (s == 0), cera, None)
    for x, z, h in ((-7.4, -.6, .7), (2.3, 3.7, .42), (6.6, 1.2, .8)): at(lathe('vaso', smooth_prof([(0, 0), (.36, 0), (.42, .06), (.46, .3), (.5, .52), (.47, .52), (.42, .3), (.36, .1), (0, .08)], 4), mat('ambar', '#ffb060', .08, trans=.9), 40), P(x, Y, z)); vela(x, Y + .08, z, h * .7, cera, None, .28)
    # despertador de viaje de laton (las agujas las mueve el juego)
    rx, rz = -4.5, -2.35; box('reloj', 2.0, 1.25, 2.5, laton, .06, loc=P(rx, Y + 1.5, rz)); box('base', 2.5, 1.7, .22, laton, .08, loc=P(rx, Y + .13, rz)); box('tapa', 2.4, 1.6, .16, laton, .07, loc=P(rx, Y + 2.8, rz)); at(lathe('cupula', smooth_prof([(.0, .34), (.3, .3), (.52, .16), (.62, 0), (0, 0)], 5), laton, 40), P(rx, Y + 2.88, rz)); tube('asa', [P(rx - .75, Y + 2.9, rz), P(rx - .8, Y + 3.5, rz), P(rx, Y + 3.75, rz), P(rx + .8, Y + 3.5, rz), P(rx + .75, Y + 2.9, rz)], .075, laton, 12, kind='N')
    for s in (-1, 1): at(lathe('columna', smooth_prof([(0, 0), (.13, 0), (.13, .1), (.08, .16), (.075, 2.2), (.13, 2.28), (.13, 2.4), (0, 2.4)], 3), laton, 20), P(rx + s * 1.02, Y + .26, rz + .66))
    esf = mat('esfera', '#fbf3df', .35); neg = mat('tinta', '#1c1410', .5); F = rz + .632; cy = Y + 1.62; at(lathe('esfera', [(0, .02), (.78, .02), (.78, 0)], esf, 64), P(rx, cy, F), (pi / 2, 0, 0)); at(lathe('bisel', [(.74, .02), (.76, .09), (.83, .12), (.9, .07), (.92, 0)], laton, 72), P(rx, cy, F), (pi / 2, 0, 0))
    for i in range(12): a = i * pi / 6; o = text('h', ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'][i], .19, .004, neg, 0, font()); o.matrix_world = Matrix.Translation(P(rx + .59 * math.sin(a), cy + .59 * math.cos(a), F + .025)) @ Matrix.Rotation(-a, 4, 'Y') @ Matrix.Rotation(pi / 2, 4, 'X')
    for i in range(60): a = i * pi / 30; o = box('min', .012 if i % 5 else .026, .004, .035 if i % 5 else .06, neg, 0); o.matrix_world = Matrix.Translation(P(rx + .705 * math.sin(a), cy + .705 * math.cos(a), F + .025)) @ Matrix.Rotation(a, 4, 'Y')
    # serpentinas, confeti y matasuegras
    cols = [mat('p%d' % i, c, .5, m) for i, (c, m) in enumerate((('#e8b84a', .9), ('#d63c4a', 0), ('#f3ead8', 0), ('#1f8f86', 0), ('#d9dde2', .9)))]
    def rizo(x, z, n, r, m, y=Y, dx=.6, dz=.1):
        v, f = [], []; k = n * 26
        for i in range(k + 1): t = i / k; a = t * n * 6.283; q = r * (1 - .35 * t); px, pz, py = x + dx * n * .34 * t + q * math.cos(a) * .55, z + dz * n * t + q * math.sin(a) * .5, y + q + q * math.sin(a) * .98; v += [P(px, py, pz - .07), P(px + .015, py, pz + .07)]
        for i in range(k): f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        return mesh('serpentina', v, f, m, True, None)
    rizo(-8.6, 2.0, 6, .27, cols[0], dx=.7); rizo(-1.9, 3.6, 4, .2, cols[1], dx=-.5, dz=.12); rizo(5.6, 3.4, 6, .25, cols[0], dx=.7, dz=.08); rizo(7.6, .3, 5, .3, cols[1]); rizo(5.2, -.2, 4, .22, cols[3], dx=.5, dz=.1); rizo(-10.5, .2, 5, .3, cols[3]); rizo(-7.2, 3.6, 5, .22, cols[1], dx=.4, dz=.1)
    for i in range(420):
        x = R.gauss(0, 7); z = R.uniform(-3, 4.7)
        if (x / 4.5) ** 2 + (z / 2.1) ** 2 < 1 or abs(x) > 15: continue
        a = R.random() * 6.28; o = box('confeti', .11, .11 if i % 3 else .05, .006, cols[i % 5], 0, loc=P(x, Y + .008 + .02 * R.random(), z), rot=(R.gauss(0, .16), R.gauss(0, .16), a))
    mx, mz = -.9, 4.1; tube('matasuegras', [P(mx - .1 + .5 * k, Y + .17, mz - .22 * k) for k in (0, 1, 2)], .13, cols[1], 14, rs=[.5, .8, 1.25]); tube('boquilla', [P(mx - .55, Y + .13, mz + .2), P(mx - .1, Y + .17, mz)], .06, cols[2], 12)
    v, f = [], []; k = 60
    for i in range(k + 1): a = i / k * 4 * 6.283; q = .33 - .06 * i / k * 4; cxx = mx + 1.25; v += [P(cxx + q * math.sin(a) * .92 + .0, Y + .36 - q * math.cos(a), mz - .56 - q * math.sin(a) * .35 - .16), P(cxx + q * math.sin(a) * .92 + .12, Y + .36 - q * math.cos(a), mz - .56 - q * math.sin(a) * .35 + .14)]
    for i in range(k): f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    mesh('rollo', v, f, cols[0], True, None)
    # gorros de fiesta
    for x, z, h, c1, c2, r in ((-6.3, .9, 2.1, 3, 0, .06), (7.4, 2.7, 1.7, 1, 2, -.1)):
        o = [lathe('gorro', [(.72 * (1 - t), h * t) for t in np.linspace(0, .985, 14)], cols[c1], 64)] + [mesh('cinta', [((.725 * (1 - t) + .006) * math.cos(q + t * 5 + w), (.725 * (1 - t) + .006) * math.sin(q + t * 5 + w), h * t) for t in np.linspace(0, .95, 40) for w in (0, .34)], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(39)], cols[c2], True, None) for q in np.linspace(0, 6.283, 6)[:-1]]
        for k in range(46): a = k / 46 * 6.283; o.append(tube('f', [(.7 * math.cos(a), .7 * math.sin(a), .02), (.8 * math.cos(a) + .03 * R.random(), .8 * math.sin(a), .0 + .05 * R.random()), (.86 * math.cos(a), .86 * math.sin(a), .02)], .02, cols[c2], 4))
        for k in range(130): u, a = R.uniform(-1, 1), R.random() * 6.283; q = math.sqrt(1 - u * u); o.append(tube('pompon', [(0, 0, h), (.2 * q * math.cos(a), .2 * q * math.sin(a), h + .02 + .2 * u)], .02, cols[c2], 4))
        g = join('gorro', o); at(g, P(x, Y + .01, z), (r, r * .7, 0))
    # luces generales
    area(P(0, 14, 6), P(0, 0, -1), 5, 700, '#ffd9a4'); area(P(0, 8, 8), P(0, 17, -5), 9, 420, '#ffc78a'); area(P(0, 9, 16), P(0, 4, -6), 9, 900, '#ffcf9a'); area(P(-10, 9, 12), P(-3, 2, -3), 5, 420, '#ffc489'); area(P(11, 9, 11), P(4, 2, -3), 5, 330, '#ff9f86'); area(P(0, 7, -9), P(0, 2, 2), 8, 230, '#8fb0ff', 8); world('#120c14', .5)
def jarra():
    """jarra de plata: cuerpo con gallones, pico, asa de volutas y anillos de perlas. Origen en la boca del pico"""
    plata = mat('plata', '#e4e7ea', .14, 1); oro = mat('oro', '#e2ab50', .2, 1)
    pr = smooth_prof([(0, 0), (.62, 0), (.66, .05), (.6, .12), (.36, .2), (.2, .32), (.18, .42), (.3, .5), (.62, .68), (.95, 1.02), (1.06, 1.45), (.95, 1.9), (.66, 2.3), (.5, 2.62), (.48, 2.86), (.56, 3.08), (.64, 3.2)], 6); inn = [(r - .035, z) for r, z in pr[::-1] if z > 2.2]; v, f, n = [], [], 128; p = pr + inn
    for i in range(n):
        t = i / n * 2 * pi
        for r, z in p:
            g = max(0, min(1, (z - .6) / .3)) * max(0, min(1, (1.62 - z) / .5)); q = r * (1 + .035 * g * abs(math.cos(12 * t)) - .02 * g); up = max(0, (z - 2.55) / .65); lip = up ** 1.6 * math.exp(-(((t + pi) % (2 * pi) - pi) / .42) ** 2) if t < pi else up ** 1.6 * math.exp(-((t - 2 * pi) / .42) ** 2); back = up ** 2 * math.exp(-((t - pi) / .7) ** 2); q += .5 * lip; sq = 1 - .45 * up * math.exp(-((abs((t + pi) % (2 * pi) - pi) - .62) / .3) ** 2) * .5; v.append((q * math.cos(t), q * math.sin(t) * sq, z + .2 * lip + .12 * back - .1 * up * math.exp(-((abs((t + pi) % (2 * pi) - pi) - 1.1) / .5) ** 2)))
    K = len(p)
    for i in range(n):
        j = (i + 1) % n
        for k in range(K - 1): f.append((i * K + k, j * K + k, j * K + k + 1, i * K + k + 1))
    o = [mesh('cuerpo', v, f, plata, True, .9)]
    def anillo(r, z, s, m): return [at(lathe('a', [(r - s, 0), (r - s * .5, s * .8), (r + s * .3, s), (r + s, 0), (r + s * .3, -s), (r - s * .5, -s * .8), (r - s, 0)], m, 64), (0, 0, z))]
    o += anillo(.31, .5, .045, oro) + anillo(1.0, 1.74, .04, oro) + anillo(.5, 2.64, .035, oro) + anillo(.62, .06, .04, oro); pe = lathe('perla', smooth_prof([(0, -.045), (.032, -.032), (.045, 0), (.032, .032), (0, .045)], 2), oro, 10)
    for i in range(44): a = i / 44 * 6.2832; o.append(dup(pe, (1.0 * math.cos(a), 1.0 * math.sin(a), 1.85)))
    bpy.data.objects.remove(pe)
    asa = [(-.56, 0, 3.12), (-.95, 0, 3.55), (-1.55, 0, 3.45), (-1.85, 0, 2.85), (-1.72, 0, 2.1), (-1.35, 0, 1.55), (-.98, 0, 1.3)]; o.append(tube('asa', asa, .095, oro, 14, kind='N', rs=[1, 1.05, 1.25, 1.35, 1.2, 1, .9])); o.append(tube('voluta', [(-1.6 - .02 * t + .2 * (1 - t / 14) * math.cos(t * .75 + 2), 0, 3.4 + .22 * (1 - t / 14) * math.sin(t * .75 + 2)) for t in range(13)], .06, oro, 10, kind='N')); o.append(tube('voluta2', [(-1.12 + .2 * (1 - t / 14) * math.cos(-t * .75 - 1), 0, 1.36 + .2 * (1 - t / 14) * math.sin(-t * .75 - 1)) for t in range(13)], .055, oro, 10, kind='N'))
    for s in (-1, 1): o.append(tube('hoja', [(-1.78, 0, 2.55), (-2.02, s * .06, 2.75), (-2.1, s * .1, 3.05)], .07, oro, 8, rs=[1, .9, .2]))
    # el pico mira a la izquierda; el escudo, de frente
    for q in o: q.matrix_world = Matrix.Rotation(pi, 4, 'Z') @ q.matrix_world
    o.append(at(shape('escudo', [[(.3 * math.cos(a) * (1 + .1 * math.cos(3 * a)), .36 * math.sin(a) - .06 * math.cos(2 * a)) for a in np.linspace(0, 6.283, 40)[:-1]]], .05, oro, .015), (-.05, -1.045, 1.42), (pi / 2 - .02, 0, 0)))
    for i, ch in enumerate('BR'): o.append(at(text('letra', ch, .34, .03, plata, .006, font()), (-.05 + (-.12 if i == 0 else .11), -1.085, 1.44), (pi / 2 - .02, 0, 0)))
    return join('jarra', o)
if __name__ == '__main__':
    q = sys.argv[1]; S = reset(int(os.environ.get('N', 24)))
    if q == 'jarra':
        o = jarra(); world('#ffffff', 1, None); camera((3, -11, 4), (0, 0, 1.7), 26); shot(TALLER + 'jarra.jpg', 500, 500); pieza(OUT + 'gota_jarra.pza', o, dec=.42)
    else:
        salon(); g = mat('cristal', '#ffffff', .0, trans=1, ior=1.45)
        for c in copas(g): c.visible_camera = False
        if q == 'entorno': camera(P(0, 5, 4), P(0, 5, 0), pano=True); save(grab(1024, 512, 96), TALLER + 'gota_env.jpg', 1.2)
        else:
            camera(P(*CAM), P(*TGT), FOV, dof=24.5, fst=.055 if 0 else 1.2); bpy.context.scene.camera.data.shift_y = SUBE; w, h = (800, 700) if q == 'prueba' else (2400, 2100); a = grab(w, h, alpha=True); np.save(TALLER + 'gota_fondo.npy', a) if q == 'fondo' else None; k = a.copy(); k[..., :3] += (1 - a[..., 3:]) * np.array(lin('#16233f')[:3]); save(k, TALLER + 'gota_%s.jpg' % q, 1.35); print('LLAMAS', [tuple(round(v, 2) for v in p) for p in FL])
