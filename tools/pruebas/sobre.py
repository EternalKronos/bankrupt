# El sobre del día.  python3 tools/prueba.py /tmp gota "exec(open('tools/pruebas/sobre.py').read())"
# Guardado roto, todos los niveles, salir a medias, abrirlo arruinado, medianoche con la pantalla abierta y que nunca pague dos veces.
import json
fallos = []; T = js("_b.S.day"); st = lambda: json.loads(js("JSON.stringify([_b.S.so,_b.S.cash,_b.S.x,_b.S.bust])"))
def es(n, a, b): print(('bien ' if a == b else 'MAL  ') + n, a, '' if a == b else f'(tenía que ser {b})', flush=True); fallos.append(n) if a != b else None
def abre(o): js(f"localStorage.setItem('bankrupt',JSON.stringify({json.dumps(o)}))"); p.reload(); p.wait_for_function("document.getElementById('load').classList.contains('off')&&window._b&&_b.view=='menu'&&document.querySelector('.mn.ya')", timeout=90000); espera(500)
quieto = lambda: p.wait_for_function("_b.V.game&&_b.V.game.id=='sobre'&&_b.V.game.lab.listo&&!_b.V.game.playing&&!document.querySelector('.carga')", timeout=120000)
V = {'v': 2, 'day': T, 'g': 'gota', 'seen': {'domino': 1, 'pararrayos': 1, 'gota': 1}, 'ver': 9999, 'cash': 1000, 'log': [1000]}; NUEVO = {'n': 0, 't': 0, 'a': False, 'k': '', 'm': 0}
abre(V); es('partida de antes de los sobres', st(), [NUEVO, 1000, 0, False]); es('sale en el menú', js("document.querySelectorAll('.rd')[3].ariaLabel"), 'Correo, un sobre por abrir')
abre({**V, 'so': {'n': 99, 't': -4, 'a': 0, 'k': None, 'm': 'x'}}); es('guardado roto', st()[0], {**NUEVO, 'n': 5})
azar = lambda x: js("(()=>{const o=window.__o=window.__o||Rules.O.toca;Rules.O.toca=q=>o(q,(()=>{let i=0;return()=>i++?Math.random():%s})())})()" % x)
# de papel a oro tocando la pantalla de verdad, con pausas para cerrar y volver
abre(V); p.click('.rd:nth-of-type(4)'); quieto(); X, Y = p.viewport_size['width'] / 2, p.viewport_size['height'] * .4; azar(.99); p.mouse.click(X + 40, Y - 30); espera(300); quieto(); es('el primer toque nunca lo abre', [st()[0]['t'], st()[0]['a']], [1, False]); azar(.95 if 0 else .6); p.mouse.click(X, Y); espera(300); quieto(); es('aguanta', st()[0], {**NUEVO, 't': 2})
azar(.01)
for n in range(1, 6): p.mouse.click(X - 30, Y + 40); espera(300); quieto(); es(f'sube a {n}', [st()[0]['n'], js("document.querySelector('.so h2').textContent")], [n, js(f"Rules.O.NIVEL[{n}]")])
p.click('#back'); p.wait_for_function("_b.view=='menu'&&document.querySelector('.mn.ya')", timeout=60000)
js("_b.set({cash:0,bust:true,played:3,safe:0})"); js("_b.go('hoy')"); p.wait_for_function("_b.V.game&&_b.V.game.id=='gota'", timeout=60000); es('a medias en la portada si te arruinas', js("document.querySelector('.sb').textContent"), 'Sobre a mediasVa por oroAbrir'); js("_b.bust()"); espera(300); es('arruinado, ofrece el sobre', js("document.querySelector('#bact button').textContent"), 'Abrir el sobre'); p.click('#bact button'); quieto(); azar(.99); js("document.querySelector('.sp button').click()"); p.wait_for_function("_b.S.so.a", timeout=20000); s = st(); es('paga en el momento de abrirse y quita la bancarrota', [s[1] == s[0]['m'], s[2] == s[0]['m'], 5000 <= s[0]['m'] <= 8000, s[3]], [True, True, True, False])
for _ in range(6): p.mouse.click(X, Y); espera(200)
p.wait_for_function("document.querySelector('.sp .go')", timeout=120000); es('no paga dos veces', st()[1], s[1]); es('el marcador coincide', js("document.getElementById('cash').textContent.replace(/\\./g,'')"), str(s[1]))
p.click('.sp .go'); p.wait_for_function("_b.view=='play'&&_b.V.game&&_b.V.game.id=='gota'", timeout=60000); es('a jugar', st()[1], s[1]); espera(600); p.click('#back'); p.wait_for_function("_b.view=='hoy'"); espera(900); js("document.querySelectorAll('dialog[open]').forEach(d=>d.close())"); js("_b.go('menu')"); p.wait_for_function("document.querySelector('.mn.ya')", timeout=60000); es('en el menú, para mañana', js("document.querySelectorAll('.rd')[3].ariaLabel"), 'Correo, mañana llega otro sobre')
abre({**V, 'so': s[0], 'cash': s[1], 'x': s[2]}); es('al volver a entrar sigue abierto', st()[0]['a'], True)
# salir justo mientras se abre
abre(V); js("_b.set({so:{n:2,t:3}})"); js("_b.go('sobre')"); quieto(); azar(.99); js("void _b.V.game.toque(0,0)"); espera(500); js("atras()"); p.wait_for_function("_b.view=='menu'&&document.querySelector('.mn.ya')", timeout=60000); s = st(); espera(1500); es('salir mientras se abre no pierde nada', [s[0]['a'], st()[1] == 1000 + s[0]['m'], js("document.getElementById('cash').textContent.replace(/\\./g,'')") == str(s[1])], [True, True, True])
# medianoche con la pantalla del sobre abierta
abre(V); js("_b.set({so:{n:3,t:5}})"); js("_b.go('sobre')"); quieto(); js("_b.skip(1)"); p.wait_for_function(f"_b.S.day!='{T}'", timeout=20000); espera(500); es('a medianoche llega otro', [st()[0], js("_b.view")], [NUEVO, 'hoy'])
print('SOBRE:', 'todo bien' if not fallos else 'FALLA ' + ', '.join(fallos))
