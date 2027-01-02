# BankRupt por dentro

Lo que hace falta saber para seguir trabajando desde cualquier sesión. Última puesta al día: 2 de enero de 2027, versión 20.

## Qué es

Cada día a las 00:00 (hora de Madrid) sale un juego de apuestas distinto. Se empieza con 1.000 monedas ficticias y hay todo el día para hacer la mayor fortuna posible con ese juego. A medianoche se cierra la cuenta y se vuelve a 1.000, pero lo guardado en la caja se queda y se va sumando. No hay dinero real en ningún sitio ni se puede comprar nada.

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

- **Entrada y menú:** al abrir la app no se cae directamente en el juego del día. Hay una entrada de cine (se inspira en cómo reciben Balatro o Stardew Valley, no en su aspecto) que recorre un casino siguiendo a la moneda, y al fondo aparece un menú de verdad: juego del día, banco, racha, correo y juegos. La primera versión, un paseo recto en directo, le pareció «hecha rápido por una IA»: por eso ahora es una película calculada.
- **Portada de cada juego:** la pantalla de antes de jugar, con fecha, dinero, explicación, billete y dos botones, le parecía un PowerPoint. Pidió mirar los menús de Balatro, Stardew Valley y otros juegos bien hechos y dejar solo el juego, su título y un botón abajo. Sin subtítulos con información: el dinero se mira en el banco. Quiere sentir que es un juego, con buena música, y que no se pase de una diapositiva a otra.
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
| `juego/rules.js` | Cuentas puras sin pantalla: `D` Dominó, `P` Pararrayos, `G` La gota, `A` Al filo, `U` Sin dueño, `C` Cucú, `F` racha, `O` sobre |
| `juego/portada.js` | La portada de los juegos: botón en 3D, música, orden de entrada y salida, precinto de arruinado y título de serie |
| `juego/domino.js`, `pararrayos.js`, `gota.js`, `filo.js`, `maletas.js`, `cucu.js` | Los juegos. `gota.js` es el mejor ejemplo; `filo.js`, el de personajes que se mueven |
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

`day` y `g` día y juego de hoy · `ent` último día que vio la entrada larga y `peli` qué película era (subir el 2 de `main.js` al estrenar otra) · `cash` para jugar · `safe` todo lo guardado en la caja, no se reinicia nunca · `sh` lo guardado hoy (con `cash` hace el total del día, y decide si hay ruina) · `played` jugadas · `bust` arruinado · `log` evolución del dinero · `best` mejor jugada · `x` monedas que hoy han salido de regalos (cofres y sobre) · `so` sobre de hoy (`n` nivel 0–5, `t` toques, `a` abierto, `k` clase de premio, `m` cuánto) · `hist` últimos 120 días · `r` racha (`n` días, `d` último, `ini` primero, `max` récord, `v` último visto encender, `pend` cofres sin abrir) · `q`, `qt`, `env` nota, comentario y notas por enviar · `gs` totales por juego · `ent` último día que se vio la entrada larga · `seen` juegos aprendidos · `ver` última versión vista.

## Las secciones

No hay barra de pestañas. Se entra al **menú** (`go('menu')`) y desde ahí a cada sección; la flecha de arriba, el logotipo y el botón de atrás del móvil vuelven al menú, y de una partida se vuelve a la página del juego. Tocar el dinero de arriba lleva al Banco. Cambiar de escena va con un fundido (`open()` de `main.js`, no `Core.open` a pelo), menos entre el menú y el juego de hoy, que es un solo movimiento (ver «La portada»).

- **Juego de hoy** (`hoy`): la portada. Solo el título, hecho con cosas del juego, y el botón; una estrella arriba para la nota cuando ya se ha jugado. Aprender sale solo la primera vez y luego está en el `?` de la mesa.
- **Banco:** cámara acorazada. Lo que se guarda se queda para siempre y se suma de un día a otro; no se puede sacar. Se gira el volante para guardar.
- **Racha:** templo con el fuego, camino de cofres, calendario de llamas y ficha de cada día. Detalles en GUIA.md, «La racha».
- **Juegos:** los que han salido, para practicar sin dinero. La versión sale abajo.

