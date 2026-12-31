# La entrada y el menú.  MENU=larga python3 tools/prueba.py /tmp gota "exec(open('tools/pruebas/menu.py').read())"
# Entrada entera, saltarla, la corta de la segunda vez, ir y volver de cada sitio, atrás, palanca, arruinado y medianoche.
import json
fallos = []; T = js("_b.S.day")
def es(n, a, b): print(('bien ' if a == b else 'MAL  ') + n, a, '' if a == b else f'(tenía que ser {b})', flush=True); fallos.append(n) if a != b else None
ya = lambda t=240000: p.wait_for_function("_b.view=='menu'&&_b.V.game&&_b.V.game.id=='entrada'&&_b.V.game.acabada&&_b.V.game.lab.zoom<.005&&document.querySelector('.mn.ya')&&!document.querySelector('.carga')", timeout=t); tl = lambda: js("_b.V.game.lab.tl")
es('la primera vez del día sale entera', [js("_b.view"), tl() < 11, js("_b.S.ent")], ['menu', True, T]); p.wait_for_function("_b.V.game.lab.tl>4", timeout=120000); es('hasta el final no se puede elegir', js("getComputedStyle(document.querySelector('.rd')).pointerEvents"), 'none')
p.mouse.click(200, 380); espera(400); es('un toque la salta', tl() > 15, True); ya(); js("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
q = [js("(b=>{const r=b.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom].map(Math.round)})(document.querySelectorAll('.rd')[%d])" % i) for i in range(5)]; W, H = p.viewport_size['width'], p.viewport_size['height']; es('los cinco rodillos caben y se dejan tocar', all(a >= 0 and b >= 0 and c <= W and d <= H and d - b >= 44 for a, b, c, d in q) and all(q[i][3] <= q[i + 1][1] + 1 for i in range(4)), True)
for i, (v, g) in enumerate((('hoy', 'gota'), ('banco', 'boveda'), ('racha', 'racha'), ('sobre', 'sobre'), ('juegos', 'entrada'))):
    x0, y0, x1, y1 = q[i]; p.mouse.click((x0 + x1) / 2, (y0 + y1) / 2); p.wait_for_function(f"_b.view=='{v}'&&_b.V.game&&_b.V.game.id=='{g}'&&!document.querySelector('.carga')", timeout=90000); espera(300); es(f'{v}: atrás vuelve al menú', js("atras()"), True); ya(); espera(700)
es('atrás en el menú sale de la app', js("atras()"), False); js("_b.V.game.palanca()"); espera(300); p.wait_for_function("!_b.V.game.lab.girando", timeout=60000); es('la palanca gira y vuelve', js("_b.V.game.lab.rod.map(r=>Math.abs(r.m.uniforms.rot.value)<.02).every(Boolean)"), True)
js("_b.enter(false)"); p.wait_for_function("_b.view=='play'&&_b.V.game&&_b.V.game.id=='gota'", timeout=60000); espera(500); js("atras()"); p.wait_for_function("_b.view=='hoy'", timeout=20000); es('de la mesa se vuelve al juego del día', js("_b.view"), 'hoy')
js("_b.set({cash:0,bust:true,safe:0,played:4})"); js("_b.go('menu')"); espera(500); ya(); es('arruinado, el menú lo dice', js("_b.V.game.ruina"), True); js("_b.skip(1)"); p.wait_for_function(f"_b.S.day!='{T}'", timeout=20000); espera(300); es('a medianoche giran los rodillos', [js("_b.view"), tl() < 16], ['menu', True]); ya(); es('y el banco vuelve a estar en pie', js("_b.V.game.ruina"), False)
p.reload(); p.wait_for_function("document.getElementById('load').classList.contains('off')&&window._b&&_b.V.game", timeout=90000); espera(300); es('la segunda vez del día sale la corta', tl() >= 10, True); ya()
print('MENU:', 'todo bien' if not fallos else 'FALLA ' + ', '.join(fallos))
