# BankRupt por dentro

Lo que hace falta saber para seguir trabajando desde cualquier sesión. Última puesta al día: 31 de diciembre de 2026, versión 11.

## Qué es

Cada día a las 00:00 (hora de Madrid) sale un juego de apuestas distinto. Se empieza con 1.000 monedas ficticias y hay todo el día para hacer la mayor fortuna posible con ese juego. A medianoche se cierra la cuenta y se vuelve a 1.000. No hay dinero real en ningún sitio ni se puede comprar nada.

## Lo que quiere el jugador (y no hay que volver a preguntarle)

- **Azar primero.** Riesgo, probabilidad y más premio cuanto más riesgo. Estrategia sí; habilidad con el dedo, no.
- **Nada sencillo ni conocido.** Juegos que no se le ocurrirían a nadie y, algunos días, una variante con gracia de un clásico de casino. No repetir el esquema de uno anterior con otro decorado, aunque le haya gustado.
- **Temas para todo el mundo**, no elegidos por lo que se sepa de sus aficiones.
- **Aspecto:** nocturno, luminoso, de casino, 3D con animaciones trabajadas. Cada objeto con su forma real y sus detalles, en los minijuegos y en la interfaz. Que uno se quede embobado mirando, sin que agobie. Lo que más le molesta es que parezca hecho por una IA: genérico, plano, «un conjunto de figuras geométricas».
- **Textos** cortos y naturales, sin chistes forzados, sin explicar de más, sin estadísticas de devolución.
- **Interfaz completa** alrededor del juego; las fichas de información, elaboradas, no una caja con texto.
- **Aprender jugando** o viendo una partida paso a paso. Nunca tarjetas.
- **Notas del 1 al 10 con comentario** que lleguen solas a quien hace los juegos, y que se aprenda de ellas.
- **Todo por parches.** No quiere volver a instalar la app.
- **Sin prisa.** Prefiere algo lento y muy cuidado a algo rápido.
- **Racha:** acabar una partida al día enciende el fuego y suma; un día sin jugar la apaga y vuelve a cero; el color cambia con los días; hay recompensas como monedas. Fuego realista en el pebetero y de dibujo animado, bonito y currado, en el resto.

- **Entrada y menú:** al abrir la app no se cae directamente en el juego del día. Hay una animación de entrada muy trabajada (se inspira en cómo reciben Balatro o Stardew Valley, no en su aspecto) que avanza por un casino hasta el fondo, y allí aparece un menú de verdad: juego del día, banco, racha, correo y juegos.
- **Sobre del día:** al estilo de los premios que se golpean en otros juegos: se le va dando y cada toque puede mejorarlo de nivel o abrirlo. Uno al día. Por ahora da monedas para ese mismo día; más adelante quiere protectores de racha y otras bonificaciones. La apertura tiene que ser de lo más cuidado del juego: que se raje de verdad, que suene bien, que dé gusto.

## Empezar en una sesión nueva

1. Conseguir el repositorio **con permiso de escritura** (en Claude: herramienta `add_repo`, owner `EternalKronos`, repo `bankrupt`, access `push`) y clonarlo como diga. Leer este archivo.
2. `bash tools/preparar.sh`. La primera vez tarda unos minutos y acaba con una foto de prueba en `/tmp/prueba_ok.png`.
3. Trabajar en `juego/`, probar, publicar (abajo) y dejar este archivo al día.

**Convivencia:** una tarea automática trabaja aquí cada madrugada desde las 4:24 y publica en `main`. Hacer `git pull` al empezar y `git pull --rebase` justo antes de publicar. Si las dos partes han sacado la misma versión: quedarse con el `canal/` del servidor (`git checkout origin/main -- canal`), subir `v` a la siguiente en `juego/version.js` y repetir `construir.py parche`.

## Mapa