- **Correo** (`sobre`): el sobre del día.

Encajar la escena con la página es cosa de `V.inset()`: cada sección dice cuánto espacio libre deja. `#shade` es el velo oscuro de cada una (`#app[data-view=…] #shade` en `style.css`).

## La entrada y el menú

- **Qué pasa.** La primera vez de cada día se ve una película de 17 segundos: la moneda gira en el aire, cae en el mármol y baila de canto, revientan las puertas, entra rodando, pasa junto a la ruleta, se lleva por delante un castillo de naipes a cámara lenta, corre vista desde arriba, salta, se cuela por la ranura y, dentro, su peso suelta los engranajes y cierra un interruptor. Con la chispa se corta a la máquina en directo: sube la luz por los arcos, giran las teclas y se clavan de una en una. El resto del día sale la corta, solo con la máquina. Un toque la salta. En Juegos se puede volver a ver.
- **Lo que pidió:** que parezca real, que juegue con los giros de cámara, que todo gire en torno a la moneda y que nada aparezca o desaparezca porque sí. Las cartas son 52, pesan, caen y se quedan en el suelo. La máquina, los botones y los textos tienen que ser bonitos y dar gusto al tocarlos: nada de placas blancas.
- **La película** es `juego/img/entrada.webm` (VP9, sin sonido) y se pone en un `<video>` encima del 3D. Va en un Blob porque el puente de la app no sirve trozos de archivo. Manda su reloj: `tl = currentTime`, y la música (`m_intro.mp3`, que lleva dentro los efectos de la película) se pega a él corrigiendo un 6 % la velocidad del vídeo cuando se separan. Si el vídeo falla o se atasca, sigue la máquina.
- **El menú** es `juego/entrada.js`: la máquina son fotos de Blender proyectadas sobre su geometría con dos luces (la de la sala y la suya), y encima se mueve lo que se mueve. Hay fotos con teclas y sin ellas: las teclas llevan su trozo de foto pegado, y por eso giran y se hunden. El arco de cristal con burbujas, las bombillas, el tambor de la ventana y el cartel se pintan en directo. Las fotos sin teclas van a 2000 de ancho; las de las teclas y el botón son solo un trozo (`RECT` en `fortuna.py`, repetido en `proy` de `entrada.js`), a más detalle.
- **Las secciones** las rellena `enMenu()` de `main.js`. La ventana grande lleva el cartel del juego de hoy (`img/ID_cartel.webp`). Cada tecla tiene un dibujo que flota (arca, llama, sobre, abanico de carteles) y un marcador con el valor. Encima de cada pieza hay un botón de verdad, invisible, que la sigue. Una sección más pide otra tecla en `fortuna.py` (`TECLAS` en `arte.py`, `SITIO`) y en `TEC` de `entrada.js`, y hacer otra vez las fotos.
- **Los tiempos** están en `TM` (`entrada.js`) y en `T` y `CORTES` (`cine.py`): son los golpes de la canción. Si se cambia uno, hay que cambiar los tres sitios (el tercero es `tools/cine_sonido.py`).

### Rehacer la película

Todo en `tools/modelos/`. Los originales quedan en `~/m`. Además de lo que instala `preparar.sh`, pide `pip install mujoco OpenEXR`.

