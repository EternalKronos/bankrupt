# La portada de un juego.  MENU=1 python3 tools/prueba.py /tmp filo "exec(open('tools/pruebas/portada.py').read())"
# Entrar por la ventana del menú, tocar el título, jugar, volver, salir a mitad, arruinado, y entrar a la mesa desde otra pantalla.
fallos = []
def es(n, a, b): print(('bien ' if a == b else 'MAL  ') + n, a, '' if a == b else f'(tenía que ser {b})', flush=True); fallos.append(n) if a != b else None
def hasta(c, t=90000):
    for _ in range(t // 300):
        if js(f'!!({c})'): return True
        espera(300)
    return False
menu = "_b.view=='menu'&&_b.V.game&&_b.V.game.id=='entrada'&&_b.V.game.acabada&&document.querySelector('.mn.ya')&&!document.querySelector('.carga')"; lista = f"_b.view=='hoy'&&_b.V.game&&_b.V.game.id=='{juego}'&&document.querySelector('.pt.ya')&&(!_b.V.game.port||_b.V.game.port.modo=='quieto')"; modo = lambda: js("_b.V.game.port?_b.V.game.port.modo:'sin portada'")
es('el menú está', hasta(menu), True); es('el juego se prepara solo mientras se mira el menú', hasta(f"_b.Core.games.find(g=>g.id=='{juego}')?.caliente"), True)
js("document.querySelectorAll('.rd')[0].click()"); es('por la ventana se llega a la portada con el título ya puesto', hasta(lista), True); espera(3500)
es('no queda resto del paso', js("[document.getElementById('gl').style.transform,!!document.querySelector('#paso:not([hidden])'),_b.Core.capa.on].join()"), ',false,true')
es('no hay textos de más', js("[...document.querySelectorAll('#app *')].filter(e=>e.offsetParent&&!e.children.length&&e.textContent.trim()&&getComputedStyle(e).opacity>0&&parseFloat(getComputedStyle(e).fontSize)>6&&e.id!='toast').map(e=>e.textContent.trim()).join('|')"), '')
bj = js("(r=>[r.left,r.top,r.right,r.bottom].map(Math.round))(document.querySelector('.jg').getBoundingClientRect())"); es('el botón cabe y se deja tocar', bj[0] > 0 and bj[2] < w and bj[3] <= h and bj[3] - bj[1] > 56, True)
for y in (.2, .3, .4, .5, .6): p.mouse.click(w * .42, h * y); espera(120)
espera(900); es('tocar el título no rompe nada', modo(), 'quieto'); p.mouse.click((bj[0] + bj[2]) / 2, (bj[1] + bj[3]) / 2); es('el botón lleva a la mesa', hasta("_b.view=='play'"), True); espera(9000); es('el título se ha ido', hasta("!_b.V.game.port||_b.V.game.port.modo=='fuera'"), True); es('en la mesa el botón no está', js("_b.Core.capa.on"), False); foto('portada_mesa')
js("atras()"); es('atrás vuelve a la portada', hasta(lista), True); js("document.querySelector('.jg').click()"); espera(500); js("atras()"); espera(200); es('salir a mitad lleva al menú', hasta(menu), True)
js("_b.enter(false)"); es('se puede entrar sin pasar por la portada', hasta("_b.view=='play'"), True); espera(2500); es('y no hay título en la mesa', modo(), 'fuera'); js("atras()"); hasta(lista)
js("_b.set({cash:0,bust:true,safe:0,played:4});_b.go('menu')"); hasta(menu); js("document.querySelectorAll('.rd')[0].click()"); es('arruinado también se entra', hasta(lista), True); espera(2500); foto('portada_ruina'); js("document.querySelector('.jg').click()"); es('y se practica', hasta("_b.view=='play'"), True); espera(600); es('con dinero de mentira', js("document.getElementById('mode').textContent"), 'Práctica'); js("atras()"); hasta(lista); js("atras()"); es('y se vuelve al menú por la ventana', hasta(menu), True)
print('PORTADA:', 'todo bien' if not fallos else 'FALLA ' + ', '.join(fallos))