| Sitio | Qué hay |
|---|---|
| `juego/` | Todo lo que ve el jugador. Páginas sueltas, sin empaquetador; three.js r128 |
| `juego/dias.js` | Qué juego toca cada día, ficha de cada juego y dirección del formulario de notas |
| `juego/version.js` | Número de versión y novedades que salen al actualizar |
| `juego/core.js` | Lo común: imagen, cámara, tiempo, sonido, chispas, botones, `escenario`, `pieza`, `entorno` |
| `juego/ui.js` | Dibujos de la interfaz: billete, fichas, carteles, gráfico, llama de dibujo animado |
| `juego/main.js` | Pestañas (`pages`), partida guardada (`S`), entrar y salir, notas, guía, novedades, puente con la app |
| `juego/rules.js` | Cuentas puras sin pantalla: `D` Dominó, `P` Pararrayos, `G` La gota, `A` Al filo, `F` racha, `O` sobre |
| `juego/domino.js`, `pararrayos.js`, `gota.js`, `filo.js` | Los juegos. `gota.js` es el mejor ejemplo; `filo.js`, el de personajes que se mueven |
| `juego/entrada.js` | La entrada por el casino y el menú de la tragaperras |
| `juego/boveda.js`, `racha.js`, `sobre.js` | La caja fuerte, el templo del fuego y la estafeta del sobre: escenas con la misma forma que un juego |
| `juego/img`, `juego/snd` | Escenarios renderizados, modelos `.pza`, sonidos |
| `tools/modelos/` | Los guiones de Blender que hacen todo lo de `img` (`bl.py` es la biblioteca) y la simulación de fuego |
| `tools/` | Construir, probar, juntar fotos, comprobar lo publicado, recortar sonidos, hacer carteles |
| `canal/` | Lo que baja la app. Lo escribe `construir.py`; nunca a mano |
| `android/` | La app 1.1. No se toca |

## Cómo llegan los cambios al móvil

La app 1.1 mira `canal/canal.json` al arrancar y al volver a ella si han pasado quince minutos. `piezas` dice la última versión y apunta a `vN.json`, una lista de archivos con su sha256. Baja solo los que no tiene, los comprueba y sale el aviso «Hay un parche nuevo · Aplicar». Si una versión no consigue arrancar tres veces seguidas, vuelve sola a la anterior. GitHub guarda copia unos cinco minutos, así que no es inmediato.

La app solo carga archivos propios: nada de internet dentro del juego. Las notas son la excepción y salen por el puente nativo, que solo acepta formularios de Google. La entrada `juego` del canal es para la app 1.0 y se deja como está.

**Publicar:** subir `v` y escribir dos o tres novedades cortas en `version.js`, pasando la versión anterior a `antes` → `python3 tools/construir.py parche` → `python3 tools/paquete.py /tmp` → commit → `git pull --rebase` → `git push` → `python3 tools/verifica.py`. Si hay que rehacer un parche que aún no se ha subido: `git checkout -- canal && git clean -fdq canal` y otra vez.

## Partida guardada

`localStorage.bankrupt`, siempre a través de `clean()` en `main.js`, que aguanta partidas viejas o estropeadas. **Un campo nuevo tiene que entrar en `clean()`** (si no, se borra al abrir) y, si es del día, reiniciarse en `roll()`.

`day` y `g` día y juego de hoy · `cash` para jugar · `safe` guardado en la caja · `played` jugadas · `bust` arruinado · `log` evolución del dinero · `best` mejor jugada · `x` monedas que hoy han salido de regalos (cofres y sobre) · `so` sobre de hoy (`n` nivel 0–5, `t` toques, `a` abierto, `k` clase de premio, `m` cuánto) · `hist` últimos 120 días · `r` racha (`n` días, `d` último, `ini` primero, `max` récord, `v` último visto encender, `pend` cofres sin abrir) · `q`, `qt`, `env` nota, comentario y notas por enviar · `gs` totales por juego · `ent` último día que se vio la entrada larga · `seen` juegos aprendidos · `ver` última versión vista.

## Las secciones

No hay barra de pestañas. Se entra al **menú** (`go('menu')`) y desde ahí a cada sección; la flecha de arriba, el logotipo y el botón de atrás del móvil vuelven al menú, y de una partida se vuelve a la página del juego. Tocar el dinero de arriba lleva al Banco. Cambiar de escena siempre va con un fundido: `open()` de `main.js`, no `Core.open` a pelo.

- **Juego de hoy** (`hoy`): el juego del día moviéndose de fondo, billete con el dinero, telón del de mañana, chip de la racha y nota; si uno se arruina con el sobre sin abrir, también sale el sobre. `--hy` es dónde empieza el título: el velo oscuro lo sigue para que el texto se lea siempre.
- **Banco:** cámara acorazada. Lo que se guarda ya no se pierde, pero ese día no se puede volver a jugar. Se gira el volante para guardar.
- **Racha:** templo con el fuego, camino de cofres, calendario de llamas y ficha de cada día. Detalles en GUIA.md, «La racha».
- **Juegos:** los que han salido, para practicar sin dinero. La versión sale abajo.