1. `arte.py baraja`: la baraja. `cine.py castillo`: la física del castillo (`naipes.py`, con MuJoCo; medio minuto). `cine.py fuera`: la luz de la calle. Hace falta también `cas_luz.npz`, que sale de `casino.py luz 96 1280`.
2. `cine.py rueda PLANOS ancho muestras cada carpeta`: los planos van de `A1` a `K`. Para probar, `cine.py rueda F 160 3 6 prev` y `revela.py hoja prev salida.jpg 160 1`: un segundo por imagen. La buena va a **1080 de ancho con 4 o 5 muestras**, los puntos de verdad de un móvil: de medio minuto a tres por imagen (el plano J es el más lento) y unas siete horas en total. Rodar en una copia de `tools` y en una cola que se pueda relanzar: el equipo puede reiniciarse a mitad. La del parche 12 se calculó a 460 y se veía pixelada: no bajar de 1080. Se salta las que ya están hechas.
3. `revela.py video final ../../juego/img/entrada.webm 1040 9000` (1040 y no 1080 porque muchos móviles no descodifican por hardware vídeos de más de 2176 de alto): resplandor, color, grano y vídeo.
4. `tools/cine_sonido.py CANCION CARPETA`: música y efectos.

**Las colisiones se calculan, no se fingen.** Nada se mueve antes de que lo toque algo, y la moneda nunca se hunde ni flota:

- *La caída y los botes* (`cine.py`, `hueco`, `apoyo`, `_lam`): una sola gravedad para caer y para botar; la altura sale del punto del canto que toca el suelo según lo tumbada que vaya.
- *Las puertas* se abren justo cuando el canto llega a la junta (`YP`), y el salto a la máquina sale del choque con el primer escalón (`YS`). En la ranura entra apoyándose en el borde de abajo (`salto`).
- *El castillo* se sostiene solo, por rozamiento (`asienta` lo deja quieto antes de empezar). La moneda sigue su camino por la alfombra (`_fx`) y golpea de verdad las cartas del túnel por el que pasa. Para que reviente y no solo se venga abajo, cada carta golpeada se lleva un empujón extra y se lo pasa, mermado y un instante después, a la siguiente con la que choca (`golpe`, `demora`, `merma`): el golpe se ve subir carta a carta. La semilla (`sem`) está elegida para que las cartas no tapen la moneda desde la cámara del plano F; si se cambia el camino o la cámara hay que volver a buscarla.
- *Dentro* (`mecanismo.py`): cae al raíl, bota, rueda, da en el tope y cae al platillo, con la misma gravedad.

El truco de la velocidad: la luz de la sala está cocida y las paredes brillan con ella, así que solo se calculan de verdad los reflejos, la moneda y las cartas. `object.color` lleva cuánto le llega a cada tramo de su lámpara, de la de atrás y de la de delante.

La máquina: `fortuna.py prueba todo 12 620`, `fotos 16 2000`, `icono 24`, `piezas` y `pega`. No lanzar dos Blender a la vez: con 8 GB se queda sin memoria y mata uno.

## La portada

- **Por la ventana.** Al tocar la ventana de la tragaperras, `paso` (`main.js`) hace una copia de lo que se ve, le recorta el hueco de la ventana (`g.ventana()` de `entrada.js`) y pone el juego de verdad, ya en marcha, detrás y encogido para que encaje. La copia crece hasta que la ventana se come la pantalla; al volver, al revés. Para que no se note, el cartel del juego es un trozo de su propia portada (`tools/cartel.py`) y `alto` y `corte` dicen dónde va el título. El juego se carga y se calienta (`Portada.prepara`, `Core.calienta`) mientras se mira el menú. Con «reducir movimiento» se usa el fundido.
- **Segunda capa** (`Core.capa`, `camC`): una escena que se pinta encima, en píxeles de css con el centro en (0, 0). Ahí van el botón, el precinto y los títulos de serie. El botón en 3D sigue al `.jg` de la página, que es el que se toca.
- **El botón** son dos piezas, marco y cuerpo; el cuerpo se hunde con un muelle. Cada juego tiene el suyo (chapa roja, óvalo negro y oro, ficha de marfil, neón) y si no, el de la casa.
- **Los títulos:** *Al filo*, seis tacos de letras; la O se asoma al borde y los juguetes los tiran; los precios del tablero son láminas que se dan la vuelta. *La gota*, letras de cristal colgadas y llenas de champán, con su líquido que se bambolea; una gota va llenando la torre y al jugar cae la grande. *Dominó*, DO / MI / NÓ en fichas de pie que caen en cadena; el circuito sale de la mesa. *Pararrayos*, un neón en la azotea al que le caen rayos; el último lo tira.
- **Movimientos calculados** con MuJoCo en `tools/modelos/portada_mov.py`; `Core.mov` los lee y dice cuándo ha habido un golpe, para el sonido y la vibración.
  *Sin dueño*, escrito en un panel de palas de aeropuerto; las letras pasan hasta dar con la suya y al jugar el mismo panel pasa a dar el precio.
  *Cucú*, cuatro letras talladas que salen de las puertas en sus brazos; al jugar se meten y las puertas se cierran.
