# La caja no se vacía a medianoche.  MENU=1 python3 tools/prueba.py /tmp filo "exec(open('tools/pruebas/caja.py').read())"
import json
fallos = []
def es(n, a, b): print(('bien ' if a == b else 'MAL  ') + n, a, '' if a == b else f'(tenía que ser {b})', flush=True); fallos.append(n) if a != b else None
carga = lambda: p.wait_for_function("document.getElementById('load').classList.contains('off')&&window._b&&_b.view=='menu'&&_b.V.game", timeout=240000); T = js("_b.S.day"); R = lambda: js("[_b.S.cash,_b.S.safe,_b.S.sh]")
def pon(o): p.evaluate("o=>{localStorage.setItem('bankrupt',JSON.stringify(o));Storage.prototype.setItem=()=>{}}", o); p.reload(); carga(); espera(300)
def noche():
    d = js("_b.S.day"); js("_b.skip(1)"); p.wait_for_function(f"_b.S.day!='{d}'", timeout=30000); espera(200)
carga(); ayer, ante = js("[1,2].map(k=>{const d=new Date();d.setDate(d.getDate()-k);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')})")
viejo = {'v': 2, 'cash': 1000, 'safe': 0, 'played': 0, 'ver': 999, 'g': 'filo'}; H = [{'d': ante, 'g': 'pararrayos', 'n': 1200, 'k': 4, 'log': [1000, 1200]}, {'d': ayer, 'g': 'gota', 'n': 5000, 'k': 9, 'log': [1000, 5000]}]
pon({**viejo, 'day': T, 'hist': H}); es('se recupera lo de los días cerrados', R(), [1000, 6200, 0]); p.reload(); carga(); es('y solo una vez', R(), [1000, 6200, 0])
js("_b.go('banco')"); p.wait_for_selector('.bi input', state='attached', timeout=90000); espera(1500); foto('caja_antes'); js("(i=>{i.value=50;i.oninput()})(document.querySelector('.bi input'))"); js("document.querySelector('.bi button').click()"); p.wait_for_function("!_b.V.game.playing", timeout=120000); espera(1500); es('guardar 500', R(), [500, 6700, 500]); foto('caja_despues')
js("_b.S.played=1"); noche(); es('a medianoche la caja sigue', R(), [1000, 6700, 0]); es('el día cerrado apunta solo lo suyo', js("_b.S.hist[_b.S.hist.length-1].n"), 1000)
p.reload(); carga(); es('y tras cerrar la app, también', js("_b.S.safe"), 6700)
pon({**viejo, 'day': ayer, 'cash': 300, 'safe': 700, 'played': 3, 'g': 'gota', 'hist': H[:1]}); es('actualizar pasada la medianoche', [R(), js("_b.S.hist.map(h=>h.n)")], [[1000, 1900, 0], [1200, 1000]])
pon({**viejo, 'day': T, 'cash': 0, 'safe': 700, 'played': 3, 'bust': True, 'hist': []}); es('guardado hoy y sin dinero: no es ruina', [R(), js("_b.V.game.ruina")], [[0, 700, 700], False])
js("_b.set({cash:0,sh:0,safe:9000,bust:true,played:2})"); js("_b.go('hoy')"); espera(300); js("_b.go('menu')"); espera(1500); es('arruinado hoy, con ahorros: ruina, y la caja intacta', [js("_b.V.game.ruina"), js("_b.S.safe")], [True, 9000])
print('CAJA:', 'todo bien' if not fallos else 'FALLA ' + ', '.join(fallos))
