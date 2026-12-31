#!/usr/bin/env python3
"""Miniaturas del sobre para la portada (juego/img/sobre_tN.webp), sacadas del propio juego.  python3 tools/modelos/sobre_mini.py
Se pinta el sobre solo, una vez sobre negro y otra sobre blanco, y de la diferencia sale la transparencia."""
import os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(AQUI, '..', '..', 'juego', 'img')
PASOS = r'''
import base64, numpy as np
from PIL import Image
js("_b.go('sobre')"); p.wait_for_function("_b.V.game&&_b.V.game.id=='sobre'&&_b.V.game.lab.listo", timeout=120000)
for n in range(6):
    js(f"_b.V.game.lab.ver({n})"); espera(1500)
    q = js("""(()=>{const {T,R,scene}=_b.Core,L=_b.V.game.lab,G=L.G,Q=L.Q,W=1200,H=1600,rt=new T.WebGLRenderTarget(W,H);rt.texture.encoding=T.sRGBEncoding;const c=new T.PerspectiveCamera(17,W/H,16,26);c.position.set(0,0,20.5);const v=Q.children.filter(o=>o!==G&&!o.isLight&&o.visible);v.forEach(o=>o.visible=false);const ot=scene.children.filter(o=>o!==Q&&o.visible&&!o.isLight);ot.forEach(o=>o.visible=false);
      const p=G.position.clone(),r=G.rotation.clone();G.position.set(0,0,0);G.rotation.set(-.12,.42,.02);L.U.bend.value=.5;L.U.tor.value=.35;L.U.t.value=2.1;const o=[];for(const k of [0,0xffffff]){R.setRenderTarget(rt);R.setClearColor(k,1);R.clear();R.render(scene,c);const d=new Uint8Array(W*H*4);R.readRenderTargetPixels(rt,0,0,W,H,d);let s='';for(let i=0;i<d.length;i+=8192)s+=String.fromCharCode.apply(null,d.subarray(i,i+8192));o.push(btoa(s))}
      R.setRenderTarget(null);R.setClearColor(0,1);G.position.copy(p);G.rotation.copy(r);v.forEach(o=>o.visible=true);ot.forEach(o=>o.visible=true);return o})()""")
    a, z = [np.frombuffer(base64.b64decode(x), 'u1').reshape(1600, 1200, 4)[::-1, :, :3] / 255. for x in q]
    al = np.clip(1 - (z - a).mean(2), 0, 1); c = np.where(al[..., None] > .02, a / np.maximum(al[..., None], .02), 0); im = Image.fromarray((np.dstack([np.clip(c, 0, 1), al]) * 255 + .5).astype('u1'), 'RGBA'); im = im.crop((105, 100, 1095, 1500)).resize((198, 280), Image.LANCZOS); im.save(os.path.join(RAIZ, 'juego', 'img', f'sobre_t{n}.webp'), quality=88, method=6); print(n, im.getbbox())
'''
subprocess.run([sys.executable, os.path.join(AQUI, '..', 'prueba.py'), '/tmp', 'gota', PASOS], check=True)
print(sum(os.path.getsize(os.path.join(IMG, f'sobre_t{n}.webp')) for n in range(6)) // 1024, 'KB')