- **Arruinado:** la escena se apaga y el banco la precinta con una tira de papel. El botón lleva a practicar.
- **Música:** `snd/p_ID.mp3`, bucles sacados con `tools/bucle.py`. Se traen cuando hacen falta (`Core.pide`), suenan en la portada y bajan al jugar.
- **Inclinar el móvil** mueve un poco la cámara y los títulos (`deviceorientation` en `core.js`); la postura de reposo se aprende sola.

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
- **La caja no se vacía a medianoche** (versión 17). Antes sí, y el jugador lo vivió como un fallo: lo guardado es guardado. Al actualizar se devuelve lo que se tenía al cerrar cada día de `hist` (dinero de mesa incluido, porque lo de la caja no se apuntaba aparte); se hace una sola vez, cuando la partida no trae `sh`.
- **Dos fotos con cosas en medio** (Sin dueño): «fondo» con las ventanas transparentes y «frente» solo con lo que va por delante (`visible_camera = False` en lo demás). Las maletas pasan entre las dos y la luz cuadra porque es la misma escena. El truco del escáner: los sólidos llevan un `discard` donde los tapa el cristal (`solido`) y los del escáner, al revés (`rayos`); nada se recorta a mano.
- **Una luz por puerta con solo dos fotos** (Cucú): «luz» es un render con las cinco puertas encendidas y todo lo demás apagado; el sombreador reparte cada punto entre la puerta más cercana y suma cada una con su fuerza (`w[5]`). La fachada es geometría con los huecos abiertos de verdad, así que lo que sale de dentro queda tapado por el marco sin recortar nada.
- **Figuras por fórmula** (`cucu_figuras.py`): cada animal es una suma de elipsoides y husos fundidos, pasada a malla con marching cubes y pintada sabiendo a qué parte pertenece cada punto. Un minuto las siete, unos 170 KB cada una. Es la manera más rápida que hay aquí de tener personajes redondos y bien pintados.
- **Practicar no cuenta** ni para el dinero ni para la racha.
- **La mesa se queda entre el 4 % y el 8 %** y no se dice en ningún sitio.
- **Pararrayos y Dominó se conservan** aunque el primero tenga pegas: salen en la pestaña Juegos.

## Trampas conocidas

