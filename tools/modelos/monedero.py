"""La moneda de verdad: relieve en geometría, canto estriado, pátina en los huecos y el uso marcado en lo que sobresale. Eje en y, cara hacia -y, radio 1."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
import arte, cv2
def moneda_fina(na=1440, nr=430, g=.105, estrias=150):
    p = TALLER + 'moneda_rel.npz'
    if not os.path.exists(p): (H, Z), G = arte.caras(2048); np.savez(p, H=H, Z=Z, G=G, hh=arte.hueco(H, (4, 12, 40)), hz=arte.hueco(Z, (4, 12, 40)))
    d = np.load(p); N = d['H'].shape[0]; u = np.linspace(0, 1, nr) ** .86; a = np.linspace(0, 2 * pi, na, endpoint=False); U, A = np.meshgrid(u, a, indexing='ij'); V, C, F = [], [], []; base = 0
    for s, (hn, cn) in ((-1, ('H', 'hh')), (1, ('Z', 'hz'))):
        X, Y = U * np.cos(A), U * np.sin(A); px, py = (X * .995 + 1) * N / 2 - .5, (1 - Y * .995) * N / 2 - .5; m = lambda q, i=cv2.INTER_CUBIC: cv2.remap(q, px.astype(np.float32), py.astype(np.float32), i, borderMode=cv2.BORDER_REPLICATE)
        h, c, gr = m(d[hn]), m(d[cn]), m(d['G']); rim = np.clip((U - .965) / .035, 0, 1); z = g - .06 + h - gr * .075 - .03 * rim ** 2.5; V.append(np.stack([s * -X, s * z, Y], -1).reshape(-1, 3)); C.append(np.stack([np.clip(c, 0, 1), np.clip(gr * 1.6, 0, 1), np.clip(h / .09, 0, 1)], -1).reshape(-1, 3))
        i = np.arange(nr - 1)[:, None] * na + np.arange(na)[None]; j = np.arange(nr - 1)[:, None] * na + (np.arange(na)[None] + 1) % na; f = np.stack([i, j, j + na, i + na], -1).reshape(-1, 4) + base; F.append(f[:, ::-1] if s < 0 else f); base += nr * na
    # canto: estrías redondeadas
    nk = 9; b0 = (nr - 1) * na; b1 = nr * na + (nr - 1) * na; z0, z1 = V[0][b0:b0 + na, 1], V[1][(nr - 1) * na:, 1]; vs = []
    for k in range(nk):
        t = (k + 1) / (nk + 1); q = np.sin(t * pi) ** .25; r = 1 + .006 * q - .02 * q * (.5 + .5 * np.cos(estrias * a)) ** 1.5; idx = np.arange(na); z = z0 * (1 - t) + z1[(na // 2 - idx) % na] * t; vs.append(np.stack([r * np.cos(a), z, r * np.sin(a)], -1))
    V.append(np.concatenate(vs)); C.append(np.concatenate([np.stack([np.clip(.25 + .75 * (.5 + .5 * np.cos(estrias * a)) ** 2, 0, 1), 0 * a, 0 * a + .5], -1)] * nk)); e0 = base; idx = np.arange(na); jd = (idx + 1) % na
    # anillos: la cara s=-1 tiene x=+cos, la s=1 tiene x=-cos: se casan por ángulo reflejado
    r0 = b0 + idx; r1 = b1 + (na // 2 - idx) % na; an = [r0] + [e0 + k * na + idx for k in range(nk)] + [r1]
    for p0, p1 in zip(an[:-1], an[1:]): F.append(np.stack([p0, p1, p1[jd], p0[jd]], -1))
    V, C, F = np.concatenate(V), np.concatenate(C), np.concatenate(F); me = bpy.data.meshes.new('moneda'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(F) * 4); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, len(F) * 4, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), 4, np.int32)); me.update(calc_edges=True)
    c = me.color_attributes.new('uso', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); o = bpy.data.objects.new('moneda', me); bpy.context.scene.collection.objects.link(o); me.materials.append(oro_viejo()); return o
def oro_viejo():
    m = mat('oro_viejo', '#ffc65a', .2, 1); N, Lk = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; at_ = N.new('ShaderNodeAttribute'); at_.attribute_name = 'uso'; s = N.new('ShaderNodeSeparateColor'); Lk.new(at_.outputs['Color'], s.inputs[0]); tc = N.new('ShaderNodeTexCoord')
    def ruido(e, d=5, est=(1, 1, 1), rot=(0, 0, 0)):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = est; mp.inputs['Rotation'].default_value = rot; Lk.new(tc.outputs['Object'], mp.inputs[0]); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = e; t.inputs['Detail'].default_value = d; Lk.new(mp.outputs[0], t.inputs['Vector']); return t.outputs[0]
    def mapa(x, a0, a1, b0, b1): r = N.new('ShaderNodeMapRange'); Lk.new(x, r.inputs[0]); [setattr(r.inputs[i + 1], 'default_value', v) for i, v in enumerate((a0, a1, b0, b1))]; return r.outputs[0]
    def mat2(op, a, c):
        x = N.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a, c)): (setattr(x.inputs[i], 'default_value', v) if isinstance(v, (int, float)) else Lk.new(v, x.inputs[i]))
        return x.outputs[0]
    mz = lambda f, a, c: (lambda x: (Lk.new(f, x.inputs[0]), [Lk.new(v, x.inputs[i + 1]) if not isinstance(v, tuple) else setattr(x.inputs[i + 1], 'default_value', v) for i, v in enumerate((a, c))], x.outputs[0])[2])(N.new('ShaderNodeMixRGB'))
    man = ruido(2.2, 6); suc = mat2('MULTIPLY', s.outputs[0], mapa(man, .3, .7, .55, 1.)); col = mz(suc, lin('#ffcb62'), lin('#7a3c12')); col = mz(mapa(ruido(9, 4), .55, .75, 0, .35), col, lin('#f2a544')); col = mz(s.outputs[1], col, (.004, .002, .002, 1)); Lk.new(col, b.inputs['Base Color'])
    ar = [ruido(38, 2, (1, 1, .03), (0, .5, 0)), ruido(46, 2, (.03, 1, 1), (0, .9, 0))]; ra = mat2('ADD', mapa(ar[0], .62, .7, 0, 1), mapa(ar[1], .64, .72, 0, 1)); ro = mat2('ADD', mat2('ADD', mapa(man, .3, .75, .1, .24), mat2('MULTIPLY', suc, .3)), mat2('MULTIPLY', ra, .07)); Lk.new(mz(s.outputs[1], ro if not isinstance(ro, tuple) else ro, (.8, .8, .8, 1)), b.inputs['Roughness'])
    k = N.new('ShaderNodeBump'); k.inputs['Strength'].default_value = .16; k.inputs['Distance'].default_value = .006; Lk.new(mat2('SUBTRACT', mat2('MULTIPLY', ruido(120, 3), .5), mat2('MULTIPLY', ra, .6)), k.inputs['Height']); Lk.new(k.outputs[0], b.inputs['Normal']); return m
if __name__ == '__main__':
    import time
    s = reset(24); s.cycles.max_bounces = 3; world('#141a26', .5); o = moneda_fina(); print(len(o.data.polygons)); area((-3, -3, 3), (0, 0, 0), 1.2, 160, '#ffd9a0', 3); area((3, -1.5, 1), (0, 0, 0), .5, 90, '#ff8a4a', 3); area((0, -4, -3), (0, 0, 0), 2, 40, '#6fa0ff'); area((1.5, 2.5, 2), (0, 0, 0), 1, 120, '#ffe6c0')
    t = time.time(); o.rotation_euler = (.0, 0, -.35); camera((-.3, -3.4, .4), (0, 0, 0), 36); shot('/home/claude/c/m0.jpg', 700, 700, 32, 1.); camera((-.6, -1.25, .75), (.05, -.1, .1), 38, 1.15, .35); shot('/home/claude/c/m1.jpg', 560, 1160, 32, 1.); print(time.time() - t)
