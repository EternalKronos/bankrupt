"""La portada de cada juego: el título hecho con cosas de la escena y el botón de jugar.  python3 portada.py filo|gota|domino|pararrayos|marco [ver]
Todo sale mirando a -Y (la cámara) y en tamaño 1: la escala y el sitio los pone el juego. Un juego nuevo: añade aquí su función o usa `marco` con sus letras (python3 portada.py marco ID "LA|GOTA").
Las tipografías (OFL) están en tools/lib/letras; al juego solo va la forma de cada letra."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(AQUI, '..', '..', 'juego', 'img', ''); R = random.Random(7)
def letra(n):
    if n == 'rozha': return font()
    p = f'/tmp/{n}.ttf'
    if not os.path.exists(p):
        from fontTools.ttLib import TTFont
        t = TTFont(os.path.join(AQUI, '..', 'lib', 'letras', n + '.woff2')); t.flavor = None; t.save(p)
    return p
CLAVE = lambda ch: {'Ó': 'O2', 'Á': 'A2', 'É': 'E2', 'Í': 'I2', 'Ú': 'U2', 'Ñ': 'N2'}.get(ch, ch if ch.isupper() else ch + '_') if ch.isalpha() else 'x%02x' % ord(ch)   # nombre de archivo de una letra (las minúsculas llevan _)
FRENTE = Matrix.Rotation(pi / 2, 4, 'X')   # lo dibujado en XY, con z hacia arriba, pasa a mirar a la cámara
def frente(o, loc=(0, 0, 0)): o.matrix_world = Matrix.Translation(loc) @ FRENTE @ o.matrix_world; bpy.context.view_layer.update(); return o
def centra(o, alto=None, ancho=None):
    """letra centrada en su caja y escalada a ese alto o ancho"""
    v = np.array([o.matrix_world @ Vector(c) for c in o.bound_box]); a, b = v.min(0), v.max(0); k = min(alto / (b[1] - a[1]) if alto else 9e9, ancho / (b[0] - a[0]) if ancho else 9e9); o.matrix_world = Matrix.Diagonal((k, k, 1, 1)) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, 0)) @ o.matrix_world; bpy.context.view_layer.update(); return o
def redondo(w, h, r, d=0, n=10, m=8):
    """rectángulo de esquinas redondas metido d hacia dentro, siempre con los mismos puntos"""
    w, h, r = w - 2 * d, h - 2 * d, max(r - d, 1e-3); p = []; r = min(r, w / 2, h / 2)
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 1), (-w / 2 + r, -h / 2 + r, 2), (w / 2 - r, -h / 2 + r, 3)):
        c = [(cx + r * math.cos((a + i / n) * pi / 2), cy + r * math.sin((a + i / n) * pi / 2)) for i in range(n + 1)]
        if p: q = p[-1]; p += [(q[0] + (c[0][0] - q[0]) * i / m, q[1] + (c[0][1] - q[1]) * i / m) for i in range(1, m)]
        p += c
    q, c = p[-1], p[0]; return p + [(q[0] + (c[0] - q[0]) * i / m, q[1] + (c[1] - q[1]) * i / m) for i in range(1, m)]
def ovalo(w, h, r=0, d=0, n=10, m=8, e=2.5):
    k = 4 * (n + 1) + 4 * (m - 1); f = lambda c, q: math.copysign(abs(c) ** (2 / q), c); return [((w / 2 - d) * f(math.cos(2 * pi * i / k), e), (h / 2 - d) * f(math.sin(2 * pi * i / k), e)) for i in range(k)]
def anillos(name, forma, w, h, r, prof, m, tapa=True, ang=.6):
    """barre un perfil (metido, altura) alrededor de una forma; con tapa, cierra el último anillo"""
    v, f = [], []; N = 0
    for d, z in prof: q = forma(w, h, r, d); N = len(q); v += [(x, y, z) for x, y in q]
    for j in range(len(prof) - 1):
        for i in range(N): a, b = j * N + i, j * N + (i + 1) % N; f.append((a, b, b + N, a + N))
    if tapa:   # tapa en malla para que la luz corra bien por encima
        q = v[-N:]; K = 5; base = len(v) - N
        for k in range(1, K):
            t = 1 - k / K; v += [(x * t, y * t, z) for x, y, z in q]
        for k in range(K - 1):
            for i in range(N): a, b = base + k * N + i, base + k * N + (i + 1) % N; f.append((a, b, b + N, a + N))
        c = len(v); v.append((0, 0, q[0][2])); s = base + (K - 1) * N; f += [(s + i, s + (i + 1) % N, c) for i in range(N)]
    return mesh(name, v, f, m, True, ang)
def luna(r, a, n=7): return [(r * (1 - math.cos(t)), r * math.sin(t) * a) for t in np.linspace(0, pi / 2, n)]   # canto redondo
def rotulo(t, tipo, alto, ancho, z, fondo, m, bev=.012, esp=1., res=6, gordo=0.):
    """texto centrado a la altura z. gordo ensancha el trazo hacia fuera, para hacer el contorno de otro igual"""
    c = bpy.data.curves.new('r', 'FONT'); c.body = t; c.size = 1; c.font = bpy.data.fonts.load(letra(tipo), check_existing=True); c.align_x = c.align_y = 'CENTER'; c.resolution_u = res; q = conv(link(bpy.data.objects.new('m', c.copy()), None, False)); a, b = np.array(q.bound_box).min(0), np.array(q.bound_box).max(0); bpy.data.objects.remove(q); k = min(alto / (b[1] - a[1]), ancho / ((b[0] - a[0]) * esp) if ancho else 9e9)
    c.extrude = fondo / 2 / k; c.bevel_depth = bev / k; c.bevel_resolution = 3; c.offset = gordo / k; o = conv(link(bpy.data.objects.new('r', c), None, False), m); o.data.transform(Matrix.Translation((0, 0, z)) @ Matrix.Diagonal((k * esp, k, k, 1)) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, 0))); return o
def sale(nombre, obs, dist=.4, dec=None, **k): o = join(nombre, [q for q in obs if q]); frente(o); pieza(OUT + nombre + '.pza', o, dist=dist, dec=dec, limpio=('rojo', 'marfil', 'negro', 'verde'), **k); return o
def M(n):
    return bpy.data.materials.get(n) or mat(n)
# ---------------------------------------------------------------- Al filo: tacos de madera de aprender a leer
COL = ('#2f7fd0', '#f0b51c', '#d32f22', '#43a637', '#8a7fd0')
def dibujo(k):
    s = lambda n, a, b, g=0: [((a if i % 2 == 0 else b) * math.cos(pi * i / n + pi / 2 + g), (a if i % 2 == 0 else b) * math.sin(pi * i / n + pi / 2 + g)) for i in range(2 * n)]
    c = lambda r, x=0, y=0, n=36: [(x + r * math.cos(2 * pi * i / n), y + r * math.sin(2 * pi * i / n)) for i in range(n)]
    if k == 0: return [s(5, .3, .13)]
    if k == 1: return [[(.17 * 16 * math.sin(t) ** 3 / 9.5, .17 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 9.5 + .02) for t in np.linspace(0, 2 * pi, 40)[:-1]]]
    if k == 2: return [[(math.cos(a) * r, math.sin(a) * r) for i in range(10) for a, r in ((2 * pi * (i + .0) / 10, .3), (2 * pi * (i + .5) / 10, .3), (2 * pi * (i + .5) / 10, .23), (2 * pi * (i + 1.0) / 10, .23))], c(.1)[::-1]]
    if k == 3: return [[(.28 * math.cos(t), .28 * math.sin(t)) for t in np.linspace(.9, 2 * pi - .9, 30)] + [(.12 + .2 * math.cos(t), .2 * math.sin(t)) for t in np.linspace(2 * pi - 1.4, 1.4, 24)]]
    return [[(0, .3), (.2, 0), (0, -.3), (-.2, 0)]]
def taco(ch, i, S=512):
    """un cubo de lado 1 con marco pintado en cada cara, la letra delante y dibujos a los lados"""
    ma = ramp_mat('arce', 'noise', 1.6, [(.25, '#d8a765'), (.5, '#efcd92'), (.62, '#e2b577'), (.8, '#f6dcaa')], .4, distort=1.2, stretch=(1.2, 9, 9)); pin = [ramp_mat('p%d' % k, 'noise', 7, [(.0, c), (.70, c), (.80, '#dcb27a')], .35, distort=.4, detail=9) for k, c in enumerate(COL)]; cr = ramp_mat('crema', 'noise', 6, [(0, '#fff3d8'), (.7, '#fbe8c4'), (.85, '#dcb27a')], .4, distort=.5, detail=8)
    o = [box('cubo', 1, 1, 1, ma, .045, 4)]; k0 = i % 5; caras = [(Matrix.Identity(4), None), (Matrix.Rotation(pi / 2, 4, 'Z'), (i + 1) % 5), (Matrix.Rotation(-pi / 2, 4, 'Z'), (i + 3) % 5), (Matrix.Rotation(pi, 4, 'Z'), (i + 2) % 5), (Matrix.Rotation(-pi / 2, 4, 'X'), i % 5), (Matrix.Rotation(pi / 2, 4, 'X'), (i + 4) % 5)]
    for G, d in caras:
        q = [anillos('marco', redondo, .87, .87, .09, [(0, -.01), (.0, .006), (.008, .014), (.055, .014), (.063, .006), (.063, -.01)], pin[k0 if d is None else (k0 + d) % 5], False)]
        if d is None: q.append(rotulo(ch, 'alfa-slab-one', .64, .70, .012, .05, pin[k0], .012))
        else: x = shape('dib', dibujo(d), .045, pin[(k0 + 1 + d) % 5], .012); x.location.z = .012; bpy.context.view_layer.update(); q.append(x)
        for x in q: frente(x, (0, -.5, 0)); x.matrix_world = G @ x.matrix_world
        o += q
    bpy.context.view_layer.update(); J = join('taco', o); unwrap(J, .006); c = bake(J, S, 'DIFFUSE', 2, 5); bpy.context.scene.world.light_settings.distance = .16; ao = bake(J, S, 'AO', 48, 5)[..., :1]; c[..., :3] *= .28 + .72 * np.clip(ao, 0, 1) ** 1.3; n = 'port_filo_' + CLAVE(ch); save(c, OUT + n + '.webp', 1, 90, tone=False)
    for q in list(J.data.materials): pass
    J.data.materials.clear(); J.data.materials.append(mat('taco')); pieza(OUT + n + '.pza', J, ao=False, uv='UVMap'); return J
def filo():
    for i, ch in enumerate('ALFIO'): reset(16); taco(ch, (0, 3, 2, 1, 4)[i])
    reset(); sale('port_filo_boton', [anillos('cuerpo', redondo, 3.5, 1.06, .3, [(.0, -.16), (0, .0), (.02, .05), (.06, .085), (.12, .105), (.2, .122), (.3, .134), (.42, .14)], M('rojo')), anillos('filete', redondo, 3.5, 1.06, .3, [(.1, .09), (.1, .115), (.112, .122), (.135, .122), (.147, .115), (.147, .09)], M('crema'), False), rotulo('JUGAR', 'alfa-slab-one', .50, 2.5, .15, .1, M('crema'), .025, 1.06), rotulo('JUGAR', 'alfa-slab-one', .50, 2.5, .14, .05, M('sombra'), .012, 1.06, gordo=.035)])
    reset(); sale('port_filo_marco', [anillos('aro', redondo, 3.86, 1.42, .46, [(.03, -.2), (0, -.12), (0, 0), (.025, .06), (.07, .1), (.12, .105), (.165, .07), (.2, .02), (.24, -.2)], M('oro'), False), anillos('fondo', redondo, 3.7, 1.26, .4, [(0, -.2), (.1, -.19)], M('hueco'))] + [at(lathe('remache', [(0, .055), (.03, .045), (.045, .015), (.05, -.02)], M('oro'), 16), (x, y, .085)) for x in (-1.78, 1.78) for y in (-.42, .42)])
# ---------------------------------------------------------------- botones de los demás
def boton(ID, forma, w, h, r, tipo, texto, cuerpo, letras, sombra=None, filo='crema', aro='oro', alto=.5, esp=1., perlas=0, extra=None, gordo=.03, ancho=None):
    """marco quieto y cuerpo que se hunde, los dos con el centro en (0, 0). Tamaño de fuera: w x h"""
    W, H, q = w - .36, h - .36, max(.05, r - .16); o = [anillos('cuerpo', forma, W, H, q, [(.0, -.16), (0, .0), (.02, .05), (.06, .085), (.12, .105), (.2, .122), (.3, .134), (.42, .14)], M(cuerpo))]
    if filo: o.append(anillos('filete', forma, W, H, q, [(.1, .09), (.1, .115), (.112, .122), (.135, .122), (.147, .115), (.147, .09)], M(filo), False))
    if sombra: o.append(rotulo(texto, tipo, alto, ancho or W * .74, .14, .05, M(sombra), .012, esp, gordo=gordo))
    o.append(rotulo(texto, tipo, alto, ancho or W * .74, .15, .1, M(letras), .024, esp)); o += extra(W, H) if extra else []; sale(f'port_{ID}_boton', o)
    m = [anillos('aro', forma, w, h, r, [(.03, -.2), (0, -.12), (0, 0), (.025, .06), (.07, .1), (.12, .105), (.165, .07), (.2, .02), (.24, -.2)], M(aro), False), anillos('fondo', forma, w - .16, h - .16, max(.05, r - .06), [(0, -.2), (.1, -.19)], M('hueco'))]
    if perlas:
        p = np.array(forma(w, h, r, .085)); d = np.r_[0, np.cumsum(np.hypot(*(np.roll(p, -1, 0) - p).T))]; p = np.vstack([p, p[:1]])
        for k in range(perlas): t = d[-1] * k / perlas; m.append(at(lathe('perla', [(0, .06), (.028, .052), (.046, .028), (.05, 0), (.045, -.02)], M('luz' if perlas > 30 else aro), 10), (float(np.interp(t, d, p[:, 0])), float(np.interp(t, d, p[:, 1])), .1)))
    sale(f'port_{ID}_marco', m)
def puntos(xs, ys, r=.062): return lambda W, H: [at(lathe('punto', [(r, .0), (r * .9, .004), (0, .006)], M('tinta'), 20), (sx * (W / 2 - x), y, .1415)) for sx in (-1, 1) for x in xs for y in ys]
def casa(): reset(); boton('casa', ovalo, 3.9, 1.5, 0, 'rozha', 'JUGAR', 'rojo', 'crema', 'sombra', alto=.56, perlas=44)
# ---------------------------------------------------------------- La gota: letras de cristal en su marco de oro, para llenar de champán
def reparto(tipo, t, sep=0.):
    """dónde cae el centro de cada letra (en emes, desde el centro de la palabra) según la propia tipografía"""
    from fontTools.ttLib import TTFont
    from fontTools.pens.boundsPen import BoundsPen
    f = TTFont(letra(tipo)); c, g, h, e = f.getBestCmap(), f.getGlyphSet(), f['hmtx'], f['head'].unitsPerEm; x, r = 0, []
    for q in t:
        n = c[ord(q)]; b = BoundsPen(g); g[n].draw(b); a = b.bounds or (0, 0, 0, 0); r.append([(x + (a[0] + a[2]) / 2) / e, a[1] / e, a[3] / e, (a[2] - a[0]) / e]); x += h[n][0] + sep * e
    m = (r[0][0] - r[0][3] / 2 + r[-1][0] + r[-1][3] / 2) / 2; return [[round(k, 4) for k in (a - m, b, c_, w)] for a, b, c_, w in r]
def glifo(ch, tipo, fondo, m, bev, gordo, z, res=8, seg=4):
    """una letra en emes, centrada en x y apoyada en su línea"""
    c = bpy.data.curves.new('g', 'FONT'); c.body = ch; c.size = 1; c.font = bpy.data.fonts.load(letra(tipo), check_existing=True); c.resolution_u = res; q = conv(link(bpy.data.objects.new('m', c.copy()), None, False)); a, b = np.array(q.bound_box).min(0), np.array(q.bound_box).max(0); bpy.data.objects.remove(q); e = reparto(tipo, ch)[0][3] / (b[0] - a[0]); c.extrude = max(1e-4, fondo / 2 - bev) / e; c.bevel_depth = bev / e; c.bevel_resolution = seg; c.offset = (gordo - bev) / e; o = conv(link(bpy.data.objects.new('g', c), None, False), m); o.data.transform(Matrix.Translation((0, 0, z)) @ Matrix.Diagonal((e, e, e, 1)) @ Matrix.Translation((-(a[0] + b[0]) / 2, 0, 0))); return o   # Blender no mide las letras en emes: e lo corrige
def gota():
    print('La', reparto('shrikhand', 'La')); print('gota', reparto('shrikhand', 'gota'))
    for ch in 'Lagot':
        reset(); sale('port_gota_' + CLAVE(ch), [glifo(ch, 'shrikhand', .15, M('oro'), .016, .022, 0), glifo(ch, 'shrikhand', .07, M('champan'), .022, -.006, .052)], dist=.12)
    reset(); boton('gota', ovalo, 3.9, 1.5, 0, 'shrikhand', 'Jugar', 'negro', 'dorado', None, filo='oro', alto=.66, perlas=30)
# ---------------------------------------------------------------- Dominó: seis fichas de marfil con la letra arriba y los puntos abajo
PIPS = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}
def domino():
    for i, ch in enumerate('DOMINÓ'):
        reset(); D = .3; o = anillos('marfil', redondo, 1, 2, .1, [(.5, -.02), (.02, -.02), (0, .0), (0, .1), (.012, .13), (.04, .15)], M('marfil')); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.holes_fill(b, edges=b.edges); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
        cut = [rotulo(ch, 'ultra', .70 if ch != 'Ó' else .84, .78, .15, .09, M('letra'), .008, res=5)]; cut[0].data.transform(Matrix.Translation((0, .47 + (.035 if ch == 'Ó' else 0), 0)))
        for x, y in PIPS[i + 1]: cut.append(at(lathe('pip', [(0, -.045), (.06, -.036), (.09, -.012), (.095, .06), (0, .06)], M('tinta'), 24), (x * .24, -.5 + y * .26, .15)))
        cut.append(box('raya', .8, .022, .05, M('tinta'), .004, 1, (0, 0, .15)))
        for c in cut:
            mod(o, 'BOOLEAN', operation='DIFFERENCE', object=c, solver='EXACT', material_mode='TRANSFER'); apply(o); bpy.data.objects.remove(c)
        link(o, None, True, .5); eb = anillos('ebano', redondo, 1, 2, .1, [(.5, -.15), (.04, -.15), (.012, -.13), (0, -.1), (0, -.022), (.02, -.02)], M('negro'), False); e2 = shape('tapa', [redondo(1, 2, .1, .04)[::-1]], .002, M('negro'), 0); e2.location.z = -.15
        sale('port_domino_%d' % i, [o, eb, e2, at(lathe('clavo', [(0, .05), (.04, .042), (.065, .02), (.07, -.01)], M('laton'), 24), (0, 0, .15))], dist=.25)
    reset(); boton('domino', redondo, 3.9, 1.42, .34, 'ultra', 'JUGAR', 'marfil', 'letra', None, filo=None, aro='laton', alto=.52, ancho=2.45, extra=puntos((.27,), (-.26, 0, .26)))
# ---------------------------------------------------------------- Pararrayos: el rótulo de neón de una azotea
def pararrayos():
    reset(); L1, L2 = reparto('tilt-neon', 'PARA', .05), reparto('tilt-neon', 'RRAYOS', .05); an = lambda l: l[-1][0] + l[-1][3] / 2 - l[0][0] + l[0][3] / 2; W = 6.; k1, k2 = W * .86 / an(L1), W / an(L2); y1, y2 = 1.62, -.62; neon, caja = [], []; n = 0
    for t, l, k, y in (('PARA', L1, k1, y1), ('RRAYOS', L2, k2, y2)):
        for ch, (x, *_) in zip(t, l):
            for lista, g, z, b, m in ((neon, 0., .20, .028, M('n%d' % n)), (caja, .10, 0., .012, M('chapa')), (caja, .062, .080, .004, M('hueco'))):
                f = .06 if lista is neon else .14 if m.name == 'chapa' else .04; o = glifo(ch, 'tilt-neon', f, m, b, g, z / k, 2, 2 if lista is neon else 0); o.data.transform(Matrix.Translation((x * k, y, 0)) @ Matrix.Diagonal((k, k, k, 1))); lista.append(o)
            n += 1
    # el andamio: dos torres de celosía, vigas y tirantes
    hi = M('hierro'); tb = lambda a, b, r=.035: tube('t', [a, b], r, hi, 6)
    for sx in (-1, 1):
        for dx in (-.16, .16):
            for dz in (-.62, -.3): caja.append(tb((sx * 2.35 + dx, -2.2, dz), (sx * 2.35 + dx, 3.75, dz)))
        for j in range(12):
            y = -2.2 + j * .496; s = 1 if j % 2 else -1; caja += [tb((sx * 2.35 - .16 * s, y, -.3), (sx * 2.35 + .16 * s, y + .496, -.3), .018), tb((sx * 2.35 - .16, y, -.3), (sx * 2.35 + .16, y, -.3), .018)]
        caja.append(tb((sx * 2.35, 1.2, -.62), (sx * 1.6, -2.2, -2.2), .03))
    for y in (-.75, .55, 1.5, 3.2): caja.append(tb((-3.1, y, -.3), (3.1, y, -.3), .045))
    for x in np.linspace(-2.8, 2.8, 9): caja.append(tb((x, -.95, -.3), (x, -.95, .25), .02))
    caja.append(box('pasarela', 6.1, .05, .5, hi, .01, 1, (0, -.95, -.05)))
    # el pararrayos de verdad, arriba del todo, y el rayo que lo cruza
    caja += [tb((0, 3.2, -.3), (0, 4.5, -.3), .045)] + [at(lathe('bola', [(.11 * math.sin(a), -.11 * math.cos(a)) for a in np.linspace(0, pi, 12)], M('oro'), 20), (0, 4.5, -.3)), tube('punta', [(0, 4.55, -.3), (0, 5.05, -.3)], .035, M('oro'), 8, rs=[1, .05])]
    z = [(.42, 3.95), (-.30, 2.72), (.05, 2.72), (-.28, 1.72), (.5, 3.02), (.12, 3.02), (.42, 3.95)]
    neon_z = tube('rayo', [(x * .95 + .02, 3.32 + (y - 1.72) * .66, .1) for x, y in z[:-1]], .085, M('rayo'), 8, cyc=True)
    a = join('neon', neon); frente(a); pieza(OUT + 'port_pararrayos_neon.pza', a, dist=.2); b = join('caja', caja); frente(b); pieza(OUT + 'port_pararrayos_caja.pza', b, dist=.5, dec=.7); frente(neon_z); pieza(OUT + 'port_pararrayos_rayo.pza', neon_z, dist=.2)
    reset(); boton('pararrayos', redondo, 3.9, 1.42, .24, 'tilt-neon', 'JUGAR', 'hueco', 'neonA', None, filo='neon', aro='acero', alto=.56, esp=1.1)
# ---------------------------------------------------------------- Sin dueño: el botón es un panel de palas con sus cinco letras
def maletas():
    reset(); W, H = 3.86, 1.16; o = [anillos('cuerpo', redondo, W, H, .2, [(.0, -.16), (0, .0), (.02, .05), (.06, .085), (.1, .1), (.13, .1), (.15, .06)], M('hueco'))]
    for i, ch in enumerate('JUGAR'):
        x = (i - 2) * .705
        for s in (-1, 1): q = anillos('pala', redondo, .66, .405, .05, [(0, .06), (0, .13), (.012, .142), (.03, .145)], M('negro')); q.data.transform(Matrix.Translation((x, s * .212, 0))); o.append(q)
        q = rotulo(ch, 'limelight', .56, .56, .15, .03, M('dorado'), .006); q.data.transform(Matrix.Translation((x, 0, 0))); c = box('corte', 2, .02, .5, M('hueco'), 0, loc=(x, 0, .15)); mod(q, 'BOOLEAN', operation='DIFFERENCE', object=c, solver='EXACT'); apply(q); bpy.data.objects.remove(c); o.append(q)
        for s in (-1, 1): o.append(at(lathe('eje', [(0, -.02), (.03, -.02), (.03, .02), (0, .02)], M('oro'), 12), (x + s * .335, 0, .13), (0, pi / 2, 0)))
    sale('port_maletas_boton', o)
    reset(); w, h, r = W + .36, H + .36, .36; sale('port_maletas_marco', [anillos('aro', redondo, w, h, r, [(.03, -.2), (0, -.12), (0, 0), (.025, .06), (.07, .1), (.12, .105), (.165, .07), (.2, .02), (.24, -.2)], M('laton'), False), anillos('fondo', redondo, w - .16, h - .16, r - .06, [(0, -.2), (.1, -.19)], M('hueco'))] + [at(lathe('remache', [(0, .05), (.03, .042), (.042, .015), (.046, -.02)], M('plata'), 16), (x, y, .085)) for x in (-w / 2 + .17, w / 2 - .17) for y in (-h / 2 + .17, h / 2 - .17)])
# ---------------------------------------------------------------- título de serie, para un juego que aún no tiene el suyo
def marco(ID, titulo, tipo='ultra', cara='crema', canto='oro', boton_='', cuerpo='rojo', letras='crema'):
    """letras con relieve que cuelgan de cadenas (Portada.colgado). titulo lleva los renglones separados por |. Con boton_='si' hace también un botón con esa letra y esos colores"""
    reset(); o = []; n = 0; y = 0.; filas = titulo.split('|')
    for f in filas:
        l = reparto(tipo, f, .03); an = l[-1][0] + l[-1][3] / 2 - l[0][0] + l[0][3] / 2; k = 1 / an if len(f) > 3 else min(1 / an, .34); alto = max(q[2] for q in l) * k; y -= alto + (.05 if n else 0)
        for ch, (x, *_) in zip(f, l):
            for m, g, z, d in ((canto, .030, 0, .17), (cara, -.004, .075, .05)): q = glifo(ch, tipo, d, M(f'{m}{n}'), .014, g, z, 5, 2); q.data.transform(Matrix.Translation((x * k, y, 0)) @ Matrix.Diagonal((k, k, k, 1))); o.append(q)
            n += 1
        y += min(0, min(q[1] for q in l) * k)
    a = join('titulo', o); frente(a); pieza(OUT + f'port_{ID}_titulo.pza', a, dist=.06, limpio=())
    if boton_: reset(); boton(ID, redondo, 3.9, 1.46, .4, tipo, 'JUGAR', cuerpo, letras, 'sombra' if cuerpo == 'rojo' else None, alto=.5)
if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