- WebView viejos: nada de `??=`, `||=`, `replaceAll` (`construir.py` lo comprueba), `.at()`, `aspect-ratio` imprescindible, ni propiedades sueltas `scale:` o `rotate:`. `construir.py` traduce `inset:`.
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
- Las caras grandes con pocos vértices salen con picos oscuros al hornear la oclusión: `pieza(…, limpio=('marfil',))` se la quita a esos materiales.
- Blender no mide las letras en emes: `glifo()` lo corrige con el ancho de la propia tipografía.
- Dos materiales con `onBeforeCompile` igual escrito comparten programa aunque lleven datos distintos: darles `customProgramCacheKey`.
- Hornear `DIFFUSE` de un material metálico sale negro: poner `Metallic` a 0 antes (`hornea` de `maletas.py`).
- Un juego que mueva la cámara a un lado tiene que volver a llamar a `cam.setViewOffset` en su `tick` (`pan` en `maletas.js`); `core.js` solo lleva la altura.
- Una malla con `vertexColors` y sin el atributo `color` sale negra.
- **Nitidez** (`nitidez` en `core.js`): siempre se empieza con todos los puntos de la pantalla. Antes había un tope de 1,75 por punto y además bajaba con cualquier parón: por eso se veía pixelado. Ahora solo baja si el fotograma de en medio va lento un buen rato, nunca por una carga; si al llegar al mínimo no va más rápido (ahorro de batería, procesador), devuelve la nitidez, y si luego sobra tiempo prueba a subir. Cada escena guarda la suya en `nit`; `prisa` dice cuántas tandas lentas de 40 fotogramas aguanta. En la nota de cada día llega `px`: sirve para saber a qué resolución juega de verdad.

- `#top` va por encima de `#page` y ocupa todo el ancho: un botón de la página puesto arriba no recibe toques si la barra no los deja pasar. Probar con toques de verdad (`p.mouse.click`), no con `.click()`, que se salta lo que haya encima.

- `c.offset` negativo en una letra de Blender deja picos en las esquinas: `metida()` de `cucu.py` la encoge con shapely.
- Con un título de dos renglones altos la ventana del menú solo enseña uno: `alto` va al centro de ese renglón, no al de los dos.
- Si los mandos cambian de alto a mitad de la jugada, la escena da un salto: en `cucu.js` el encuadre usa el alto máximo visto (`bajo`).

## Probar

- `DPR=1 A='[6,2,1,2,0]' B='[2,2,2,2,2]' python3 tools/prueba.py /tmp cucu "exec(open('tools/pruebas/cucu.py').read())" 411 860`: una jugada de Cucú segundo a segundo, con las figuras que se le digan. `node tools/pruebas/cuentas_cucu.js`: lo que devuelve según cómo se juegue (unos minutos).
- `python3 tools/prueba.py /tmp maletas "exec(open('tools/pruebas/nota.py').read())" 360 780` repasa la estrella y la nota (un minuto).
- `python3 tools/prueba.py /tmp JUEGO "foto('a')" 390 760` abre la página de un juego (con `MENU=1` delante, el menú; con `MENU=larga` o `MENU=corta`, la entrada); dentro hay `p`, `foto`, `js`, `espera`, y `window._b` da la partida (`_b.set({...})`, `_b.skip(días)`, `_b.go('racha')`, `_b.enter(false)`). `DPR=2` para verlo nítido.
- `pelicula('a', 2000, 150, antes="_b.V.game.toque(0,0)")` para el reloj del juego y saca una foto cada 150 ms de juego, por lento que vaya aquí. Es la manera de ver una animación de verdad.
- `python3 tools/junta.py tira.jpg 800 a.png b.png` para verlas juntas.
- `python3 tools/prueba.py /tmp domino "exec(open('tools/pruebas/racha.py').read())"` repasa la racha entera (unos diez minutos).
- `MENU=larga python3 tools/prueba.py /tmp gota "exec(open('tools/pruebas/menu.py').read())"` repasa la entrada, el menú y las idas y vueltas (cuatro minutos).
- `python3 tools/prueba.py /tmp gota "exec(open('tools/pruebas/sobre.py').read())"` repasa el sobre (dos minutos).
- `node tools/pruebas/cuentas_gota.js` como modelo de simulación de pagos.
- `node tools/pruebas/cuentas_filo.js 20000`: lo calculado y lo que sale, apuesta por apuesta, en cada parada de Al filo.
- `MENU=1 python3 tools/prueba.py /tmp filo "exec(open('tools/pruebas/caja.py').read())"` repasa la caja: guardar, medianoche, reabrir, actualizar y ruina (un minuto).
- `node tools/pruebas/cuentas_maletas.js 200000`: lo que devuelve Sin dueño según cómo se puje, también con fichas enteras pequeñas.
- `python3 tools/paquete.py /tmp` prueba el paquete final con la partida de alguien que actualiza.
- `MENU=1 python3 tools/prueba.py /tmp filo "exec(open('tools/pruebas/portada.py').read())"` repasa la portada de un juego: entrar por la ventana, tocar, jugar, volver, salir a mitad y arruinado (dos minutos).
- Mirar siempre 411×860, 360×640 y 1280×760.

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
- **31 dic, versión 12.** Entrada de cine calculada con Cycles, tragaperras nueva y botones de rubí en toda la app. La nave en directo de la versión 7 desaparece.
- **31 dic, versión 13.** Todo a la nitidez de la pantalla, fotos de la máquina con más detalle y carteles a 1080.
- **31 dic, versión 14.** La película rehecha a 1080 con física de verdad: botes, puertas, castillo, salto y tripas. Las monedas que echa la máquina también chocan como discos.