- **Correo** (`sobre`): el sobre del día.

Encajar la escena con la página es cosa de `V.inset()`: cada sección dice cuánto espacio libre deja. `#shade` es el velo oscuro de cada una (`#app[data-view=…] #shade` en `style.css`).

## La entrada y el menú

- **Qué pasa:** cae una moneda ante las puertas, entra rodando y la cámara la sigue por la nave; cada golpe de la música enciende una lámpara; salta en silencio, se mete en la ranura, baja la palanca, y los rodillos se paran de abajo arriba formando el menú. Con el último golpe se descuelga medio cartel. La larga sale la primera vez de cada día; después, la corta (desde la ranura). Un toque la salta. En «Juegos» hay un «Ver la entrada».
- **Un solo reloj:** `tl`, casado con la música. `TM` tiene los segundos de cada golpe de `m_intro.mp3`; si se cambia la música, se miden otra vez y se cambian ahí. Casi todo se calcula a partir de `tl`, así que saltar es adelantarlo.
- **La nave** es un tramo de 8 unidades repetido cinco veces (los impares, reflejados), con la luz calculada en Blender y guardada en tres capas: la de su lámpara, la del tramo de atrás y la del de delante. Por eso se encienden de una en una con el resplandor que toca. Lo grande lleva mapa de luz (`casino_luz.webp`; `casino_luzf.webp` es la del último tramo, donde la tercera capa es la de la máquina) y lo menudo, la luz en los vértices (`luz0`, `luz1`). Los reflejos salen de `casino_env.jpg` corregidos con la forma de la sala.
- **La fachada y la máquina** son fotos de Blender proyectadas sobre su propia geometría. Encima, en directo: neones, bombillas con su halo, rodillos, palanca, cartel, monedas y cartas.
- **Los rodillos** los rellena `enMenu()` de `main.js` (título, valor, dibujo y a dónde va) y los pinta `cara()` de `entrada.js`. El de arriba usa el cartel del juego de hoy (`img/ID_cartel.webp`). Encima de cada uno hay un botón de verdad, invisible, que lo sigue. Hay cinco ventanas; una sección más pide cambiar `VENT` aquí y en `casino.py` y volver a hacer la foto.
- **Arruinado:** la máquina se queda a media luz y el cartel parpadea (`g.ruina`).
- **Rehacerlo:** `casino_arte.py` (alfombra, mármol, papel, madera, tapete) y `casino.py`: `prueba CÁMARA` para verlo rápido, `luz 96 1280` (40 minutos), `piezas`, `env`, `fondo 72 1250` y `puerta 56 1250` (más de media hora entre las dos) y `pega`. Los originales quedan en `~/m/cas_*`.

## El sobre

- **Cuentas** en `Rules.O`: `TOQUE` (probabilidad de subir y de abrirse por nivel; lo que falta es que aguante; el primer toque nunca lo abre) y `PREMIOS`. `node tools/pruebas/cuentas_sobre.js` dice cómo queda el reparto: papel 20 %, esmeralda 31, zafiro 23, amatista 15, rubí 7,5 y oro 3; de media unas 670 monedas, y la mitad de los días menos de 250.
- **Se decide y se guarda en cada toque**, antes de la animación, y las monedas se abonan en el momento de abrirse. Cerrar la app no sirve para repetir ni hace perder nada.
- **Añadir otro premio** (un protector de racha, por ejemplo): una línea en `Rules.O.PREMIOS` del nivel que toque con su `k` y su peso `p`; su efecto en `PREMIA` de `main.js`; su dibujo del vale en `CENTRO` de `sobre.js`; y en `cae()` de `pages.sobre` lo que se enseña si no son monedas.
- **Cómo está hecho:** cuatro hojas (delante y detrás, cuerpo y tira de arriba) que se doblan en el sombreador con `def()`: hinchado, golpe del dedo, onda, boca que se abre y tira que se enrolla. `jag()` es por dónde se rasga. Al subir de nivel hay dos sobres y cada uno descarta su lado de un círculo que crece. El papel de cada nivel (color, relieve y metal) lo hace `tools/modelos/sobre_arte.py`; la estafeta y los lacres, `sobre.py`; las miniaturas de la portada, `sobre_mini.py`. El dorso lleva el matasellos con la fecha del día.

