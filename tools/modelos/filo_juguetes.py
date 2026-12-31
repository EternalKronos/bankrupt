"""Al filo: los cinco juguetes de hojalata y su llave.  python3 filo_juguetes.py prueba [juguete] | todo
Cada juguete se modela por partes, se despliega entero en una sola textura y se pinta a mano en numpy: de cada punto de la textura se sabe su sitio en el juguete, así que la litografía (manchas, ojos, remaches, letras) son dibujos en 3D.
Miran hacia -Y (la cámara). Salen filo_ID.webp y una pieza por parte móvil: filo_ID_PARTE.pza."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'juego', 'img', ''); R = random.Random(5)
def cr(p, n):
    p = [np.array(q, float) for q in p]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []
    for i in range(1, len(p) - 2):
        for k in range(n): t = k / n; o.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return o + [p[-2]]
def loft(name, secs, m, n=56, k=6, eje='y'):
    """secciones a lo largo de Y: (y, centro z, ancho, alto por arriba, alto por abajo, cuadratura 2 = elipse)"""
    S = cr(secs, k); v, f = [], []; P2 = lambda a, e: math.copysign(abs(a) ** (2 / e), a)
    for y, cz, rx, up, dn, e in S:
        for i in range(n): t = i / n * 2 * pi; c, s = math.cos(t), math.sin(t); z = cz + max(1e-4, up if s > 0 else dn) * P2(s, e); x = max(1e-4, rx) * P2(c, e); v.append((x, y, z) if eje == 'y' else (x, z, y))
    for j in range(len(S) - 1):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; f.append((a, b, b + n, a + n))
    f.append(tuple(range(n))[::-1]); f.append(tuple(range((len(S) - 1) * n, len(S) * n))); o = mesh(name, v, f, m, True, None); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.9); return o
def bola(r, m, loc, sc=(1, 1, 1), n=28): o = lathe('bola', [(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, pi, n // 2 + 1)], m, n, angle=None); return at(o, loc, sc=sc)
def remache(p, m, r=.028, d=(0, -1, 0)): o = lathe('rem', [(0, r * .7), (r * .6, r * .55), (r, r * .1), (r, -.01)], m, 10); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); o.location = p; return o
def rueda(r, w, goma, metal, radios=6):
    """rueda con neumático, llanta y radios; eje en X"""
    o = [lathe('neu', smooth_prof([(r * .7, -w * .5), (r * .9, -w * .5), (r, -w * .28), (r * 1.01, 0), (r, w * .28), (r * .9, w * .5), (r * .7, w * .5)], 3), goma, 36)]
    for s in (-1, 1): o += [lathe('lla', [(r * .7, s * w * .5), (r * .72, s * w * .42), (r * .6, s * w * .2), (r * .2, s * w * .34), (r * .16, s * w * .62), (0, s * w * .66)], metal, 36)] + [at(box('radio', r * .5, .045, .03, metal, .01), (r * .42 * math.cos(a), r * .42 * math.sin(a), s * w * .34), (0, 0, a)) for a in np.linspace(0, 2 * pi, radios + 1)[:-1]]
    q = join('rueda', o); q.matrix_world = Matrix.Rotation(pi / 2, 4, 'Y'); bpy.context.view_layer.update(); return q
def pon(o, loc=(0, 0, 0), rot=(0, 0, 0)): o.matrix_world = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ o.matrix_world; return o
def mats(): return mat('lata', '#cccccc', .3, .2), mat('metal', '#cccccc', .28, 1)
# ---- los cinco. Cada uno devuelve { parte: objetos }; los pivotes de lo que gira van en PIV (los lee filo.js)
def robot(L, M):
    c = [loft('torso', [(-.36, 0, .30, .30, .30, 9), (-.35, 0, .44, .37, .37, 9), (-.33, 0, .465, .385, .385, 9), (.33, 0, .42, .345, .345, 9), (.35, 0, .40, .33, .33, 9), (.36, 0, .27, .27, .27, 9)], L, 72, 3)]   # eje Y = altura
    t = c[0]; t.matrix_world = Matrix.Translation((0, 0, .88)) @ Matrix.Rotation(pi / 2, 4, 'X'); bpy.context.view_layer.update()
    c += [lathe('cuello', [(.0, 1.2), (.17, 1.2), (.17, 1.25), (.13, 1.27), (.17, 1.29), (.17, 1.34), (0, 1.34)], M, 28)]
    c += [at(lathe('reloj', [(0, .02), (.13, .02), (.135, .05), (.165, .05), (.17, 0)], M, 36), (-.17, -.375, .98), (pi / 2, 0, 0)), at(lathe('esfera', [(0, .028), (.128, .028), (.128, .0)], L, 36), (-.17, -.375, .98), (pi / 2, 0, 0))] + [at(lathe('boton', [(0, .05), (.035, .045), (.045, .02), (.055, .015), (.055, 0)], L, 18), (.13 + .12 * i, -.378, 1.05), (pi / 2, 0, 0)) for i in range(3)] + [at(box('rej', .3, .02, .022, M, .006), (.17, -.375, .78 + .055 * i)) for i in range(4)]
    c += [remache((s * .39, -.37, z), M, .024) for s in (-1, 1) for z in (.62, .74, .88, 1.02, 1.14)] + [at(box('hombro', .16, .3, .3, L, .05), (s * .5, 0, 1.02)) for s in (-1, 1)]
    h = [at(box('cabeza', .66, .54, .46, L, .07, 4), (0, 0, 1.58)), at(box('visera', .7, .58, .05, M, .02), (0, 0, 1.36)), at(lathe('casquete', smooth_prof([(.2, 0), (.19, .05), (.1, .1), (.05, .12), (.035, .2), (.03, .27), (.055, .3), (.05, .35), (0, .37)], 3), M, 24), (0, 0, 1.8))]
    for s in (-1, 1): h += [at(lathe('ojo', [(0, .06), (.07, .05), (.095, .02), (.1, .045), (.125, .045), (.13, 0)], L, 28), (s * .155, -.27, 1.63), (pi / 2, 0, 0)), at(lathe('oreja', smooth_prof([(.12, 0), (.12, .04), (.06, .07), (.045, .14), (.075, .17), (.04, .22), (0, .23)], 2), M, 20), (s * .33, 0, 1.6), (0, s * pi / 2, 0))]
    h += [at(box('diente', .035, .03, .09, M, .008), (-.14 + .056 * i, -.272, 1.45)) for i in range(6)]
    P_ = {'cuerpo': c, 'cabeza': h}
    for s, k in ((-1, 'brazoI'), (1, 'brazoD')): x = s * .64; P_[k] = [bola(.1, M, (x - s * .02, 0, 1.04)), tube('b', [(x, 0, 1.02), (x + s * .03, -.02, .84), (x + s * .02, -.12, .7), (x, -.3, .66)], .075, L, 14, kind='N')] + [at(lathe('anillo', [(.09, -.02), (.1, 0), (.09, .02), (.07, .02), (.07, -.02), (.09, -.02)], M, 20), (x + s * .025, -.01, z)) for z in (.86, .92)] + [tube('pinza', [(x, -.3, .66), (x + q * .09, -.36, .66), (x + q * .1, -.46, .66), (x + q * .035, -.54, .66)], .032, M, 8, kind='N') for q in (-1, 1)] + [at(lathe('muñeca', [(0, 0), (.1, 0), (.1, .05), (0, .05)], M, 20), (x, -.27, .66), (pi / 2, 0, 0))]
    for s, k in ((-1, 'pieI'), (1, 'pieD')): x = s * .23; P_[k] = [box('pierna', .25, .3, .36, L, .04, loc=(x, .02, .37)), loft('zapato', [(-.46, .06, .15, .03, .06, 5), (-.44, .06, .19, .06, .06, 5), (-.3, .06, .2, .13, .06, 5), (-.1, .06, .2, .2, .06, 5), (.3, .06, .2, .2, .06, 5), (.34, .06, .17, .16, .06, 5)], L, 40, 3)] + [remache((x + q * .1, -.3, .19), M, .02, (0, -.5, 1)) for q in (-1, 1)] + [at(box('suela', .41, .8, .04, M, .015), (x, -.05, .02))]; P_[k][1].location.x = x
    return P_
def pato(L, M):
    c = [loft('cuerpo', [(-.66, .6, .04, .05, .05, 2), (-.6, .6, .3, .2, .24, 2), (-.35, .58, .5, .3, .38, 2.1), (.05, .56, .55, .3, .38, 2.1), (.4, .6, .44, .24, .32, 2), (.68, .74, .24, .14, .2, 2), (.88, .93, .1, .08, .09, 2), (.95, 1.0, .02, .02, .02, 2)], L, 60, 6)]
    c += [loft('cuello', [(.72, -.34, .3, .28, .28, 2), (.86, -.37, .24, .22, .24, 2), (1.0, -.4, .2, .19, .2, 2), (1.1, -.41, .19, .18, .18, 2)], L, 40, 4, 'z')]
    for s in (-1, 1):
        a = loft('ala', [(-.3, 0, .02, .03, .03, 2), (-.22, .02, .06, .15, .16, 2), (0, .02, .085, .21, .2, 2), (.25, .05, .07, .17, .14, 2), (.46, .12, .04, .08, .06, 2), (.55, .16, .01, .01, .01, 2)], L, 32, 4); c.append(pon(a, (s * .5, .05, .64), (0, s * -.12, s * .1)))
    c += [tube('costura', [(s * w, y, z) for y, z, w in ((-.62, .6, .2), (-.45, .59, .45), (-.2, .575, .545), (.1, .575, .553), (.35, .6, .47), (.6, .7, .3), (.86, .92, .12))], .014, M, 6, kind='N') for s in (-1, 1)] + [at(lathe('peana', [(0, 0), (.2, 0), (.22, .05), (.1, .1), (0, .1)], M, 24), (0, 0, .12))]
    hz, hy = 1.3, -.44; h = [bola(.3, L, (0, hy, hz), (1, 1.08, .98), 40)]
    h += [pon(loft('pico', [(-.34, 0, .02, .02, .02, 2), (-.31, 0, .13, .035, .03, 2.4), (-.2, .01, .17, .05, .03, 2.4), (-.08, .03, .13, .08, .04, 2.2), (.04, .04, .12, .1, .05, 2)], L, 32, 4), (0, hy - .24, hz - .06), (.05, 0, 0)), pon(loft('pico2', [(-.27, 0, .02, .01, .01, 2), (-.24, 0, .1, .02, .025, 2.4), (-.1, 0, .12, .02, .03, 2.4), (.02, 0, .1, .03, .04, 2)], L, 28, 3), (0, hy - .24, hz - .12), (.22, 0, 0))]
    h += [bola(.052, L, (s * .2, hy - .2, hz + .09), n=18) for s in (-1, 1)] + [tube('pluma', [(0, hy + .02, hz + .27), (.02 * q, hy + .1, hz + .38), (.07 * q, hy + .22, hz + .4 + .02 * q)], .022, L, 8, kind='N', rs=[1, 1, .3]) for q in (-1, 0, 1)]
    h += [at(lathe('gorra', smooth_prof([(.0, .15), (.12, .14), (.2, .1), (.215, .06), (.17, .02), (.17, -.04), (.18, -.05)], 3), L, 40), (.04, hy + .02, hz + .27), (-.12, .16, 0)), bola(.035, L, (.065, hy + .035, hz + .43), n=12)]
    P_ = {'cuerpo': c, 'cabeza': h}
    for s, k in ((-1, 'pieI'), (1, 'pieD')):
        x = s * .27; q = shape('pata', [[(x + a, b) for a, b in ((-.05, .2), (.05, .2), (.09, .0), (.2, -.32), (.12, -.28), (.03, -.36), (0, -.3), (-.03, -.36), (-.12, -.28), (-.2, -.32), (-.09, 0))]], .035, L, .012); P_[k] = [at(q, (0, -.02, .03)), tube('canilla', [(x, .1, .04), (x, .08, .2), (x, .04, .34)], .05, L, 10)]
    return P_
def coche(L, M):
    c = [loft('morro', [(-.98, .4, .2, .2, .16, 3), (-.96, .4, .23, .23, .18, 3), (-.7, .42, .27, .26, .2, 2.6), (-.2, .44, .33, .3, .22, 2.5), (.25, .45, .34, .28, .23, 2.5), (.6, .46, .27, .24, .2, 2.3), (.9, .5, .12, .12, .12, 2), (1.0, .52, .02, .02, .02, 2)], L, 60, 6)]
    c += [at(shape('radiador', [[(.19 * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)), .19 * math.copysign(abs(math.sin(a)) ** .6, math.sin(a)) + .01) for a in np.linspace(0, 2 * pi, 40)[:-1]]], .05, M, .018), (0, -.985, .42), (pi / 2, 0, 0))] + [at(box('lama', .018, .03, .3, M, .005), (-.13 + .052 * i, -1.01, .43)) for i in range(6)] + [at(lathe('tapon', smooth_prof([(.05, 0), (.05, .04), (.03, .06), (.045, .09), (0, .12)], 2), M, 16), (0, -.86, .64))]
    c += [at(lathe('faro', smooth_prof([(0, -.12), (.07, -.1), (.115, 0), (.125, .04), (.11, .05), (0, .065)], 3), M, 28), (s * .3, -.86, .62), (pi / 2, 0, 0)) for s in (-1, 1)] + [tube('soporte', [(s * .16, -.8, .52), (s * .3, -.82, .56)], .025, M, 8) for s in (-1, 1)]
    c += [tube('banera', [(.25 * math.cos(a), .28 + .27 * math.sin(a), .735 - .02 * math.cos(a) ** 2 - .05 * math.sin(a)) for a in np.linspace(0, 2 * pi, 40)[:-1]], .035, L, 10, True), at(lathe('fondo', [(0, 0), (.25, .0), (.25, .02), (0, .02)], L, 32), (0, .28, .7))]
    pb = shape('cristal', [[(.2 * math.cos(a), .17 * math.sin(a)) for a in np.linspace(0, pi, 20)]], .015, M, .005); c.append(at(pb, (0, -.02, .72), (pi / 2 - .35, 0, 0)))
    c += [tube('escape', [(.31, -.45, .47), (.42, -.4, .44), (.46, -.2, .4), (.45, .3, .37), (.43, .82, .36)], .045, M, 12, kind='N')] + [tube('colector', [(.28, y, .52), (.39, y + .04, .49), (.45, y + .12, .41)], .03, M, 8, kind='N') for y in (-.3, -.16, -.02)]
    c += [tube('ejeD', [(-.55, -.6, .3), (.55, -.6, .3)], .035, M, 10), tube('ejeT', [(-.6, .5, .34), (.6, .5, .34)], .035, M, 10)] + [remache((s * .3, y, .62), M, .02, (s, 0, .6)) for s in (-1, 1) for y in (-.62, -.44, -.26)] + [tube('correa', [(.275 * math.cos(a) * 1.02, -.34, .44 + .285 * math.sin(a) * 1.03) for a in np.linspace(.0, pi, 18)], .022, L, 6)]
    P_ = {'cuerpo': c, 'cabeza': [loft('busto', [(.68, .27, .19, .13, .13, 2.4), (.82, .27, .17, .12, .12, 2.2), (.9, .27, .08, .08, .08, 2)], L, 32, 4, 'z'), bola(.165, L, (0, .26, 1.04), (1, 1.05, 1.08), 32), tube('visera', [(.15 * math.cos(a), .25 - .19 * math.sin(a), 1.12) for a in np.linspace(.2, pi - .2, 14)], .022, L, 8)] + [at(lathe('gafa', [(0, .02), (.045, .02), (.05, .035), (.062, .03), (.065, 0)], M, 20), (s * .066, .1, 1.05), (pi / 2, 0, s * .3)) for s in (-1, 1)] + [bola(.03, L, (0, .085, .99), n=12)] + [tube('bufanda', [(.12, .32, .88), (.2, .5, .92), (.16, .7, .86), (.22, .86, .92)], .05, L, 8, kind='N', rs=[1.3, 1.1, 1, .8])] + [lathe('nudo', [(.1, .84), (.15, .87), (.14, .92), (.09, .93)], L, 24)]}
    P_['cabeza'][-1].location = (0, .27, 0)
    for k, y, r, w, x in (('ruedasD', -.6, .3, .2, .56), ('ruedasT', .5, .34, .25, .6)): P_[k] = [pon(rueda(r, w, L, M, 8), (s * x, y, r)) for s in (-1, 1)]
    return P_
def rana(L, M):
    c = [loft('cuerpo', [(-.74, .52, .03, .03, .03, 2), (-.7, .52, .36, .12, .14, 2.2), (-.5, .55, .56, .22, .28, 2.3), (-.15, .56, .62, .32, .36, 2.3), (.25, .5, .56, .32, .32, 2.2), (.6, .38, .34, .2, .22, 2), (.8, .3, .1, .08, .08, 2), (.84, .29, .02, .02, .02, 2)], L, 64, 6)]
    for s in (-1, 1): c += [bola(.2, L, (s * .33, -.42, .84), (1, 1, 1), 32), at(lathe('parpado', smooth_prof([(.205, .02), (.212, .05), (.17, .14), (.09, .2), (0, .215)], 3), L, 32), (s * .33, -.4, .85), (-.12, s * .3, 0))]
    c += [tube('costura', [(s * w, y, z) for y, z, w in ((-.71, .52, .3), (-.52, .54, .565), (-.15, .55, .628), (.25, .49, .568), (.6, .375, .345), (.81, .3, .09))], .015, M, 6, kind='N') for s in (-1, 1)]
    for s in (-1, 1):
        c += [tube('brazo', [(s * .46, -.36, .46), (s * .62, -.42, .3), (s * .56, -.56, .08)], .085, L, 12, kind='N', rs=[1.2, 1, .8])] + [tube('dedo', [(s * .56, -.54, .05), (s * .56 + a, -.76, .035)], .042, L, 8, rs=[1, .8]) for a in (-.12, 0, .12)] + [bola(.05, L, (s * .56 + a, -.77, .04), n=12) for a in (-.12, 0, .12)]
    P_ = {'cuerpo': c}
    for s, k in ((-1, 'pataI'), (1, 'pataD')):
        P_[k] = [tube('muslo', [(s * .42, .36, .42), (s * .66, .1, .44), (s * .74, -.12, .34)], .17, L, 16, kind='N', rs=[1, 1.1, .6]), tube('pierna', [(s * .74, -.12, .32), (s * .76, .15, .2), (s * .72, .5, .1)], .09, L, 12, kind='N', rs=[1.1, .9, .7]), remache((s * .84, -.02, .4), M, .035, (s, 0, 0)), remache((s * .55, .32, .55), M, .04, (s, 0, .6))] + [tube('dedo', [(s * .72, .5, .07), (s * (.74 + a), .16, .035)], .045, L, 8, rs=[1.1, .7]) for a in (-.14, 0, .14)] + [bola(.052, L, (s * (.74 + a), .15, .04), n=12) for a in (-.14, 0, .14)]
    return P_
def raton(L, M):
    c = [loft('cuerpo', [(-.86, .3, .02, .02, .02, 2), (-.82, .3, .07, .065, .06, 2), (-.62, .34, .2, .19, .17, 2), (-.3, .42, .38, .34, .28, 2.1), (.1, .48, .5, .44, .35, 2.2), (.45, .46, .46, .4, .33, 2.2), (.7, .38, .26, .24, .24, 2), (.8, .34, .04, .04, .04, 2)], L, 60, 6), bola(.062, L, (0, -.87, .31), n=20)]
    c += [tube('costura', [(s * w, y, z) for y, z, w in ((-.8, .3, .09), (-.6, .34, .215), (-.3, .415, .388), (.1, .47, .508), (.45, .455, .468), (.72, .375, .24))], .013, M, 6, kind='N') for s in (-1, 1)]
    for s in (-1, 1):
        c += [bola(.05, L, (s * .17, -.6, .47), n=18)] + [tube('bigote', [(s * .06, -.78, .3), (s * .22, -.86, .34 + a), (s * .42, -.84, .34 + 2.4 * a)], .009, M, 4, kind='N') for a in (-.04, 0, .05)]
        c += [pon(lathe('oreja', smooth_prof([(0, -.02), (.12, -.015), (.2, .02), (.235, .06), (.225, .075), (.18, .04), (.1, .01), (0, .005)], 3), L, 40), (s * .3, -.26, .88), (pi / 2 - .25, 0, s * .35)), tube('oreja pie', [(s * .2, -.2, .7), (s * .27, -.24, .78)], .05, L, 8)]
        c += [tube('mano', [(s * .26, -.42, .24), (s * .3, -.52, .12)], .05, L, 8, rs=[1, .7])]
    c += [tube('cola', [(0, .78, .34), (.04, .98, .28), (.2, 1.1, .3), (.22, 1.2, .42), (.06, 1.24, .5), (-.06, 1.16, .56)], .034, L, 10, kind='N', rs=[1.4, 1.2, 1, .9, .7, .4])]
    P_ = {'cuerpo': c}
    for k, y, r, x in (('ruedasD', -.28, .15, .3), ('ruedasT', .36, .2, .43)): P_[k] = [pon(rueda(r, .09, L, M, 5), (s * x, y, r)) for s in (-1, 1)] + [tube('eje', [(-x, y, r), (x, y, r)], .022, M, 8)]
    return P_
TODOS = dict(robot=robot, pato=pato, coche=coche, rana=rana, raton=raton)
DEC = dict(cocheruedasD=.4, cocheruedasT=.4, ratonruedasD=.35, ratonruedasT=.35, cochecuerpo=.7, ratoncuerpo=.75, ranacuerpo=.8, patocuerpo=.8)   # cuánto se aligera cada pieza
def llave():
    m = mat('oro', '#e8b257', .25, 1); f = []
    for s in (-1, 1): f.append([(s * (.25 + .19 * math.cos(a) * (1 + .12 * math.cos(a))), .34 + .17 * math.sin(a)) for a in np.linspace(0, 2 * pi, 40)[:-1]]); f.append([(s * (.27 + .10 * math.cos(a)), .34 + .085 * math.sin(a)) for a in np.linspace(0, 2 * pi, 30)[:-1]])
    o = [at(shape('ala', [f[2 * i], f[2 * i + 1]], .06, m, .02), (0, 0, 0), (pi / 2, 0, 0)) for i in (0, 1)] + [lathe('vastago', [(0, 0), (.055, 0), (.055, .18), (.085, .2), (.085, .235), (.06, .25), (.06, .42), (.07, .44), (.04, .48), (0, .49)], m, 18), lathe('casquillo', [(.05, .03), (.1, .025), (.115, -.02), (.12, -.05)], m, 22)]
    return join('llave', o)
# ---- pintura
def ruido(p, s, seed=0):
    r = np.random.RandomState(seed); q = p * s; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); T = r.rand(4096); h = lambda a, b, c: T[(a * 73 + b * 179 + c * 283) & 4095]; o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + h(i[..., 0] + a, i[..., 1] + b, i[..., 2] + c) * np.where(a, f[..., 0], 1 - f[..., 0]) * np.where(b, f[..., 1], 1 - f[..., 1]) * np.where(c, f[..., 2], 1 - f[..., 2])
    return o
hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
class Lienzo:
    def __init__(s, p, n, part, met): s.p, s.n, s.part, s.met = p, n, part, met; s.x, s.y, s.z = p[..., 0], p[..., 1], p[..., 2]; s.c = np.zeros(p.shape) + .5
    def de(s, *k): return np.isin(s.part, k)
    def pinta(s, col, m, a=1): m = np.clip(np.asarray(m, float) * a, 0, 1)[..., None]; s.c = s.c * (1 - m) + (hx(col) if isinstance(col, str) else col) * m
def lt(d, w=.008): return np.clip(.5 - d / w / 2, 0, 1)   # 1 dentro (d < 0)
def linea(d, g, w=.008): return lt(np.abs(d) - g, w)
def pintar(k, l, N):
    """N: nombres de las piezas pequeñas, por número"""
    x, y, z, ax = l.x, l.y, l.z, np.abs(l.x); es = lambda *q: np.isin(l.part, [i for i, n in enumerate(N) if n.split('.')[0] in q]); P_ = l.pinta; ang = lambda a, b: np.arctan2(a, b)
    if k == 'robot':
        P_('#2f8fd8', es('torso', 'hombro')); P_('#bfe3f7', es('torso') * linea(np.maximum(np.abs(x) / .40, np.abs(z - .88) / .31) - 1, .035)); P_('#f2c230', es('torso') * lt(.665 - z) * lt(z - .7)); P_('#1b4f86', es('torso') * (y > .1))
        for i, c in enumerate(('#e8402c', '#f6c62d', '#4fc06a')): P_(c, es('boton') * (np.abs(x - .13 - .12 * i) < .06))
        P_('#3aa0e4', es('cabeza')); P_('#bfe3f7', es('cabeza') * linea(np.maximum(np.abs(x) / .3, np.abs(z - 1.58) / .2) - 1, .03) * (y < -.2)); P_('#17324f', es('cabeza') * lt(np.maximum(np.abs(x) - .19, np.abs(z - 1.45) - .062)) * (y < -.2))
        e = np.hypot(ax - .155, z - 1.63); P_('#e4e7ea', es('ojo')); P_('#ffd23c', es('ojo') * lt(e - .09)); P_('#e8402c', es('ojo') * lt(e - .06)); P_('#2a0b08', es('ojo') * lt(e - .034)); P_('#ffffff', es('ojo') * lt(np.hypot(x - np.sign(x) * .155 + .025, z - 1.658) - .014))
        P_('#d8dde2', es('b')); P_('#8f9aa5', es('b') * (np.sin(z * 90) > .3) * (z > .7)); P_('#2f8fd8', es('pierna')); P_('#f2c230', es('pierna') * linea(z - .42, .025)); P_('#e8402c', es('zapato')); P_('#ffd9a0', es('zapato') * linea(z - .1, .012)); P_('#8d1d12', es('zapato') * linea(y + .26, .01) * (z > .1))
        d = np.hypot(x + .17, z - .98); a = ang(z - .98, x + .17); g = es('esfera'); P_('#fdf3d8', g * lt(d - .2)); P_('#2a1a10', g * lt(np.abs(d - .1) - .014) * (np.cos(a * 12) > .7) * (z > .95)); P_('#e0301e', g * lt(np.abs((x + .17) * .8 - (z - .98) * .6) - .01) * (z > .97) * lt(d - .1)); return
    if k == 'pato':
        am = '#ffc91f'; P_(am, es('cuerpo', 'cuello', 'ala', 'bola', 'pluma')); P_('#fff3c4', es('cuerpo') * lt(z - .42 - .05 * np.sin(y * 14), .1)); P_('#f29b12', es('cuerpo', 'cuello') * linea(np.hypot(y + .35, z - .95) - .33, .012) * 0)
        for i in range(5): P_('#e88a0c', es('ala') * linea(np.hypot(y + .42, (z - .7) * 1.35) - .3 - .125 * i, .013))
        P_('#e88a0c', es('ala') * linea(z - .5, .01) * 0); P_('#ffffff', es('ala') * lt(np.hypot(y + .1, z - .76) - .045))
        for i in range(4): P_('#e88a0c', es('cuerpo') * linea(np.abs(x) - .06 * i - .02 * np.sin(y * 30), .01) * (y > .5) * (z > .75))
        P_('#d6362c', es('cuello') * lt(z - .935) * lt(.8 - z)); P_('#ffffff', es('cuello') * lt(np.hypot(((ang(x, -(y + .38)) * .25 + .06) % .12) - .06, z - .867) - .026)); P_('#ff7a1c', es('pico', 'pico2', 'pata', 'canilla')); P_('#b8430a', es('pico') * lt(np.hypot(ax - .05, y + .86) - .017) * (z > 1.24)); P_('#b8430a', es('pata') * linea(ax - .27, .008) * (z > .03))
        e = es('bola') * (y < -.55) * (z < 1.6); P_('#fffdf4', e * lt(np.hypot(ax - .19, z - 1.385) - .088)); P_('#1a0d08', e * lt(np.hypot(ax - .185, z - 1.385) - .062)); P_('#ffffff', es('bola') * lt(np.hypot(x - np.sign(x) * .2 + .012, z - 1.412) - .015) * (y < -.65)); P_('#f59a7a', es('bola') * lt(np.hypot(ax - .24, z - 1.24) - .06, .04) * (y < -.5), .7)
        P_('#fbfbf4', es('gorra')); P_('#1f4fa8', es('gorra') * lt(z - 1.565 - x * .1)); P_('#d6362c', es('bola') * (z > 1.66)); return
    if k == 'coche':
        P_('#d92b20', es('morro', 'banera')); P_('#fff4dc', es('morro') * lt(np.abs(x) - .085) * (z > .5)); P_('#8f130c', es('morro') * linea(np.abs(x) - .1, .008) * (z > .5)); P_('#8f130c', es('morro') * linea(z - .46, .008))
        for i in range(7): P_('#5a0a06', es('morro') * lt(np.maximum(np.abs(y + .66 - i * .07) - .015, np.abs(z - .55 + .2 * np.abs(y + .4) * 0) - .045)) * (ax > .15))
        for s in (-1, 1):
            d = np.hypot(y - .34, z - .5); g = es('morro') * (x * s > .1); P_('#fff4dc', g * lt(d - .155)); P_('#1c1411', g * linea(d - .155, .01)); u = (y - .34) * -s * -1; v = z - .5; P_('#1c1411', g * lt(np.maximum(np.abs(u) - .065, np.abs(v - .07) - .017))); P_('#1c1411', g * lt(np.maximum(np.abs(u * s * s + (0.0) - (.048 + (v - .07) * .42) * 1) - .02, np.maximum(v - .08, -.1 - v))))
        P_('#fff4dc', es('morro') * linea(np.hypot(x, (y - .72)) - .08, .01) * (z > .5)); P_('#4a2a17', es('fondo', 'correa')); P_('#5b3318', es('busto')); P_('#8a5a2c', es('bola')); P_('#f3c79c', es('bola') * lt(np.hypot(x, (z - 1.0) * .9) - .115) * (y < .22)); P_('#5b3318', es('bola') * (z > 1.075)); P_('#3a1f0e', es('visera')); P_('#e88f6c', es('bola') * lt(np.hypot(ax - .085, z - .965) - .03, .03) * (y < .2), .8); P_('#8a2a1c', es('bola') * linea(np.hypot(x, z - 1.0) - .075, .008) * (z < .955) * (ax < .05) * (y < .2)); P_('#fff4dc', es('bufanda', 'nudo')); P_('#2a63c0', es('bufanda') * (np.sin(y * 48) > .2)); P_('#2a63c0', es('nudo') * linea(z - .885, .014))
        P_('#1b1b1d', es('rueda')); r = np.where(y < 0, np.hypot(y + .6, z - .3) / .3, np.hypot(y - .5, z - .34) / .34); P_('#efe6d2', es('rueda') * linea(r - .8, .05)); P_('#3b3b3e', es('rueda') * (np.sin(ang(y + np.where(y < 0, .6, -.5), z - .32) * 26) > .4) * (r > .97)); return
    if k == 'rana':
        P_('#46b03a', es('cuerpo', 'parpado', 'brazo', 'dedo', 'muslo', 'pierna')); P_('#fff2b8', es('cuerpo') * lt(z - .5 + .03 * np.cos(x * 6), .02)); arr = es('cuerpo') * (z > .55)
        for a, b, r in ((0, .42, .16), (.3, .12, .13), (-.3, .12, .13), (.02, -.12, .14), (.34, .5, .09), (-.34, .5, .09), (.44, -.14, .085), (-.44, -.14, .085), (0, -.42, .07), (.18, -.32, .05), (-.18, -.32, .05)): d = np.hypot(x - a, (y - b) * .9) - r * (1 + .1 * np.sin(5 * ang(x - a, y - b) + a * 9)); P_('#c8e84a', arr * lt(d - .028)); P_('#1c6b2a', arr * lt(d))
        for i, c in enumerate(('#1c6b2a',)): P_(c, es('muslo', 'pierna') * (np.sin(y * 24 + z * 9) > .45))
        P_('#c8e84a', es('dedo', 'bola') * (z < .2)); my = .50 + .07 * (ax / .5) ** 2; P_('#7d1626', es('cuerpo') * linea(z - my, .02) * (y < -.42)); P_('#f49a86', es('cuerpo') * lt(np.hypot(ax - .44, z - .47) - .055, .03) * (y < -.45), .8); P_('#1c6b2a', es('cuerpo') * lt(np.hypot(ax - .07, z - .635) - .016) * (y < -.6))
        o = es('bola') * (z > .5); P_('#fffbe9', o); d = np.hypot(ax - .345, z - .865); f = o * (y < -.42); P_('#f5b81c', f * lt(d - .115)); P_('#17110c', f * lt(np.hypot((ax - .345) * .8, (z - .865) * 1.1) - .07)); P_('#ffffff', f * lt(np.hypot(x - np.sign(x) * .345 + .035, z - .905) - .026)); P_('#1c6b2a', es('parpado') * lt(np.abs(z - (.86 - (y + .4) * .6)) - .012) * 0); return
    if k == 'raton':
        P_('#8f86c9', es('cuerpo', 'oreja', 'oreja pie')); P_('#efe9ff', es('cuerpo') * lt(z - .27 - .1 * (y + .3) ** 2, .02)); P_('#f29ab0', es('mano', 'cola')); P_('#f7a8bd', es('oreja') * lt(np.hypot(ax - .3, (z - .88)) - .165) * (y < -.2)); P_('#c96a86', es('cola') * (np.sin(ang(x, 1.3 - y) * 0 + (y * 1 + z + x) * 70) > .7))
        g = es('cuerpo') * lt(np.abs(y - .2) - .3) * (z > .3); P_('#d23a5e', g); P_('#ffd56a', es('cuerpo') * linea(np.abs(y - .2) - .3, .02) * (z > .3)); P_('#ffd56a', es('cuerpo') * linea(z - .31, .018) * (np.abs(y - .2) < .3))
        a0 = ang(x, z - .48); u = ((a0 * .5 / .2 + .5) % 1 - .5) * .2; v = ((y - .2) / .2 + .5) % 1 * .2 - .1; r = np.hypot(u, v); q = ang(u, v); P_('#ffe9a8', g * lt(r - .038 * (1 + .45 * np.cos(5 * q)), .006))
        P_('#120c12', es('bola')); P_('#ffffff', es('bola') * lt(np.hypot(x - np.sign(x) * .18 + .01, z - .49) - .013) * (y > -.7)); P_('#ff6f8d', es('bola') * (y < -.8)); P_('#fff', es('bola') * lt(np.hypot(x + .02, z - .34) - .013) * (y < -.8)) if 0 else None; P_('#574d96', es('cuerpo') * linea(np.hypot(ax - .17, z - .49) - .075, .006) * (y < -.5)); P_('#b14a68', es('cuerpo') * linea(z - .245 - 1.1 * ax, .007) * (y < -.7) * (ax < .05))
        P_('#e9dcc0', es('rueda')); r = np.where(y < .05, np.hypot(y + .28, z - .15) / .15, np.hypot(y - .36, z - .2) / .2); P_('#d23a5e', es('rueda') * lt(r - .72))
def hacer(k, S=1024, prueba=False, muestras=48):
    L, M = mats(); partes = TODOS[k](L, M); obs, rg, N = [], {}, []; bpy.context.view_layer.update()
    for p, l in partes.items():
        rg[p] = (len(obs), len(obs) + len(l)); obs += l
    for i, o in enumerate(obs): o.data.attributes.new('num', 'FLOAT', 'FACE').data.foreach_set('value', np.full(len(o.data.polygons), i, np.float32)); N.append(o.name)
    J = join(k, obs); print(k, len(J.data.polygons), 'caras'); unwrap(J, .004, 60)
    def emite(nodo, *a):
        olds = list(J.data.materials); q = bpy.data.materials.new('e'); q.use_nodes = True; n = q.node_tree.nodes; n.clear(); e = n.new('ShaderNodeEmission'); o = n.new('ShaderNodeOutputMaterial'); t = n.new(nodo)
        if a: t.attribute_name = a[0]
        q.node_tree.links.new(t.outputs['Fac' if a else 'Position'], e.inputs[0]); q.node_tree.links.new(e.outputs[0], o.inputs[0])
        for i in range(len(olds)): J.data.materials[i] = q
        r = bake(J, S, 'EMIT', 1, margin=8) if len(set(olds)) == 1 else bake1(J, q, S); 
        for i, m in enumerate(olds): J.data.materials[i] = m
        return r
    def bake1(o, q, S):   # un solo material repetido en todas las ranuras
        im = bpy.data.images.new('b', S, S, alpha=False, float_buffer=True); bpy.context.scene.cycles.samples = 1; t = q.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; q.node_tree.nodes.active = t; t.select = True; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='EMIT', margin=8); r = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(r); bpy.data.images.remove(im); return r.reshape(S, S, 4)[::-1]
    pos = emite('ShaderNodeNewGeometry')[..., :3]; num = np.round(emite('ShaderNodeAttribute', 'num')[..., 0]).astype(int); bpy.context.scene.world.light_settings.distance = .5; suelo = mesh('suelo', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], L); ao = bake(J, S, 'AO', muestras, 8)[..., 0]; bpy.data.objects.remove(suelo)
    met = np.isin(num, [i for i, o in enumerate(N) if 0]); l = Lienzo(pos, np.zeros(num.shape), num, met); mm = [None] * len(N)
    for f in J.data.polygons: pass
    at_ = np.empty(len(J.data.polygons), np.float32); J.data.attributes['num'].data.foreach_get('value', at_); mi = np.empty(len(J.data.polygons), np.int32); J.data.polygons.foreach_get('material_index', mi); nm = [m.name.split('.')[0] for m in J.data.materials]
    es_m = np.zeros(len(N), bool)
    for i in range(len(N)): q = mi[at_ == i]; es_m[i] = nm[np.bincount(q).argmax()] == 'metal' if len(q) else False
    N = [n.split('.')[0] for n in N]; es_m &= np.array([n != 'rueda' for n in N]); pintar(k, l, N); metal = es_m[np.clip(num, 0, len(N) - 1)]; l.c[metal] = hx('#dfe0de'); la = np.isin(num, [i for i, n in enumerate(N) if n in ('costura',)]); l.c[la] = hx('#e9c57c')
    if k in ('coche', 'raton'):   # la rueda lleva goma pintada y llanta de metal en la misma pieza
        w = np.isin(num, [i for i, n in enumerate(N) if n == 'rueda']); y, z = l.y, l.z; r = (np.where(y < 0, np.hypot(y + .6, z - .3) / .3, np.hypot(y - .5, z - .34) / .34) if k == 'coche' else np.where(y < .05, np.hypot(y + .28, z - .15) / .15, np.hypot(y - .36, z - .2) / .2)); l.c[w & (r < .69)] = hx('#e8c46c' if k == 'coche' else '#d23a5e')
    v = .5 * ruido(pos, 5, 1) + .3 * ruido(pos, 14, 2) + .2 * ruido(pos, 40, 3); c = l.c * (.9 + .2 * v)[..., None]; ras = (ruido(pos * np.array([1, .25, 1]), 60, 4) > .93) * (ruido(pos, 6, 5) > .62); c = np.where(ras[..., None], c * .55 + .4 * hx('#cfc6b4'), c)
    c = c * (.28 + .72 * np.clip(ao * 1.08, 0, 1) ** .8)[..., None]; from PIL import Image
    im = Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)); d = TALLER + f'filo_{k}.png' if prueba else OUT + f'filo_{k}.webp'; im.save(d, quality=82, method=6) if not prueba else im.save(d); print(d, os.path.getsize(d) // 1024, 'KB'); return J, rg, im
def textura(J, k, im):
    """materiales con la pintura puesta, para verlos o para salir de atrezo en la tienda"""
    p = TALLER + f'filo_{k}_t.png'; im.save(p)
    for m in J.data.materials: n = m.node_tree.nodes; t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); m.node_tree.links.new(t.outputs[0], n['Principled BSDF'].inputs['Base Color'])
def trozo(J, a, b):
    d = J.data.copy(); o = bpy.data.objects.new('t', d); bpy.context.scene.collection.objects.link(o); q = bmesh.new(); q.from_mesh(d); y = q.faces.layers.float['num']; bmesh.ops.delete(q, geom=[f for f in q.faces if not a - .5 < f[y] < b - .5], context='FACES'); q.to_mesh(d); q.free(); return o
if __name__ == '__main__':
    que = sys.argv[1]; quien = sys.argv[2:] or list(TODOS); S = reset(24); prueba = que == 'prueba'
    if not prueba and not sys.argv[2:]: pieza(OUT + 'filo_llave.pza', llave(), dist=.3)
    for i, k in enumerate(quien):
        for o in list(bpy.data.objects):   # nadie alrededor: haría sombra al calcular la oclusión
            o.location.z += 50
        J, rg, im = hacer(k, 512 if prueba else 1024, prueba, 16 if prueba else 64); textura(J, k, im)
        if prueba: J.location.x = (i - (len(quien) - 1) / 2) * 2.0
        else:
            for p, (a, b) in rg.items(): o = trozo(J, a, b); pieza(OUT + f'filo_{k}_{p}.pza', o, ao=False, uv='UVMap', dec=DEC.get(k + p)); bpy.data.objects.remove(o)
            bpy.data.objects.remove(J); bpy.data.batch_remove(bpy.data.materials)   # si no, los nombres del siguiente llevarían .001
    if prueba:
        for o in bpy.data.objects: o.location.z = 0
        q = llave(); q.location = (0, -1.6, 0); w = max(2.6, 2.05 * len(quien)); mesh('s', [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)], mat('mesa', '#b98a56', .4)); area((-4, -6, 8), (0, 0, 0), 4, 900, '#fff0d8'); area((5, -4, 5), (0, 0, 1), 3, 300, '#cfe0ff'); area((0, 6, 6), (0, 0, 1), 5, 400, '#ffc890'); world('#40302a', .8); camera((0, -11, 6.2), (0, 0, .75), 15 if len(quien) > 2 else 13); shot(TALLER + 'filo_juguetes.jpg', 1500 if len(quien) > 2 else 800, 560 if len(quien) > 2 else 800, 32, 1)
