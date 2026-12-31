#!/usr/bin/env python3
"""La película de la entrada, calculada con Cycles. La luz de la sala ya está cocida (casino.py luz) y aquí se usa como si las paredes brillaran: así cada imagen tarda segundos y solo se calculan de verdad los reflejos, la moneda y las cartas.
Cada tramo guarda en object.color cuánto le llega de su lámpara (r), de la del tramo anterior (g) y de la del siguiente (b)."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import casino as K
from casino import *
import arte, monedero, naipes
from mathutils import Quaternion
OBRA = os.path.join(os.path.expanduser('~'), 'm', 'cine', ''); os.makedirs(OBRA, exist_ok=True)
GAN = 1.8   # la sala, algo más clara que en el juego
C_LUZ = lin('#ffdcb4'); LUM = np.array([.3, .5, .2], np.float32)
def imagen(a, nombre, srgb_=False):
    """array HxWx3 (fila 0 arriba) a imagen de Blender en memoria"""
    h, w = a.shape[:2]; im = bpy.data.images.new(nombre, w, h, alpha=False, float_buffer=not srgb_, is_data=not srgb_); b = np.ones((h, w, 4), np.float32); b[..., :3] = a; im.pixels.foreach_set(b[::-1].ravel()); im.pack() if srgb_ else None; return im
# nombre: (metal, rugosidad, brillo de barniz, relieve)
PIEL = dict(alfombra=(0, .9, 0), losa=(0, .045, .05), marmol=(0, .1, .045), papel=(0, .34, .05), madera=(0, .16, .05), oro=(1, .2, 1), oro2=(1, .32, 1), laca=(0, .08, .05), negro=(0, .12, .05), yeso=(0, .5, .03), tela=(0, 1, 0), cuero=(0, .3, .04), crema=(0, .35, .04), tapete=(0, 1, 0))
def cocida(m, fuente, sombra=False):
    """copia de un material cuya parte mate sale de la luz cocida. fuente: imagen (uv LM) o nombre de atributo"""
    n0 = m.name.split('.')[0]; q = m.copy(); q.name = n0 + '_c'; t = q.node_tree; N, Lk = t.nodes, t.links; b = N['Principled BSDF']; out = next(x for x in N if x.type == 'OUTPUT_MATERIAL'); me, ru, f0 = PIEL.get(n0, (0, .5, .03)); col = b.inputs['Base Color']; src = col.links[0].from_socket if col.links else None
    def nodo(tipo, **k):
        x = N.new(tipo)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def mul(a, c, op='MULTIPLY'):
        x = nodo('ShaderNodeMixRGB', blend_type=op); x.inputs[0].default_value = 1
        for i, s in ((1, a), (2, c)):
            if hasattr(s, 'links') or hasattr(s, 'is_linked'): Lk.new(s, x.inputs[i])
            else: x.inputs[i].default_value = s
        return x.outputs[0]
    if src is None: r = nodo('ShaderNodeRGB'); r.outputs[0].default_value = col.default_value; src = r.outputs[0]
    if isinstance(fuente, str): l = nodo('ShaderNodeAttribute', attribute_name=fuente); luz = l.outputs['Vector']
    else: uv = nodo('ShaderNodeUVMap', uv_map='LM'); l = nodo('ShaderNodeTexImage', image=fuente, interpolation='Linear', extension='EXTEND'); Lk.new(uv.outputs[0], l.inputs[0]); luz = l.outputs[0]
    oi = nodo('ShaderNodeObjectInfo'); d = nodo('ShaderNodeVectorMath', operation='DOT_PRODUCT'); Lk.new(luz, d.inputs[0]); Lk.new(oi.outputs['Color'], d.inputs[1]); E = d.outputs['Value']
    if sombra: ao = nodo('ShaderNodeAmbientOcclusion', samples=4); ao.samples = 2; ao.inputs['Distance'].default_value = sombra; p = nodo('ShaderNodeMath', operation='POWER'); Lk.new(ao.outputs['AO'], p.inputs[0]); p.inputs[1].default_value = 1.5; e2 = nodo('ShaderNodeMath', operation='MULTIPLY'); Lk.new(E, e2.inputs[0]); Lk.new(p.outputs[0], e2.inputs[1]); E = e2.outputs[0]
    N.remove(b); add = nodo('ShaderNodeAddShader'); gl = nodo('ShaderNodeBsdfAnisotropic') if 0 else nodo('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = ru
    if me: Lk.new(mul(src, (1.02, 1, .96, 1)), gl.inputs['Color']); Lk.new(gl.outputs[0], out.inputs['Surface']); return q
    em = nodo('ShaderNodeEmission'); Lk.new(mul(src, tuple(C_LUZ[:3]) + (1,)), em.inputs['Color']); mask = None
    if n0 in ('papel', 'losa'):   # los hilos de oro del dibujo brillan como metal
        s = nodo('ShaderNodeSeparateColor'); Lk.new(src, s.inputs[0]); r = nodo('ShaderNodeMath', operation='SUBTRACT'); Lk.new(s.outputs[0], r.inputs[0]); Lk.new(s.outputs[2], r.inputs[1]); mr = nodo('ShaderNodeMapRange'); Lk.new(r.outputs[0], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value = (.03, .16) if n0 == 'papel' else (.04, .12); mask = mr.outputs[0]
        i = nodo('ShaderNodeMath', operation='MULTIPLY_ADD'); Lk.new(mask, i.inputs[0]); i.inputs[1].default_value = -.8; i.inputs[2].default_value = 1; e3 = nodo('ShaderNodeMath', operation='MULTIPLY'); Lk.new(E, e3.inputs[0]); Lk.new(i.outputs[0], e3.inputs[1]); E = e3.outputs[0]
    Lk.new(E, em.inputs['Strength'])
    if not f0: Lk.new(em.outputs[0], out.inputs['Surface']); return q
    fr = nodo('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.5; F = fr.outputs[0]
    if mask is not None: mx = nodo('ShaderNodeMixRGB'); Lk.new(mask, mx.inputs[0]); Lk.new(F, mx.inputs[1]); Lk.new(mul(src, (1.5, 1.4, 1.2, 1)), mx.inputs[2]); F = mx.outputs[0]
    if ru > .3: k = nodo('ShaderNodeMath', operation='MULTIPLY'); Lk.new(fr.outputs[0], k.inputs[0]); k.inputs[1].default_value = .55; F = F if mask is not None else k.outputs[0]
    Lk.new(F, gl.inputs['Color']); Lk.new(em.outputs[0], add.inputs[0]); Lk.new(gl.outputs[0], add.inputs[1]); Lk.new(add.outputs[0], out.inputs['Surface']); return q
def brilla(nombre, col, f, canal=0, halo=0):
    """bombillas y tubos: brillan con la lámpara de su tramo (canal r)"""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; N, Lk = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = lin(col); o = N.new('ShaderNodeObjectInfo'); s = N.new('ShaderNodeSeparateColor'); Lk.new(o.outputs['Color'], s.inputs[0]); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; Lk.new(s.outputs[canal], k.inputs[0]); k.inputs[1].default_value = f; k.inputs[2].default_value = f * .012; Lk.new(k.outputs[0], e.inputs[1]); Lk.new(e.outputs[0], next(x for x in N if x.type == 'OUTPUT_MATERIAL').inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
class Nave:
    """los cinco tramos con su luz cocida. luz[k] = brillo de la lámpara k (0..4), luz[5] = máquina"""
    def __init__(s, M):
        import pyoidn
        z = np.load(TALLER + 'cas_luz.npz'); L_ = lambda n: np.stack([z[f'{n}{c}'] @ LUM for c in range(3)], -1)
        lm = {k: imagen(np.stack([pyoidn.denoise(np.ascontiguousarray(z[f'{k}{c}'], np.float32), hdr=True, filter_type='RTLightmap') @ LUM for c in range(3)], -1), 'lm_' + k) for k in ('g', 'gf')}
        G, V, J = tramo(M); G.data.uv_layers.new(name='LM'); G.data.uv_layers['LM'].data.foreach_set('uv', np.load(TALLER + 'cas_uv.npy').ravel())
        luces = dict(bombilla=brilla('b_c', '#ffcf86', 9), luz=brilla('l_c', '#ffb45e', 1.35), pantalla=brilla('p_c', '#ffdca6', .9))
        def viste(o, f):
            for i, m in enumerate(o.data.materials): b = m.name.split('.')[0]; o.data.materials[i] = luces[b] if b in luces else cocida(m, f, .7 if b in ('alfombra', 'losa') else 0)
        for o, f in ((V, 'v'), (J, 'j')): c = o.data.color_attributes.new('luz', 'FLOAT_COLOR', 'CORNER'); a = np.ones((len(o.data.loops), 4), np.float32); a[:, :3] = L_(f); c.data.foreach_set('color', a.ravel())
        Gf = G.copy(); Gf.data = G.data.copy(); Vf = V.copy(); Vf.data = V.data.copy(); a = np.ones((len(V.data.loops), 4), np.float32); a[:, :3] = L_('vf'); Vf.data.color_attributes['luz'].data.foreach_set('color', a.ravel())
        viste(G, lm['g']); viste(Gf, lm['gf']); viste(V, 'luz'); viste(J, 'luz'); viste(Vf, 'luz') if 0 else [Vf.data.materials.__setitem__(i, m) for i, m in enumerate(V.data.materials)]
        sc = bpy.context.scene.collection; s.tr = []; s.platos = []; s.aranas = []; P0 = plato(M); A0 = arana(M)
        for o in (P0, A0):
            for i, m in enumerate(o.data.materials):
                b = m.name.split('.')[0]; o.data.materials[i] = {'bombilla': brilla('vela', '#ffc070', 16), 'cristal': s.cristal()}.get(b) or (cocida(m, 'luz') if b != 'oro' else cocida(m, 'luz'))
            c = o.data.color_attributes.new('luz', 'FLOAT_COLOR', 'CORNER'); a = np.ones((len(o.data.loops), 4), np.float32); a[:, :3] = (.55, .12, .12) if o is P0 else (.6, .1, .1); c.data.foreach_set('color', a.ravel())
        def pon(d, k, loc=(0, 0, 0)):
            q = bpy.data.objects.new(d.name, d.data); sc.objects.link(q); e = -1 if k % 2 else 1; q.scale = (e, 1, 1); q.location = (loc[0] * e, 8 * k + loc[1], loc[2]); s.tr[k].append(q); return q
        for k in range(NB):
            s.tr.append([]); fin = k == NB - 1; pon(Gf if fin else G, k); pon(Vf if fin else V, k)
            if not fin: pon(J, k); s.platos.append(pon(P0, k, (-3.55, -1.15, 1.36))); s.aranas.append(pon(A0, k, (0, 0, 11.2)))
        [sc.objects.unlink(o) for o in (G, V, J, P0, A0)]
    def cristal(s):
        m = bpy.data.materials.new('crist'); m.use_nodes = True; N, Lk = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); g = N.new('ShaderNodeBsdfGlossy'); g.inputs[1].default_value = .04; g.inputs[0].default_value = (1, .95, .86, 1); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = lin('#ffd49a'); o = N.new('ShaderNodeObjectInfo'); c = N.new('ShaderNodeSeparateColor'); Lk.new(o.outputs['Color'], c.inputs[0]); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; Lk.new(c.outputs[0], k.inputs[0]); k.inputs[1].default_value = .35; Lk.new(k.outputs[0], e.inputs[1]); a = N.new('ShaderNodeAddShader'); Lk.new(g.outputs[0], a.inputs[0]); Lk.new(e.outputs[0], a.inputs[1]); Lk.new(a.outputs[0], next(x for x in N if x.type == 'OUTPUT_MATERIAL').inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
    def pon_luz(s, l, f=None):
        """l: lista de 7 (calle, 5 tramos, máquina)"""
        for k, t in enumerate(s.tr):
            for o in t:
                o.color = (l[k + 1] * GAN, l[k] * GAN, l[k + 2] * GAN, 1)
                if f is not None: o.keyframe_insert('color', frame=f)
def pared(M):
    """el muro de la entrada visto desde dentro, con su puerta"""
    ar = [(1.75, 0), (1.75, 6.25)] + [(1.75 * math.cos(a), 6.25 + 1.75 * math.sin(a)) for a in np.linspace(0, pi, 25)[1:-1]] + [(-1.75, 6.25), (-1.75, 0)]; o = [frente(shape('pi', [[(-W, 0), (W, 0)] + arco(W, ZV)[1:-1] + [(-W, ZV)], ar[::-1]], .2, M['papel'], .01, 1), -3.6)]
    for d, r in ((.06, .07), (.3, .035), (.42, .05)): o.append(tube('pm', [(x + math.copysign(d, x) if z <= 6.25 else (1.75 + d) * math.cos(math.atan2(z - 6.25, x)), -3.47, z if z <= 6.25 else 6.25 + (1.75 + d) * math.sin(math.atan2(z - 6.25, x))) for x, z in ar], r, M['oro'], 6))
    o.append(box('pz', 3.3, .1, 1.7, M['madera'], .02, 1, (-3.55, -3.46, .85))); o.append(box('pz', 3.3, .1, 1.7, M['madera'], .02, 1, (3.55, -3.46, .85))); o.append(box('pl', 10.2, .3, .3, M['oro'], .04, 2, (0, -3.45, 9.0)))
    for s in (-1, 1):
        for i in range(5): o.append(box('pp', .07, .08, 5.6, M['oro'], .01, 1, (s * (3.0 + .4 * i), -3.46, 5.1)))
    return join('pared', o)
def nombra_uv(o): unwrap(o, .003, 60, 'LM'); d = o.data.uv_layers['LM'].data; a = np.empty(len(d) * 2, np.float32); d.foreach_get('uv', a); return a
def coce_fuera(n=48, T=2048):
    M = mats(); world('#0a1420', .12); a, b = fachada(M); H = [at(hoja(M, -1), (-1.7, -4, 0)), at(hoja(M, 1), (1.7, -4, 0))]; difuso(M); L1 = luces_fachada() + [area((-3.5, -13, 7.5), (0, -4, 3.3), 3.2, 420, '#ffd9a0'), area((4, -12.5, 1.6), (0, -4, 3.3), 2.4, 110, '#6f97c8')]
    for k, v in dict(bombilla=9, luz=2.4).items(): z = M[k].node_tree.nodes['Principled BSDF']; z.inputs['Emission Color'].default_value = z.inputs['Base Color'].default_value; z.inputs['Emission Strength'].default_value = v
    out = dict(uv=nombra_uv(a)); out['fuera'] = cuece(a, n, T); print('fuera', flush=True); [bpy.data.objects.remove(q) for q in L1 + H + [a, b]]
    world('#000000', 0); p = pared(M); G, V, J = tramo(M); difuso(M); L0 = luces(0, 1); L2 = luces(1, -1); out['uvp'] = nombra_uv(p); capa(L0 + L2, L0); out['pared'] = cuece(p, n, 1024); print('pared', flush=True); np.savez(TALLER + 'cine_fuera.npz', **out)
def ajustes(n=16, reb=2):
    s = bpy.context.scene; c = s.cycles; c.samples = n; c.use_adaptive_sampling = False; c.max_bounces = reb; c.diffuse_bounces = 1; c.glossy_bounces = reb; c.transmission_bounces = 4; c.transparent_max_bounces = 6; c.sample_clamp_indirect = 6; c.sample_clamp_direct = 0; c.use_light_tree = False; c.denoising_quality = 'FAST'; c.denoising_prefilter = 'FAST'; c.blur_glossy = .3; s.render.use_persistent_data = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; return s
# ------------------------------------------------------------------ cosas que se mueven
def enlaza(luz, col):
    """esta luz solo alumbra (y solo hace sombra con) lo que hay en la colección"""
    luz.light_linking.receiver_collection = col; luz.light_linking.blocker_collection = col; return luz
def coleccion(n): c = bpy.data.collections.new(n); return c
SIM = ['M0,-1L.95,-.31L.59,.81L-.59,.81L-.95,-.31Z']
def tira_simbolos():
    """los dibujos de los rodillos de la sala, uno debajo de otro"""
    f = lambda i, d, c, k=.62: f'<rect y="{i * 200}" width="200" height="200" fill="#fbf0d6"/><rect x="8" y="{i * 200 + 8}" width="184" height="184" rx="10" fill="none" stroke="#c08a32" stroke-width="4"/><g transform="translate(100,{i * 200 + 100}) scale({62 * k / .62})" stroke="#5a2a08" stroke-width=".05">{d.replace("COL", c)}</g>'
    p = lambda d: f'<path d="{d}" fill="COL"/>'; mon = '<circle r="1" fill="COL"/><circle r=".78" fill="none"/>' + arte.poli(arte.grieta(.1), 'fill="#5a1a08"'); sie = '<path d="M-.7,-.9H.72V-.5C.2,.1 0,.5 -.05,1H-.55C-.5,.4 -.2,-.1 .2,-.5H-.3L-.45,-.25H-.7Z" fill="COL"/>'
    est = p('M0,-1L.27,-.36L.95,-.31L.43,.14L.59,.81L0,.45L-.59,.81L-.43,.14L-.95,-.31L-.27,-.36Z'); im = arte.svg(''.join([f(0, mon, '#e3a63a'), f(1, p(arte.PALO['P']), '#16222e'), f(2, sie, '#b3121f'), f(3, p(arte.PALO['D']), '#a5121f'), f(4, est, '#e8a92c'), f(5, p(arte.PALO['T']), '#0d5a46')]), 200, 1200); return im[..., :3]
def pantallas(nv):
    im = imagen(tira_simbolos(), 'simb', True); r = []
    for k in range(NB - 1):
        e = -1 if k % 2 else 1
        for i, y in enumerate((-2.05, .35, 2.75)):
            for c in range(3):
                m = bpy.data.materials.new('pan'); m.use_nodes = True; N, Lk = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); uv = N.new('ShaderNodeUVMap'); mp = N.new('ShaderNodeMapping'); Lk.new(uv.outputs[0], mp.inputs[0]); mp.inputs['Location'].default_value = (0, random.randrange(6) / 6 - .04, 0); mp.inputs['Scale'].default_value = (1, 1.25 / 6, 1); t = N.new('ShaderNodeTexImage'); t.image = im; Lk.new(mp.outputs[0], t.inputs[0]); em = N.new('ShaderNodeEmission'); Lk.new(t.outputs[0], em.inputs[0]); o = N.new('ShaderNodeObjectInfo'); s = N.new('ShaderNodeSeparateColor'); Lk.new(o.outputs['Color'], s.inputs[0]); q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; Lk.new(s.outputs[0], q.inputs[0]); q.inputs[1].default_value = .85; Lk.new(q.outputs[0], em.inputs[1]); Lk.new(em.outputs[0], next(x for x in N if x.type == 'OUTPUT_MATERIAL').inputs[0]); m.cycles.emission_sampling = 'NONE'
                x0 = -.475 + c * .32; d = bpy.data.meshes.new('pq'); d.from_pydata([(x0, -.02, -.32), (x0 + .305, -.02, -.32), (x0 + .305, -.02, .32), (x0, -.02, .32)], [], [(0, 1, 2, 3)]); u = d.uv_layers.new(name='UVMap'); [setattr(u.data[j], 'uv', v) for j, v in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; d.materials.append(m)
                base = Matrix.Translation((0, 8 * k, 0)) @ Matrix.Diagonal((e, 1, 1, 1)) @ Matrix.Translation((3.75, y, 1.62)) @ Matrix.Rotation(-.72, 4, 'Z') @ Matrix.Translation((0, -.022, 0)); o = bpy.data.objects.new('pan', d); bpy.context.scene.collection.objects.link(o); o.matrix_world = base @ (Matrix.Diagonal((e, 1, 1, 1))); nv.tr[k].append(o); r.append((mp, k, i, c))
    return r
def material_carta(im):
    m = mat('carta', '#ffffff', .32, coat=.25); N, Lk = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; g = N.new('ShaderNodeNewGeometry'); mx = N.new('ShaderNodeMixRGB'); t = []
    for u in ('cara', 'dorso'): uv = N.new('ShaderNodeUVMap'); uv.uv_map = u; x = N.new('ShaderNodeTexImage'); x.image = im; x.interpolation = 'Cubic'; Lk.new(uv.outputs[0], x.inputs[0]); t.append(x.outputs[0])
    Lk.new(g.outputs['Backfacing'], mx.inputs[0]); Lk.new(t[0], mx.inputs[1]); Lk.new(t[1], mx.inputs[2]); Lk.new(mx.outputs[0], b.inputs['Base Color']); b.inputs['Subsurface Weight'].default_value = 0; return m
def hace_cartas(col, n=52, w=.82, h=1.146):
    im = bpy.data.images.load(TALLER + 'baraja.png', check_existing=True); m = material_carta(im); r = []; nx, ny = 9, 13; rad = .054; orden = list(range(n)); random.Random(8).shuffle(orden)
    for c in range(n):
        k = orden[c % 52]; vs = []
        for j in range(ny):
            for i in range(nx):
                x, y = (i / (nx - 1) - .5) * w, (j / (ny - 1) - .5) * h; ex, ey = abs(x) - (w / 2 - rad), abs(y) - (h / 2 - rad)
                if ex > 0 and ey > 0 and math.hypot(ex, ey) > rad: q = rad / math.hypot(ex, ey); x = math.copysign(w / 2 - rad + ex * q, x); y = math.copysign(h / 2 - rad + ey * q, y)
                vs.append((x, y, 0))
        d = bpy.data.meshes.new('carta'); d.from_pydata(vs, [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]); d.materials.append(m); d.shade_smooth()
        for nm, kk, es in (('cara', k, 1), ('dorso', 52 + (c // 26) % 2, -1)):
            u = d.uv_layers.new(name=nm); f, q = divmod(kk, 9)
            for l in d.loops: x, y, _ = vs[l.vertex_index]; a = (es * x / w * .994 + .5); u.data[l.index].uv = ((q + a) / 9, 1 - (f + 1 - (y / h * .994 + .5)) / 6)
        o = bpy.data.objects.new('carta', d); col.objects.link(o); o.shape_key_add(name='b', from_mix=False); s = o.shape_key_add(name='curva', from_mix=False); s.slider_min = -2
        for i, p in enumerate(vs): s.data[i].co = (p[0], p[1], .42 * (p[1] / h) ** 2 * h - .035)
        o.rotation_mode = 'QUATERNION'; r.append(o)
    return r
# ------------------------------------------------------------------ el tiempo, la moneda y la cámara de cada plano
FPS = 30; RM = .41; YC = 16.; IMP = 8.83; YI = YC - .52 - RM
T = dict(golpe=2.83, puerta=4.83, lamp=(4.83, 5.83, 6.83, 7.83), castillo=IMP, picado=11.33, baja=12.83, salto=13.83, ranura=15.7, fin=17.31)
CORTES = [('A1', 0., 1.4), ('A2', 1.4, 2.83), ('B', 2.83, 4.83), ('C', 4.83, 6.83), ('D', 6.83, 7.83), ('E', 7.83, 8.83), ('F', 8.83, 11.33), ('G', 11.33, 12.83), ('H', 12.83, 13.83), ('I', 13.83, 15.03), ('J', 15.03, 15.73), ('K', 15.73, 17.33)]
cl = lambda x, a=0., b=1.: max(a, min(b, x)); lerp = lambda a, b, k: a + (b - a) * k
def ss(a, b, x): x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x)
def ss5(a, b, x): x = cl((x - a) / (b - a)); return x ** 3 * (x * (6 * x - 15) + 10)
V = lambda *a: Vector(a); vl = lambda a, b, k: V(*a).lerp(V(*b), k)
# --- cada movimiento sale de una cuenta con gravedad y con el punto de apoyo: la moneda nunca se hunde ni se mueve nada antes de que lo toque
from scipy.interpolate import CubicSpline, CubicHermiteSpline, PchipInterpolator
GM = .0411; GC = 15.   # medio grueso de la moneda; gravedad de la caída y del salto
QZ = lambda a: Quaternion((0, 0, 1), a); QX = lambda a: Quaternion((1, 0, 0), a); QY = lambda a: Quaternion((0, 1, 0), a)
def apoyo(la): return RM * abs(math.cos(la)) + GM * abs(math.sin(la))   # altura del centro cuando el canto toca el suelo con la moneda inclinada
def ritmo(t): return 1. if t < IMP + .02 else lerp(1, .18, ss(IMP + .02, IMP + .12, t)) + .32 * ss(9.5, 10.7, t) + .50 * ss(10.7, 11.45, t)
_N = 6000; _ta = np.linspace(IMP, IMP + 6, _N + 1); _tau = np.concatenate([[0], np.cumsum([ritmo(x) for x in _ta[:-1]])]) * (6 / _N)
def tau(t): return float(np.interp(t, _ta, _tau)) if t > IMP else t - IMP
YS = 34.4 - 1.99 - math.sqrt(RM ** 2 - (RM - .2) ** 2)   # donde el canto da contra el primer escalón de la máquina: ahí salta
YP = -4.1 - RM   # donde da contra la puerta
_ts = tau(T['salto']); _ye = CubicHermiteSpline([T['puerta'], 6.83, 7.83, IMP], [YP, 3.1, 8.9, YI], [3.3, 5.2, 6.1, 5.5]); _k = [0, .3, .95, 1.6]; _yk = [YI, YI + 1.3, YI + 3.6, YI + 6.6]; _v = (YS - _yk[3]) / (_ts - 1.6); _yc = CubicHermiteSpline(_k + [_ts], _yk + [YS], [5.5, 3.6, 3.9, _v, _v])   # al reventar el castillo pierde velocidad
def ymon(t): return float(_ye(t)) if t <= IMP else float(_yc(min(_ts, tau(t))))
_fx = CubicSpline([-6, -4, -1.5, 3, 7.5, 11.5, 14.4, 16.3, 18.2, 20.8, 24.6, 28.2, 30.4, 31.4, 32.06, 34], [0, 0, .02, .34, .1, -.52, -.52, .06, .5, .42, -.5, .3, .05, 0, 0, 0])   # el camino por la alfombra, en eses
_yy = np.linspace(-6, 34, 8001); _arco = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_yy), np.diff(_fx(_yy))))])
def inclina(y):
    """se tumba hacia dentro de la curva, como una bici; en el castillo, un poco más"""
    d, c = float(_fx(y, 1)), float(_fx(y, 2)); return -1.9 * c / (1 + d * d) ** 1.5 + .34 * math.exp(-((y - 15.7) / 1.1) ** 2)
# la caída: tiempo propio s (0 = primer golpe). Bota tres veces, gira de pie como una peonza y, al perder giro, echa a rodar
ALT = 5.2 - RM; TC = math.sqrt(2 * ALT / GC); _r0 = 2 * TC / (T['golpe'] - 1.4) - 1
_ss = np.linspace(-TC - .05, 2.05, 8401); _bot = []; _q = 0.; _vb = GC * TC * .42
for _ in range(4): _bot.append((_q, _vb)); _q += 2 * _vb / GC; _vb *= .36
_quieta = _q
def hueco(s):
    """a qué altura del suelo está el canto"""
    if s < 0: return ALT - .5 * GC * (s + TC) ** 2 if s > -TC else ALT
    for a, v in _bot:
        if s < a + 2 * v / GC: return max(0., v * (s - a) - .5 * GC * (s - a) ** 2)
    return 0.
def _om(s): return 11.5 if s < 0 else 10.5 if s < _bot[1][0] else 9.6 if s < _quieta else 9.4 * max(0, 1 - (s - _quieta) / (1.86 - _quieta)) ** 1.5
_vy = np.interp(_ss, [-TC - .1, 0, .001, .9, 1.35, 2.05], [1.75, 1.75, 1.6, 1.7, 2.6, 3.35]); _h = _ss[1] - _ss[0]; _sy = np.cumsum(_vy) * _h; _sy += YP - np.interp(2., _ss, _sy); _yaw = np.cumsum([_om(x) for x in _ss]) * _h; _yaw += -pi / 2 - _yaw[-1]
def _lam(s): return .13 if s < 0 else .17 * math.exp(-1.5 * s) * math.cos(14.5 * s + .7) * (1 - ss(1.5, 1.95, s))
_mira = np.stack([np.cos(_yaw), np.sin(_yaw)], -1); _rue = np.cumsum(np.where(_ss < _quieta, 0, _vy * -_mira[:, 1])) * _h * ss(0, 1, 1.) / RM; _rue -= _rue[-1]
def de_s(t):
    """tiempo propio de la caída: arranca a cámara lenta y llega al suelo a velocidad de verdad"""
    if t >= T['golpe']: return t - T['golpe']
    u = (t - 1.4) / (T['golpe'] - 1.4); D = T['golpe'] - 1.4; return -TC + D * (_r0 * u + (1 - _r0) * (u ** 3 - u ** 4 / 2)) if u > 0 else -TC + _r0 * (t - 1.4)
# el salto a la ranura: golpe contra el escalón, vuelo libre y adentro
SV = (3.0, 6.36); YR = 34.25; SILL = 1.55; _js = PchipInterpolator([T['salto'] - .01, T['salto'], 13.93, 14.35, 15.03, 15.4, 15.73, 15.9], [0, 0, .07, .23, .47, .625, .87, 1.02]); GS = 12.
def salto(t):
    """(y, z, tiempo de vuelo)"""
    s = float(_js(t)); y = YS + SV[0] * s; z = apoyo(0) + SV[1] * s - .5 * GS * s * s; d = y + RM - YR
    if d > 0: c = math.sqrt(max(0, RM ** 2 - max(0, RM - d) ** 2)); z = min(max(z, SILL + c + .004), SILL + .86 - c - .004) if s < .56 or 1 else z
    return y, z, s
def rodando(y): la = inclina(y); d = float(_fx(y, 1)); g = -pi / 2 - math.atan(d); k = RM * -math.sin(la); return V(float(_fx(y)) - math.sin(g) * k, y + math.cos(g) * k, apoyo(la)), QZ(g) @ QX(la) @ QY(-(float(np.interp(y, _yy, _arco)) - float(np.interp(YP, _yy, _arco))) / RM)
def moneda_en(t, n=None):
    """(posición, giro). La moneda tiene el eje en y y la cara hacia -y"""
    if n == 'A1' or t < 1.4 and n != 'A2': return V(0, -9.3, 5.2), QZ(-.42 + .5 * t) @ QX(.16 - .2 * t)
    if t < T['puerta']:
        s = de_s(max(1.34, t)); la = _lam(s); g = float(np.interp(s, _ss, _yaw)); y = float(np.interp(s, _ss, _sy)); k = ss(_bot[1][0], _quieta, s) * RM * -math.sin(la); return V(-math.sin(g) * k, y + math.cos(g) * k, hueco(s) + apoyo(la)), QZ(g) @ QX(la) @ QY(float(np.interp(s, _ss, _rue)))
    if t < T['salto']:
        return rodando(ymon(t))
    y, z, s = salto(t); u = cl(s / .56); r0 = -(float(np.interp(YS, _yy, _arco)) - float(np.interp(YP, _yy, _arco))) / RM; return V(0, y, z), QZ(-pi / 2 + 2 * pi * u) @ QX(.42 * math.sin(pi * u) ** 1.5) @ QY(r0 - 7.5 * s)
def temblor(t, k=1.):
    r = V(math.sin(t * 5.1) + .6 * math.sin(t * 11.3 + 1), math.sin(t * 4.3 + 2) + .5 * math.sin(t * 9.1), math.sin(t * 5.9 + 4) + .6 * math.sin(t * 12.7 + 3)) * .006 * k
    for h, f in ((T['golpe'], .035), (T['puerta'], .05), (IMP, .06), (T['ranura'], .02)):
        if t >= h: r += V(math.sin((t - h) * 71), 0, math.cos((t - h) * 83)) * f * math.exp(-(t - h) * 8)
    return r
def orbita(c, r, a, z): return V(c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)
def camara_en(t, n=None):
    """(posición, a dónde mira, giro, ángulo vertical, distancia de enfoque o None, abertura)"""
    c, _ = moneda_en(t, n if n in ('A1', 'A2') else None); n = n or next((k for k, a, b in CORTES if a <= t < b), 'K')
    if n == 'A1': u = ss(-.25, 1.4, t); p = V(-.34, -.78, .42).lerp(V(.3, -1.35, -.12), u); l = V(-.2, 0, .27).lerp(V(.02, 0, .0), ss(.0, 1.3, t)); return c + p, c + l, lerp(.34, -.06, u), 38, None, .9 
    if n == 'A2': u = max(0, (t - 1.4) / 1.43); a = lerp(-pi / 2 - .5, -pi / 2 + .3, ss(0, 1, u)); z = lerp(5.75, .34, ss(-.05, .93, u)); q = c.z - lerp(.2, .95, ss(.3, .7, u)); q = .5 * (q + .55 + math.sqrt((q - .55) ** 2 + .35)); return orbita(c, lerp(2.3, 2.6, u), a, z), V(c.x, c.y, q), lerp(-.3, .1, ss(0, 1, u)), 52, None, 2.   # en el suelo, la cámara espera a que la moneda entre en cuadro y golpee
    if n == 'B': u = t - T['golpe']; a = -pi / 2 + .3 - (2 * pi + .3) * (.55 * ss(.05, 1.95, u) + .45 * ss(.0, 2., u) ** .9); r = lerp(2.6, 2.1, ss(0, .7, u)) + .5 * ss(1.2, 2, u); return orbita((c.x * .5, c.y, 0), r, a, lerp(.34, .62, ss(.2, 1, u)) - .2 * ss(1.2, 2., u)), V(c.x * .5, c.y + .9 * ss(1.1, 2., u), lerp(.6, .62, u) + .75 * ss(1.1, 2., u)), .12 * math.sin(pi * cl(u / 1.8)), 56, None, 2.6
    if n == 'C':
        u = t - T['puerta']; fi = pi * (.35 * ss(.35, 2.0, u) + .65 * ss(.55, 1.8, u)); k = math.sin(fi); z = lerp(.42, .62, ss(0, .5, u)) + 1.75 * k ** 1.4 - .1 * ss(1.4, 2, u); p = V(c.x * .5 - 1.0 * k, c.y - (2.6 - .3 * ss(0, .5, u) + .9 * ss(1.1, 2., u)) * math.cos(fi), z)
        ade = ss(.35, 1.0, u); l = V(c.x * lerp(.4, 1, ade), c.y + lerp(1.0, .1, ade), lerp(1.37, 1.95, ss(0, .4, u)) * (1 - ade) + .45 * ade + 1.05 * ss(1.35, 2., u)); return p, l, -.22 * math.sin(pi * ss(.3, 1.9, u)), 56 + 16 * math.sin(pi * cl(u / 1.5)), None, 3.2
    if n == 'D': u = t - 6.83; p = V(4.75, 5.3, 2.15).lerp(V(4.2, 6.6, 2.75), ss(0, 1, u)); m = V(3.5, 6.85, 1.45); k = ss(.02, .55, u); l = m.lerp(c + V(.4, .25, .1), k); return p, l, lerp(.2, -.1, u), lerp(46, 40, u), lerp((m - p).length, (c - p).length, ss(.12, .55, u)), 1.1
    if n == 'E': u = (t - 7.83); p = V(.55, YC + 4.9, .5).lerp(V(-.36, YC + 4.2, .56), ss(0, 1, u)); d = lerp((c - p).length, 4.4, ss(.55, 1., u)); return p, V(-.25 * ss(.2, 1, u), YC, lerp(2.35, 1.5, ss(0, 1, u))), lerp(-.05, .04, u), 62, d, 1.8   # acaba mirando por el túnel de cartas por el que llega la moneda
    if n == 'F':   # delante de la moneda: se la ve venir, romper las cartas y salir hacia la cámara, que sube, gira y la deja pasar
        u = (t - IMP) / 2.5; a = pi / 2 + .085 - .9 * ss(.02, 1.05, u); r = 4.2 - .6 * ss(0, .9, u); z = .56 + 1.94 * ss(.15, .85, u); k = ss(.3, .85, u); p = orbita((0, YC, 0), r, a, z); q = V(-.25 * (1 - ss(0, .5, u)), YC, 1.5 - .1 * ss(.1, .5, u)).lerp(V(c.x, c.y - .5 + .3 * ss(.8, 1, u), .95), k); return p, q, .04 - .34 * math.sin(pi * cl(u)) * ss(.0, .3, u), 62 + 5 * math.sin(pi * u) - 5 * k, lerp(max(1.2, (V(0, YC + .4, 1.2) - p).length - .3), (c - p).length - .2, ss(.3, .6, u)), 2.4
    if n == 'G': u = (t - 11.33) / 1.5; g = lerp(.0, 1.9, ss(0, 1, u)); h = lerp(7.3, 2.1, ss(.1, 1, u)); w = ss(.35, 1, u); p = V(c.x * .6, c.y - lerp(.3, 2.7, w), h); return p, V(c.x, c.y + lerp(.9, .6, w), lerp(0, .6, w)), lerp(-1.25, .0, ss(0, .95, u)), lerp(60, 66, u), None, 5
    if n == 'H': u = t - 12.83; p = V(c.x * .7 - .5 * math.cos(u * 2.2), c.y - lerp(2.7, 2.0, ss(0, 1, u)), lerp(2.1, .3, ss(-.45, .6, u))); return p, V(c.x * .6, c.y + 2.4, lerp(.75, 1.9, ss(0, 1, u))), lerp(0, .13, ss(.1, .9, u)), lerp(66, 80, ss(0, .9, u)), None, 5
    if n == 'I': u = (t - 13.83) / 1.2; a = lerp(-pi / 2 - .35, -pi / 2 - 2.0, ss(0, 1, u)); return orbita((0, c.y, 0), lerp(1.95, 1.55, ss(0, .7, u)), a, lerp(.35, 2.95, ss(.05, 1.0, u))), c + V(0, 0, lerp(.5, .0, ss(0, .5, u))), lerp(.1, -.3, ss(0, 1, u)), lerp(72, 52, ss(0, .7, u)), None, 1.4
    if n == 'J': u = (t - 15.03) / .7; p = V(-1.75, 32.35, 2.9).lerp(V(-.95, 33.05, 2.12), ss(0, .95, u)); return p, V(0, 33.75, 2.45).lerp(V(0, 34.2, 1.98), ss(0, .8, u)), lerp(-.22, .02, ss(0, 1, u)), lerp(50, 40, u), (V(0, 34.2, 1.98) - p).length, 1.6
    return dentro_cam(t)
def dentro_cam(t): return V(0, -4, 0), V(0, 0, 0), 0, 50, None, 4
# ------------------------------------------------------------------ el mundo
def clave(o, dp, f): o.keyframe_insert(dp, frame=f)
def recta(*obs):
    """las claves van imagen a imagen: entre ellas, en línea recta"""
    for o in obs:
        for ad in {id(q): q for q in (o.animation_data, getattr(o.data, 'animation_data', None), getattr(getattr(o.data, 'shape_keys', None), 'animation_data', None)) if q}.values():
            if ad.action:
                for l in ad.action.layers:
                    for st in l.strips:
                        for cb in st.channelbags:
                            for fc in cb.fcurves: fc.keyframe_points.foreach_set('interpolation', np.full(len(fc.keyframe_points), 1, np.int8)); fc.update()
def limpia(*obs):
    for o in obs:
        for q in (o, o.data, getattr(o.data, 'shape_keys', None)):
            if q is not None and getattr(q, 'animation_data', None): q.animation_data_clear()
def luz_en(t):
    r = [.45]
    for q in T['lamp']: a = t - q; r.append(.09 if a < 0 else 1.6 if a < .05 else .3 if a < .1 else 1.25 if a < .15 else 1 + .45 * math.exp(-(a - .15) * 3))
    return r + [.13, 0]
class Mundo:
    def __init__(s, partes, fina=False):
        s.sc = reset(8); world('#050912', .35); s.M = M = mats(); M['cristal'] = mat('cristal'); M['neon'] = mat('neon', '#ff7a3a', .2); M['letra'] = mat('letra', '#fff3da', .3); s.dyn = coleccion('dyn'); s.sc.collection.children.link(s.dyn); s.maq = coleccion('maq'); s.sc.collection.children.link(s.maq); s.p = partes; s.lam = []; s.nv = None; s.cartas = []; s.hojas = []
        mv = lambda o, c: ([k.objects.unlink(o) for k in list(o.users_collection)], c.objects.link(o))[0] and o or o
        s.mon = monedero.moneda_fina(*((1440, 400) if fina else (960, 270))); s.mon.scale = (RM,) * 3; s.mon.rotation_mode = 'QUATERNION'; mv(s.mon, s.dyn)
        if 'sala' in partes:
            s.nv = nv = Nave(M); s.pan = pantallas(nv); z = np.load(TALLER + 'cine_fuera.npz'); import pyoidn; dn = lambda a: pyoidn.denoise(np.ascontiguousarray(a, np.float32), hdr=True, filter_type='RTLightmap')
            pa = pared(M); pa.data.uv_layers.new(name='LM'); pa.data.uv_layers['LM'].data.foreach_set('uv', z['uvp']); lm = imagen(np.stack([dn(z['pared']) @ LUM, 0 * z['pared'][..., 0], 0 * z['pared'][..., 0]], -1), 'lm_p'); [pa.data.materials.__setitem__(i, cocida(m, lm)) for i, m in enumerate(pa.data.materials)]; s.pared = pa
            for k in range(NB - 1):
                e = -1 if k % 2 else 1
                for loc, w, r in (((0, 8 * k, 8.2), 900, .7), ((0, 8 * k, 9.4), 350, .4), ((4.3, 8 * k, 3.6), 110, .5), ((-4.3, 8 * k, 3.6), 110, .5)): l = enlaza(point(loc, w * 1.5, '#ffe4bd', r), s.dyn); s.lam.append((l, k + 1, w * 1.5))
            [enlaza(area(q, (0, YC, 1.1), .9, w, c_), s.dyn) for q, w, c_ in (((.9, YC + 5.4, .9), 62, '#ffd9a6'), ((4.6, YC + 1.4, 2.6), 32, '#ffe0b8'))]
            s.bol = [bolas('bola', [(0, 0, 0)], .042, mat('marfil', '#fff6e2', .12, coat=.6), 20, 12) for _ in range(4)]; [mv(b, s.dyn) for b in s.bol]
        if 'calle' in partes:
            z = np.load(TALLER + 'cine_fuera.npz'); import pyoidn; a, b = fachada(M); a.data.uv_layers.new(name='LM'); a.data.uv_layers['LM'].data.foreach_set('uv', z['uv']); q = pyoidn.denoise(np.ascontiguousarray(z['fuera'], np.float32), hdr=True, filter_type='RTLightmap') @ LUM; lm = imagen(np.stack([q, 0 * q, 0 * q], -1), 'lm_f'); [a.data.materials.__setitem__(i, cocida(m, lm, .7 if m.name.startswith('losa') else 0)) for i, m in enumerate(a.data.materials)]; a.color = (1, 0, 0, 1); b.color = (1, 0, 0, 1); lu = dict(bombilla=brilla('bf', '#ffcf86', 10), luz=brilla('lf', '#ffb45e', 2.4)); [b.data.materials.__setitem__(i, lu[m.name.split('.')[0]]) for i, m in enumerate(b.data.materials)]; s.calle = [a, b]
            s.hojas = [at(hoja(M, -1), (-1.7, -4, 0)), at(hoja(M, 1), (1.7, -4, 0))]; [mv(h, s.dyn) for h in s.hojas]
            for l in luces_fachada() + [area((-3.5, -13, 7.5), (0, -4, 3.3), 3.2, 420, '#ffd9a0'), area((4, -12.5, 1.6), (0, -4, 3.3), 2.4, 110, '#6f97c8')]: enlaza(l, s.dyn)
            ci = mat('ciudad', '#ffffff', .9); nd = ci.node_tree.nodes; tx = nd.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(IMG + 'gota_ciudad.jpg'); b_ = nd['Principled BSDF']; b_.inputs['Base Color'].default_value = (0, 0, 0, 1); ci.node_tree.links.new(tx.outputs[0], b_.inputs['Emission Color']); b_.inputs['Emission Strength'].default_value = 1.6; ci.cycles.emission_sampling = 'NONE'; 
            for q in ([(34, -36, -3), (-34, -36, -3)], [(-30, -40, -3), (-19, 4, -3)], [(19, 4, -3), (30, -40, -3)]):
                cm = mesh('ciudad', [q[0], q[1], (q[1][0], q[1][1], 21), (q[0][0], q[0][1], 21)], [(0, 1, 2, 3)], ci, False); u = cm.data.uv_layers.new(name='UVMap'); [setattr(u.data[j], 'uv', v) for j, v in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
            rg = random.Random(5); g = [[], [], []]
            for i in range(150): x = rg.uniform(-16, 16); g[rg.choice((0, 0, 0, 1, 2))].append((x, -rg.uniform(24, 44), rg.uniform(.3, 9) if abs(x) > 4 else rg.uniform(.4, 3)))
            for q, c, e in zip(g, ('#ffb45e', '#ff5a3a', '#6fb4ff'), (26, 16, 12)): m = mat('ciu', c, .5, emit=e); m.cycles.emission_sampling = 'NONE'; bolas('ciu', q, .1, m, 8, 5)
            s.brasa = mesh('brasa', [(-1.7, -3.86, 0), (1.7, -3.86, 0), (1.7, -3.86, 6.2), (-1.7, -3.86, 6.2)], [(0, 1, 2, 3)], mat('brasa', '#ffb04a', .5, emit=7), False)
        if 'castillo' in partes: s.cartas = hace_cartas(s.dyn); z = np.load(naipes.FIL); s.cC, s.cR, s.cB = z['C'], z['R'], z['B']; s.cb = [random.Random(i).choice((-1, 1)) for i in range(52)]
        if 'maquina' in partes:
            import fortuna as FO
            antes = set(bpy.data.objects); MF = FO.mats_f(); FO.monta_f(MF, True, .0); c = K.cartel(MF, 'Bank', 3.35, 1.62, 1.74); c.location = (0, -.42, 12.55); d = K.cartel(MF, 'Rupt', 3.35, 1.62, 1.74, True); d.location = (.06, -.42, 12.55); b = K.palanca(MF); b.location = (MX + .18, .62, 5.6)
            for o in set(bpy.data.objects) - antes: o.location.y += YM; mv(o, s.maq)
            s.boq = [bolas('boq', [(.27 * q, YM - .125, 1.66 + .16 * i) for q in (-1, 1)], .04, brilla(f'boq{i}', '#ffcf86', 14), 12, 8) for i in range(5)]; [enlaza(point((x, 31.2, z), w, c, .5), s.dyn) for x, z, w, c in ((-2.6, 4.6, 190, '#ffe4bd'), (2.4, 2.6, 120, '#ffb070'))]; enlaza(point((-.5, 34.1, 4.6), 130, '#ffe9c8', .35), s.dyn); s.lboq = point((0, YM - .55, 2.05), 0, '#ffcf90', .12)
            for l in FO.luz_ambiente(.2): l.location.y += YM; mv(l, s.sc.collection); enlaza(l, s.maq)
            MF['bombilla'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0
        s.cam = camera((0, 0, 0), (0, 1, 0), 50); s.cam.rotation_mode = 'QUATERNION'; s.cam.data.dof.use_dof = True; ajustes(8)
    def clava(s, n, t0, t1):
        """pone las claves de todo para un plano"""
        c = s.cam; limpia(c, s.mon, *s.cartas, *s.hojas, *[l for l, _, _ in s.lam], *([o for tr in s.nv.tr for o in tr] + s.bol if s.nv else [])); f0, f1 = round(t0 * FPS) - 1, round(t1 * FPS) + 1; qa = qb = None; qc = [None] * 52
        for f in range(f0, f1 + 1):
            t = f / FPS; tm = max(t0 - .06, min(t1 + .06, t)); p, l, r, fov, foc, fst = camara_en(tm, n); p = p + temblor(t); q = (l - p).to_track_quat('-Z', 'Y') @ QZ(r)
            if qa and qa.dot(q) < 0: q.negate()
            qa = q.copy(); c.location = p; c.rotation_quaternion = q; c.data.angle = math.radians(fov); m, g = moneda_en(t, n if n in ('A1', 'A2') else None); c.data.dof.focus_distance = foc or max(.2, (m - p).length - RM * .4); c.data.dof.aperture_fstop = fst; [clave(c, k, f) for k in ('location', 'rotation_quaternion')]; clave(c.data, 'lens', f); clave(c.data.dof, 'focus_distance', f)
            if qb and qb.dot(g) < 0: g.negate()
            qb = g.copy(); s.mon.location = m; s.mon.rotation_quaternion = g; clave(s.mon, 'location', f); clave(s.mon, 'rotation_quaternion', f); L_ = luz_en(t)
            for l_, k, w in s.lam: l_.data.energy = w * L_[k]; clave(l_.data, 'energy', f)
            if s.nv:
                s.nv.pon_luz(L_, f); s.pared.color = (L_[1] * GAN, 0, 0, 1); clave(s.pared, 'color', f)
                for k, (pl, b) in enumerate(zip(s.nv.platos, s.bol)): a = 2.4 * t * (1 if k % 2 else -1); pl.rotation_euler.z = a; clave(pl, 'rotation_euler', f); w = -3.6 * t - k; b.location = pl.location + V(.7 * math.cos(w), .7 * math.sin(w), .085); clave(b, 'location', f)
            for i, h in enumerate(s.hojas): a = max(0, t - T['puerta']); ang = 1.72 * (1 - math.exp(-a * 5.2)) + .1 * math.sin(a * 11) * math.exp(-a * 3.2); h.rotation_euler.z = ang * (1 if i == 0 else -1); clave(h, 'rotation_euler', f)
            if hasattr(s, 'boq'):
                for i, o in enumerate(s.boq): o.color = (ss(14.85 + .09 * i, 14.9 + .09 * i, t), 0, 0, 1); clave(o, 'color', f)
                s.lboq.data.energy = 14 * ss(14.85, 15.3, t); clave(s.lboq.data, 'energy', f)
            if s.cartas:
                w = max(0, tau(t)) if t > IMP else 0; x = min(len(s.cC) - 1.001, w / naipes.DT); a = int(x); k = x - a; C = s.cC[a] * (1 - k) + s.cC[a + 1] * k; B = s.cB[a] * (1 - k) + s.cB[a + 1] * k
                for i, o in enumerate(s.cartas):
                    q = Matrix(s.cR[a, i].tolist()).to_quaternion().slerp(Matrix(s.cR[a + 1, i].tolist()).to_quaternion(), k)
                    if qc[i] and qc[i].dot(q) < 0: q.negate()
                    qc[i] = q; o.location = (float(C[i, 0]), float(C[i, 1]) + YC, float(C[i, 2])); o.rotation_quaternion = q; o.data.shape_keys.key_blocks['curva'].value = float(B[i]) * 1.5 + .06 * s.cb[i]; clave(o, 'location', f); clave(o, 'rotation_quaternion', f); clave(o.data.shape_keys.key_blocks['curva'], 'value', f)
        recta(c, s.mon, *s.cartas, *s.hojas, *[l for l, _, _ in s.lam], *([o for tr in s.nv.tr for o in tr] + s.bol + [s.pared] if s.nv else []))
        if s.nv:
            for mp, k, i, col in s.pan: v = t0 * .9 + k * .37 + i * .21; mp.inputs['Location'].default_value[1] = (random.Random(k * 40 + i * 5 + col).randrange(6)) / 6 - .02
    def plano(s, n, ancho=576, spp=8, cada=1, carpeta='final', desde=0, hasta=99):
        t0, t1 = next((a, b) for k, a, b in CORTES if k == n); s.clava(n, t0, t1); r = prepara(s.sc, ancho, spp, carpeta)
        ys = [moneda_en(x)[0].y for x in (t0, (t0 + t1) / 2, t1)]
        for l, k, w in s.lam: l.hide_render = min(abs(l.location.y - y) for y in ys) > (9 if n != 'E' else 14)
        if hasattr(s, 'calle'):
            for o in s.calle: o.hide_render = n not in ('A1', 'A2', 'B', 'C')
        for f in range(round(t0 * FPS), round(t1 * FPS), cada):
            p = OBRA + f'{carpeta}/{f:04d}.exr'
            if os.path.exists(p) or not desde <= f / FPS <= hasta: continue
            if SOLO and f not in SOLO: continue
            if hasattr(s, 'brasa'): s.brasa.hide_render = f / FPS > T['puerta'] + .02
            t = time.time(); s.sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True); print(n, f, round(time.time() - t, 1), flush=True)
SOLO = [int(x) for x in os.environ.get('SOLO', '').split(',') if x]
GRUPO = dict(A1=('calle',), A2=('calle',), B=('calle',), C=('calle', 'sala'), D=('sala',), E=('sala', 'castillo', 'calle'), F=('sala', 'castillo', 'maquina'), G=('sala', 'castillo', 'maquina'), H=('sala', 'maquina'), I=('sala', 'maquina'), J=('sala', 'maquina'))
def prepara(s, ancho, spp, carpeta):
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = ancho, round(ancho / .48 / 2) * 2, 100; s.cycles.samples = spp; r.use_motion_blur = True; r.motion_blur_shutter = .5; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'DWAA'; r.film_transparent = False; os.makedirs(OBRA + carpeta, exist_ok=True); return r
def rueda_dentro(w, n, cada, carpeta, desde=0, hasta=99):
    import mecanismo as Me; m = Me.Mecanismo(); ajustes(n, 3); r = prepara(m.sc, w, n, carpeta); f0, f1 = round(15.73 * FPS), round(17.33 * FPS); m.clava(f0 - 1, f1 + 1)
    for f in range(f0, f1, cada):
        p = OBRA + f'{carpeta}/{f:04d}.exr'
        if os.path.exists(p) or not desde <= f / FPS <= hasta: continue
        t = time.time(); m.sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True); print('K', f, round(time.time() - t, 1), flush=True)
if __name__ == '__main__' and sys.argv[1] == 'rueda':   # rueda PLANOS ancho muestras cada carpeta
    if sys.argv[2] == 'K': rueda_dentro(*map(int, sys.argv[3:6]), sys.argv[6], *[float(x) for x in sys.argv[7:9]]); sys.exit()
    pl = sys.argv[2].split(','); w, n, c = map(int, sys.argv[3:6]); d = sys.argv[6]; ex = [float(x) for x in sys.argv[7:9]]; partes = set().union(*[GRUPO[p] for p in pl]); t = time.time(); m = Mundo(partes, 'A1' in pl or 'I' in pl); print('mundo', round(time.time() - t), flush=True)
    for p in pl: m.plano(p, w, n, c, d, *ex)
def castillo(verb=True, **k):
    """la física del castillo con el camino de la moneda de esta película"""
    def pose(t): p, q = rodando(float(_yc(max(0, min(t, _ts))))); return np.array(p) - (0, YC, 0), np.array(q.to_matrix())
    return (*naipes.simula(pose, RM, GM, verb=verb, **k), pose)
if __name__ == '__main__' and sys.argv[1] == 'castillo': castillo()
if __name__ == '__main__' and sys.argv[1] == 'fuera': reset(48); coce_fuera()
if __name__ == '__main__' and sys.argv[1] == 'tiempo':
    s = reset(16); world('#000000', 0); M = mats(); M['cristal'] = mat('cristal'); t = time.time(); nv = Nave(M); print('nave', round(time.time() - t, 1)); ajustes(16); nv.pon_luz([.4, 1, 1, 1, 1, 1, 0])
    for i, (p, q, n) in enumerate([((.2, -2.5, 1.5), (0, 20, 3.6), 16), ((.2, -2.4, 1.5), (0, 20, 3.6), 16), ((-1.6, 3.5, .5), (2, 12, 1.2), 16)]): camera(p, q, 66); t = time.time(); a = grab(576, 1200, n); print(i, round(time.time() - t, 1), flush=True); save(a, f'/home/claude/c/t{i}.jpg', 1.35)
