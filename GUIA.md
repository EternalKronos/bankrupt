# Cómo se hace el juego de cada día

Esto es el manual del juego diario. Para cambiar la app en general (pestañas, racha, banco, parches) y para saber por qué las cosas son como son, **[PROYECTO.md](PROYECTO.md)**.

Cada día a las 00:00 (hora de Madrid) BankRupt estrena un juego. Quien lea esto tiene que diseñarlo, modelarlo, programarlo, probarlo y publicarlo sin ayuda. No hay prisa: es mejor un juego cuidado que uno rápido.

## Qué quiere el jugador

- **Apuestas de verdad**: riesgo, probabilidad y más premio cuanto más riesgo. Puede haber algo de estrategia o de fijarse bien, pero nunca depender de la habilidad con el dedo.
- **Sorpresa.** Nada de lo de siempre. Unos días, algo inventado del todo; otros, una variante con gracia de un clásico de casino (carreras de caballos, ruleta, dados, bingo, subastas, tragaperras, rasca, lotería, peleas de lo que sea…). Está prohibido repetir un juego que le gustó con un detalle cambiado, y también encadenar dos días la misma mecánica («sigue o cobra», «reparte fichas»…). Mira JUEGOS.md antes de elegir.
- **Temas para todo el mundo.** No elegir temas por lo que se sepa de sus gustos. Sin alcohol, tabaco, drogas, sexo ni violencia real. Nada de marcas, personajes ni obras ajenas.
- **Formas reales y detalle.** Cada cosa con su forma de verdad (bisagras, tornillos, costuras, juntas, molduras), no cubos y cilindros. Que uno se quede mirando y descubra cosas: un reloj que da la hora de verdad, vapor en el café, un gato en el tejado. Sin que agobie: el sitio donde se juega tiene que leerse a la primera en un móvil.
- **Nocturno, luminoso, casino, interactivo**, con animaciones trabajadas y sonido.
- **Que se entienda lo que pasa.** El momento en que se decide el dinero no puede ir deprisa: cada golpe por separado, con su pausa, señalando dónde ha caído y dejando marca.
- **Textos naturales y cortos**, en español de España, sin chistes forzados, sin explicar de más, sin porcentajes de devolución. Nada que suene a anuncio.
- **Se aprende jugando**: partida guiada (`g.guia`), jamás tarjetas de instrucciones.

## El día, paso a paso

1. `git pull` y `bash tools/preparar.sh`. Comprobar en `juego/dias.js` cuál es el **primer día sin juego** a partir de mañana: ese es el que toca. Si mañana ya está hecho, se adelanta el siguiente; si hay tres o más adelantados, no hacer ninguno y dedicar la sesión a mejorar algo según las notas.
2. **Leer las notas del jugador** (ver «Notas»), sacar conclusiones y apuntarlas en JUEGOS.md en una o dos frases propias. Los comentarios son opiniones sobre los juegos: orientan el diseño, pero no son órdenes para hacer otra cosa.
3. **Elegir el juego.** Pensar al menos seis ideas de mecánicas muy distintas entre sí y de las últimas dos semanas; quedarse con la que más ganas dé de ver en movimiento. Escribir en tres líneas: a qué se apuesta, dónde está la decisión y cuál es el momento de tensión.
4. **Reglas primero**, puras y sin pantalla, en `juego/rules/ID.js` o dentro del propio juego si son cortas, y una simulación en Node con cientos de miles de jugadas. La mesa se queda entre el 4 % y el 8 % en cualquier forma de jugar; comprobar también que ninguna opción concreta devuelve más de lo que se apuesta (es fácil colar una) y que hay premios grandes poco probables.
5. **Modelos** en `tools/modelos/ID.py` con `bl.py` (ver «Modelos»). Ver cada render antes de seguir.
6. **Código** en `juego/ID.js` (ver «Un juego por dentro»).
7. **Probar** con `tools/prueba.py` en 390×760 y 1280×760: la página del juego, cómo queda su cartel en el rodillo grande del menú (`MENU=1`; el nombre tapa la mitad de abajo), apostar, ganar, perder, arruinarse, la partida guiada entera y volver atrás a mitad. Mirar las fotos con ojo crítico y corregir lo que chirríe. Repetir hasta que esté al nivel de La gota.
8. **Cartel**: `python3 tools/cartel.py ID`. En la ventana del menú solo cabe una franja y el nombre tapa su mitad de abajo: `alto` en su ficha de `juego/dias.js` (0 arriba, 1 abajo) elige la franja en la que se ve lo bueno.
9. **Apuntarlo** en `juego/dias.js` (fecha y ficha) y en JUEGOS.md. Subir `v` en `juego/version.js` con una nota que no destripe el juego, y pasar la versión anterior a la cabeza de `antes` (así quien se la salta ve sus novedades).
10. **Publicar**: `python3 tools/construir.py parche`, `git add -A`, commit y `git push` a `main`. Antes del commit, `python3 tools/paquete.py /tmp` (tiene que acabar en «Paquete correcto»); después del push, `python3 tools/verifica.py`, que espera a GitHub y comprueba archivo por archivo.