## Decisiones y por qué

- **Escenario renderizado en Blender y encima lo que se mueve en directo.** Es lo que dio el salto de «figuras geométricas» a algo con luz de verdad, y va fluido en el móvil.
- **Una luz que cambia de color** (la racha): dos fotos del mismo sitio, una con la luz fija y otra solo con la que cambia, en blanco. Se suman en el juego.
- **Fuego realista:** simulación de fluidos propia sumada de frente y guardada sin color en una tira de 80 fotogramas. El simulador que trae Blender no funciona en el módulo de Python que se instala aquí.
- **Los cofres no caducan** aunque se pierda la racha, y sus monedas valen el día en que se abren. Así pueden rescatar un día de ruina. Decisión de quien programa, contada al jugador; puede cambiar.
- **Objetos pintados con numpy** (`filo_juguetes.py`): se despliega el juguete entero en una textura, se hornea la posición de cada punto y la pintura son dibujos en 3D (manchas, ojos, letras). Es lo que da más detalle por menos peso: unos 100 KB por juguete.
- **Practicar no cuenta** ni para el dinero ni para la racha.
- **La mesa se queda entre el 4 % y el 8 %** y no se dice en ningún sitio.
- **Pararrayos y Dominó se conservan** aunque el primero tenga pegas: salen en la pestaña Juegos.

## Trampas conocidas

- WebView viejos: nada de `??=`, `replaceAll`, `.at()`, `aspect-ratio` imprescindible, ni propiedades sueltas `scale:` o `rotate:`. `construir.py` traduce `inset:`.
- three.js r128: colores por `lin()`; en `InstancedMesh`, llamar a `setColorAt` antes de poner `count = 0`; `setViewOffset` manda sobre el aspecto de la cámara.
- Una escena con transparencia encima del cielo: el fondo va opaco con mezcla a medida (`CustomBlending`), o los objetos sólidos se pintan antes y desaparecen.
- Los colores de un sombreador propio salen tal cual a la pantalla; los materiales normales pasan por conversión.
- `bl.at()` coloca, pero la matriz no se actualiza hasta `bpy.context.view_layer.update()`: llamarlo antes de mover un grupo.
- El sombreado por vértices (`pieza`) ennegrece tablas y cajas con pocos vértices en rincones: subdividir o bajar su peso en el material.
- Los nombres de clase de CSS son cortos y chocan: buscar antes de estrenar uno.
- Las pruebas van sin tarjeta gráfica: todo es entre diez y veinte veces más lento que en el móvil. Esperar con `wait_for_function`, no con tiempos fijos.
- Pintar en un `WebGLRenderTarget` tiene 16 bits de profundidad: superficies muy juntas salen en zigzag. Acercar `near` y `far`.
- Una animación de la web (`animate`) sobre algo que aún no está en la página se queda en su primer fotograma.
- `requestAnimationFrame` lento: el tiempo que reciben los juegos (`dt`) se recorta a 50 ms; lo que vaya con música tiene que usar `V.raw`.
- En Blender, una malla abierta con las caras del revés recibe la luz por detrás: `orienta()` de `casino.py` las coloca antes de cocer. Las curvas convertidas traen las tapas sueltas.
- El oro no tiene luz difusa: para cocer se le quita lo metálico (`difuso()`).
- Una simulación con premios de x100 necesita muchísimas partidas: mirar el margen de error antes de tocar los pagos.
- Al hornear la oclusión de una pieza no puede haber otra cerca: sale con manchas negras. Y si se repite un material, Blender lo llama `.001` y `Core.pieza` no lo encuentra: borrar los anteriores.
- Con el reloj parado (`pelicula`), `js("algoAsync()")` se queda esperando para siempre: `js("void algoAsync()")`.
- La resolución baja sola si el móvil no llega (`S.q` en `core.js`). Cada escena guarda la suya en `nit`; antes, una escena pesada dejaba borrosas a todas las demás. `prisa` en el objeto de la escena dice cuántos segundos aguanta antes de bajarla.

## Probar

