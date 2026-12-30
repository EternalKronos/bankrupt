#!/usr/bin/env python3
"""Hace el cartel de un juego (600x840) con una foto del propio juego, sin interfaz.
python3 cartel.py JUEGO [milisegundos de espera en portada, para pillar un buen momento] [ampliacion] [mover x] [mover y]"""
import sys, os, subprocess
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); g = sys.argv[1]; ms = int(sys.argv[2]) if len(sys.argv) > 2 else 6000; z, mx, my = [float(a) for a in (sys.argv[3:6] + ['1.25', '0', '0'][len(sys.argv[3:6]):])]
p = f"p.add_style_tag(content='#page,#top,#nav,#shade,#dock,#tags,#val{{display:none!important}}'); js(\"_b.V.inset=()=>({{top:0,bottom:0,x:0,fw:1,hub:true}})\"); espera({ms}); foto('_cartel')"
print(subprocess.run([sys.executable, D + '/prueba.py', '/tmp', g, p, '600', '840'], capture_output=True, text=True, env={**os.environ, 'DPR': '1.6'}).stdout[-300:])
i = Image.open('/tmp/_cartel.png').convert('RGB'); w, h = i.size; cw, ch = w / z, h / z; x = (w - cw) / 2 + mx * w; y = (h - ch) / 2 + my * h; i.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((600, 840), Image.LANCZOS).save(f'{D}/../juego/img/{g}_cartel.webp', quality=82, method=6); print('hecho', os.path.getsize(f'{D}/../juego/img/{g}_cartel.webp') // 1024, 'KB')
