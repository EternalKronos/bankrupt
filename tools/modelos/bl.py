"""Utilidades de modelado con Blender (pip install bpy). Cada juego tiene su propio archivo que importa este.
Ejes de Blender: X derecha, Z arriba, -Y hacia la camara. En el juego: X derecha, Y arriba, Z hacia la camara. P(x,y,z) pasa del juego a Blender."""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Euler
pi = math.pi; TALLER = os.path.join(os.path.expanduser('~'), 'm', ''); os.makedirs(TALLER, exist_ok=True)   # renders de prueba, fuera del repositorio
def P(x, y, z): return Vector((x, -z, y))
def reset(samples=64, engine='CYCLES'):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = engine
    s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 12; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; return s
def lin(h):
    if not isinstance(h, str): return tuple(h) + ((1,) if len(h) == 3 else ())
    h = h.lstrip('#'); f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)
def mat(name, col='#888888', rough=.5, metal=0, emit=0, trans=0, coat=0, sheen=0, ior=1.45, bump=None, spec=.5):
    """bump: ('noise'|'wave'|'voronoi', escala, fuerza)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n.get('Principled BSDF')
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['IOR'].default_value = ior
    b.inputs['Transmission Weight'].default_value = trans; b.inputs['Coat Weight'].default_value = coat; b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Specular IOR Level'].default_value = spec
    if emit: b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
    if bump:
        t = n.new({'noise': 'ShaderNodeTexNoise', 'wave': 'ShaderNodeTexWave', 'voronoi': 'ShaderNodeTexVoronoi'}[bump[0]]); t.inputs['Scale'].default_value = bump[1]; c = n.new('ShaderNodeTexCoord'); l.new(c.outputs['Object'], t.inputs['Vector']); k = n.new('ShaderNodeBump'); k.inputs['Strength'].default_value = bump[2]; k.inputs['Distance'].default_value = .05; l.new(t.outputs['Fac' if 'Fac' in t.outputs else 'Distance'], k.inputs['Height']); l.new(k.outputs['Normal'], b.inputs['Normal'])
    return m
def ramp_mat(name, kind, scale, stops, rough=.4, metal=0, coat=0, distort=2, detail=6, stretch=(1, 1, 1), bump=0, coord='Object'):
    """material con color procedural: vetas de madera, marmol, ladrillo sucio..."""
    m = mat(name, '#808080', rough, metal, coat=coat); n = m.node_tree.nodes; l = m.node_tree.links; b = n.get('Principled BSDF'); c = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; l.new(c.outputs[coord], mp.inputs['Vector'])
    t = n.new({'noise': 'ShaderNodeTexNoise', 'wave': 'ShaderNodeTexWave', 'voronoi': 'ShaderNodeTexVoronoi'}[kind]); t.inputs['Scale'].default_value = scale; l.new(mp.outputs['Vector'], t.inputs['Vector'])
    for k, v in (('Distortion', distort), ('Detail', detail)):
        if k in t.inputs: t.inputs[k].default_value = v
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (p, col) in zip(e, stops): q.position = p; q.color = lin(col)
    l.new(t.outputs['Fac' if 'Fac' in t.outputs else 'Distance'], r.inputs['Fac']); l.new(r.outputs['Color'], b.inputs['Base Color'])
    if bump: k = n.new('ShaderNodeBump'); k.inputs['Strength'].default_value = bump; k.inputs['Distance'].default_value = .04; l.new(t.outputs['Fac' if 'Fac' in t.outputs else 'Distance'], k.inputs['Height']); l.new(k.outputs['Normal'], b.inputs['Normal'])
    return m
def link(o, m=None, smooth=True, angle=.6):
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    if m is not None: o.data.materials.clear(); o.data.materials.append(m)
    if smooth and o.type == 'MESH':
        o.data.shade_smooth()
        if angle: o.data.set_sharp_from_angle(angle=angle)
    return o
def mesh(name, v, f, m=None, smooth=True, angle=.6):
    d = bpy.data.meshes.new(name); d.from_pydata([tuple(p) for p in v], [], f); d.update(); return link(bpy.data.objects.new(name, d), m, smooth, angle)
def at(o, loc=(0, 0, 0), rot=(0, 0, 0), sc=1): o.location = loc; o.rotation_euler = rot; o.scale = (sc,) * 3 if isinstance(sc, (int, float)) else sc; return o
def lathe(name, prof, m=None, n=64, a=2 * pi, angle=.7, flute=None):
    """prof: [(radio, altura)]. flute=(cuantas, hondo) hace gallones"""
    v, f, full = [], [], abs(a - 2 * pi) < 1e-6; k = n if full else n + 1
    for i in range(k):
        t = a * i / n
        for r, z in prof:
            q = r * (1 - (flute[1] * (.5 + .5 * math.cos(flute[0] * t)) if flute else 0)); v.append((q * math.cos(t), q * math.sin(t), z))
    p = len(prof)
    for i in range(n):
        j = (i + 1) % k
        for q in range(p - 1): f.append((i * p + q, j * p + q, j * p + q + 1, i * p + q + 1))
    o = mesh(name, v, f, m, True, None); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); o.data.shade_smooth()
    if angle: o.data.set_sharp_from_angle(angle=angle)
    return o
def smooth_prof(pts, n=8):
    """curva suave (Catmull-Rom) por los puntos del perfil"""
    p = [np.array(q, float) for q in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n; o.append(tuple(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3)))
    o.append(tuple(p[-2])); return [(max(0, x), y) for x, y in o]
def box(name, sx, sy, sz, m=None, bev=.03, seg=3, loc=(0, 0, 0), rot=(0, 0, 0)):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(sx, sy, sz), verts=b.verts)
    if bev: bmesh.ops.bevel(b, geom=b.edges[:], offset=min(bev, min(sx, sy, sz) * .49), segments=seg, affect='EDGES', profile=.5)
    d = bpy.data.meshes.new(name); b.to_mesh(d); b.free(); return at(link(bpy.data.objects.new(name, d), m, True, .5), loc, rot)
def tube(name, pts, r, m=None, res=8, cyc=False, kind='POLY', rs=None, cap=True):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res // 2; c.use_fill_caps = cap; s = c.splines.new('POLY' if kind == 'POLY' else 'NURBS'); s.points.add(len(pts) - 1)
    for i, (q, w) in enumerate(zip(s.points, pts)): q.co = (*w, 1); q.radius = rs[i] if rs else 1
    if kind != 'POLY': s.order_u = 4; s.use_endpoint_u = True; s.resolution_u = 6
    s.use_cyclic_u = cyc; return conv(link(bpy.data.objects.new(name, c), None, False), m)
def conv(o, m=None, angle=.7):
    dg = bpy.context.evaluated_depsgraph_get(); d = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new(o.name, d); q.matrix_world = o.matrix_world.copy(); bpy.data.objects.remove(o); return link(q, m, True, angle)
def shape(name, loops, depth, m=None, bev=.02, seg=3):
    """contornos 2D (x,y) rellenos y extruidos; el primero por fuera y los demas pueden ser agujeros"""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(0, depth / 2 - bev); c.bevel_depth = bev; c.bevel_resolution = seg
    for lp in loops:
        s = c.splines.new('POLY'); s.points.add(len(lp) - 1); s.use_cyclic_u = True
        for q, w in zip(s.points, lp): q.co = (*w, 0, 1)
    return conv(link(bpy.data.objects.new(name, c), None, False), m)
def text(name, t, size, depth, m=None, bev=.01, font=None, seg=2, align='CENTER', res=4):
    c = bpy.data.curves.new(name, 'FONT'); c.body = t; c.size = size; c.extrude = depth / 2; c.bevel_depth = bev; c.bevel_resolution = seg; c.resolution_u = res; c.align_x = align; c.align_y = 'CENTER'
    if font: c.font = bpy.data.fonts.load(font, check_existing=True)
    return conv(link(bpy.data.objects.new(name, c), None, False), m)
def mod(o, kind, **k):
    q = o.modifiers.new(kind, kind)
    for a, b in k.items(): setattr(q, a, b)
    return o
def apply(o):
    dg = bpy.context.evaluated_depsgraph_get(); d = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = d; return o
def dup(o, loc=None, rot=None, sc=None, m=None):
    q = bpy.data.objects.new(o.name, o.data if m is None else o.data.copy()); bpy.context.scene.collection.objects.link(q); q.matrix_world = o.matrix_world.copy()
    if loc is not None: q.location = loc
    if rot is not None: q.rotation_euler = rot
    if sc is not None: q.scale = (sc,) * 3 if isinstance(sc, (int, float)) else sc
    if m is not None: q.data.materials.clear(); q.data.materials.append(m)
    return q
def join(name, obs, keep=False):
    """une objetos en uno solo, con sus materiales"""
    bpy.context.view_layer.update(); b = bmesh.new(); ms = []; d = bpy.data.meshes.new(name); sm = []
    for o in obs:
        k = o.data.copy(); k.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0: k.flip_normals()
        off = []
        for q in o.data.materials or [None]:
            if q not in ms: ms.append(q)
            off.append(ms.index(q))
        for p in k.polygons: p.material_index = off[min(p.material_index, len(off) - 1)]
        b.from_mesh(k); bpy.data.meshes.remove(k)
    b.to_mesh(d); b.free()
    for q in ms: d.materials.append(q)
    if not keep:
        for o in obs: bpy.data.objects.remove(o)
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); return o
def area(loc, tgt, size, power, col='#ffffff', sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.color = lin(col)[:3]; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('a', l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def point(loc, power, col='#ffffff', r=.1):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = power; l.color = lin(col)[:3]; l.shadow_soft_size = r; o = bpy.data.objects.new('p', l); bpy.context.scene.collection.objects.link(o); o.location = loc; return o
def world(col='#000000', s=1, hdri=None, rot=0):
    n = bpy.context.scene.world.node_tree.nodes; b = n.get('Background'); b.inputs[0].default_value = lin(col); b.inputs[1].default_value = s
    if hdri: t = n.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(hdri); bpy.context.scene.world.node_tree.links.new(t.outputs[0], b.inputs[0])
def camera(loc, tgt, fov=30, dof=None, fst=2.8, pano=False):
    """fov vertical en grados, igual que en three.js"""
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); c.clip_end = 500
    if dof: c.dof.use_dof = True; c.dof.focus_distance = dof; c.dof.aperture_fstop = fst
    if pano: c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'
    bpy.context.scene.camera = o; return o
def film(a, exp=1.):
    """de luz lineal a pantalla, con las luces altas suavizadas"""
    a = np.maximum(a * exp, 0); k = .72; return np.where(a < k, a, k + (1 - k) * (1 - np.exp(-(a - k) / (1 - k))))
def srgb(a): return np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055)
def grab(w, h, samples=None, alpha=False):
    """renderiza y devuelve un array lineal RGBA, con la primera fila arriba"""
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = w, h; s.render.film_transparent = alpha
    if samples: s.cycles.samples = samples
    p = f'/tmp/r{os.getpid()}.exr'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(p); return a.reshape(h, w, 4)[::-1]
def save(a, path, exp=1., q=88, tone=True, alpha=False):
    from PIL import Image
    c = film(a[..., :3], exp) if tone else np.clip(a[..., :3] * exp, 0, 1); c = (srgb(c) * 255 + .5 + (np.random.rand(*c.shape) - .5) * .9).clip(0, 255).astype(np.uint8)
    if alpha: c = np.dstack([c, (a[..., 3] * 255 + .5).clip(0, 255).astype(np.uint8)])
    im = Image.fromarray(c); im.save(path, quality=q, method=6) if path.endswith('.webp') else im.save(path, quality=q) ; print(path, im.size, os.path.getsize(path) // 1024, 'KB')
def shot(path, w=700, h=700, samples=24, exp=1.): save(grab(w, h, samples), path, exp)
def unwrap(o, margin=.01, angle=66, uv='UVMap'):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    if uv not in o.data.uv_layers: o.data.uv_layers.new(name=uv)
    o.data.uv_layers.active = o.data.uv_layers[uv]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin); bpy.ops.object.mode_set(mode='OBJECT')
def bake(o, size, kind='COMBINED', samples=48, margin=6, uv=None, **k):
    """hornea sobre el desplegado del objeto y devuelve el array lineal. kind: COMBINED, AO, DIFFUSE (color), NORMAL, ROUGHNESS, EMIT"""
    im = bpy.data.images.new('b', size, size, alpha=False, float_buffer=True); s = bpy.context.scene; s.cycles.samples = samples
    for m in o.data.materials: n = m.node_tree.nodes; t = n.new('ShaderNodeTexImage'); t.name = '_b'; t.image = im; n.active = t; t.select = True
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    if uv: o.data.uv_layers.active = o.data.uv_layers[uv]
    a = dict(type=kind, margin=margin)
    if kind == 'DIFFUSE': a['pass_filter'] = {'COLOR'}
    a.update(k); bpy.ops.object.bake(**a); r = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(r)
    for m in o.data.materials: m.node_tree.nodes.remove(m.node_tree.nodes['_b'])
    bpy.data.images.remove(im); return r.reshape(size, size, 4)[::-1]
def denoise(a, r=1):
    from scipy.ndimage import median_filter
    return np.dstack([median_filter(a[..., i], 2 * r + 1) for i in range(3)] + [a[..., 3]])
def export(path, obs, ao=None):
    """GLB sin materiales de Blender complicados: geometria, uv, color de vertice"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_yup=True, export_apply=True, export_image_format='NONE', export_materials='EXPORT', export_normals=True, export_cameras=False, export_lights=False, export_animations=False, export_vertex_color='ACTIVE'); print(path, os.path.getsize(path) // 1024, 'KB')