- `python3 tools/prueba.py /tmp JUEGO "foto('a')" 390 760` abre la página de un juego (con `MENU=1` delante, el menú; con `MENU=larga` o `MENU=corta`, la entrada); dentro hay `p`, `foto`, `js`, `espera`, y `window._b` da la partida (`_b.set({...})`, `_b.skip(días)`, `_b.go('racha')`, `_b.enter(false)`). `DPR=2` para verlo nítido.
- `pelicula('a', 2000, 150, antes="_b.V.game.toque(0,0)")` para el reloj del juego y saca una foto cada 150 ms de juego, por lento que vaya aquí. Es la manera de ver una animación de verdad.
- `python3 tools/junta.py tira.jpg 800 a.png b.png` para verlas juntas.
- `python3 tools/prueba.py /tmp domino "exec(open('tools/pruebas/racha.py').read())"` repasa la racha entera (unos diez minutos).
- `MENU=larga python3 tools/prueba.py /tmp gota "exec(open('tools/pruebas/menu.py').read())"` repasa la entrada, el menú y las idas y vueltas (cuatro minutos).
- `python3 tools/prueba.py /tmp gota "exec(open('tools/pruebas/sobre.py').read())"` repasa el sobre (dos minutos).
- `node tools/pruebas/cuentas_gota.js` como modelo de simulación de pagos.
- `node tools/pruebas/cuentas_filo.js 20000`: lo calculado y lo que sale, apuesta por apuesta, en cada parada de Al filo.
- `python3 tools/paquete.py /tmp` prueba el paquete final con la partida de alguien que actualiza.
- Mirar siempre 390×760 y 1280×760.

## Lo que no está en el repositorio

- **La llave que firma la app.** Solo haría falta para otra APK. La tiene el jugador en `BankRupt-llave.zip`.
- **Los originales grandes de los renders** (`~/m/*.npy`). `racha.py lena` + `pega` los necesita: volver a sacarlos con `racha.py fondo` (unos 25 minutos con dos núcleos) y `fuego.py simula` (media hora larga).
- **Epidemic Sound:** los efectos se buscan con su conector guardando el resultado en un archivo y se recortan con `tools/sonido.py`.
- **Las notas del jugador:** formulario y hoja de Google (JUEGOS.md dice dónde).
- **La tarea diaria**, en las tareas programadas de Claude de la cuenta del jugador: «BankRupt: juego de cada día», 4:24. Sigue GUIA.md, así que para cambiar cómo trabaja se cambia GUIA.md.

## Historia

- **29 dic 2026.** Empezó como una app de sobres para un amigo. Pasó a ser BankRupt: un juego de apuestas distinto cada día. El primero, Horizonte, dependía de la habilidad y se descartó. Salieron Dominó y Pararrayos con interfaz completa y la app 1.0.
- **30 dic, versión 2.** Todo remodelado con Blender, La gota, cámara acorazada, partida guiada, notas del 1 al 10, parches por piezas y app 1.1 (la 1.0 cortaba el logotipo al abrir).
- **Versión 3.** Las notas se envían solas.
- **Versión 4.** Días pasa a ser Racha: templo, colores, cofres y calendario de llamas.
- **Versión 5.** Fuego simulado con leña y brasas en el pebetero; llama de dibujo animado en la interfaz.
- **Noche del 30.** Este archivo, CLAUDE.md y las herramientas de prueba que solo existían en la sesión donde se hizo todo.

- **31 dic, versión 6.** El sobre del día.
- **31 dic, versiones 7 a 10.** Entrada por el casino y menú en la tragaperras; se va la barra de pestañas.
- **31 dic, versión 11.** Al filo, el juego del 1 de enero. El primero de la tarea automática.

## Pendiente y sin comprobar

- **Entrada y menú en un móvil de verdad:** fluidez del recorrido, que la música empiece a la vez que la imagen y volumen de cada cosa.
- **Idea propuesta y sin contestar:** una fortuna que no se pierda a medianoche y con la que ir restaurando el casino.
- **Sobres:** protectores de racha y otras bonificaciones, cuando el jugador diga cuáles. Sin comprobar en un móvil: fluidez al subir de nivel (dos sobres a la vez) y volumen de los sonidos.
- **Pararrayos:** bajar el ritmo para que se vea dónde cae cada rayo (nota del 30 dic).
- Racha en un móvil de verdad: fluidez y volumen de los sonidos. El jugador aún no ha dicho nada de las versiones 4 y 5.
- **Al filo** en un móvil de verdad: fluidez (cinco juguetes con sombras en directo), volumen del ruido de la cuerda y si la última cuerda, de uno en uno, se hace larga (hay un botón «Deprisa»).
