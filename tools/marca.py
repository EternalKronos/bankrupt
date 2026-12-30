#!/usr/bin/env python3
"""Dibuja tools/lib/marca.png, el logotipo de la pantalla de entrada (1000x360, se enseña a 250x90)."""
import base64, os
from playwright.sync_api import sync_playwright as P
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); F = base64.b64encode(open(D + '/lib/fuentes/rozha-one-latin-400-normal.woff2', 'rb').read()).decode(); o = D + '/lib/marca.png'
with P() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 1000, 'height': 360}); g.set_content(f"<style>@font-face{{font-family:R;src:url(data:font/woff2;base64,{F})}}*{{margin:0}}body{{background:transparent}}</style><div style=\"font:196px/300px R;color:#f8eedd;width:1000px;text-align:center;white-space:nowrap\">Bank<span style=\"display:inline-block;transform:translateY(28px) rotate(7deg);transform-origin:0 100%\">Rupt</span></div>"); g.evaluate("document.fonts.load('40px R','B')"); g.wait_for_timeout(300); g.screenshot(path=o, omit_background=True)
x = Image.open(o).getbbox(); print('tinta', x); assert x[0] > 20 and x[1] > 10 and x[2] < 980 and x[3] < 350, 'el logotipo se sale'