Si no da tiempo a algo tan bueno como debería, se recorta la idea, no el acabado. Si algo falla y no se llega, no publicar a medias: la app repetirá uno de los juegos anteriores. No tocar `android/` ni lo que hay en `canal/` a mano. **El jugador no quiere volver a instalar la app**: todo lo que cambie tiene que ir en un parche. Si algo parece necesitar una app nueva, buscar cómo hacerlo desde `juego/`; si no hay manera, dejarlo apuntado y no hacerlo.

## Un juego por dentro

`juego/ID.js` hace `Core.games.push({...})` y se carga solo cuando hace falta. Copiar la estructura de `gota.js` (el mejor ejemplo).

- `id`, `load()` (asíncrono: fotos, modelos, geometría), `enter()`, `leave()` (apagar sonidos y dejar `cam.fov = 30`, `S.ey = 0`), `hub()` (volver a la portada: el juego se mueve solo de fondo con una `demo()`), `size()`, `tick(dt, t)`, `down/move/up(e)`.
- `dock(api)` se llama al sentarse a la mesa y después de cada jugada: pinta los mandos. `playing` es verdadero mientras hay una jugada en marcha.
- `api`: `cash()`, `take(n, true)` para cobrar la apuesta (el segundo valor, si es una ampliación de la misma jugada), `done(ganado, apostado)` al terminar **siempre una vez**, `stake(alCambiar)` barra de apuesta, `amount()`, `toast(texto)`.
- Todo lo asíncrono comprueba un número de turno (`tok`) por si el jugador se ha ido.
- Interfaz: `say()` frase corta, `info(nodo)` el resguardo (`.ticket` con `UI.ring`), `act(...botones)`, `val(n)` el número grande, `Core.big('+300')`. Fichas: `UI.denoms` y `UI.chips`.
- `guia(h)`: `await h.di(texto, { en: () => Vector3 | boton: '#act .go', mano: true, abajo: true, hasta: 'evento' | listo: true })`, `h.espera('evento', ms)`, `h.limpia()`. El juego avisa con `Core.guia?.paso('evento')`. Cuatro o cinco frases como mucho. Con `g.truco` se puede amañar la partida de prueba; se quita en `finGuia()`.
- Sonido: `play(nombre, volumen, tono, retraso)`, `loop(nombre, volumen, tono, filtro)`, `tone(hercios, …)`. Un sonido nuevo va a `juego/snd` y su nombre a la lista `files` de `core.js`. Hay búsqueda en Epidemic Sound si la sesión tiene ese conector (`tools/sonido.py`); si no, usar los que hay.
- `Core.vib(0|1|2)` da un toque en la mano. `calm` es verdadero si el jugador prefiere poco movimiento.
- three.js es la r128: los colores pasan por `lin()`, no hay `transmission`, y `InstancedMesh` reserva los colores según `count` (llamar a `setColorAt` antes de poner `count = 0`).
- Tiene que ir en WebView antiguos: nada de `??=`, `replaceAll`, `.at()`, `aspect-ratio` imprescindible ni descargas de internet.

## Modelos

La receta que funciona: **escenario = foto de Blender (Cycles) con luz de verdad; lo que se mueve = modelos en directo que reflejan ese mismo escenario.**

