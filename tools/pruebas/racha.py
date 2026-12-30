# La racha entera.  python3 tools/prueba.py /tmp domino "exec(open('tools/pruebas/racha.py').read())"
# Partidas viejas sin racha, partidas estropeadas y varios días jugados de verdad con el calendario del juego (seguidos, saltados y cambio de año).
import json
from datetime import date, timedelta
T = js("_b.S.day"); d = lambda k: (date.fromisoformat(T) - timedelta(days=k)).isoformat(); st = lambda: json.loads(js("JSON.stringify([_b.S.r.n,_b.S.r.max,_b.S.r.pend.map(p=>p.n),_b.S.cash,_b.S.played])")); fallos = []
def es(n, a, b): print(('bien ' if a == b else 'MAL  ') + n, a, '' if a == b else f'(tenía que ser {b})'); fallos.append(n) if a != b else None
def abre(o): js(f"localStorage.setItem('bankrupt',JSON.stringify({json.dumps(o)}))"); p.reload(); p.wait_for_function("document.getElementById('load').classList.contains('off')&&window._b", timeout=90000); espera(600)
V = {'v': 2, 'day': T, 'seen': {'domino': 1, 'pararrayos': 1, 'gota': 1}, 'ver': 9999}
abre({**V, 'played': 2, 'log': [1000, 800], 'cash': 800, 'hist': [{'d': d(4), 'k': 1}, {'d': d(2), 'k': 3}, {'d': d(1), 'k': 0}]}); es('sin racha guardada, ayer no jugó', st()[0], 1)
abre({**V, 'played': 0, 'hist': [{'d': d(3), 'k': 1}, {'d': d(2), 'k': 3}, {'d': d(1), 'k': 2}]}); es('sin racha guardada, tres seguidos', st()[:3], [3, 3, [3]])
abre({**V, 'r': {'n': 'x', 'd': 'mal', 'pend': [{'n': 1}, None, {'n': 3, 'm': 150}]}}); es('racha estropeada', st()[:3], [0, 0, [3]])
js("_b.set({r:{n:0,pend:[]},hist:[],played:0,log:[1000],cash:1000})")
def una(real):
    js(f"_b.enter({'false' if real else 'true'})"); p.wait_for_function("_b.view=='play'&&_b.V.game&&_b.V.game.id=='domino'", timeout=60000); espera(900)
    for i in range(40):
        js("(()=>{const v=q=>[...document.querySelectorAll(q)].filter(b=>!b.disabled&&b.offsetWidth),g=v('#act .go')[0],t=v('#tags .tag')[0];if(g){g.click();window.G=1}else if(window.G&&_b.idle)window.F=1;else if(t&&_b.idle)t.click()})()"); espera(700)
        if js("window.F"): break
    js("window.F=window.G=0"); p.wait_for_function("_b.idle")
una(False); es('una de práctica no cuenta', st()[0], 0); una(True); es('la primera de verdad enciende', st()[0], 1); una(True); es('la segunda del día no suma', st()[0], 1)
for salto, n, m in ((1, 2, 2), (1, 3, 3), (2, 1, 3), (1, 2, 3)):
    js("document.getElementById('back').click()"); p.wait_for_function("_b.view=='hoy'"); espera(900); js("document.querySelectorAll('dialog[open]').forEach(d=>d.close())"); a = js("_b.S.day"); js(f"_b.skip({salto})"); p.wait_for_function(f"_b.S.day!='{a}'"); js("_b.set({cash:1000,bust:false})"); espera(500); una(True); es(f'tras {salto} día(s), {js("_b.S.day")}', st()[:2], [n, m])
es('el cofre del día 3 sigue ahí tras perder la racha', st()[2], [3]); print('RACHA:', 'todo bien' if not fallos else 'FALLA ' + ', '.join(fallos))
