# La estrella de la portada y la nota, con toques de verdad.  python3 tools/prueba.py /tmp maletas "exec(open('tools/pruebas/nota.py').read())" 360 780
fallos = []
def es(n, a, b): print(('bien ' if a == b else 'MAL  ') + n, a, '' if a == b else f'(tenía que ser {b})', flush=True); fallos.append(n) if a != b else None
def toca(s, fx=.5): r = js(f"(r=>[r.left,r.top,r.width,r.height])(document.querySelector('{s}').getBoundingClientRect())"); p.mouse.click(r[0] + r[2] * fx, r[1] + r[3] / 2)
encima = lambda s: js(f"(()=>{{const b=document.querySelector('{s}'),r=b.getBoundingClientRect(),e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return b.contains(e)}})()")
abierta = "!!document.querySelector('dialog[open]')"
js("_b.set({played:2});_b.go('hoy')"); p.wait_for_selector('.nt', timeout=90000); p.wait_for_selector('.pt.ya', timeout=90000); espera(1500); foto('nota_estrella')
for s in ('.nt', '#back', '#mute'): es('nada tapa ' + s, encima(s), True)
toca('.nt'); espera(900); es('la estrella abre la nota', js(abierta), True)
toca('.mr', .45); p.fill('#sheet textarea', 'Prueba'); espera(900); foto('nota_puesta'); es('marca un 5', js("document.querySelector('.mr').getAttribute('aria-valuenow')"), '5')
toca('#sheet .cta .go'); espera(1200); es('se cierra al guardar', js(abierta), False)
es('queda guardada', js("(s=>[s.q,s.qt,s.env.length].join())(JSON.parse(localStorage.bankrupt))"), '5,Prueba,1')
p.wait_for_selector('.nt', timeout=90000); espera(1500); toca('.nt'); espera(900); es('al volver a abrirla sigue ahí', js("document.querySelector('#sheet textarea').value"), 'Prueba'); toca('#sheet .x'); espera(500)
toca('#back'); espera(1500); es('la flecha vuelve al menú', js("_b.view"), 'menu')
print('NOTA:', 'todo bien' if not fallos else 'FALLA ' + ', '.join(fallos))