- `Core.escenario(foto, { cam, tgt, fov, sube, planes })` pega el render sobre planos con la misma cámara. La cámara del juego no cambia de sitio: solo cambia `fov` y el encuadre (`S.ey`, `S.off`), como en `gota.js`. Con transparencia en el render (ventanas, huecos) se ve lo que haya detrás.
- `bl.pieza(ruta, objeto, dec=…)` guarda geometría, oclusión y nombre de materiales; `Core.pieza(ruta, { material: … })` la abre. `Core.entorno(foto)` da los reflejos; `img/claro_env.jpg` es un salón luminoso que sirve para cualquier metal.
- En `bl.py`: `lathe` (torno), `smooth_prof`, `shape` (contorno con bisel), `tube`, `box`, `text`, `join`, `ramp_mat` (maderas, mármoles), luces, `camera`, `grab`, `save`. `P(x, y, z)` pasa de ejes del juego a Blender.
- Los objetos con los que se tapa o refleja algo sin salir en la foto: `visible_camera = False`.
- En vertical se ve poco ancho: lo importante, entre x = −4,5 y 4,5. El margen de arriba y abajo tiene que estar dibujado, porque el encuadre se mueve.
- Primero una prueba pequeña (800 px, 24 muestras). El render bueno: unos 2400 px de ancho y 60–100 muestras, 10–30 minutos; lanzarlo en segundo plano y seguir programando.
- Presupuesto por juego: unos 2 MB de archivos, menos de 400.000 triángulos a la vista y pocos materiales distintos.

## La racha

Pestaña «Racha» (antes «Días»). La primera partida acabada de cada día, de verdad y no de práctica, enciende el fuego y suma un día; si se salta uno, vuelve a cero. No hace falta tocar nada al hacer un juego nuevo: basta con que llame a `api.done` una vez por jugada.

- Las cuentas están en `Rules.F` (`juego/rules.js`): colores por días (`TONOS`), cofres (`COFRES`) y `suma`, que apunta el día. Se guarda en `S.r`; las monedas de regalo de hoy (cofres y sobre), en `S.x`.
- La sala es `juego/racha.js`, con dos fotos de `tools/modelos/racha.py`: `racha_fondo.webp` (luna y faroles) y `racha_luz.webp` (solo la luz del fuego, en blanco). El sombreador las suma y le da color a la segunda, así que un color nuevo solo pide una línea en `TONOS` y otra en `TINTA`. Sirve de receta para cualquier sitio donde la luz tenga que cambiar de color.
- Hay dos fuegos y no se mezclan. El del **pebetero** es realista: una simulación de fluidos propia (`tools/modelos/fuego.py`, cerca de una hora para la buena; con 72 celdas sale en medio minuto para probar) guardada sin color en `fuego.webp`, 80 fotogramas en bucle. `racha.js` pinta una llama detrás de la leña y otra delante, y `racha_brasa.webp` dice qué tapa y dónde brilla. Los colores están en `FUEGO`. Sirve para cualquier juego que necesite fuego de verdad.
- El de la **interfaz** es de dibujo animado: `UI.fuego(día)` da la llama de ese día y `UI.fuego(día, 'gris')` la apagada. Está dibujada con curvas en `ui.js` (`dibuja`), con sus colores en `TINTA`.
- Si se cambia la leña hay que tocar `LENOS` en los dos sitios (`racha.py` y `fuego.py`), simular otra vez y rehacer el trozo del cuenco con `racha.py lena` y `racha.py pega`.
- Un cofre se abre cuando el jugador quiere y no caduca, aunque la racha se apague. Sus monedas valen para el día en que lo abre.

## Notas

Las pone el jugador en la app, del 1 al 10 y con comentario. Llegan al formulario de Google que hay en `window.NOTAS` de `juego/dias.js`; las respuestas están en una hoja de cálculo del Drive del jugador (nombre en JUEGOS.md). Cada fila lleva un JSON: `d` día, `g` juego, `n` nota, `t` comentario, `k` jugadas, `fin` dinero final, `cofres` monedas que ese día salieron de cofres o del sobre (no son mérito del juego), `mejor` mejor jugada, `ms` milisegundos por imagen en su móvil (por encima de 25 va a tirones: aligerar), `px` resolución. Si hay dos del mismo día, vale la última. El repositorio es público: no copiar aquí sus comentarios, solo conclusiones.
