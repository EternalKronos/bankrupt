#!/usr/bin/env python3
"""Abre el juego en un navegador de verdad y saca fotos.  python3 prueba.py DESTINO JUEGO 'pasos en python con p (pagina), foto(nombre), js(codigo), espera(ms)' [ancho alto]
Entra directo a la página del juego; con MENU=1 se queda en el menú, y con MENU=larga o corta enseña la entrada. Pide: pip install playwright. El 3D va por software, asi que aqui todo es mucho mas lento que en un movil."""
import sys, os, threading, http.server, functools
from playwright.sync_api import sync_playwright
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); dest, juego, pasos = sys.argv[1:4]; w, h = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (390, 760)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=os.path.join(RAIZ, 'juego'))); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as P:
    b = P.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required']); p = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=float(os.environ.get('DPR', 1.5)))
    p.on('pageerror', lambda e: print('ERROR', str(e)[:600])); p.on('console', lambda m: print('CONSOLA', m.text[:900]) if m.type in ('error', 'warning') and 'GPU stall' not in m.text and 'fonts.g' not in m.text and 'ERR_' not in m.text else None)
    p.route('**/three.min.js', lambda r: r.fulfill(path=os.path.join(RAIZ, 'tools/lib/three.min.js'), content_type='text/javascript')); p.route('**/fonts.g*/**', lambda r: r.abort())
    L = os.path.join(RAIZ, 'tools/lib/fuentes'); css = ''.join(f"@font-face{{font-family:'{f}';font-weight:{q};src:url(data:font/woff2;base64,{__import__('base64').b64encode(open(os.path.join(L, n), 'rb').read()).decode()})}}" for f, q, n in (('Limelight', 400, 'limelight-latin-400-normal.woff2'), ('Rozha One', 400, 'rozha-one-latin-400-normal.woff2'), ('Instrument Sans', '400 700', 'instrument-sans-latin-wght-normal.woff2')))
    js = lambda c: p.evaluate(c); espera = p.wait_for_timeout; foto = lambda n: (p.screenshot(path=os.path.join(dest, n + '.png')), print('foto', n))
    def pelicula(n, ms, cada=100, paso=33, antes=None, caja=None):
        '''Para el reloj del juego y lo mueve a mano: una foto cada tantos milisegundos de juego, por lento que vaya aquí. Devuelve las rutas; tools/junta.py las pone en tira'''
        js("(()=>{if(window.__paso)return;const q=[];let t=0;window.requestAnimationFrame=f=>(q.push(f),q.length);window.__paso=d=>{t=t||window.__t0+16;t+=d;const l=q.splice(0);l.forEach(f=>f(t))};window.__t0=performance.now()})()"); js("new Promise(ok=>setTimeout(ok,500))"); r = []; u = 0
        if antes: js('(()=>{' + antes + '})()')
        while u <= ms:
            f = os.path.join(dest, f'{n}{len(r):02d}.png'); p.screenshot(path=f, **({'clip': dict(zip(('x', 'y', 'width', 'height'), caja))} if caja else {})); r.append(f); d = 0
            while d < cada: js(f"new Promise(ok=>{{__paso({paso});setTimeout(ok,0)}})"); d += paso
            u += cada
        return r
    dia = {'gid': juego}; p.add_init_script(f"window.__juego='{juego}';window.__entrada={'1' if os.environ.get('MENU') in ('larga', 'corta') else '0'};localStorage.getItem('bankrupt')||localStorage.setItem('bankrupt',JSON.stringify({{v:2,seen:{{domino:1,pararrayos:1,gota:1,{juego}:1}},ver:999}}))")
    p.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); p.add_style_tag(content=css); p.wait_for_function("document.getElementById('load').classList.contains('off')||document.getElementById('load').classList.contains('err')", timeout=120000); print('listo', p.inner_text('#load') if p.evaluate("document.getElementById('load').classList.contains('err')") else '')
    if not os.environ.get('MENU'): js("_b.go('hoy')"); p.wait_for_function("_b.view=='hoy'&&_b.V.game&&_b.V.game.id=='%s'&&!document.querySelector('.carga')" % juego, timeout=120000); espera(400)
    exec(pasos); print('ms por imagen', round(js('_b.V.ms'))); b.close()