- **Noche del 31, versiones 15 y 16.** Portadas: cada juego con su título en 3D, su botón y su música; se entra por la ventana de la tragaperras sin corte. Desaparece la página con fecha, dinero, explicación, billete y «Mañana».

- **1 ene 2027, versión 17.** La caja se conserva de un día para otro y se devuelve lo perdido.

- **1 ene, versión 18.** Sin dueño, el juego del 2 de enero.

- **2 ene, versión 19.** La estrella de la nota no respondía: la tapaba la barra de arriba (`#top`), que ahora en la portada deja pasar los toques.

- **2 ene, versión 20.** Cucú, el juego del 3 de enero, hecho por la tarea automática con lo aprendido de Sin dueño.

## Pendiente y sin comprobar

- **Cucú** en un móvil de verdad: fluidez, volumen del cuco y de la cuerda, y si esperar a las puertas de una en una se hace largo (hay un botón «Deprisa» y tocar la casa también corre).

- **Resguardo blanco de abajo** (`info()`, `.ticket`), en todos los juegos menos Cucú, que estrena una escalera de premios (`.kk`) de la que se puede partir: rehacerlo más visual y dinámico, con menos cifras (nota del 2 ene).
- **Sin dueño:** aprendizaje más claro y premios más altos (nota del 2 ene). No tocarlo hasta que pase el 2 de enero.

- **Sin dueño** en un móvil de verdad: fluidez con el escáner (muchas capas transparentes), volumen del murmullo de la sala y de las palas, y si el ritmo de la subasta cansa.

- **Portadas en un móvil de verdad:** fluidez (sobre todo al cruzar la ventana, que copia la pantalla entera), volumen de las cuatro músicas, y si inclinar el móvil se nota y no molesta.

- **Entrada y menú en un móvil de verdad:** que la película se vea sin tirones, que la música vaya a la vez que la imagen, el volumen de cada cosa y la fluidez de la máquina.
- **Sin decidir por el jugador:** para qué sirve lo que se acumula en la caja (sacarlo para jugar, restaurar el casino…). Por ahora solo se acumula.
- **Sobres:** protectores de racha y otras bonificaciones, cuando el jugador diga cuáles. Sin comprobar en un móvil: fluidez al subir de nivel (dos sobres a la vez) y volumen de los sonidos.
- **Pararrayos:** bajar el ritmo para que se vea dónde cae cada rayo (nota del 30 dic).
- Racha en un móvil de verdad: fluidez y volumen de los sonidos. El jugador aún no ha dicho nada de las versiones 4 y 5.
- **Al filo** en un móvil de verdad: fluidez (cinco juguetes con sombras en directo), volumen del ruido de la cuerda y si la última cuerda, de uno en uno, se hace larga (hay un botón «Deprisa»).
