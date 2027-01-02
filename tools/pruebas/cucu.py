# Una jugada de Cucú foto a foto, con el resultado puesto.  DPR=1 python3 tools/prueba.py /tmp cucu "exec(open('tools/pruebas/cucu.py').read())" 411 860
# a: la primera llamada; b: la segunda. Cada lista va en el orden de las puertas (arriba, medio izquierda, medio derecha, abajo izquierda, abajo derecha)
import json as _j
A = _j.loads(os.environ.get('A', '[6,2,1,2,0]')); B = _j.loads(os.environ.get('B', '[2,2,2,2,2]')); js("_b.enter(false)"); p.wait_for_function("_b.V.game.ready&&document.querySelector('#act .go')", timeout=90000); espera(1500)
js(f"_b.V.game.truco={{a:{A},b:{B}}}"); _n = int(os.environ.get('N', 12)); _t = lambda c: js(f"(()=>{{const b=document.querySelector('{c}');b&&b.click()}})()")
pelicula('j', 1000 * _n, 1000, paso=40, antes="document.querySelector('#act .go').click()"); print(js("document.getElementById('dock').innerText"))
pelicula('k', 1000 * _n, 1000, paso=40, antes="document.querySelectorAll('#act button')[1].click()"); print(js("document.getElementById('dock').innerText"))
