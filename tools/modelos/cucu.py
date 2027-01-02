"""Cucú: la casa reloj en la plaza de un pueblo nevado.  python3 cucu.py prueba [ancho muestras] | fondo ANCHO MUESTRAS | luz ANCHO MUESTRAS | env | piezas | pega
Medidas en unidades del juego (x derecha, y arriba, z a la cámara). La fachada es el plano z = 0 y las puertas son huecos de verdad. Dos fotos: «fondo», con todo menos las puertas, y «luz», solo con la luz de las puertas encendidas."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'juego', 'img', ''); R = random.Random(11); np.random.seed(4)
PUERTAS = [(0, 7.75), (-2.95, 3.85), (2.95, 3.85), (-2.95, 0), (2.95, 0)]; HW, HR, HT = 1.15, 1.72, 2.72   # medio ancho, alto de la parte recta y alto total
CAM, TGT, FOV, SUBE = (0, 5, 30), (0, 5, 0), 47.0, .0   # a z = 0 se ven 26,1 de alto (de -8 a 18)
ESF = (0, 5.55)   # centro de la esfera
def arco(hw=HW, hr=HR, ht=HT, d=0, n=18):
    """contorno de la puerta ensanchado d, con la base en y = -d"""
    a, b = hw + d, ht - hr + d; return [(-a, -d), (a, -d)] + [(a * math.cos(t), hr + b * math.sin(t)) for t in np.linspace(0, pi, n)]
def fr(o, x=0, y=0, z=0, rz=0, sc=1): o.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(pi / 2, 4, 'X') @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(sc, 4) @ o.matrix_world; return o   # lo dibujado en XY pasa a mirar a la cámara
def cr_(p, n=8):
    """curva cerrada y suave por esos puntos"""
    q = [p[-1]] + list(p) + [p[0], p[1]]; return [tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)) for a, b, c, d in zip(q, q[1:], q[2:], q[3:]) for t in [k / n for k in range(n)]]
def caja(n, x0, x1, y0, y1, z0, z1, m, bev=.04, seg=2): return box(n, x1 - x0, z1 - z0, y1 - y0, m, bev, seg, loc=P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
def barre(n, f, prof, m, ang=.7, cerrado=True):
    """perfil [(metido hacia fuera, z)] a lo largo de un contorno f(d)"""
    v, c = [], []; N = 0
    for d, z in prof: q = f(d); N = len(q); v += [(x, y, z) for x, y in q]
    for j in range(len(prof) - 1):
        for i in range(N if cerrado else N - 1): a, b = j * N + i, j * N + (i + 1) % N; c.append((a, b, b + N, a + N))
    o = mesh(n, v, c, m, True, None); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=ang); return o
def hoja(m, lob=5, seed=0):
    """hoja tallada, con su nervio y los bordes caídos; mide 1 de alto, apoyada en el origen"""
    N, K = 60, 7; v = [(0, .5, .16)]; f = []
    for k in range(1, K + 1):
        r = k / K
        for i in range(N):
            a = 2 * pi * i / N; b = (.34 + .16 * abs(math.cos(a * lob / 2 + .0)) ** .6) * (1 + .22 * math.sin(a)); ve = abs(math.sin(a * lob / 2)) ; h = .16 * (1 - r ** 2.2) - .05 * (1 - ve) ** 4 * r * 0 + .035 * (abs(math.cos(a * lob / 2)) ** 8) * (1 - r * .6) - .03 * math.cos(a * 30) * r * .25; v.append((b * r * math.cos(a), .5 + b * r * math.sin(a), h))
    for i in range(N): f.append((0, 1 + i, 1 + (i + 1) % N))
    for k in range(K - 1):
        for i in range(N): a, b = 1 + k * N + i, 1 + k * N + (i + 1) % N; f.append((a, a + N, b + N, b))
    return mesh('hoja', v, f, m, True, .9)
def flor(x, y, z, s, c, cen):
    o = []
    for i in range(5): a = 2 * pi * i / 5 + pi / 2; q = lathe('pet', [(0, .05), (.5, .04), (.9, 0), (1, -.05)], c, 12); q.scale = (s * .5, s * .36, s * .6); q.rotation_euler = (0, 0, a); bpy.context.view_layer.update(); q.matrix_world = Matrix.Translation((math.cos(a) * s * .55, math.sin(a) * s * .55, 0)) @ q.matrix_world; o.append(q)
    q = lathe('cen', [(0, .2), (.5, .15), (.8, 0)], cen, 12); q.scale = (s * .38,) * 3; bpy.context.view_layer.update(); o.append(q); return [fr(q, x, y, z) for q in o]
def nieve_sobre(n, x0, x1, z0, z1, y, g, m, seed=0, rot=0):
    """manto de nieve con bordes redondos y desiguales"""
    from mathutils import noise
    nx, nz = max(8, int((x1 - x0) * 9)), max(6, int((z1 - z0) * 9)); v, f = [], []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, w = i / nx, j / nz; e = min(1, min(u, 1 - u) * (x1 - x0) / .22) ; e2 = min(1, min(w, 1 - w) * (z1 - z0) / .22); k = math.sqrt(max(0, 1 - (1 - e) ** 2)) * math.sqrt(max(0, 1 - (1 - e2) ** 2)); x, z = x0 + u * (x1 - x0), z0 + w * (z1 - z0); h = g * k * (1 + .45 * noise.noise((x * .9 + seed, z * .9, seed)) + .12 * noise.noise((x * 4 + seed, z * 4, 0))); w2 = .1 * noise.noise((x * 1.7, seed, 2)) * (1 if j > nz * .7 else 0); v.append((x, -(z + w2), y + h))
    for j in range(nz):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + nx + 1, a + nx + 2, a + 1))
    o = mesh(n, v, f, m, True, None); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); o.data.shade_smooth(); return o
def nieve_mat():
    m = mat('nieve', '#eef4ff', .55, bump=('noise', 9, .25)); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (.15, .2, .3); return m
def lampara(x, y, z, M, LUZ, s=1):
    """farol de pared: brazo, tejadillo, cristales y llama"""
    o = []; o.append(tube('brazo', [P(x, y + .46 * s, 0), P(x, y + .56 * s, z * .6), P(x, y + .44 * s, z)], .028 * s, M, 8, kind='N')); a = lathe('techo', [(0, .40), (.03, .38), (.04, .33), (.09, .28), (.17, .20), (.19, .17), (.13, .16)], M, 6, angle=.3); a.scale = (s,) * 3; a.location = P(x, y, z); o.append(a); a = lathe('base', [(.13, -.13), (.16, -.15), (.1, -.2), (.03, -.24), (0, -.27)], M, 6, angle=.3); a.scale = (s,) * 3; a.location = P(x, y, z); o.append(a); a = lathe('llama', [(0, .12), (.06, .08), (.1, -.0), (.1, -.1), (0, -.13)], LUZ, 12); a.scale = (s,) * 3; a.location = P(x, y, z); o.append(a)
    for i in range(6): t = pi / 3 * i; o.append(tube('varilla', [P(x + .14 * s * math.cos(t), y - .14 * s, z + .14 * s * math.sin(t)), P(x + .155 * s * math.cos(t), y + .17 * s, z + .155 * s * math.sin(t))], .012 * s, M, 5))
    return o
def abeto(x, y, z, h, V, N, seed=0, luces=None):
    rr = random.Random(seed); o = []; K = 7
    for k in range(K):
        u = k / K; r = h * .30 * (1 - u) ** .85 + .05; y0 = y + h * (.10 + .84 * u); al = h * .24 * (1 - u * .45); n = 44; v, f = [], []
        for j, (q, w) in enumerate(((1, 0), (.94, .05), (.55, .5), (.16, 1), (0, 1.02))):
            for i in range(n): a = 2 * pi * i / n; pk = (1 + .16 * math.sin(a * 11 + k * 2) + .07 * math.sin(a * 23 + k)) if j < 2 else 1; v.append(P(x + r * q * pk * math.cos(a), y0 + al * w - (.10 * r * (pk - 1) * 4 if j < 2 else 0) - (.12 * al if j == 0 else 0), z + r * q * pk * math.sin(a)))
        for j in range(4):
            for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; f.append((a, b, b + n, a + n))
        q = mesh('ab', v, f, V, True, .8); q.data.materials.append(N)
        b = bmesh.new(); b.from_mesh(q.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(q.data); b.free()
        for p in q.data.polygons: p.material_index = 1 if (p.center.z - y0) > al * (.10 + .12 * math.sin(p.center.x * 9 + k)) and p.normal.z > .05 and math.sin(math.atan2(p.center.y + z, p.center.x - x) * 5 + k * 1.3) > -.35 else 0
        o.append(q)
        if luces:
            for i in range(int(4 + 9 * (1 - u))): a = 2 * pi * (i + .5 * (k % 2)) / int(4 + 9 * (1 - u)); o.append(at(lathe('bo', [(0, .07), (.05, .05), (.07, 0), (.05, -.05), (0, -.07)], luces[i % len(luces)], 8), P(x + r * 1.02 * math.cos(a), y0 + .02, z + r * 1.02 * math.sin(a))))
    return o
def casita(x, z, w, h, t, paredes, madera, N, LUZ, giro=0, y0=-6.4, seed=0):
    rr = random.Random(seed); o = []; d = w * .9; pi_ = w / 2; G = Matrix.Translation(P(x, y0, z)) @ Matrix.Rotation(giro, 4, 'Z'); L = []
    L.append(shape('muro', [[(-pi_, 0), (pi_, 0), (pi_, h), (0, h + t), (-pi_, h)]], d, paredes, .03)); L[-1].matrix_world = Matrix.Rotation(pi / 2, 4, 'X')
    an = math.atan2(t, pi_); la = math.hypot(t, pi_) + .6
    for s in (-1, 1):
        q = box('tejado', la, d + 1.1, .16, madera, .03); q.matrix_world = Matrix.Translation((s * (pi_ / 2 + .18), 0, h + t / 2 - .02)) @ Matrix.Rotation(s * an, 4, 'Y'); L.append(q); q = box('nv', la + .1, d + 1.2, .34, N, .15, 4); q.matrix_world = Matrix.Translation((s * (pi_ / 2 + .2), 0, h + t / 2 + .2)) @ Matrix.Rotation(s * an, 4, 'Y'); L.append(q)
    cols, fil = max(2, int(w / 1.35)), max(1, int(h / 1.9))
    for j in range(fil):
        for i in range(cols):
            wx, wy = (i - (cols - 1) / 2) * w / cols * .92, 1.15 + j * 1.9; on = rr.random() < .72; L += [box('v', .62, .08, .86, LUZ[rr.randrange(len(LUZ))] if on else madera, .01, 1, loc=(wx, -d / 2 - .03, wy)), box('m1', .05, .1, .86, madera, .0, 1, loc=(wx, -d / 2 - .07, wy)), box('m2', .62, .1, .05, madera, 0, 1, loc=(wx, -d / 2 - .07, wy + .08)), box('alf', .84, .2, .09, N, .03, 2, loc=(wx, -d / 2 - .1, wy - .48))] + [box('pt', .28, .06, .86, madera, .015, 1, loc=(wx + s * .46, -d / 2 - .05, wy)) for s in (-1, 1)]
    L.append(box('v', .5, .08, .5, LUZ[0], .1, 2, loc=(0, -d / 2 - .03, h + t * .32)))
    for i in range(int(w / .9) + 1): xx = -pi_ + i * w / int(w / .9); L.append(box('viga', .1, .08, h, madera, .01, 1, loc=(xx, -d / 2 - .02, h / 2)))
    for j in range(fil + 1): L.append(box('viga', w, .08, .12, madera, .01, 1, loc=(0, -d / 2 - .03, min(h, .1 + j * 1.9))))
    L += [box('chim', .5, .5, 1.5, paredes, .03, loc=(pi_ * .45, .4, h + t * .8)), box('chn', .62, .62, .22, N, .08, 3, loc=(pi_ * .45, .4, h + t * .8 + .84))]; bpy.context.view_layer.update()
    for q in L: q.matrix_world = G @ q.matrix_world
    return L
def cielo():
    """noche con luna, estrellas y montañas nevadas, pintada en numpy; se pone lejos como un telón que da luz"""
    from PIL import Image, ImageFilter
    W, H = 2400, 1900; y, x = np.mgrid[0:H, 0:W]; u, v = x / W, 1 - y / H; top, mid, low = (np.array(c) for c in ((.006, .011, .042), (.020, .040, .125), (.075, .10, .21))); t = np.clip(v, 0, 1)[..., None]; a = np.where(t > .45, mid + (top - mid) * np.clip((t - .45) / .55, 0, 1) ** .8, low + (mid - low) * (t / .45)); rs = np.random.RandomState(3)
    def rui(s, sd, oc=5):
        o = np.zeros((H, W)); amp = 1; tot = 0
        for k in range(oc):
            n = np.random.RandomState(sd + k).rand(int(s * H / W * 2 ** k) + 2, int(s * 2 ** k) + 2).astype(np.float32); o += amp * np.asarray(Image.fromarray(n).resize((W, H), Image.BICUBIC)); tot += amp; amp *= .5
        return o / tot
    nb = np.clip((rui(5, 50) - .5) * 3, 0, 1) * np.clip((v - .35) * 3, 0, 1); a = a + nb[..., None] * np.array([.020, .026, .045])
    for _ in range(520): sx, sy, b = rs.randint(4, W - 4), rs.randint(4, int(H * .62)), rs.rand() ** 3; a[sy - 1:sy + 2, sx - 1:sx + 2] += np.array([[.15, .5, .15], [.5, 1, .5], [.15, .5, .15]])[..., None] * (b * .9 + .06) * np.array([.9, .95, 1])
    mx, my, r = .285 * W, .16 * H, 66; d = np.hypot(x - mx, y - my); cr = rui(40, 9, 4); lum = np.clip((r - d) / 2, 0, 1)[..., None] * (np.array([1.0, .95, .82]) * (1 - .6 * np.clip((cr - .48) * 4, 0, 1))[..., None]); a = a * (1 - np.clip((r - d) / 2, 0, 1)[..., None]) + lum + (np.exp(-np.maximum(0, d - r) / 90) * .10 + np.exp(-np.maximum(0, d - r) / 340) * .07)[..., None] * np.array([.75, .85, 1.1])
    for base, amp, sd, col, som in ((.46, .26, 70, (.20, .25, .42), (.055, .075, .16)), (.35, .17, 90, (.13, .17, .31), (.030, .045, .105))):
        h1 = rui(4, sd, 8)[10]; h = base + (h1 - .5) * amp * 2; m = np.clip((h[None, :] - v) * H / 1.5, 0, 1); rel = rui(18, sd + 5, 6) + .35 * rui(70, sd + 9, 4); gx = np.gradient(rel, axis=1) * 90 + np.gradient(h)[None, :] * 260; luzm = np.clip(.5 - gx, 0, 1); alt = np.clip((h[None, :] - v) / .2, 0, 1); c = np.array(som) + (np.array(col) - np.array(som)) * luzm[..., None]; c = c * (1 - .35 * alt)[..., None] + np.array([.07, .09, .17]) * .5 * alt[..., None]; a = a * (1 - m[..., None]) + c * m[..., None]
    p = TALLER + 'cucu_cielo.png'; Image.fromarray((np.clip(srgb(np.clip(a, 0, 1)), 0, 1) * 255).astype(np.uint8)).save(p); return p
def materiales():
    M = {}; M['nogal'] = ramp_mat('nogal', 'noise', 2.2, [(.2, '#2c130a'), (.5, '#5a2b14'), (.66, '#42200f'), (.85, '#6d3719')], .42, coat=.25, distort=1.4, detail=9, stretch=(6, 6, .55), bump=.35); M['nogalH'] = ramp_mat('nogalH', 'noise', 2.2, [(.2, '#3a1a0d'), (.5, '#70381a'), (.66, '#532812'), (.85, '#8a4a22')], .4, coat=.3, distort=1.4, detail=9, stretch=(.55, 6, 6), bump=.3); M['claro'] = ramp_mat('claro', 'noise', 2.5, [(.2, '#7a431b'), (.5, '#b8742f'), (.7, '#965824'), (.9, '#cf8d42')], .38, coat=.4, distort=1.5, detail=9, stretch=(1, 1, 1), bump=.25)
    M['rojo'] = mat('rojo', '#a3161a', .32, coat=.5, bump=('noise', 14, .08)); M['crema'] = mat('crema', '#f2dfb4', .4, coat=.2, bump=('noise', 20, .08)); M['verde'] = mat('verde', '#14503f', .36, coat=.4, bump=('noise', 14, .08)); M['oro'] = mat('oro', '#f0b24a', .24, 1); M['hierro'] = mat('hierro', '#1b1c22', .45, .8); M['hojaV'] = mat('hojaV', '#2f7a3c', .42, coat=.3); M['hojaO'] = mat('hojaO', '#c8892f', .32, .75); M['roja'] = mat('roja', '#d8262a', .4, coat=.3); M['azul'] = mat('azul', '#2f62c4', .4, coat=.3); M['cen'] = mat('cen', '#ffcf3a', .4); M['negro'] = mat('negro', '#140d0c', .5); M['nieve'] = nieve_mat(); M['abeto'] = mat('abeto', '#123a2a', .8, bump=('noise', 30, .6))
    M['piedra'] = ramp_mat('piedra', 'noise', 3, [(.25, '#4a4c58'), (.5, '#747684'), (.75, '#8f909b')], .8, detail=9, bump=.5); M['yeso'] = ramp_mat('yeso', 'noise', 2, [(.3, '#8d7c6c'), (.7, '#b7a48c')], .85, detail=8, bump=.2); M['yeso2'] = ramp_mat('yeso2', 'noise', 2, [(.3, '#6d7f8a'), (.7, '#93a7ae')], .85, detail=8, bump=.2); M['viga'] = mat('viga', '#2a1610', .7); return M
def emis(n, c, e): m = mat(n, c, .5); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = lin(c); b.inputs['Emission Strength'].default_value = e; return m
def escena(luz=False):
    """luz: solo las puertas encendidas"""
    K = 0 if luz else 1; M = materiales(); V1, V2, V3 = emis('v1', '#ffc46a', 2.6 * K), emis('v2', '#ffae4a', 2.0 * K), emis('v3', '#ffc272', .55 * K); BOM = emis('bom', '#ffcf7a', 5 * K); FAR = emis('far', '#ffb95a', 0 if not luz else 16); FAR2 = emis('far2', '#ffc46a', 9 * K); nog, oro, N = M['nogal'], M['oro'], M['nieve']
    # ---- muro: tablones de pie, cortados por el perfil del tejado y por las puertas
    techo = lambda x: 12.55 - abs(x) * 1.0; W = 4.75; huecos = [[(x + a, y + b) for a, b in arco(d=.02)] for x, y in PUERTAS] + [[(a, .35 + b) for a, b in arco(1.02, 2.3, 3.25)]]
    fr(shape('muro', [[(-W, -.9), (W, -.9), (W, techo(W)), (0, techo(0)), (-W, techo(W))]] + [h[::-1] for h in huecos], .2, nog, .01), 0, 0, -.1)
    def libre(x, y0, y1):
        """tramos de la vertical x que no caen en ningún hueco"""
        t = [(y0, y1)]
        for h in huecos:
            ys = []
            for (x0, a), (x1, b) in zip(h, h[1:] + h[:1]):
                if (x0 - x) * (x1 - x) < 0: ys.append(a + (b - a) * (x - x0) / (x1 - x0))
            if len(ys) > 1: lo, hi = min(ys) - .1, max(ys) + .1; t = [q for a, b in t for q in ((a, min(b, lo)), (max(a, hi), b)) if q[1] - q[0] > .05]
        return t
    for i in range(1, 24):
        x = -W + i * 2 * W / 24 + .013
        for a, b in libre(x, -.9, techo(x) - .03): caja('junta', x - .012, x + .012, a, b, -.02, .006, M['negro'], 0); caja('lis', x + .016, x + .05, a, b, -.02, .03, M['nogalH'], .012, 2)
    # postes de las esquinas con una parra que sube
    for s in (-1, 1):
        caja('poste', s * 4.72 - .2, s * 4.72 + .2, -.9, 8.1, -.2, .22, M['nogalH'], .06, 3)
        for i in range(17): y = -.5 + i * .5; w = math.sin(i * 1.9) * .1; fr(hoja(M['hojaV'] if i % 3 else M['hojaO']), s * 4.72 + w, y, .24, (.95 if i % 2 else -.95), .46); i % 4 == 2 and flor(s * 4.72 - w, y + .28, .36, .11, M['roja'] if i % 8 == 2 else M['azul'], M['cen'])
        tube('parra', [P(s * 4.72 + .1 * math.sin(k * .55), -.8 + k * .14, .25) for k in range(62)], .025, M['hojaV'], 6)
    # tallas en los claros del muro: bajo el alero y entre puerta y puerta
    for s in (-1, 1):
        for x, y, g, e, m in ((2.1, 8.0, -.7, .8, 'hojaV'), (2.55, 7.65, -1.25, .8, 'hojaO'), (2.15, 7.5, -2.0, .7, 'hojaV'), (1.85, 9.3, -.35, .62, 'hojaO'), (2.5, 8.6, -.5, .66, 'hojaV'), (1.78, 8.7, .35, .5, 'hojaV')): fr(hoja(M[m]), s * x, y, .06, s * g, e)
        flor(s * 2.2, 7.85, .3, .2, M['roja'], M['cen']); flor(s * 2.05, 9.0, .24, .13, M['azul'], M['cen'])
    # ---- cada puerta: hueco forrado, marco tallado, repisa con ménsulas, faroles y flores
    for k, (x, y) in enumerate(PUERTAS):
        fo = lambda d, x=x, y=y: [(x + a, y + b) for a, b in arco(d=d)]; fr(barre('hueco', fo, [(.02, .0), (.02, -2.4)], M['claro'], .7)); fr(shape('tras', [fo(.05)], .06, M['rojo'] if k % 2 else M['verde'], 0), 0, 0, -2.42)
        for i in range(7): t = pi * (i + .5) / 7; q = shape('rayo', [[(x, y + 1.3), (x + 1.08 * math.cos(t - .11), y + 1.3 + 1.3 * math.sin(t - .11)), (x + 1.08 * math.cos(t + .11), y + 1.3 + 1.3 * math.sin(t + .11))]], .02, M['crema'], 0); fr(q, 0, 0, -2.385)
        ta = caja('suelo', x - HW - .02, x + HW + .02, y - .1, y - .0, -2.4, .0, M['claro'], .0)
        for prof, m in (([(.0, -.05), (.0, .16), (.03, .2), (.09, .2), (.11, .16)], oro), ([(.10, .1), (.11, .2), (.16, .25), (.24, .25), (.29, .2), (.30, .1)], M['crema'] if k % 2 == 0 else M['rojo']), ([(.29, .0), (.30, .14), (.33, .17), (.37, .17), (.39, .12), (.40, .0)], oro)): fr(barre('marco', fo, prof, m))
        L2_ = arco(d=.20, n=40); pts = np.array([(x + a, y + b) for a, b in L2_[1:] + [L2_[0]]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; nn = 23
        for i in range(nn): t = d[-1] * (i + .5) / nn; fr(at(lathe('tach', [(0, .05), (.03, .04), (.045, 0)], oro if i % 2 else (M['rojo'] if k % 2 == 0 else M['crema']), 12), (0, 0, 0)), float(np.interp(t, d, pts[:, 0])), float(np.interp(t, d, pts[:, 1])), .25)
        caja('repisa', x - 1.55, x + 1.55, y - .20, y - .02, -.1, 1.02, M['nogalH'], .05, 3); caja('canto', x - 1.6, x + 1.6, y - .13, y - .07, -.1, 1.07, oro, .025)
        for s in (-1, 1):
            q = shape('mensula', [[(0, 0), (.85, 0), (.85, -.12), (.62, -.16), (.5, -.3), (.34, -.34), (.26, -.52), (.1, -.56), (.07, -.72), (0, -.74)]], .2, M['claro'], .03); q.matrix_world = Matrix.Translation(P(x + s * 1.2, y - .2, 0)) @ Matrix.Rotation(-pi / 2, 4, 'Z') @ Matrix.Rotation(pi / 2, 4, 'X') @ q.matrix_world
        pun = [(x - 1.55 + 3.1 * i / 62, y - .2 - .13 * abs(math.sin(pi * i / 62 * 7)) - .04) for i in range(63)]; fr(shape('puntilla', [[(x - 1.55, y - .16)] + pun + [(x + 1.55, y - .16)]], .06, M['crema'], .012), 0, 0, 1.0)
        for s in (-1, 1): nieve_sobre('nr', x + s * 1.38 - .2, x + s * 1.38 + .2, .25, 1.06, y - .03, .15, N, k * 3 + s)
        lam = lampara(x - 1.52 if k else -1.62, y + 1.55, .52, M['hierro'], FAR, .95) + lampara(x + 1.52 if k else 1.62, y + 1.55, .52, M['hierro'], FAR, .95)
        fy = y + HT + .28; h = fr(hoja(M['hojaO']), x, fy - .1, .24, 0, .62)
        for s in (-1, 1): fr(hoja(M['hojaV']), x + s * .12, fy - .02, .2, -s * 1.15, .6); fr(hoja(M['hojaV']), x + s * .45, fy - .12, .16, -s * 1.7, .5)
        flor(x, fy + .08, .44, .2, M['roja'] if k % 2 == 0 else M['azul'], M['cen'])
        for s in (-1, 1): flor(x + s * .34, fy - .0, .34, .13, M['azul'] if k % 2 == 0 else M['roja'], M['cen'])
        if luz:
            for q in (point(P(x, y + 2.1, -.75), 34, '#ffc070', .35), point(P(x, y + .9, -2.0), 10, '#ffb060', .3)): q.visible_glossy = False
            [point(P(x + s * (1.52 if k else 1.62), y + 1.55, .62), 9, '#ffb25a', .1) for s in (-1, 1)]
    # ---- la esfera
    ex, ey = ESF
    for prof, m in (([(0, .12), (.98, .12), (1.0, .14)], M['verde']), ([(.98, .0), (.98, .2), (1.04, .25), (1.10, .2), (1.12, .15)], oro), ([(1.10, .0), (1.12, .22), (1.2, .30), (1.34, .30), (1.42, .2), (1.44, .0)], M['nogalH']), ([(1.42, 0), (1.44, .16), (1.5, .18), (1.54, .12), (1.54, 0)], oro)): fr(lathe('esf', prof, m, 72), ex, ey, 0)
    fr(lathe('disco', [(0, .2), (.34, .19), (.5, .15), (.52, .12)], M['rojo'], 48), ex, ey, 0); fr(hoja(M['hojaO'], 8), ex, ey - .42, .17, 0, .84)
    for i, t in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')): a = pi / 2 - i * pi / 6; q = text('n', t, .30, .035, M['crema'], .006, font()); fr(q, ex + .78 * math.cos(a), ey + .78 * math.sin(a), .135, a - pi / 2)
    for i in range(60): a = i * pi / 30; fr(at(lathe('pt', [(0, .03), (.014 if i % 5 else .026, .015), (.016 if i % 5 else .028, 0)], oro, 8)), ex + 1.27 * math.cos(a), ey + 1.27 * math.sin(a), .3)
    for s in (-1, 1):
        for a, r, e, m in ((.35, 1.5, .85, 'hojaV'), (.8, 1.52, .8, 'hojaO'), (1.18, 1.5, .8, 'hojaV')): fr(hoja(M[m]), ex + s * r * math.sin(a), ey + r * math.cos(a), .1, -s * (a + .1), e)
        for a, r, e, m in ((2.0, 1.5, .62, 'hojaV'), (2.45, 1.5, .7, 'hojaO')): fr(hoja(M[m]), ex + s * r * math.sin(a), ey + r * math.cos(a), .1, -s * a, e)
    fr(hoja(M['hojaO']), ex, ey + 1.38, .2, 0, .8); flor(ex, ey + 1.72, .42, .22, M['roja'], M['cen'])
    # ---- la ventana del péndulo, con los engranajes dentro
    fo = lambda d: [(a, .35 + b) for a, b in arco(1.02, 2.3, 3.25, d)]
    fr(barre('nicho', fo, [(.0, 0), (.0, -1.2)], M['nogalH'])); fr(shape('nf', [fo(.05)], .05, M['negro'], 0), 0, 0, -1.22)
    for prof, m in (([(.0, -.05), (.0, .1), (.02, .14), (.07, .14), (.09, .1)], oro), ([(.08, .05), (.1, .15), (.16, .2), (.22, .15), (.23, .0)], M['rojo'])): fr(barre('mn', fo, prof, m))
    def rueda_d(r, n, m, g=.1):
        p = []
        for i in range(n):
            for a, q in ((0, .9), (.22, .9), (.32, 1.06), (.62, 1.06), (.72, .9)): t = 2 * pi * (i + a) / n; p.append((r * q * math.cos(t), r * q * math.sin(t)))
        hs = []
        for i in range(5): t0, t1 = 2 * pi * (i + .13) / 5, 2 * pi * (i + .87) / 5; hs.append([(r * .74 * math.cos(t), r * .74 * math.sin(t)) for t in np.linspace(t0, t1, 10)] + [(r * .26 * math.cos(t), r * .26 * math.sin(t)) for t in np.linspace(t1, t0, 6)])
        return shape('rd', [p] + [h[::-1] for h in hs], g, m, .015)
    for x, y, z, r, n in ((-.45, 3.0, -.95, .52, 22), (.42, 2.62, -.85, .44, 18), (-.5, 1.95, -.8, .40, 16), (.3, 1.62, -.95, .5, 20), (-.3, .9, -.9, .46, 18), (.58, .78, -.8, .3, 12)): fr(rueda_d(r, n, oro), x, y, z, R.random()); fr(lathe('eje', [(0, .12), (.05, .1), (.06, -.2)], M['hierro'], 12), x, y, z)
    area(P(0, 3.2, .1), P(0, 1.2, -1), .6, 26 * K, '#ffc27a')
    # ---- cornisa de abajo, con puntilla y bombillas
    caja('corn1', -5.1, 5.1, -1.25, -.85, -.3, .62, M['nogalH'], .06, 3); caja('corn2', -5.25, 5.25, -.98, -.84, -.3, .8, oro, .03); caja('corn3', -4.95, 4.95, -1.62, -1.25, -.3, .42, M['rojo'], .04)
    for i in range(33): fr(at(lathe('bq', [(0, .07), (.05, .05), (.07, 0), (.06, -.03)], BOM, 12)), -4.8 + i * .3, -1.43, .46)
    for i in range(27): q = fr(hoja(M['hojaO'] if i % 2 else M['hojaV']), -4.95 + i * .381, -1.25, .6, 0 if i % 2 else pi, .42)
    nieve_sobre('nc', -5.2, 5.2, .45, .82, -.84, .10, N, 5)
    # ---- tejado, faldones tallados, nieve, carámbanos
    for s in (-1, 1):
        an = math.atan2(1, 1); q = box('faldon', 9.0, 6.4, .3, M['nogalH'], .04, loc=(0, 0, 0)); q.matrix_world = Matrix.Translation(P(s * 3.05, 10.15, -1.5)) @ Matrix.Rotation(s * an, 4, 'Y'); bpy.context.view_layer.update()
        u = Vector((s * math.cos(an), 0, -math.sin(an))); nm = Vector((s * math.sin(an), 0, math.cos(an))); o0 = P(0, 13.15, 1.75)
        # tabla de delante, con borde recortado en ondas; se dibuja a lo largo de la pendiente
        LG = 8.6; on = [(LG * i / 180, -.78 - .2 * abs(math.sin(pi * i / 180 * 13)) ** .7) for i in range(181)]; q = shape('ala', [[(0, 0)] + on + [(LG, 0)]], .14, M['rojo'], .02); B = Matrix(((u.x, nm.x, 0, o0.x), (0, 0, -1 if s > 0 else 1, o0.y), (u.z, nm.z, 0, o0.z), (0, 0, 0, 1))); q.matrix_world = B @ q.matrix_world
        for d0, d1, g, m in ((-.02, -.16, .24, oro), (-.60, -.68, .19, oro)): q = box('fil', LG, abs(d1 - d0), g, m, .02, loc=(LG / 2, (d0 + d1) / 2, 0)); bpy.context.view_layer.update(); q.matrix_world = B @ q.matrix_world
        for i in range(13):   # corazones y bombillas
            c = LG * (i + .5) / 13; h = [(c + .0085 * 16 * math.sin(t) ** 3, -.38 + .0085 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * pi, 30)[:-1]]; q = shape('cor', [h], .2, M['crema'], .02); q.matrix_world = B @ q.matrix_world
            q = lathe('bb', [(0, .17), (.05, .15), (.075, .1), (.06, .06)], BOM, 12); p = Vector(o0) + u * (LG * i / 13 + .02) - nm * .38; q.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(pi / 2, 4, 'X'); 
        q = nieve_sobre('nt', 0, 8.95, -4.6, 1.95, 0, .52, N, 20 + s); q.matrix_world = Matrix.Translation(Vector(P(0, 13.3, 0)) - u * .15) @ Matrix(((u.x, 0, nm.x, 0), (0, 1, 0, 0), (u.z, 0, nm.z, 0), (0, 0, 0, 1)))
        for i in range(34):
            c = .5 + R.random() * 8; l = .15 + R.random() ** 2 * .6; p = Vector(o0) + u * c - nm * (.80 + .17 * abs(math.sin(pi * c / LG * 13))); q = lathe('car', [(0, -l), (.018, -l * .6), (.04, 0), (0, .02)], M['hielo'] if 'hielo' in M else M.setdefault('hielo', mat('hielo', '#dcebff', .08, trans=.6, coat=.6)), 8); q.location = p
    for f, z, m in ((1, 0, oro), (.88, .05, M['rojo']), (.66, .1, M['nogalH'])): fr(shape('escudo', [[(f * a, 12.45 + f * b) for a, b in cr_([(0, -1.15), (.5, -.8), (.82, -.2), (.86, .35), (.6, .62), (0, .72), (-.6, .62), (-.86, .35), (-.82, -.2), (-.5, -.8)])]], .12, m, .03), 0, 0, 1.86 + z)
    # remate de la cumbrera: hojas, flor y una veleta con luna
    for s in (-1, 1): fr(hoja(M['hojaV']), s * .2, 12.75, 1.95, -s * 1.5, 1.2); fr(hoja(M['hojaO']), s * .16, 12.95, 2.02, -s * .75, 1.15); fr(hoja(M['hojaV']), s * .1, 12.3, 1.98, -s * 2.4, .9)
    fr(hoja(M['hojaO']), 0, 13.05, 2.08, 0, 1.25); flor(0, 13.0, 2.3, .36, M['roja'], M['cen'])
    # el alero por debajo da sombra; un poco de luz propia para que se lea la talla
    # ---- chimenea
    caja('ch', 3.15, 4.15, 9.5, 12.5, -2.6, -1.6, M['piedra'], .05); caja('ch2', 3.0, 4.3, 12.4, 12.65, -2.75, -1.45, M['piedra'], .04); nieve_sobre('nch', 2.95, 4.35, -2.8, -1.4, 12.63, .25, N, 41)
    # ---- planta baja: la tienda
    caja('pb', -4.5, 4.5, -6.4, -1.6, -3, -.25, M['yeso'], .03)
    for s in (-1, 1):
        caja('pil', s * 4.5 - .32, s * 4.5 + .32, -6.4, -1.6, -.3, .12, M['piedra'], .06, 3); cx = s * 2.75; caja('esc', cx - 1.2, cx + 1.2, -4.9, -2.35, -.3, -.2, V3, .0); ca = [(cx - 1.3, -5.0), (cx + 1.3, -5.0), (cx + 1.3, -2.2), (cx - 1.3, -2.2)]
        for a0, a1, b0, b1 in ((-1.35, -1.15, -5.05, -2.15), (1.15, 1.35, -5.05, -2.15), (-1.35, 1.35, -2.4, -2.15), (-1.35, 1.35, -5.1, -4.85), (-.04, .04, -4.9, -2.3), (-1.2, 1.2, -3.05, -2.97)): caja('ve', cx + a0, cx + a1, b0, b1, -.25, .05, M['verde'], .03)
        for j, (a, h, r) in enumerate(((-.8, .62, .3), (-.25, .42, .2), (.3, .7, .34), (.85, .5, .24))): fr(lathe('rel', [(0, .05), (r * .8, .05), (r, .03), (r, -.03)], M['nogalH'], 28), cx + a, -4.85 + h + .25, -.1); fr(lathe('rel2', [(0, .07), (r * .74, .06)], M['crema'], 28), cx + a, -4.85 + h + .25, -.1); [fr(box('ag', .03, r * .55, .01, M['negro'], 0, loc=(0, r * .25, 0)), cx + a, -4.85 + h + .25, -.02, q) for q in (.6 + j, 2.6 + j)]; caja('pie', cx + a - .1, cx + a + .1, -4.86, -4.85 + h + .25 - r * .9, -.15, -.05, M['nogalH'], .01)
        caja('alf', cx - 1.5, cx + 1.5, -5.3, -5.08, -.25, .45, M['piedra'], .05); nieve_sobre('na', cx - 1.5, cx + 1.5, -.1, .48, -5.09, .16, N, 50 + s)
        caja('tol', cx - 1.5, cx + 1.5, -2.12, -2.0, -.2, .9, M['rojo'], .04); nieve_sobre('ntl', cx - 1.55, cx + 1.55, -.2, .95, -2.0, .2, N, 60 + s)
        for q in lampara(s * 1.18, -3.1, .55, M['hierro'], FAR2, 1.1): pass
        if K: point(P(s * 1.18, -3.1, .7), 22, '#ffb25a', .12); point(P(cx, -3.5, 1.0), 20, '#ffc27a', .5)
        for q in abeto(s * 5.9, -6.4, 2.2, 3.9, M['abeto'], N, 7 + s, [emis('bl%d%d' % (i, s), c, 6 * K) for i, c in enumerate(('#ff5a3c', '#ffc83c', '#5ad0ff', '#7ae06a'))]): pass
    caja('pu', -.75, .75, -6.1, -2.6, -.2, -.05, M['rojo'], .04); [caja('pc', x0, x0 + .5, y0, y0 + 1.0, -.1, .0, M['nogalH'], .03) for x0 in (-.6, .1) for y0 in (-5.8, -4.5)]; caja('pv', -.55, .55, -3.3, -2.8, -.1, -.02, V1, .0); fr(lathe('pomo', [(0, .12), (.07, .09), (.05, .03), (.07, 0)], oro, 16), .55, -4.65, 0)
    for a0, a1, b0, b1 in ((-.95, -.75, -6.2, -2.4), (.75, .95, -6.2, -2.4), (-.95, .95, -2.6, -2.35)): caja('pm', a0, a1, b0, b1, -.25, .1, M['verde'], .03)
    for j in range(3): caja('esc', -1.5 - j * .3, 1.5 + j * .3, -6.5, -6.1 - j * .13, -.2, .5 + j * .5, M['piedra'], .04)
    # ---- plaza nevada y pueblo
    from mathutils import noise
    nx, nz = 90, 70; v = [(x, -z, -6.45 + .35 * noise.noise((x * .22, z * .22, 1)) + .05 * noise.noise((x * 1.9, z * 1.9, 4)) - (.16 if abs(x) < 1.5 + .2 * math.sin(z * 2) and z > .5 else 0)) for z in np.linspace(-60, 16, nz + 1) for x in np.linspace(-50, 50, nx + 1)]; mesh('suelo', v, [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)], N, True, None)
    LZ = [V1, V2, V3]
    for i, (x, z, w, h, t, ma, g) in enumerate(((-10.2, -6, 5.2, 7.4, 3.6, 'yeso2', .35), (10.6, -7, 5.6, 6.6, 3.9, 'yeso', -.35), (-15.5, -15, 6.5, 9.2, 4.2, 'yeso', .3), (15.8, -16, 6.5, 10.4, 4.0, 'yeso2', -.28), (-9.3, -22, 6, 10, 4.4, 'yeso', .1), (9.0, -24, 6.4, 11.4, 4.5, 'yeso', -.1), (-22, -26, 8, 11, 5, 'yeso2', .2), (23, -27, 8, 12, 5, 'yeso', -.2))): casita(x, z, w, h, t, M[ma], M['viga'], N, LZ, g, seed=i)
    for i, (x, z, h) in enumerate(((-7.6, -3.2, 5.6), (7.7, -3.6, 6.4), (-13.2, -4, 7), (13.6, -4.5, 6.6), (-7.0, -11, 8), (7.2, -12, 8.6), (-18, -9, 9), (18.5, -10, 9.5))): abeto(x, -6.5, z, h, M['abeto'], N, 30 + i)
    # campanario a lo lejos
    caja('torre', -7.6, -5.2, -6, 11.5, -34, -31.6, M['yeso'], .05); q = lathe('chap', [(0, 6.2), (.14, 5), (.6, 3), (1.15, 1.4), (1.9, .0), (1.7, -.05)], M['nieve'], 8, angle=.3); q.location = P(-6.4, 11.5, -32.8); caja('cv', -6.8, -6.0, 8.4, 10.1, -31.7, -31.5, V2, .0)
    for s in (-1, 1):   # farolas de la plaza
        x = s * 8.6; z = 3; tube('farola', [P(x, -6.4, z), P(x, -1.6, z)], .09, M['hierro'], 10); lampara(x, -1.25, z, M['hierro'], FAR2, 2.2)
        if K: point(P(x, -1.2, z + .1), 260, '#ffb765', .25)
    t = bpy.data.images.load(cielo()); tm = mat('telon', '#000000', 1); tn = tm.node_tree; ti = tn.nodes.new('ShaderNodeTexImage'); ti.image = t; b = tn.nodes['Principled BSDF']; tn.links.new(ti.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0 * K; b.inputs['Specular IOR Level'].default_value = 0; hw = 58; hh = hw * 1900 / 2400; q = mesh('telon', [P(-hw, 14 - hh, -70), P(hw, 14 - hh, -70), P(hw, 14 + hh, -70), P(-hw, 14 + hh, -70)], [(0, 1, 2, 3)], tm, False); u = q.data.uv_layers.new(name='UVMap'); [setattr(u.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    # ---- luces de la sala
    if K:
        world('#2b3f74', .32); area(P(-9, 17, 17), P(0, 5, 0), 5, 1950, '#ffdcae'); area(P(13, 12, 14), P(0, 6, 0), 5, 620, '#8fb2ff'); area(P(0, -3, 15), P(0, 3, 0), 7, 560, '#ffb874'); area(P(-16, 26, -8), P(2, 9, -2), 4, 2200, '#9dbcff'); area(P(0, 24, -40), P(0, 0, -20), 20, 2600, '#6f8fd8'); area(P(0, 7.2, 5), P(0, 11.3, 1), 3, 110, '#ffc98a')
    else: world('#000000', 0)
    camera(P(*CAM), P(*TGT), FOV)
ASP = 23 / 26.1
def rinde(modo, w, s):
    reset(s); escena(modo == 'luz'); a = grab(w, round(w / ASP), s); np.save(TALLER + f'cucu_{modo}.npy', a.astype(np.float16)); save(a, TALLER + f'cucu_{modo}.jpg', 1.0 if modo == 'fondo' else 1.); print(a[..., :3].mean(), a[..., :3].max())
def metida(ch, d, g, z, m):
    """la letra encogida d por dentro, con las esquinas redondas (la de Blender deja picos)"""
    import portada as po
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    f = TTFont(po.letra('titan-one')); gs = f.getGlyphSet(); e = f['head'].unitsPerEm; pen = DecomposingRecordingPen(gs); gs[f.getBestCmap()[ord(ch)]].draw(pen); C_, c = [], []
    for op, a in pen.value:
        if op == 'moveTo': c = [a[0]]
        elif op == 'lineTo': c.append(a[0])
        elif op == 'qCurveTo':
            p0 = c[-1]; q = list(a)
            for k in range(len(q) - 1): c1 = q[k]; p1 = q[k + 1] if k == len(q) - 2 else ((q[k][0] + q[k + 1][0]) / 2, (q[k][1] + q[k + 1][1]) / 2); c += [tuple((1 - t) ** 2 * p0[j] + 2 * t * (1 - t) * c1[j] + t * t * p1[j] for j in (0, 1)) for t in np.linspace(.125, 1, 8)]; p0 = p1
        elif op == 'curveTo': p0 = c[-1]; c += [tuple((1 - t) ** 3 * p0[j] + 3 * t * (1 - t) ** 2 * a[0][j] + 3 * t * t * (1 - t) * a[1][j] + t ** 3 * a[2][j] for j in (0, 1)) for t in np.linspace(.1, 1, 10)]
        elif op in ('closePath', 'endPath'): C_.append(c)
    P_ = unary_union([Polygon(c).buffer(0) for c in C_ if len(c) > 2]); x0, _, x1, _ = P_.bounds; P_ = P_.buffer(-(d + .03) * e, join_style=1).buffer(.03 * e, join_style=1, quad_segs=6); o = []
    for q in getattr(P_, 'geoms', [P_]):
        if q.area < 1e-4 * e * e: continue
        r = [((x - (x0 + x1) / 2) / e, y / e) for x, y in list(q.simplify(.0006 * e).exterior.coords)[:-1]]; h = shape('cre', [r], g, m, .009); h.location.z = z; bpy.context.view_layer.update(); o.append(h)
    return o
def adornos(ch):
    """flores talladas en la cara de la letra"""
    import portada as po
    Mt = lambda n: bpy.data.materials.get(n) or mat(n); o = []; z = .224
    for x, y, r in {'C': ((-.20, .36, .05), (.02, .62, .034), (.02, .085, .034)), 'U': ((-.215, .56, .045), (.215, .56, .045), (0, .09, .036)), 'Ú': ((-.215, .56, .045), (.215, .56, .045), (0, .09, .036))}[ch]:
        for i in range(6): a = i * pi / 3; q = lathe('pe', [(0, .5), (.6, .38), (1, 0)], Mt('rojo'), 12); q.scale = (r * .52, r * .52, r * .3); q.location = (x + r * math.cos(a), y + r * math.sin(a), z); o.append(q)
        q = lathe('ce', [(0, .7), (.6, .5), (1, 0)], Mt('oro'), 12); q.scale = (r * .5,) * 3; q.location = (x, y, z); o.append(q)
        for s in (-1, 1): q = shape('hj', [[(0, 0), (.5, .16), (1, 0), (.5, -.16)]], .12, Mt('verde'), .03); q.scale = (r * 1.5,) * 3; q.rotation_euler = (0, 0, pi / 2 + s * .9 if ch == 'C' and x > 0 else pi / 2 * s - .0); q.location = (x + (0 if ch != 'C' or x < 0 else r * 1.2 * s), y + (r * 1.3 * s if ch != 'C' or x < 0 else 0), z); o.append(q)
    bpy.context.view_layer.update(); return o
def piezas(cual=''):
    """lo que se mueve: contraventana izquierda (la derecha es su espejo), péndulo, piña, agujas, peana, eslabón y letras del título"""
    import portada as po
    Mt = lambda n: bpy.data.materials.get(n) or mat(n); sale = lambda n, o, **k: (lambda j: pieza(OUT + f'cucu_{n}.pza', j, **k))(join(n, [q for q in o if q]))
    if cual in ('', 'hoja'):
        reset(8); med = lambda d, g=.012: [(x, y) for x, y in [(-(HW - d), d * .9)] + [(-(HW - d) * math.cos(t), HR + (HT - HR - d) * math.sin(t)) for t in np.linspace(0, pi / 2, 16)] if x <= -g - d * .0] + [(-g - d, HR + (HT - HR - d) * math.sqrt(max(0, 1 - ((g + d) / (HW - d)) ** 2))), (-g - d, d * .9)]
        def lim(c, d, g=.012): return [(min(x, -g - d), y) for x, y in c]
        o = [fr(shape('t', [lim(med(0), 0)], .07, Mt('tabla'), .012), 0, 0, -.045)]; a, b = lim(med(.0), 0), lim(med(.13), .13); o.append(fr(shape('m', [a, b[::-1]], .05, Mt('marco'), .012), 0, 0, .0)); c, d = lim(med(.155), .155), lim(med(.185), .185); o.append(fr(shape('f', [c, d[::-1]], .03, Mt('oro'), .007), 0, 0, -.005))
        for y in (.95,): o.append(fr(box('trav', HW - .1, .1, .05, Mt('marco'), .012), -HW / 2, y, 0))
        for y in (.3, 1.75): o.append(fr(shape('bis', [[(0, -.05), (.4, -.035), (.5, -.1), (.56, 0), (.5, .1), (.4, .035), (0, .05)]], .03, Mt('hierro'), .007), -HW + .01, y, .035)); o += [fr(lathe('cl', [(0, .03), (.018, .02), (.024, 0)], Mt('oro'), 8), -HW + q, y, .05) for q in (.1, .3)]
        # corazón arriba, tulipán abajo
        he = [(.017 * 16 * math.sin(t) ** 3, .017 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * pi, 40)[:-1]]; o.append(fr(shape('cor', [he], .05, Mt('adorno'), .016), -.56, 1.50, .0)); o.append(fr(shape('tul', [[(0, -.16), (.13, -.06), (.17, .16), (.075, .06), (0, .2), (-.075, .06), (-.17, .16), (-.13, -.06)]], .045, Mt('adorno'), .014), -.56, .66, .0)); o.append(fr(box('tallo', .03, .22, .03, Mt('hojas'), .008), -.56, .42, .0))
        for s in (-1, 1): o.append(fr(shape('hj', [[(0, 0), (.1, .02), (.2, .12), (.22, .22), (.1, .17), (.02, .08)]], .03, Mt('hojas'), .008), -.56, .32, .0)); q = o[-1]; s < 0 and setattr(q, 'matrix_world', Matrix.Translation(P(-.56, 0, 0)) @ Matrix.Diagonal((-1, 1, 1, 1)) @ Matrix.Translation(-P(-.56, 0, 0)) @ q.matrix_world)
        for x, y in ((-.28, 1.16), (-.84, 1.16), (-.28, 1.86), (-.84, 1.9), (-.56, 2.02), (-.56, 1.1)): o.append(fr(lathe('pu', [(0, .035), (.03, .025), (.042, 0)], Mt('adorno'), 10), x, y, -.01))
        o.append(fr(lathe('tir', [(0, .09), (.045, .07), (.03, .04), (.05, 0)], Mt('oro'), 14), -.075, 1.2, .025)); bpy.context.view_layer.update()
        for q in o: q.matrix_world = Matrix.Translation(P(HW, 0, 0)) @ q.matrix_world
        a, b = lim(med(.0), 0), lim(med(.13), .13); dt = [fr(shape('m', [a, b[::-1]], .04, Mt('marco'), .012), 0, 0, -.09), fr(box('trav', HW - .1, .1, .04, Mt('marco'), .01), -HW / 2, .95, -.09), fr(shape('cor', [he], .03, Mt('adorno'), .01), -.56, 1.50, -.085), fr(shape('tul', [[(0, -.16), (.13, -.06), (.17, .16), (.075, .06), (0, .2), (-.075, .06), (-.17, .16), (-.13, -.06)]], .03, Mt('adorno'), .01), -.56, .60, -.085)]; bpy.context.view_layer.update()
        for q in dt: q.matrix_world = Matrix.Translation(P(HW, 0, 0)) @ q.matrix_world
        sale('hoja', o + dt, dist=.2, limpio=('tabla',))
    if cual in ('', 'pendulo'):
        reset(8); o = [box('var', .07, .03, 2.0, Mt('claro'), .012, loc=P(0, -1.0, 0)), fr(lathe('len', [(0, .10), (.1, .1), (.24, .075), (.34, .05), (.36, .07), (.40, .06), (.42, 0), (.38, -.05), (0, -.06)], Mt('laton'), 48), 0, -2.1, 0), fr(hoja(Mt('verde'), 4), 0, -2.1 - .24, .07, 0, .5), fr(lathe('tu', [(0, .05), (.06, .04), (.07, -.03)], Mt('laton'), 12), 0, -2.62, 0), box('ga', .03, .03, .2, Mt('laton'), .008, loc=P(0, -2.58, 0)), fr(shape('lira', [[(-.14, -1.6), (-.2, -1.35), (-.12, -1.12), (0, -1.0), (.12, -1.12), (.2, -1.35), (.14, -1.6), (.1, -1.58), (.13, -1.36), (.07, -1.18), (0, -1.1), (-.07, -1.18), (-.13, -1.36), (-.1, -1.58)]], .04, Mt('laton'), .01))]; sale('pendulo', o, dist=.3)
    if cual in ('', 'pina'):
        reset(8); o = [lathe('nu', smooth_prof([(0, -.95), (.1, -.9), (.17, -.7), (.19, -.45), (.15, -.2), (.07, -.06), (0, -.03)], 4), Mt('pina'), 18), lathe('cap', [(0, .0), (.05, -.01), (.09, -.06), (.1, -.1), (0, -.11)], Mt('laton'), 14), fr(lathe('an', [(.05 + .014 * math.cos(t), .014 * math.sin(t)) for t in np.linspace(0, 2 * pi, 9)], Mt('laton'), 14), 0, .05, 0)]
        for i in range(74):
            u = (i + .5) / 74; y = -.92 + .82 * u; r = np.interp(y, [-.95, -.88, -.7, -.45, -.2, -.08], [.03, .11, .18, .2, .15, .07]); a = i * 2.39996; e = .07 + .06 * math.sin(pi * u); q = lathe('es', [(0, .5), (.5, .38), (.95, .1), (1, -.1), (.6, -.25), (0, -.3)], Mt('pina'), 7); q.matrix_world = Matrix.Translation(Vector((r * math.cos(a), r * math.sin(a), y))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(pi / 2 + .75, 4, 'Y') @ Matrix.Diagonal((e * 1.15, e, e * .42, 1)); o.append(q)
        bpy.context.view_layer.update(); sale('pina', o, dist=.12, dec=.6)
    if cual in ('', 'agujas'):
        ag = lambda L, w: [(-.05, -.2), (.05, -.2), (.035, 0), (.03, L * .42), (w, L * .56), (w * .9, L * .68), (.035, L * .76), (.05, L * .86), (0, L), (-.05, L * .86), (-.035, L * .76), (-w * .9, L * .68), (-w, L * .56), (-.03, L * .42), (-.035, 0)]
        for n, L, w in (('hora', .72, .15), ('minuto', 1.06, .12)): reset(8); h = [(w * .5 * math.cos(t), L * .62 + L * .055 * math.sin(t)) for t in np.linspace(0, 2 * pi, 16)[:-1]]; sale(n, [fr(shape('a', [ag(L, w), h[::-1]], .03, Mt('crema'), .008)), fr(lathe('c', [(0, .05), (.06, .045), (.09, .01), (.09, -.02)], Mt('laton'), 20))], dist=.1)
    if cual in ('', 'peana'):
        reset(8); o = [lathe('pe', [(0, 0), (.70, 0), (.73, -.01), (.74, -.03)], Mt('verde'), 48), lathe('pb', [(.74, -.005), (.79, -.02), (.80, -.05), (.77, -.08), (.77, -.10), (.84, -.12), (.84, -.14), (0, -.14)], Mt('laton'), 48)]; q = box('br', .3, 1.9, .07, Mt('claro'), .02, loc=P(0, -.1, -1.4)); o.append(q); sale('peana', o, dist=.3)
    if cual in ('', 'letras'):
        for ch in 'CUÚ': reset(8); o = [po.glifo(ch, 'titan-one', .34, Mt('oro'), .022, .030, 0), po.glifo(ch, 'titan-one', .08, Mt('rojo'), .020, -.006, .165), *metida(ch, .055, .03, .205, Mt('crema')), *adornos(ch)]; j = join('l', o); po.frente(j); pieza(OUT + f'port_cucu_{po.CLAVE(ch)}.pza', j, dist=.2, limpio=('rojo', 'crema')); print(ch, po.reparto('titan-one', ch))
    if cual in ('', 'boton'): po.reset(); po.boton('cucu', po.redondo, 3.9, 1.5, .62, 'titan-one', 'JUGAR', 'verde', 'crema', None, filo='oro', alto=.54, perlas=40)
def env():
    reset(48); escena(); bpy.data.objects.remove(bpy.context.scene.camera); camera(P(0, 4, 4.5), P(0, 4, -5), 90, pano=True); save(grab(1024, 512, 48), OUT + 'cucu_env.jpg', 1, 86)
def pega():
    for k, q in (('fondo', 86), ('luz', 82)): a = np.load(TALLER + f'cucu_{k}.npy').astype(np.float32); save(a, OUT + f'cucu_{k}.webp', 1, q)
if __name__ == '__main__':
    k = sys.argv[1]
    if k == 'prueba':   # con dos números más, solo un trozo: prueba ANCHO MUESTRAS x0 x1 y0 y1 (de 0 a 1)
        reset(int(sys.argv[3])); escena(len(sys.argv) > 8); w = int(sys.argv[2]); r = bpy.context.scene.render
        if len(sys.argv) > 7: r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, sys.argv[4:8]); W, H = w, round(w / ASP); cw, ch = round(W * (r.border_max_x - r.border_min_x)), round(H * (r.border_max_y - r.border_min_y)); r.resolution_x, r.resolution_y = W, H; r.image_settings.file_format = 'OPEN_EXR'; r.filepath = '/tmp/trozo.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load('/tmp/trozo.exr'); cw, ch = im.size; a = np.empty(cw * ch * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(ch, cw, 4)[::-1]
        else: a = grab(w, round(w / ASP))
        save(a, TALLER + 'cucu_prueba.jpg')
    elif k in ('fondo', 'luz'): rinde(k, int(sys.argv[2]), int(sys.argv[3]))
    elif k == 'piezas': piezas(*sys.argv[2:])
    else: globals()[k]()