def vao(o, samples=48, dist=1.5, name='Color'):
    """oclusion ambiental guardada en los vertices"""
    d = o.data
    if name in d.color_attributes: d.color_attributes.remove(d.color_attributes[name])
    d.color_attributes.new(name, 'BYTE_COLOR', 'POINT'); d.color_attributes.active_color = d.color_attributes[name]; s = bpy.context.scene; s.world.light_settings.distance = dist; s.cycles.samples = samples; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
def pieza(path, o, ao=True, samples=40, dist=1.2, uv=None, dec=None, luz=(), limpio=()):
    """modelo para el juego en un formato propio y ligero: Core.pieza(url, {nombre_material: material}) lo abre. dec=.5 deja la mitad de triangulos.
    limpio: materiales que no llevan sombra en los vértices (caras grandes con pocos puntos, donde saldrían picos oscuros).
    luz: listas (esquinas, 3) de 0 a 1 con luz ya calculada; salen como atributos luz0, luz1..."""
    import json, struct
    if dec: mod(o, 'DECIMATE', ratio=dec); apply(o)
    if ao: vao(o, samples, dist)
    d = o.data; bpy.context.view_layer.update(); d.calc_loop_triangles(); nl = len(d.loops); vi = np.empty(nl, np.int32); d.loops.foreach_get('vertex_index', vi); nr = np.empty(nl * 3, np.float32); d.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); co = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get('co', co); M = np.array(o.matrix_world); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; nr = nr @ np.linalg.inv(M[:3, :3]); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)
    c = np.ones(len(d.vertices), np.float32)
    if ao: k = np.empty(len(d.vertices) * 4, np.float32); d.color_attributes['Color'].data.foreach_get('color_srgb', k); c = k.reshape(-1, 4)[:, 0]
    G = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); p = G(co)[vi]; n = np.round(G(nr) * 127).astype(np.int8); lo = p.min(0); sz = np.maximum(p.max(0) - lo, 1e-6); q = np.round((p - lo) / sz * 65535).astype(np.uint16); cl = c[vi]
    if limpio: lm = np.zeros(nl, bool); [lm.__setitem__(slice(q.loop_start, q.loop_start + q.loop_total), True) for q in d.polygons if d.materials[q.material_index].name in limpio]; cl = np.where(lm, 1, cl)
    a = np.round(np.clip(cl, 0, 1) * 65535).astype(np.uint16); a = (a >> 8) << 8; rows = [q.astype(np.int32), a[:, None].astype(np.int32), n.astype(np.int32)]
    if uv: u = np.empty(nl * 2, np.float32); d.uv_layers[uv].data.foreach_get('uv', u); rows.append(np.round(np.clip(u.reshape(-1, 2), 0, 1) * 65535).astype(np.int32))
    if len(luz):   # media de las esquinas que comparten punto y normal, para no multiplicar vertices
        _, k = np.unique(np.concatenate([rows[0], rows[2]], 1), axis=0, return_inverse=True); k = k.reshape(-1); cn = np.bincount(k)
        for l in luz: m = np.stack([np.bincount(k, l[:, i]) / cn for i in range(3)], 1)[k]; rows.append(np.round(np.clip(m, 0, 1) * 255).astype(np.int32))
    U, ix = np.unique(np.concatenate(rows, 1), axis=0, return_inverse=True); ix = ix.reshape(-1); T = len(d.loop_triangles); tl = np.empty(T * 3, np.int32); d.loop_triangles.foreach_get('loops', tl); tm = np.empty(T, np.int32); d.loop_triangles.foreach_get('material_index', tm); od = np.argsort(tm, kind='stable'); tl = tl.reshape(-1, 3)[od]; tm = tm[od]; I = ix[tl].reshape(-1); g = []
    for m in np.unique(tm): w = np.where(tm == m)[0]; g.append([d.materials[m].name if len(d.materials) else '', int(w[0]) * 3, len(w) * 3])
    big = len(U) > 65535; h = dict(n=len(U), i=len(I), lo=[round(float(x), 5) for x in lo], sz=[round(float(x), 5) for x in sz], uv=bool(uv), big=big, g=g, **(dict(lz=len(luz)) if len(luz) else {})); j = json.dumps(h, separators=(',', ':')).encode(); j += b' ' * (-(8 + len(j)) % 4); b = b'PZA1' + struct.pack('<I', len(j)) + j + U[:, :4].astype('<u2').tobytes() + np.pad(U[:, 4:7], ((0, 0), (0, 1))).astype(np.int8).tobytes()
    if uv: b += U[:, 7:9].astype('<u2').tobytes()
    for i in range(len(luz)): b += np.pad(U[:, (9 if uv else 7) + 3 * i:][:, :3], ((0, 0), (0, 1))).astype(np.uint8).tobytes()
    b += I.astype('<u4' if big else '<u2').tobytes(); open(path, 'wb').write(b); print(os.path.basename(path), len(U), 'vertices', len(I) // 3, 'triangulos', len(b) // 1024, 'KB', [x[0] for x in g])
FONT = '/tmp/rozha.ttf'
def font():
    if not os.path.exists(FONT):
        from fontTools.ttLib import TTFont
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', 'fuentes'); f = [x for x in sorted(os.listdir(d)) if 'rozha' in x.lower() and 'ext' not in x][0]; t = TTFont(os.path.join(d, f)); t.flavor = None; t.save(FONT)
    return FONT
