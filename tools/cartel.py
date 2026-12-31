#!/usr/bin/env python3
"""Hace el cartel de un juego (1080x1512): un trozo de su propia portada, sin botón ni interfaz, para que en la ventana del menú se vea lo mismo que hay detrás.
python3 cartel.py JUEGO [corte] [milisegundos de más, para pillar un buen momento]
corte: por dónde empieza el trozo, de 0 a 1 de la altura de la portada. Hay que poner ese mismo número en la ficha del juego (juego/dias.js, corte) junto a alto, la altura a la que está el centro del título."""
import sys, os, subprocess
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); g = sys.argv[1]; c = float(sys.argv[2]) if len(sys.argv) > 2 else .08; ms = int(sys.argv[3]) if len(sys.argv) > 3 else 600
p = f"""p.add_style_tag(content='#page,#top,#shade,#dock,#tags,#val{{display:none!important}}')
for _ in range(120):
    if js("(()=>{{const g=_b.V.game;return !g.port||g.port.modo=='quieto'}})()"): break
    espera(500)
js("_b.Core.capa.on=false"); espera({ms}); foto('_cartel')"""
print(subprocess.run([sys.executable, D + '/prueba.py', '/tmp', g, p, '540', '1130'], capture_output=True, text=True, env={**os.environ, 'DPR': '2'}).stdout[-300:])
i = Image.open('/tmp/_cartel.png').convert('RGB'); y = round(c * i.height); i.crop((0, y, 1080, y + 1512)).save(os.environ.get('SAL', f'{D}/../juego/img/{g}_cartel.webp'), quality=88, method=6); print('hecho', i.size, y)
