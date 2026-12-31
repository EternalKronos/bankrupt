#!/usr/bin/env python3
"""Prueba el paquete tal como lo abre la app (salida/www, sin internet y con un puente falso) y con la partida de alguien que viene de la versión anterior.
python3 tools/construir.py web && python3 tools/paquete.py CARPETA_DE_FOTOS      Tiene que acabar con «Paquete correcto»"""
import functools, http.server, json, os, re, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); dest = sys.argv[1] if len(sys.argv) > 1 else '/tmp'; mal = []
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_error(self, c, *a, **k): mal.append(f'{c} {self.path}'); super().send_error(c, *a, **k)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=os.path.join(R, 'salida', 'www'))); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as P:
    b = P.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); p = b.new_page(viewport={'width': 390, 'height': 800}); js = p.evaluate
    p.on('request', lambda r: mal.append('de internet: ' + r.url) if '127.0.0.1' not in r.url and not r.url.startswith(('data:', 'blob:')) else None); p.on('pageerror', lambda e: mal.append(str(e)[:300])); p.on('console', lambda m: mal.append(m.text[:300]) if m.type == 'error' else None)
    p.add_init_script("window.NN=[];window.Nativo={listo(){NN.push(['listo'])},app(){return 2},nombre(){return '1.1'},aplicar(){},buscar(){},instalar(){},vibra(){},nota(i,u,b){NN.push(['nota',i,u,b])}};")
    d = lambda k: (date.today() - timedelta(days=k)).isoformat(); g = {'v': 2, 'day': d(0), 'cash': 2400, 'played': 7, 'best': 900, 'log': [1000, 1500, 2400], 'hist': [{'d': d(1), 'g': 'domino', 'n': 640, 'k': 9, 'log': [1000, 640], 'best': 200, 'q': 8}], 'seen': {'domino': 1, 'pararrayos': 1, 'gota': 1}, 'ver': 3}
    j = re.search(r"'%s': *'(\w+)'" % d(0), open(os.path.join(R, 'juego', 'dias.js'), encoding='utf-8').read()); g['g'] = j.group(1) if j else ''
    p.add_init_script("localStorage.getItem('bankrupt')||localStorage.setItem('bankrupt'," + json.dumps(json.dumps(g)) + ")"); foto = lambda n: p.screenshot(path=os.path.join(dest, n + '.png'))
    p.goto(f'http://127.0.0.1:{srv.server_port}/'); p.wait_for_function("document.getElementById('load').classList.contains('off')", timeout=120000); p.wait_for_timeout(1500); foto('paq_entrada'); listo = lambda: p.wait_for_function("_b.view=='menu'&&_b.V.game&&_b.V.game.acabada&&document.querySelector('.mn.ya')", timeout=240000); listo()
    p.wait_for_selector('dialog[open]', timeout=20000); p.wait_for_timeout(700); foto('paq_novedades'); js("document.querySelectorAll('dialog[open]').forEach(d=>d.close())"); p.wait_for_timeout(500); foto('paq_menu')
    for i, v, e in ((1, 'hoy', g['g']), (2, 'banco', 'boveda'), (3, 'racha', 'racha'), (4, 'sobre', 'sobre'), (5, 'juegos', 'entrada')):
        p.click(f'.rd:nth-of-type({i})'); p.wait_for_function(f"_b.view=='{v}'&&_b.V.game&&(!'{e}'||_b.V.game.id=='{e}')&&!document.querySelector('.carga')", timeout=120000)
        if v == 'racha': p.wait_for_function("!_b.V.game.playing", timeout=90000)
        p.wait_for_timeout(1800); foto('paq_' + v); p.click('#back'); listo(); p.wait_for_timeout(400)
    js("_b.nota(_b.S.day)"); p.wait_for_timeout(600); k = p.query_selector('.mr').bounding_box(); p.mouse.click(k['x'] + k['width'] * .85, k['y'] + k['height'] / 2); p.fill('.rn textarea', 'Prueba: ¿qué tal & <b>?'); p.click('text=Guardar nota'); p.wait_for_timeout(500)
    n = [x for x in js('NN') if x[0] == 'nota']; js("n=>onNativo('nota',n)", n[0][1]) if n else mal.append('la nota no ha salido'); mal += ['la nota sigue pendiente'] if js('_b.S.env.length') else []; mal += [] if ['listo'] in js('NN') else ['no avisa a la app de que ha arrancado']; print('Racha tras actualizar:', js('[_b.S.r.n,_b.S.r.d].join(" ")')); b.close()
sys.exit('MAL: ' + ' | '.join(mal)) if mal else print('Paquete correcto. Fotos paq_* en', dest)
