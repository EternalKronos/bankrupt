#!/usr/bin/env python3
"""Después de publicar: espera a que GitHub sirva la versión de juego/version.js y comprueba uno a uno los archivos que bajará la app.  python3 tools/verifica.py"""
import json, hashlib, os, re, sys, time, urllib.request, concurrent.futures as cf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = int(re.search(r'\bv:\s*(\d+)', open(os.path.join(R, 'juego', 'version.js'), encoding='utf-8').read()).group(1))
B = 'https://raw.githubusercontent.com/EternalKronos/bankrupt/main/canal/'; g = lambda u: urllib.request.urlopen(B + u, timeout=60).read()
for i in range(20):
    c = json.loads(g('canal.json'))['piezas']
    if c['v'] == V: break
    time.sleep(30)   # GitHub guarda copia hasta cinco minutos
else: sys.exit(f"El canal sigue en la {c['v']} y aquí va la {V}: ¿se ha hecho push?")
r = g(c['url']); lista = json.loads(r)['f']
def bien(x):
    n, (h, t) = x; d = g('f/' + h); return None if len(d) == t and hashlib.sha256(d).hexdigest() == h else n
with cf.ThreadPoolExecutor(8) as e: mal = [x for x in e.map(bien, lista.items()) if x]
if hashlib.sha256(r).hexdigest() != c['sha256']: mal.insert(0, c['url'])
print(f"Versión {V} publicada: {len(lista) - len(mal)} de {len(lista)} archivos correctos"); sys.exit('MAL: ' + ', '.join(mal) if mal else 0)
