"""Domino: mesa de marqueteria, fichas, timbres, bloques y las cosas que hay por la mesa.  python3 domino.py maderas|mesas|piezas|suelo|vista"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
from PIL import Image, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'juego', 'img', ''); M = TALLER; R = random.Random(9); SZ = 16.5; CZ = -.6
def maderas():
    W = {'nogal': [(.3, '#2b150b'), (.46, '#54301a'), (.56, '#7a4a28'), (.7, '#432411')], 'palis': [(.3, '#160a07'), (.48, '#33170f'), (.58, '#4a2316'), (.72, '#1f0e09')], 'sico': [(.3, '#9c7a4c'), (.48, '#c9a874'), (.6, '#dfc391'), (.75, '#b18d59')]}
    for n, st in W.items():
        reset(16); m = ramp_mat(n, 'noise', 1.5, st, 1, distort=1.1, detail=12, stretch=(.55, 7, 1)); b = m.node_tree.nodes['Principled BSDF']; l = m.node_tree.links; c = b.inputs['Base Color'].links[0].from_socket; l.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; b.inputs['Base Color'].links and l.remove(b.inputs['Base Color'].links[0]); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; box('p', 12, 12, .1, m, 0); c = camera((0, 0, 20), (0, 0.0001, 0), 30); c.data.type = 'ORTHO'; c.data.ortho_scale = 12; a = grab(1024, 1024, 8); save(a, M + f'mad_{n}.png', tone=False)
    Image.open(M + 'mad_nogal.png').resize((512, 512)).save(OUT + 'domino_nogal.jpg', quality=82)
def nodos(kz): return [(0, 4 * kz)] + [(s * 2.55, 1.55 * kz) for s in (-1, 1)] + [((-1 if i < 2 else 1) * 2.55 + (1 if i % 2 else -1) * 1.3, -1.35 * kz) for i in range(4)] + [(-4.62 + i * 1.32, (-4.5 - math.sin(i / 7 * pi) * .55) * kz) for i in range(8)]
def caminos(N):
    o = []; t = np.linspace(0, 1, 400); n = N[0]; o.append(np.stack([n[0] + np.sin(t * pi * 2.1) * (1 - t) * 2.7, n[1] + (1 - t) * 2.35], 1))
    for i in range(1, 15):
        A, B = N[(i - 1) >> 1], N[i]; h = A[1] - B[1]; dx = B[0] - A[0]; p = [(A[0], A[1]), (A[0] + dx * .62, A[1] - h * .16), (B[0] + dx * .06, B[1] + h * .52), B]; q = 1 - t; o.append(np.stack([q ** 3 * p[0][k] + 3 * q * q * t * p[1][k] + 3 * q * t * t * p[2][k] + t ** 3 * p[3][k] for k in (0, 1)], 1))
    return o
def mesas():
    from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates, gaussian_filter
    C = 2048; mad = {n: (np.asarray(Image.open(M + f'mad_{n}.png').convert('RGB')).astype(float) / 255) ** 2.2 for n in ('nogal', 'palis', 'sico')}; X, Z = np.meshgrid((np.arange(C) + .5) / C * SZ - SZ / 2, (np.arange(C) + .5) / C * SZ - SZ / 2 + CZ)
    def tex(n, a, dx=0, dz=0, k=1.): u = (X * np.cos(a) + Z * np.sin(a) + dx) * k; v = (-X * np.sin(a) + Z * np.cos(a) + dz) * k; c = [(v / 12 * 1024) % 1024, (u / 12 * 1024) % 1024]; return np.stack([map_coordinates(mad[n][..., i], c, order=1, mode='wrap') for i in range(3)], -1)
    ss = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1)); mix = lambda a, b, k: a + (b - a) * k[..., None]; rng = np.random.default_rng(3); ruido = gaussian_filter(rng.standard_normal((C, C)), 1.1); ruido /= ruido.std(); mancha = gaussian_filter(rng.standard_normal((C, C)), 60); mancha /= mancha.std()
    zc = Z - CZ; h2 = SZ / 2; qx, qz = np.abs(X) - (h2 - 2.2), np.abs(zc) - (h2 - 2.2); borde = 2.2 - (np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0))   # distancia al canto
    laton = np.array([.78, .50, .17])
    for nom, kz in (('h', 1.), ('v', 1.22)):
        N = nodos(kz); P2 = np.concatenate(caminos(N)); d = cKDTree(P2).query(np.stack([X.ravel(), Z.ravel()], 1), workers=2)[0].reshape(C, C); dn = cKDTree(np.array(N)).query(np.stack([X.ravel(), Z.ravel()], 1), workers=2)[0].reshape(C, C); alt = np.ones((C, C))
        # sol de marqueteria: rayos con la veta girada, nogal y palisandro
        ang = np.arctan2(zc + .5, X); K = 32; s = np.floor(ang / (2 * pi) * K).astype(int) % K; rr = np.hypot(X, zc + .5); col = np.zeros((C, C, 3)); 
        for k in range(K):
            m = s == k; a = (k + .5) / K * 2 * pi; t = tex('nogal' if k % 2 else 'palis', a, k * 1.7, k * 2.3); t = t * (1.05 if k % 2 else 1.5); col[m] = t[m]
        f = np.abs((ang / (2 * pi) * K + 1e-6) % 1 - .5) * 2; fil = ss(.0, 1., 1 - np.minimum(1, (1 - f) * rr * pi / K / .022)); sico = tex('sico', 0) * .8; col = mix(col, sico, fil * .75)
        for r0, r1 in ((2.35, 2.42), (5.1, 5.18), (5.32, 5.35)): b = ss(r0 - .008, r0, rr) * (1 - ss(r1, r1 + .008, rr)); col = mix(col, sico if r1 - r0 > .04 else laton[None, None] * np.ones_like(col), b * .8)
        # cenefa: marco de palisandro con sogueado claro y filetes de laton
        b = 1 - ss(1.32, 1.335, borde); lado = np.where(np.abs(X) - np.abs(zc) > 0, pi / 2, 0); pal = np.where((lado > 0)[..., None], tex('palis', pi / 2), tex('palis', 0)) * 1.25; col = mix(col, pal, b)
        lar = np.where(np.maximum(qx, qz) < 0, 0, 0) + np.where((qx > 0) & (qz > 0), (np.arctan2(np.maximum(qz, 0), np.maximum(qx, 1e-6))) * 1.4 + 40, np.where(qx > qz, zc, X)); sog = ((lar / .3 + (borde - .85) / .32) % 1); m = ss(.68, .685, borde) * (1 - ss(1.02, 1.025, borde)); claro = np.where((sog < .5)[..., None], sico * 1.05, tex('palis', .4) * .9); bor = np.minimum(np.abs(sog - .5), np.minimum(sog, 1 - sog)); claro = claro * (.55 + .45 * ss(0, .06, bor))[..., None]; col = mix(col, claro, m)
        for a, w in ((1.33, .035), (1.05, .02), (.66, .02), (.34, .05)): b = ss(a - w / 2 - .008, a - w / 2, borde) * (1 - ss(a + w / 2, a + w / 2 + .008, borde)); col = mix(col, laton * np.ones_like(col), b); 
        col *= (1 + .035 * mancha + .02 * ruido)[..., None]
        # rosetas y carriles hundidos con fieltro
        aro = ss(.50, .508, dn) * (1 - ss(.555, .563, dn)); an = np.zeros((C, C)); 
        for (x, z) in N: q = np.hypot(X - x, Z - z) < .75; an[q] = np.arctan2(Z - z, X - x)[q]
        pet = ss(.44, .5, dn) * 0 + (1 - ss(.0, .02, np.abs(dn - .64 - .055 * np.cos(an * 16)) - .012)); col = mix(col, laton * np.ones_like(col), np.clip(aro + pet * .9, 0, 1)); col = mix(col, tex('palis', .8) * .8, (1 - ss(.49, .5, dn)))
        canal = 1 - ss(.176, .19, d); linea = ss(.205, .212, d) * (1 - ss(.236, .243, d)); fuera = ss(.50, .51, dn); linea *= fuera; canal *= fuera; col = mix(col, laton * np.ones_like(col), linea); fiel = np.array([.018, .105, .078]) * (1 + .16 * ruido[..., None] + .08 * mancha[..., None]); col = mix(col, fiel, canal)
        # relieve: luz de arriba a la izquierda
        al = 1 - .085 * ss(.0, 1, canal) * (1 - ss(.15, .185, d) * .0) + .012 * np.clip(linea + aro + pet, 0, 1) - .03 * (1 - ss(.485, .5, dn)); al = gaussian_filter(al, 1.0); gy, gx = np.gradient(al, SZ / C); L = np.array([-.5, .78, -.38]); L /= np.linalg.norm(L); nx, nz, ny = -gx, -gy, np.ones_like(gx); nl = np.sqrt(nx ** 2 + nz ** 2 + 1); dif = (nx * L[0] + ny * L[1] + nz * L[2]) / nl / L[1]; ao = 1 - .6 * np.clip(gaussian_filter(al, 9) - al, 0, 1) / .085
        met = np.clip(linea + aro + pet * .9, 0, 1); br = .75 + .55 * np.sin(X * 1.3 + zc * .9) * np.sin(zc * 1.1 - X * .5); col = col * (.35 + .65 * np.clip(dif, 0, 2.2))[..., None] * np.clip(ao, .3, 1)[..., None]; col = mix(col, col * (1 + br[..., None] * .5), met); im = Image.fromarray((srgb(np.clip(col, 0, 1)) * 255 + rng.random(col.shape) - .5).clip(0, 255).astype(np.uint8)); im.save(OUT + f'domino_mesa_{nom}.webp', quality=84, method=6); print(nom, os.path.getsize(OUT + f'domino_mesa_{nom}.webp') // 1024, 'KB')
    fichas(rng, gaussian_filter)
def fichas(rng, G):
    """atlas de 16 caras (4x4) de 256x472 con puntos taladrados, ranura y clavo de laton, y su mapa de relieve"""
    w, h = 256, 472; A = np.zeros((h * 4, w * 4, 3)); H = np.ones((h * 4, w * 4)); P9 = [(0, 0), (-1, -1), (1, 1), (-1, 1), (1, -1), (-1, 0), (1, 0)]; PS = [[], [0], [1, 2], [0, 1, 2], [1, 2, 3, 4], [0, 1, 2, 3, 4], [1, 2, 3, 4, 5, 6]]; ss = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1)); X, Y = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5)
    for k in range(16):
        c = np.ones((h, w, 3)) * np.array([.84, .755, .60]); v = G(rng.standard_normal((h, w)), (34, 1.4)); c *= (1 + .55 * v[..., None]); c *= (1 - .07 * G(rng.standard_normal((h, w)), 26)[..., None] * 20); al = np.ones((h, w)); ranura = np.exp(-((Y - h / 2) / 3.2) ** 2) * ss(26, 32, X) * ss(26, 32, w - X); al -= .5 * ranura; c *= (1 - .85 * ranura)[..., None]
        for q, m in enumerate(((k * 5) % 7, (k * 3 + 2) % 7)):
            for j in PS[m]: r = np.hypot(X - (w / 2 + P9[j][0] * 58), Y - (h * (.255 + .49 * q) + P9[j][1] * 64)); t = np.clip(r / 23, 0, 1); al = np.where(r < 23, 1 - .9 * np.sqrt(1 - t * t), al); c = c + (np.array([.035, .022, .02]) - c) * (1 - ss(20.5, 23, r))[..., None]
        r = np.hypot(X - w / 2, Y - h / 2); al = np.where(r < 15, 1 + .55 * np.sqrt(np.clip(1 - (r / 15) ** 2, 0, 1)), al); c = c + (np.array([.80, .50, .16]) - c) * (1 - ss(13.5, 15, r))[..., None]; c *= (1 - .5 * np.exp(-((r - 16.5) / 2.2) ** 2))[..., None]
        y, x = (k // 4) * h, (k % 4) * w; A[y:y + h, x:x + w] = c; H[y:y + h, x:x + w] = al
    H = G(H, 1.2); gy, gx = np.gradient(H); n = np.stack([-gx * 9, gy * 9, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); so = 1 + np.clip((-gx - gy) * 7, -.6, 1.1); A = np.clip(A * so[..., None], 0, 1)
    Image.fromarray((srgb(A) * 255).astype(np.uint8)).resize((768, 1416), Image.LANCZOS).save(OUT + 'domino_fichas.webp', quality=86, method=6); Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8)).resize((768, 1416), Image.LANCZOS).save(OUT + 'domino_relieve.webp', quality=88, method=6)
def mats():
    n = ('laton', 'negro', 'campana', 'pulido', 'rojo', 'loza', 'cafe', 'espuma', 'nogal', 'verde', 'marfil', 'cristal', 'luz', 'esfera', 'cuerpo', 'marca', 'centro'); return {k: mat(k, c, .4) for k, c in zip(n, ('#d8a24a', '#141416', '#cccccc', '#d5d9de', '#a81f1a', '#f3ece0', '#2a130a', '#b98a58', '#5a331b', '#0f5a40', '#eadcc0', '#ffffff', '#ffe9b0', '#fbf3df', '#b02a20', '#f8eedd', '#e9dcc0'))}
def piezas(ver=False):
    g = mats(); o = {}
    o['base'] = join('b', [lathe('p', [(0, .0), (.35, 0), (.365, .012), (.365, .045), (.35, .058), (.30, .062)], g['negro'], 64), lathe('a', smooth_prof([(.32, .056), (.325, .075), (.30, .092), (.27, .098), (.25, .105)], 3), g['laton'], 64), lathe('t', [(.27, .098), (0, .1)], g['laton'], 48)] + [at(lathe('p', [(0, -.012), (.035, -.01), (.04, 0)], g['negro'], 12), (.27 * math.cos(a), .27 * math.sin(a), 0)) for a in (0, 2.1, 4.2)])
    o['campana'] = join('c', [lathe('c', smooth_prof([(.252, .098), (.258, .112), (.25, .13), (.236, .175), (.2, .232), (.14, .272), (.07, .29), (0, .294)], 6), g['campana'], 72), lathe('r', [(.05, .288), (.062, .296), (.058, .31), (.04, .312)], g['laton'], 32)])
    o['boton'] = join('b', [lathe('v', [(0, .3), (.022, .3), (.022, .35), (0, .35)], g['pulido'], 16), lathe('b', smooth_prof([(.0, .345), (.045, .346), (.062, .358), (.058, .374), (.03, .384), (0, .386)], 4), g['laton'], 32)])
    # bloque: laca negra con marco y cantoneras de laton
    b = [box('l', .62, .17, .98, g['negro'], .035, 4)]
    for s in (-1, 1):
        for y in (-.415, .415): b.append(box('m', .5, .012, .02, g['laton'], .004, 2, loc=(0, s * .087, y)))
        for x in (-.24, .24): b.append(box('m', .02, .012, .85, g['laton'], .004, 2, loc=(x, s * .087, 0)))
        for x in (-1, 1):
            for y in (-1, 1): b.append(at(lathe('t', [(0, .012), (.012, .01), (.018, 0)], g['laton'], 12), (x * .275, s * .085, y * .455), (-s * pi / 2, 0, 0)))
    for x in (-1, 1):
        for y in (-1, 1): c = shape('c', [[(0, 0), (.13, 0), (.13, .03), (.05, .05), (.03, .13), (0, .13)]], .178, g['laton'], .004); c.matrix_world = Matrix.Translation((x * .313, 0, y * .493)) @ Matrix.Diagonal((-x, 1, -y, 1)) @ Matrix.Rotation(pi / 2, 4, 'X'); b.append(c)
    o['bloque'] = join('b', b)
    # ficha de casino: cuerpo con borde estriado, ocho marcas y medallon
    p = [(0, .021), (.118, .021), (.122, .026), (.13, .026), (.134, .023), (.178, .023), (.19, .026), (.198, .021), (.2, .014), (.2, -.014), (.198, -.021), (.19, -.026), (.178, -.023), (.134, -.023), (.13, -.026), (.122, -.026), (.118, -.021), (0, -.021)]; c = lathe('c', p, g['cuerpo'], 96); c.data.materials.append(g['marca']); c.data.materials.append(g['centro'])
    for f in c.data.polygons:
        q = f.center; r = math.hypot(q.x, q.y); a = (math.atan2(q.y, q.x) / (2 * pi) * 8) % 1
        if r < .12: f.material_index = 2
        elif r < .134: f.material_index = 1
        elif r > .134 and a < .42: f.material_index = 1
    o['chip'] = c
    # taza de cafe con platillo y cucharilla
    t = [lathe('s', smooth_prof([(0, .03), (.55, .035), (.62, .06), (1.0, .16), (1.1, .2), (1.12, .185), (1.0, .12), (.6, .01), (.5, 0), (0, 0)], 5), g['loza'], 72), lathe('f', [(1.06, .19), (1.09, .205), (1.115, .195), (1.09, .188), (1.06, .19)], g['laton'], 72), lathe('t', smooth_prof([(0, .1), (.32, .1), (.36, .14), (.36, .2), (.5, .36), (.62, .62), (.68, .92), (.7, 1.0), (.67, 1.0), (.63, .9), (.57, .62), (.44, .38), (.2, .24), (0, .22)], 5), g['loza'], 72), lathe('f', [(.675, .99), (.69, 1.012), (.705, .995)], g['laton'], 72), lathe('c', [(0, .82), (.605, .82)], g['cafe'], 48), at(lathe('e', smooth_prof([(0, .822), (.2, .826), (.3, .824)], 3), g['espuma'], 32), (.12, .08, 0)), tube('asa', [(.62, 0, .82), (.86, 0, .92), (1.02, 0, .74), (.94, 0, .5), (.7, 0, .4), (.52, 0, .42)], .055, g['loza'], 12, kind='N'), tube('m', [(-.35, -.93, .24), (.1, -.85, .2), (.55, -.68, .19)], .026, g['pulido'], 8), at(lathe('p', smooth_prof([(0, -.02), (.1, .0), (.13, .03), (.12, .035), (.0, .0)], 3), g['pulido'], 24), (.68, -.62, .17), (0, 0, .4), (1.5, 1, 1))]; o['taza'] = join('t', t)
    # estuche de fichas con la tapa corrida
    L, A2, Hh = 3.1, 1.5, .62; e = [box('f', L, A2, .08, g['nogal'], .01, loc=(0, 0, .04))] + [box('l', L, .09, Hh, g['nogal'], .02, loc=(0, s * (A2 / 2 - .045), Hh / 2)) for s in (-1, 1)] + [box('l', .09, A2, Hh * k, g['nogal'], .02, loc=(s * (L / 2 - .045), 0, Hh * k / 2)) for s, k in ((-1, 1), (1, .82))] + [box('v', L - .2, A2 - .2, .03, g['verde'], 0, loc=(0, 0, .095)), box('tapa', L * .98, A2 - .16, .06, g['nogal'], .015, loc=(1.75, 0, Hh * .87))] + [box('n', .5, .06, .012, g['laton'], .003, loc=(1.75 + s * .0, 0, Hh * .87 + .034)) for s in (0,)] + [box('c', .16, .16, .02, g['laton'], .004, loc=(sx * (L / 2 - .08), sy * (A2 / 2 - .08), Hh + .004)) for sx in (-1,) for sy in (-1, 1)]
    for j in range(2):
        for i in range(9): e.append(box('d', .12, .54, .5, g['marfil'] if i % 5 else g['negro'], .02, loc=(-1.32 + i * .145, (j - .5) * .62, .36), rot=(0, -.12 * (i > 6), 0)))
    e.append(box('d', .54, .28, .1, g['marfil'], .02, loc=(-1.9, -1.0, .05), rot=(0, 0, .5))); e.append(box('d', .54, .28, .1, g['marfil'], .02, loc=(-1.3, -1.15, .05), rot=(0, 0, -.3))); o['estuche'] = join('e', e)
    # reloj de bolsillo con cadena
    r = [lathe('c', smooth_prof([(0, 0), (.3, .0), (.44, .05), (.5, .11), (.5, .15), (.45, .19), (.4, .2)], 4), g['laton'], 64), lathe('e', [(0, .185), (.41, .185)], g['esfera'], 48), at(lathe('co', [(0, 0), (.05, 0), (.06, .02), (.06, .08), (.05, .1), (0, .1)], g['laton'], 20), (0, .5, .1), (-pi / 2, 0, 0)), at(lathe('an', [(.09 + .02 * math.cos(a), .02 * math.sin(a)) for a in np.linspace(0, 2 * pi, 9)], g['laton'], 28), (0, .68, .1))] + [box('m', .012, .04, .004, g['negro'], 0, loc=(.35 * math.sin(a), .35 * math.cos(a), .189), rot=(0, 0, -a)) for a in np.linspace(0, 2 * pi, 13)[:-1]] + [box('h', .022, .2, .004, g['negro'], 0, loc=(-.05, .07, .19), rot=(0, 0, .6)), box('h', .014, .3, .004, g['negro'], 0, loc=(.06, .12, .192), rot=(0, 0, -.45))]
    es = lathe('es', [(.045 + .012 * math.cos(a), .012 * math.sin(a)) for a in np.linspace(0, 2 * pi, 7)], g['laton'], 14)
    for i in range(34): t2 = i / 33; x = .55 * math.sin(t2 * 5.2) + .5 * t2; y = .78 + 1.5 * t2 * .7 + .25 * math.sin(t2 * 9); r.append(dup(es, (x, y, .03), (1.2 * (i % 2), .2, 5.2 * t2 + .8), (1.35, .85, 1)))
    bpy.data.objects.remove(es); o['reloj'] = join('r', r)
    # lampara de banquero
    pa = []; n = 40
    for k in range(13): t = k / 12 * pi; pa.append((-1.0 * math.cos(t) * 1.0, .62 * math.sin(t)))
    v, f = [], []
    for i in range(n + 1): x = (i / n - .5) * 3.0; s = 1 - .16 * (abs(i / n - .5) * 2) ** 6; [v.append((x, a * s, b * s)) for a, b in pa]
    for i in range(n): f += [(i * 13 + k, (i + 1) * 13 + k, (i + 1) * 13 + k + 1, i * 13 + k + 1) for k in range(12)]
    pan = mesh('pantalla', v, f, g['verde'], True, None); pan.modifiers.new('s', 'SOLIDIFY').thickness = .05; apply(pan); at(pan, (0, 0, 2.55), (.18, 0, 0))
    o['lampara'] = join('l', [lathe('b', smooth_prof([(0, 0), (.85, 0), (.9, .06), (.82, .14), (.5, .2), (.2, .28), (.12, .4), (.1, .5)], 5), g['laton'], 64), lathe('c', smooth_prof([(.1, .45), (.17, .55), (.08, .68), (.07, 1.5), (.13, 1.62), (.07, 1.75), (.06, 2.9), (.12, 3.0), (.09, 3.12), (0, 3.2)], 4), g['laton'], 28), pan, tube('y', [(-1.42, 0, 2.62), (-1.42, 0, 3.0), (0, 0, 3.05), (1.42, 0, 3.0), (1.42, 0, 2.62)], .045, g['laton'], 10, kind='N'), at(lathe('bo', [(0, -1.2), (.16, -1.15), (.18, 0), (.16, 1.15), (0, 1.2)], g['luz'], 20), (0, 0, 2.62), (0, pi / 2, 0)), tube('cad', [(.5, -.4, 2.5), (.5, -.4, 1.75)], .018, g['laton'], 6), at(lathe('bol', smooth_prof([(0, 0), (.05, .03), (.05, .08), (0, .12)], 3), g['laton'], 14), (.5, -.4, 1.65))])
    if ver: return o
    for n, d in (('base', None), ('campana', None), ('boton', None), ('bloque', None), ('chip', None), ('taza', .7), ('estuche', None), ('reloj', .6), ('lampara', .8)): pieza(OUT + f'domino_{n}.pza', o[n], dec=d, dist=.8 if n in ('taza', 'estuche', 'lampara') else .15)
def suelo():
    reset(int(os.environ.get('N', 32))); mad = ramp_mat('parq', 'noise', 1.2, [(.3, '#2a160c'), (.5, '#4d2b17'), (.7, '#6b4124')], .35, distort=1, stretch=(1, 9, 1), coat=.3)
    for j in range(-16, 17):
        for i in range(-10, 11):
            for s in (0, 1): box('t', .98, 4.9, .1, mad, .02, 1, loc=(i * 7.07 + s * 3.53 + (j % 2) * 0, j * 1.414 * 1.0 + s * 0, 0), rot=(0, 0, pi / 4 if s else -pi / 4))
    c = [mat('a%d' % i, q, .95) for i, q in enumerate(('#5b1218', '#0f2f3a', '#c39a5a', '#7a2a1c', '#e0cfa8'))]; Lx, Ly = 34, 26
    for k, (m, q) in enumerate(((0, 0), (2, .8), (1, 1.1), (2, 3.6), (0, 3.9), (4, 4.1), (3, 4.4))): box('alf', Lx - q * 2, Ly - q * 2, .1, c[m], .02, 1, loc=(0, 0, .1 + k * .012))
    for i in range(-14, 15):
        for s in (-1, 1): o = box('m', .8, .8, .03, c[4 if i % 2 else 2], .1, 2, loc=(i * 1.05, s * (Ly / 2 - 2.35), .19), rot=(0, 0, pi / 4)); 
    for i in range(-10, 11):
        for s in (-1, 1): box('m', .8, .8, .03, c[4 if i % 2 else 2], .1, 2, loc=(s * (Lx / 2 - 2.35), i * 1.05, .19), rot=(0, 0, pi / 4))
    for q in range(48): a = q / 48 * 2 * pi; box('r', 5.4, .22, .02, c[2 if q % 2 else 1], .05, 1, loc=(5.6 * math.cos(a), 5.0 * math.sin(a), .2), rot=(0, 0, a))
    box('mesa', SZ, SZ, .4, mat('n', '#000000'), 1.2, 4, loc=(0, 0, 6)).visible_camera = False; area((-14, 16, 44), (0, 0, 0), 26, 26000, '#ffd6a0'); world('#20160f', .6); k = camera((0, 0, 60), (0, .0001, 0), 30); k.data.type = 'ORTHO'; k.data.ortho_scale = 52; a = grab(1024, 1024); save(a, M + 'dsuelo.png'); Image.open(M + 'dsuelo.png').filter(ImageFilter.GaussianBlur(2.2)).save(OUT + 'domino_suelo.jpg', quality=78)
if __name__ == '__main__':
    q = sys.argv[1]
    if q in ('piezas', 'vista'):
        reset(24)
        if q == 'piezas': piezas()
        else:
            o = piezas(True); x = -7.5
            for n, s in (('base', 3), ('campana', 3), ('boton', 3), ('bloque', 1.6), ('chip', 4), ('taza', 1), ('estuche', .9), ('reloj', 1.5), ('lampara', .8)): at(o[n], (x, 0, .8 if n == 'bloque' else .3 if n == 'chip' else 0), sc=s); x += {'base': 0, 'campana': 0, 'boton': 1.9, 'bloque': 1.4, 'chip': 2.0, 'taza': 3.0, 'estuche': 3.2, 'reloj': 2.4}.get(n, 2)
            box('s', 40, 20, .1, mat('s', '#6b6660', .6), 0, loc=(0, 0, -.06)); world('#ffffff', 1, None); camera((0, -20, 11), (0, 0, .8), 22); shot(M + 'domino_vista.jpg', 1200, 500, 24, .8)
    else: globals()[q]()
