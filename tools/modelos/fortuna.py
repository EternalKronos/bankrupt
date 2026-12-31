#!/usr/bin/env python3
"""La tragaperras del fondo, que es el menú: laca de medianoche, arcos de cristal con burbujas, corona de vidriera y cuatro teclas de esmalte.
Local: frente en y=0 mirando a -y, eje en x=0, suelo en z=0.
  prueba [vista] [muestras] [ancho]     fotos      fotos para el juego (con y sin teclas, dos luces)      piezas   geometría"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_a = sys.argv; sys.argv = ['x', 'nada']
import casino as K
from casino import *
import arte, cv2, monedero
sys.argv = _a
MX = 3.12; VX = 2.6; HOY = (8.3, 10.72); FILAS = ((5.1, 7.1), (2.95, 4.95)); TWU, THU = 2.55, 2.0; TXS = (-1.3125, 1.3125); BOT = (0, 7.72); RAN = (0, 1.98)   # ventana grande, filas de teclas, tamaño de tecla, botón y ranura
SITIO = dict(banco=(TXS[0], 6.1), racha=(TXS[1], 6.1), correo=(TXS[0], 3.95), juegos=(TXS[1], 3.95))
def imagen_b(a, n, color=False):
    h, w = a.shape[:2]; im = bpy.data.images.new(n, w, h, alpha=False, float_buffer=False, is_data=not color); b = np.ones((h, w, 4), np.float32); b[..., :3] = a if a.ndim == 3 else a[..., None]; im.pixels.foreach_set(b[::-1].ravel()); im.update(); return im
LIG = False   # piezas ligeras para el juego: la foto pone el detalle
def relieve(nombre, w, h, alt, nx, ny, mats_, ids=None):
    """placa w x h en el plano xz con relieve hacia -y. alt en unidades de w/ancho_px... ya en metros"""
    if LIG: nx, ny = max(2, nx // 45), max(2, ny // 45)
    H, W = alt.shape; u, v = np.linspace(0, 1, nx), np.linspace(0, 1, ny); U, V = np.meshgrid(u, v); m = lambda a, i=cv2.INTER_LINEAR: cv2.remap(a.astype(np.float32), (U * (W - 1)).astype(np.float32), ((1 - V) * (H - 1)).astype(np.float32), i)
    al = m(cv2.blur(alt, (max(1, W // nx), max(1, H // ny)))); P_ = np.stack([(U - .5) * w, -al, (V - .5) * h], -1).reshape(-1, 3); i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel(); F = np.stack([i, i + 1, i + nx + 1, i + nx], -1)
    me = bpy.data.meshes.new(nombre); me.vertices.add(len(P_)); me.vertices.foreach_set('co', P_.astype(np.float32).ravel()); me.loops.add(len(F) * 4); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, len(F) * 4, 4, dtype=np.int32)); me.update(calc_edges=True); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.stack([U, V], -1).reshape(-1, 2)[F.ravel()].astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o)
    for q in mats_: me.materials.append(q)
    return o
def esmalte(nombre, col, oro, alt, esc, emi=0., base=None, let=None):
    """esmalte de color entre hilos de oro. esc: metros por píxel"""
    m = mat(nombre, '#808080', .12, coat=.6); N, Lk = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; k = 2 if alt.shape[1] < 1100 else 1
    def tex(a, n, c=False): t = N.new('ShaderNodeTexImage'); t.image = imagen_b(a, nombre + n, c); t.interpolation = 'Cubic'; Lk.new(uv.outputs[0], t.inputs[0]); return t.outputs[0]
    o = tex(oro, '_o'); mx = N.new('ShaderNodeMixRGB'); Lk.new(o, mx.inputs[0]); mx.inputs[2].default_value = lin('#f0b552'); c = None
    if col is not None: c = tex(col, '_c', True); Lk.new(c, mx.inputs[1])
    else: mx.inputs[1].default_value = lin(base)
    Lk.new(mx.outputs[0], b.inputs['Base Color']); Lk.new(o, b.inputs['Metallic']); r = N.new('ShaderNodeMapRange'); Lk.new(o, r.inputs[0]); r.inputs[3].default_value = .1; r.inputs[4].default_value = .22; Lk.new(r.outputs[0], b.inputs['Roughness'])
    h = tex((alt / max(alt.max(), 1e-6)) ** 1., '_h'); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .55; bu.inputs['Distance'].default_value = float(alt.max()) if esc < 1 else .02; Lk.new(h, bu.inputs['Height']); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 9; b2 = N.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .05; b2.inputs['Distance'].default_value = .02; Lk.new(n2.outputs[0], b2.inputs['Height']); Lk.new(b2.outputs[0], bu.inputs['Normal']); Lk.new(bu.outputs[0], b.inputs['Normal'])
    if let is not None:   # letras de marfil que se encienden por detrás
        q = tex(let, '_l'); m2 = N.new('ShaderNodeMixRGB'); Lk.new(q, m2.inputs[0]); Lk.new(mx.outputs[0], m2.inputs[1]); m2.inputs[2].default_value = lin('#ffeec2'); Lk.new(m2.outputs[0], b.inputs['Base Color'])
    if c is not None: e = N.new('ShaderNodeMixRGB'); Lk.new(o, e.inputs[0]); Lk.new(c, e.inputs[1]); e.inputs[2].default_value = (0, 0, 0, 1); sal = e.outputs[0]
    if c is not None and let is not None: e2 = N.new('ShaderNodeMixRGB'); Lk.new(q, e2.inputs[0]); Lk.new(sal, e2.inputs[1]); e2.inputs[2].default_value = (2.1, 1.65, .95, 1); sal = e2.outputs[0]
    if c is not None: Lk.new(sal, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emi; m['emi'] = 1
    return m
def mats_f():
    M = K.mats(); M['noche'] = mat('noche', '#08131d', .07, coat=1.); M['noche2'] = mat('noche2', '#0d2230', .1, coat=1.); M['oro'] = mat('oro', '#eeb04e', .17, 1); M['oro_s'] = mat('oro_s', '#d99a3c', .34, 1, bump=('noise', 40, .05)); M['bronce'] = mat('bronce', '#8a5222', .3, 1); M['hueco'] = mat('hueco', '#040506', .5); M['tela_r'] = mat('tela_r', '#7c0f1e', .8, sheen=.7)
    M['rubi'] = mat('rubi', '#c4122a', .06, coat=1.); M['marfil'] = mat('marfil', '#f3e3bd', .22, coat=.5); M['esmeralda'] = mat('esmeralda', '#0b7a56', .06, coat=1.); M['cristal_v'] = mat('cristal_v', '#fff2dc', .02, trans=1., ior=1.45); M['letra'] = mat('letra', '#fff3da', .3); M['neon'] = mat('neon', '#ff7a3a', .2)
    for n, c in (('vid_a', '#ffb648'), ('vid_r', '#d8202c'), ('vid_t', '#1d9aa6'), ('vid_m', '#ffe9b8')): M[n] = mat(n, c, .15, coat=.5); q = n.replace('vid', 'vic'); M[q] = mat(q, c, .12, coat=.7)
    return M
def marco(x0, x1, z0, z1, y, r, m, ch=0., res=8):
    """moldura que rodea un rectángulo con las esquinas cortadas"""
    c = [(x0 + ch, z0), (x1 - ch, z0), (x1, z0 + ch), (x1, z1 - ch), (x1 - ch, z1), (x0 + ch, z1), (x0, z1 - ch), (x0, z0 + ch)] if ch else [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; return tube('ma', [(x, y, z) for x, z in c], r, m, res, True)
def rect(x0, x1, z0, z1, ch=0.): return [(x0 + ch, z0), (x1 - ch, z0), (x1, z0 + ch), (x1, z1 - ch), (x1 - ch, z1), (x0 + ch, z1), (x0, z1 - ch), (x0, z0 + ch)] if ch else [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def cuerpo(M):
    """(lo que se fotografía, luces que se pintan en directo, moneda del remate)"""
    o, l = [], []; H0, H1 = HOY; hu = [rect(-2.44, 2.44, H0, H1, .16)] + [rect(x - TWU / 2 + .02, x + TWU / 2 - .02, a + .02, b - .02, .13) for a, b in FILAS for x in TXS]
    o.append(frente(shape('cue', [silueta()] + [h[::-1] for h in hu], .4, M['noche'], .06, 4), .2)); sil = silueta(); n = len(sil)
    o.append(mesh('lat', [(x, .3, z) for x, z in sil] + [(x, 1.6, z) for x, z in sil], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], M['noche'])); o.append(mesh('fon', [(-2.7, .75, 2.7), (2.7, .75, 2.7), (2.7, .75, 10.9), (-2.7, .75, 10.9)], [(0, 1, 2, 3)], M['hueco'], False))
    # canto exterior escalonado y costillas de oro que siguen el arco
    for d, r, y in ((-.03, .05, .02), (.04, .024, -.03), (.62, .034, -.04), (.69, .018, -.02)): o.append(tube('ex', [(x, y, z) for x, z in silueta(d, .98, 48)], r, M['oro'], 8))
    # los dos arcos de cristal: canal de latón, abrazaderas y remates
    for d, r in ((.33, .19),):
        l.append(tube('tubo', [(x, -.1, z) for x, z in silueta(d, 1.2, 56)], r, M['neon'], 16)); o.append(tube('can', [(x, .06, z) for x, z in silueta(d, 1.05, 48)], r * 1.28, M['oro_s'], 10))
        zs = list(np.linspace(1.9, 10.1, 7)); ps = [(s * (MX - d), z, 0.) for z in zs for s in (-1, 1)] + [((MX - d) * math.cos(a), 10.4 + (3. - d) * math.sin(a), a - pi / 2) for a in np.linspace(.42, pi - .42, 7)]
        for x, z, a in ps:
            for dz, rr, hh in ((0, 1.22, .13), (.115, 1.13, .035), (-.115, 1.13, .035)): c = lathe('abz', [(r * (rr - .12), -hh / 2), (r * rr, -hh / 2), (r * (rr + .06), 0), (r * rr, hh / 2), (r * (rr - .12), hh / 2)], M['oro'], 28); o.append(at(c, (x - dz * math.sin(a), -.1, z + dz * math.cos(a)), (0, -a, 0)))
            o.append(at(lathe('gem', smooth_prof([(0, .075), (.045, .055), (.062, 0)], 4), M['rubi'], 20), (x, -.1 - r * 1.25, z), (pi / 2, 0, 0)))
        for s in (-1, 1): o.append(at(lathe('pie', smooth_prof([(.0, -.34), (.2, -.34), (.27, -.24), (.21, -.12), (.25, -.04), (.25, .04), (.2, .08)], 4), M['oro'], 40, flute=None), (s * (MX - d), -.1, 1.2)))
    # corona de vidriera entre el arco y el cartel
    cz = 10.9; N = 21
    for i in range(N):
        a0, a1 = pi * (i + .08) / N, pi * (i + .92) / N
        for q, (r0, r1) in enumerate(((.95, 1.55), (1.62, 2.36))):
            f = lambda r, a: (r * math.cos(a), cz + r * math.sin(a) * .93); c = [f(r1, a) for a in np.linspace(a0, a1, 4)] + [f(r0, a) for a in np.linspace(a1, a0, 4)]; g = shape('vi', [[(x, z) for x, z in c]], .06, M[('vic_a', 'vic_r', 'vic_a', 'vic_t')[(i + q * 2) % 4] if q else ('vic_m', 'vic_a')[i % 2]], .014, 2); o.append(frente(g, -.04))
        o.append(tube('pl', [(r * math.cos(pi * i / N), -.07, cz + r * math.sin(pi * i / N) * .93) for r in (.92, 2.4)], .02, M['oro'], 6))
    for r, k in ((1.585, .03), (2.41, .035), (.92, .03)): o.append(tube('pa', [(r * math.cos(a), -.08, cz + r * math.sin(a) * .93) for a in np.linspace(0, pi, 49)], k, M['oro'], 8))
    # remate: la moneda con alas
    for s in (-1, 1):
        for i in range(7): t = .12 + i * .17; L_ = 1.25 - .11 * i; o.append(tube('ala', [(s * (.62 + .02 * i) * math.cos(t), -.08 - .012 * i, 13.36 + .62 * math.sin(t) - .3), (s * (.7 + L_ * .55 * math.cos(t)), -.14, 13.1 + L_ * .55 * math.sin(t) + .06), (s * (.62 + L_ * math.cos(t * .8)), -.06, 13.02 + L_ * math.sin(t * .8) * .62)], .055, M['oro'], 7, kind='N', rs=[.6, 1.25, .15]))
    o.append(at(lathe('ani', smooth_prof([(.6, .0), (.74, .02), (.78, .1), (.7, .16), (.62, .14)], 4), M['oro'], 64), (0, -.02, 13.36), (pi / 2, 0, 0))); mo = K.moneda(M, 1., .2) if LIG else monedero.moneda_fina(720, 190); at(mo, (0, -.16, 13.36), sc=.62)
    # marco de la ventana grande: escalón de oro, canal con bombillas y filete
    for d, r, y in ((.05, .05, -.05), (.16, .03, -.015), (.3, .055, -.05), (.37, .02, -.02)): o.append(marco(-2.44 - d if d < .2 else -2.44 - d, 2.44 + d, H0 - d, H1 + d, y, r, M['oro'], .16 + d * .5)) if d < .2 else None
    P1 = [(-2.4 + 4.8 * i / 21, -.04, z) for z in (H0 - .105, H1 + .105) for i in range(22)] + [(x, -.04, H0 + .12 + (H1 - H0 - .24) * i / 9) for x in (-2.545, 2.545) for i in range(10)]; l.append(bolas('bb', P1, .044, M['bombilla'], 12, 8)); o.append(join('cas', [at(lathe('c', [(.05, 0), (.066, -.02), (.075, .02)], M['oro'], 12), (x, -.0, z), (pi / 2, 0, 0)) for x, y, z in P1]))
    # pecho: placa con el sol detrás del botón
    H, og = arte.pecho(); o.append(at(relieve('pecho', 5.2, 1.06, H, 900, 200, [esmalte('pecho', None, og, H, 5.2 / 1590, base='#0a1f2c')]), (0, -.012, 7.68)))
    h, og = arte.greca(); mg = esmalte('greca', None, og, h, 5.2 / 1590, base='#0a1f2c')
    for z in (5.025, 2.86, 7.2, 10.92): o.append(at(relieve('greca', 5.2 if z < 10.9 else 4.6, .16 if z in (7.2, 2.86, 10.92) else .12, h, 900, 24, [mg]), (0, -.014, z)))
    for x in (0,): o.append(at(box('mon', .045, .05, 4.1, M['oro'], .012, 2), (x, -.02, 5.02)))
    for z in (2.95, 5.025, 7.1): o.append(at(lathe('gem', smooth_prof([(0, .12), (.07, .09), (.1, .02), (.13, .02), (.14, -.02)], 4), M['rubi'], 28), (0, -.02, z), (pi / 2, 0, 0))); o.append(at(lathe('gm', [(.1, .0), (.105, .045), (.135, .05), (.15, 0)], M['oro'], 28), (0, -.02, z), (pi / 2, 0, 0)))
    # base: zócalo, rejas de abanico sobre tela encendida, ranura y concha de monedas
    o.append(box('bas', 6.8, 2., .5, M['marmol'], .06, 3, (0, .7, .68))); o.append(box('ba2', 6.62, 1.86, .1, M['oro'], .03, 2, (0, .7, .98))); o.append(box('ba3', 6.7, 1.92, .05, M['oro'], .02, 2, (0, .7, .5)))
    for s in (-1, 1):
        x0, x1 = .72, 2.42; o.append(frente(shape('rej', [rect(s * x0 if s > 0 else -x1, x1 if s > 0 else -x0, 1.16, 2.7, .1)], .04, M['tela_r'], .0, 1), -.015)); o.append(marco(s * x0 if s > 0 else -x1, x1 if s > 0 else -x0, 1.16, 2.7, -.05, .04, M['oro'], .1))
        cx, cz_ = s * (x0 + x1) / 2, 1.2
        for i in range(13): a = pi * (i + .5) / 13; L_ = min(.8 / max(1e-3, abs(math.cos(a))), 1.42 / max(1e-3, math.sin(a))); o.append(tube('var', [(cx + .24 * math.cos(a), -.06, cz_ + .24 * math.sin(a)), (cx + L_ * math.cos(a), -.06, cz_ + L_ * math.sin(a))], .021, M['oro'], 6))
        for r in (.24, .56, .92): o.append(tube('arr', [(cx + min(.82, r) * math.cos(a) if r < .9 else cx + .8 * math.cos(a), -.065, cz_ + r * math.sin(a)) for a in np.linspace(0, pi, 31)], .026, M['oro'], 6))
        o.append(at(lathe('co', smooth_prof([(0, .1), (.1, .08), (.2, .0)], 4), M['rubi'], 30), (cx, -.05, cz_ + .04), (pi / 2, 0, 0)))
    pl = shape('pr', [[(-.44, 1.42), (.44, 1.42)] + [(.44 * math.cos(a), 2.3 + .34 * math.sin(a)) for a in np.linspace(0, pi, 21)], rect(-.045, .045, RAN[1] - .43, RAN[1] + .43)[::-1]], .1, M['oro_s'], .03, 3); o.append(frente(pl, -.06)); o.append(tube('pm', [(x, -.115, z) for x, z in [(-.38, 1.47), (.38, 1.47)] + [(.38 * math.cos(a), 2.3 + .28 * math.sin(a)) for a in np.linspace(0, pi, 21)]], .014, M['oro'], 6, True)); o.append(marco(-.085, .085, RAN[1] - .47, RAN[1] + .47, -.12, .03, M['oro'], .05)); o.append(box('rn', .4, .02, 1.2, M['hueco'], 0, 1, (0, .1, RAN[1])))
    l.append(bolas('bb', [(.27 * s, -.12, 1.66 + .16 * i) for s in (-1, 1) for i in range(5)], .036, M['bombilla'], 12, 8))
    t = lathe('pla', smooth_prof([(.02, -.42), (.5, -.4), (.86, -.2), (1.02, .06), (1.08, .08), (1.06, .0)], 5), M['oro'], 110, a=pi, flute=(22, .055)); t.rotation_euler = (0, 0, pi); t.location = (0, -.04, 1.36); t.scale = (.86, .8, .8); o.append(t); mm = K.moneda(M, .2, .05); random.seed(3)
    for i in range(44): a = random.uniform(pi, 2 * pi); r = random.uniform(0, .62) ** .8 * .84; o.append(dup(mm, (r * math.cos(a) * .95, -.1 + r * math.sin(a) * .64, 1.13 + .22 * (1 - r) + random.uniform(0, .13)), (random.uniform(1., 2.1), random.uniform(-.5, .5), random.uniform(0, 6))))
    bpy.data.objects.remove(mm); o.append(at(lathe('sp', smooth_prof([(0, .32), (.2, .3), (.26, .18), (.36, .13), (.44, .1), (.46, 0)], 4), M['oro'], 40, flute=None), (MX - .02, .62, 5.6), (0, pi / 2, 0)))
    for r, z in ((4.9, 0), (4.3, .22)): c = [(r * math.cos(a), -1.75 * (r / 4.3) * math.sin(a) ** .8) for a in np.linspace(0, pi, 41)] + [(-r, 1.6), (r, 1.6)]; q = shape('es', [c], .22, M['marmol'], .03, 2); q.location = (0, 0, z + .11); o.append(q); o.append(tube('en', [(x, y - .01, z + .2) for x, y in c[:41]], .028, M['oro'], 5))
    return o, l, mo
def fondo(M):
    """la pared de detrás: vidriera en abanico y telones"""
    o, l = [], []; Y = 1.6; o.append(mesh('pf', [(x, Y, z) for x, z in [(-W, 0), (W, 0)] + arco(W, ZV)], [tuple(range(27))], M['papel'], False)); cz = ZV + .1; CO = ('vid_a', 'vid_m', 'vid_t', 'vid_m')
    for i in range(18):
        a0, a1 = pi * i / 18 + .02, pi * (i + 1) / 18 - .02
        for q, (r0, r1) in enumerate(((3.2, 3.6), (3.66, 4.12), (4.18, 4.74))): c = [(r1 * math.cos(a), r1 * math.sin(a)) for a in np.linspace(a0, a1, 5)] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in np.linspace(a1, a0, 5)]; g = frente(shape('vf', [c], .05, M[('vid_r', CO[i % 4], ('vid_a', 'vid_m')[i % 2])[q]], .01, 1), Y - .04); g.location.z = cz; o.append(g)
        o.append(tube('vm', [(r * math.cos(a0 - .02), Y - .08, cz + r * math.sin(a0 - .02)) for r in (3.1, 4.78)], .028, M['oro'], 6))
    for r in (3.63, 4.15, 4.8): o.append(tube('va', [(r * math.cos(a), Y - .08, cz + r * math.sin(a)) for a in np.linspace(0, pi, 57)], .04, M['oro'], 6))
    for s in (-1, 1):
        nu, nv = (70, 8) if LIG else (130, 26); vs, fs = [], []
        for j in range(nv + 1):
            for i in range(nu + 1): u = i / nu; z = 10.1 * (1 - j / nv); x = s * (2.7 + 2.5 * u); pl_ = math.sin(u * 62 + .6 * math.sin(j * .3)); vs.append((x, Y - .32 + .15 * math.copysign(abs(pl_) ** .8, pl_) + .05 * math.sin(u * 23), z))
        for j in range(nv):
            for i in range(nu): a = j * (nu + 1) + i; fs.append((a, a + 1, a + nu + 2, a + nu + 1)[::s])
        o.append(mesh('tel', vs, fs, M['tela_r'], True, None))
        for q in range(3):
            vs, fs = [], []; x0 = s * (2.6 + q * .9)
            for j in range(17):
                for i in range(25): u = i / 24; d = math.sin(pi * u); vs.append((x0 + s * .95 * u, Y - .5 - .14 * d * math.sin(j * .95) - .05, 10.2 - (.35 + .75 * d) * j / 16))
            for j in range(16):
                for i in range(24): a = j * 25 + i; fs.append((a, a + 1, a + 26, a + 25)[::s])
            o.append(mesh('bam', vs, fs, M['tela_r'], True, None)); o.append(tube('fle', [(x0 + s * .95 * u, Y - .63, 9.85 - .75 * math.sin(pi * u)) for u in np.linspace(0, 1, 25)], .05, M['oro'], 6)); o.append(at(lathe('bor', smooth_prof([(0, 0), (.07, .02), (.1, .14), (.05, .22), (.075, .3), (.05, .62), (.09, .72), (0, .74)], 3), M['oro'], 14), (x0, Y - .7, 9.95), (pi, 0, 0)))
    return o, l
PL = {}
def teclas(M, emi=0.):
    r = {}; q = arte.placas() if not PL else PL; PL.update(q)
    for n, (x, z) in SITIO.items():
        c, h, o, le = q[n]; f = relieve('t_' + n, TWU, THU, h, 360, 282, [esmalte('esm_' + n, c, o, h, TWU / arte.TW, emi, None, le)]); b = frente(shape('tb', [rect(-TWU / 2 + .015, TWU / 2 - .015, -THU / 2 + .015, THU / 2 - .015, .15)], .3, M['oro_s'], .03, 2), .16); f.location = (0, .0, 0); t = join('tecla_' + n, [f, b]); t.location = (x, -.05, z); r[n] = t
    return r
def boton(M, emi=0.):
    """cabujón de cristal con aro de oro y las letras dentro"""
    el = lambda a, b, n=64: [(a * math.cos(t) * (1 if abs(math.cos(t)) < .6 else 1), b * math.sin(t)) for t in np.linspace(0, 2 * pi, n, endpoint=False)]; a, b = 1.36, .43
    sup = lambda A, B, n=96, e=2.6: [(A * math.copysign(abs(math.cos(t)) ** (2 / e), math.cos(t)), B * math.copysign(abs(math.sin(t)) ** (2 / e), math.sin(t))) for t in np.linspace(0, 2 * pi, n, endpoint=False)]
    o = [tube('ar', [(x, -.1, z) for x, z in sup(a, b)], .06, M['oro'], 12, True), tube('ar2', [(x, -.05, z) for x, z in sup(a + .1, b + .1)], .04, M['oro'], 10, True), frente(shape('ta', [sup(a + .1, b + .1)], .1, M['bronce'], .01, 1), -.01)]
    vs, fs = [], []; ns, nr = 192, 90; S = np.array(sup(1, 1, ns)); C, hl, ml = arte.rubi(); H_, W_ = hl.shape; m = lambda q, x, z: cv2.remap(q.astype(np.float32), ((x / (2 * a) + .5) * (W_ - 1)).astype(np.float32), ((.5 - z / (2 * b)) * (H_ - 1)).astype(np.float32), cv2.INTER_LINEAR)
    k = np.linspace(0, 1, nr + 1)[:, None] ** .8; X, Z = S[None, :, 0] * a * k, S[None, :, 1] * b * k; Y = -.1 - .3 * np.sqrt(np.clip(1 - k ** 2.6, 0, 1)) - .05 * m(hl, X, Z); vs = np.stack([X, np.broadcast_to(Y, X.shape), Z], -1).reshape(-1, 3)
    for i in range(nr):
        for j in range(ns): p, q = i * ns + j, i * ns + (j + 1) % ns; fs.append((p, p + ns, q + ns, q))
    c = mesh('cab', vs, fs, None, True, None); u = c.data.uv_layers.new(name='UVMap'); vi = np.empty(len(c.data.loops), np.int32); c.data.loops.foreach_get('vertex_index', vi); u.data.foreach_set('uv', np.stack([vs[vi, 0] / (2 * a) + .5, vs[vi, 2] / (2 * b) + .5], -1).astype(np.float32).ravel()); c.data.materials.append(esmalte('cabujon', C, ml * 0, hl, 1, emi, None, np.clip(hl * 1.3 - .3, 0, 1))); r = join('boton', o + [c]); r.location = (BOT[0], -.02, BOT[1]); return r
def arte_font():
    p = os.path.join(TALLER, 'limelight.ttf')
    if not os.path.exists(p): from fontTools.ttLib import TTFont; t = TTFont(os.path.join(arte.FU, 'limelight-latin-400-normal.woff2')); t.flavor = None; t.save(p)
    return p
def monta_f(M, tecl=True, emi=0.):
    o, l, mo = cuerpo(M); f, _ = fondo(M); r = dict(luces=join('luces', l), moneda=mo, fondo=join('fondo', f), cuerpo=join('cuerpo', o)); 
    if tecl: r['teclas'] = teclas(M, emi); r['boton'] = boton(M, emi)
    return r
def sala(k=.5):
    """la nave alrededor, para que la laca y el oro reflejen algo de verdad"""
    world('#000000', k, IMG + 'casino_env.jpg')
def luz_ambiente(f=1.):
    return [point((0, -10.4, 8.3), 950 * f, '#ffd6a0', .9), point((0, -2.4 - 8, 9.6), 500 * f, '#ffd6a0', .5)] + [area((s * 4.8, -2.4, 9.), (0, 0, 7.), 1.2, 260 * f, '#ffb06a') for s in (-1, 1)] + [area((0, 1.35, 13.2), (0, -6, 9), 8, 700 * f, '#ffcf8c', 3.4), area((-7.5, -7, 13.), (0, 0, 6.6), 1.6, 900 * f, '#ffe6c4', 3), area((8, -8, 2.2), (0, 0, 5.4), 1.2, 420 * f, '#ffc890', 3)]
def luz_maquina(f=1.):
    r = []
    for s in (-1, 1): r += [area((s * 2.79, -.42, z), (s * 1.2, .4, z), .3, 26 * f, c, 2.2) for z, c in ((2.4, '#ff4a1a'), (4.8, '#ff7a22'), (7.2, '#ffa032'), (9.4, '#ffc04a'))]
    r += [area((0, -1.3, 11.9), (0, .4, 9.4), 4.4, 60 * f, '#ffd79a', .5), area((0, -.9, 8.05), (0, .2, 6.6), 4., 30 * f, '#ffc27a', .3), point((0, -.5, 1.9), 9 * f, '#ffcf90', .1), area((0, -.9, 7.7), (0, .4, 7.5), 2.4, 16 * f, '#ff3a3a', .6)]; return r
def emite_f(M, **k):
    COL = dict(bombilla='#ffc070', neon='#ff6a1e', vid_a='#ffa030', vid_r='#d8202c', vid_t='#1d9aa6', vid_m='#ffe0a0', vic_a='#ffa030', vic_r='#d8202c', vic_t='#1d9aa6', vic_m='#ffe0a0', rubi='#c4122a')
    for n, e in k.items(): b = M[n].node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = lin(COL[n]); b.inputs['Emission Strength'].default_value = e
RECT = (.23, .25, .77, .60)   # trozo de la foto donde están las teclas y el botón: va aparte y con más detalle (igual en entrada.js)
def grab_r(w, n, rec=None):
    """como grab, con la foto entera a w de ancho; rec (x0, y0, x1, y1 desde abajo) calcula solo ese trozo"""
    s = bpy.context.scene; h = round(w * 1.6); s.render.resolution_x, s.render.resolution_y = w, h; s.render.film_transparent = False; s.cycles.samples = n; s.render.use_border = s.render.use_crop_to_border = bool(rec)
    if rec: s.render.border_min_x, s.render.border_min_y, s.render.border_max_x, s.render.border_max_y = rec
    p = f'/tmp/r{os.getpid()}.exr'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); r_ = a.reshape(im.size[1], im.size[0], 4)[::-1].copy(); bpy.data.images.remove(im); os.remove(p); return r_
CAM = ((0, -13.4, 6.4), (0, 0, 6.95), 62)
if __name__ == '__main__' and len(sys.argv) > 1:
    modo = sys.argv[1]
    if modo == 'prueba':
        v = sys.argv[2] if len(sys.argv) > 2 else 'todo'; n = int(sys.argv[3]) if len(sys.argv) > 3 else 16; w = int(sys.argv[4]) if len(sys.argv) > 4 else 560; s = reset(n); s.cycles.max_bounces = 4; sala(.5); M = mats_f(); r = monta_f(M, True, .55)
        luz_ambiente(.55); luz_maquina(1.); emite_f(M, bombilla=9, neon=2.2, rubi=.25, **{f'vi{a}_{b}': .8 for a in 'dc' for b in 'artm'})
        for q in 'x': c = K.cartel(M, 'Bank', 3.35, 1.62, 1.74); c.location = (0, -.42, 12.55); d = K.cartel(M, 'Rupt', 3.35, 1.62, 1.74, True); d.location = (.06, -.42, 12.55); d.rotation_euler = (0, .13, 0); b = K.palanca(M); b.location = (MX + .18, .62, 5.6)
        CS = dict(todo=(*CAM, w, round(w * 1.96)), teclas=((.6, -7, 5.2), (0, 0, 5.1), 40, w, w), alto=((-.8, -6.5, 9.6), (0, 0, 10.6), 50, w, w), bajo=((1.6, -4.2, 2.3), (0, 0, 2.0), 46, w, w)); p, t, f, a, b = CS[v]; camera(p, t, f); shot(f'/home/claude/c/f_{v}.jpg', a, b, n, .9)

    if modo == 'fotos':   # fotos [muestras] [ancho] [cuáles]: 0 sala sin teclas, 1 máquina sin teclas, 2 sala con teclas, 3 máquina con teclas
        import cine; n = int(sys.argv[2]); w = int(sys.argv[3]); cu = [int(x) for x in sys.argv[4]] if len(sys.argv) > 4 else range(4); s = reset(n); world('#000000', 0); MK = K.mats(); MK['cristal'] = mat('cristal'); nv = cine.Nave(MK); M = mats_f(); r = monta_f(M, True, 0.)
        for o in [r['luces'], r['moneda'], r['fondo'], r['cuerpo'], r['boton'], *r['teclas'].values()]: o.location.y += YM
        c = K.cartel(M, 'Bank', 3.35, 1.62, 1.74); d = K.cartel(M, 'Rupt', 3.35, 1.62, 1.74, True); c.location = (0, YM - .42, 12.55); d.location = (.06, YM - .42, 12.55); c.visible_camera = d.visible_camera = False; r['luces'].visible_camera = False; nv.aranas[3].hide_render = True; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.use_light_tree = True; s.cycles.sample_clamp_indirect = 8
        A = luz_ambiente(.62); B = luz_maquina(1.)
        for l in A + B: l.location.y += YM
        camera((0, YM - 13.4, 6.4), (0, YM, 6.9), 66); esm = [m for m in bpy.data.materials if m.get('emi')]
        for i in cu:
            maq = i % 2; capa(A + B, B if maq else A); nv.pon_luz([0, 0, 0, 0, 0, 0, .8] if maq else [0, .5, .8, 1, 1, 1, 0]); [q.__setattr__('hide_render', i < 2) for q in [r['boton'], *r['teclas'].values()]]
            emite_f(M, bombilla=9 * maq, neon=2.2 * maq, rubi=.3 * maq, **{f'vid_{b}': 0 if maq else .75 for b in 'artm'}, **{f'vic_{b}': .9 * maq for b in 'artm'})
            for m in esm: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .6 * maq
            np.save(TALLER + f'for_{i}.npy', (grab_r(round(w * 1.3), n, RECT) if i > 1 else grab_r(w, n))[..., :3].astype(np.float16)); print('foto', i, flush=True)
    if modo == 'piezas':
        LIG = True; reset(8); world('#ffffff', 1); M = mats_f(); o, l, mo = cuerpo(M); f, _ = fondo(M); mo.location.y = 0 if 0 else mo.location.y; a = join('todo', o + f + [mo]); pieza(IMG + 'fortuna_cuerpo.pza', a, False, dec=.2); bpy.data.objects.remove(a); b = join('luces', l); pieza(IMG + 'fortuna_luces.pza', b, False); bpy.data.objects.remove(b)
        t = join('tecla', [frente(shape('tb', [rect(-TWU / 2 + .015, TWU / 2 - .015, -THU / 2 + .015, THU / 2 - .015, .15)], .36, M['oro_s'], .03, 2), .13)]); pieza(IMG + 'fortuna_tecla.pza', t, False); bpy.data.objects.remove(t); b = boton(M); b.location = (0, 0, 0); bpy.context.view_layer.update(); pieza(IMG + 'fortuna_boton.pza', b, False, dec=.06)
    if modo == 'icono':   # la puerta del arca, girando el volante
        import boveda as Bo; s = reset(int(sys.argv[2])); sala(.9); g = Bo.mats(); p = Bo.puerta(g); v = Bo.volante(g); q = bpy.data.objects.new('e', None); s.collection.objects.link(q); v.scale = (1.15,) * 3; v.location = (0, 0, .42); q.rotation_euler = (pi / 2, 0, 0)
        for o in (p, v): o.parent = q
        area((-4, -7, 6), (0, 0, 0), 2, 900, '#ffe6c4', 3); area((6, -4, 1), (0, 0, 0), 1, 420, '#ff9a4a', 5); area((0, -8, -6), (0, 0, 0), 3, 200, '#7fb0ff'); camera((0, -20, 1.2), (.42, 0, 0), 20.5); fr = []; N = 12
        for i in range(N): v.rotation_euler.z = -2 * pi / 5 * i / N; fr.append(grab(300, 300, alpha=True)); print('icono', i, flush=True)
        a = np.concatenate(fr, 1); al = np.clip(a[..., 3:], 0, 1); a = a.copy(); a[..., :3] = np.where(al > .003, a[..., :3] / np.maximum(al, .003), 0); save(a, IMG + 'fortuna_arca.webp', 1.1, 88, True, True)
    if modo == 'pega':
        from PIL import Image
        for i, n in enumerate(('sala', 'luz', 'sala_t', 'luz_t')): q = np.sqrt(np.clip(np.load(TALLER + f'for_{i}.npy').astype(np.float32) / 4., 0, 1)); im = Image.fromarray((q * 255 + .5 + (np.random.rand(*q.shape) - .5) * .8).clip(0, 255).astype(np.uint8)); im.save(IMG + f'fortuna_{n}.webp', quality=88, method=6); print(n, im.size, os.path.getsize(IMG + f'fortuna_{n}.webp') // 1024, 'KB')
