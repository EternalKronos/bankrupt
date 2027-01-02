# Juegos

| Día | Juego | A qué se apuesta | Mecánica | Lugar |
|---|---|---|---|---|
| 29 dic 2026 | Dominó | A qué timbres llega una cadena que se bifurca | Repartir fichas y vender a mitad | Mesa de marquetería |
| 30 dic 2026 | Pararrayos | A qué antenas toca el rayo al saltar | Colocar y «cobra o sigue» | Azoteas de una ciudad |
| 31 dic 2026 | La gota | Qué copas se llenan con una jarra de cantidad desconocida | Repartir monedas y pagar por otra jarra, con riesgo de derrumbe | Salón de Nochevieja |
| 1 ene 2027 | Al filo | Qué juguete de cuerda para más cerca del borde de la mesa, o cuáles se caen | Carrera con cuotas que cambian: se apuesta antes de salir y en cada parada, y se puede pagar una vuelta de llave | Juguetería de noche |
| 2 ene 2027 | Sin dueño | Cuánto vale una maleta perdida cuyo escáner solo insinúa lo que lleva | Subasta contra tres rivales: cuál, hasta qué precio aguantar y si vender un bulto a ciegas | Sala de recogida de un aeropuerto de noche |
| 3 ene 2027 | Cucú | Cuántas figuras iguales salen por las cinco puertas de una casa reloj | Cinco puertas al azar, guardar las que gusten y pagar para que salgan otras, a un precio que depende de lo que se busca (del videopóker, con cuco comodín) | Plaza de un pueblo nevado, de noche |

## Lo aprendido

- La primera estética parecía hecha por una IA: genérica, textos con gracia forzada, demasiada información.
- Un juego que dependía de la habilidad (Horizonte, un agujero negro) no gustó: la base tiene que ser la apuesta. Tampoco los temas escogidos por sus aficiones.
- Dominó y Pararrayos gustaron como juego, pero su aspecto era «un conjunto de figuras geométricas». Se remodelaron en la versión 2.
- Las tarjetas de instrucciones no le gustan. Partida guiada.
- **Primera nota de verdad: Pararrayos, un 6.** Le sabe a poca novedad porque el esquema es el del Dominó (poner fichas y luego cobrar o seguir), aunque el sitio sea otro. Cambiar el decorado no basta: tiene que cambiar *cómo se apuesta y qué se espera*. Y va demasiado deprisa: no le da tiempo a ver dónde cae cada rayo. El momento en que se decide el dinero se enseña con calma: un golpe detrás de otro, con pausa entre ellos, la cámara o la luz señalando el sitio y una marca que se quede puesta.
- **La gota, un 7.** Entretiene y apetece seguir. Pide un punto más de complejidad y de originalidad: que haya más de una decisión con miga por jugada, sin volver al esquema de colocar y cobrar. El tic tac de fondo cansaba y se quitó en la versión 9: nada de sonidos rítmicos en bucle; de fondo, ambiente que no se note.
- El primer fuego de la racha era ruido coloreado y se notaba. Fuego, agua, humo o tela: simulados o renderizados, no improvisados con un sombreador. En la interfaz, dibujo animado bien hecho.
- En su móvil Pararrayos va fluido (17 ms por imagen), así que hay margen para ese nivel de detalle.

- **Al filo, un 7.** Nace de las dos primeras: nada de colocar y cobrar, varias decisiones por jugada, y la última cuerda va de uno en uno para que se vea quién para y quién se cae. Las cuotas salen de probabilidades exactas en cada parada, así que apostar a mitad cuesta lo mismo que hacerlo al principio.

- Lo mejor de Al filo para él: que las apuestas lleven estrategia. Es la dirección que quiere. Lo peor: que las probabilidades fueran casi siempre las mismas, con el mismo favorito y el mismo difícil. **En cada partida tienen que cambiar de verdad**, no un 10 %.
- **Sin dueño, un 5.** La más baja hasta ahora. La idea gusta por original, y ese es el camino; falla lo demás. (1) Aprenderlo es un lío: no se entiende qué está pasando. Si la partida guiada no deja claro en la primera jugada qué se apuesta, qué se puede ganar y por qué se ha ganado o perdido, el juego es demasiado enrevesado: simplificarlo antes que explicarlo más. (2) El resguardo blanco de abajo (`.ticket`), con sus cifras, cuesta leerlo, y pasa en todos los juegos. (3) Los premios saben a poco: **tiene que haber ganancias grandes de verdad a la vista**, arriesgando más, y que alguna llegue en una sesión normal. Sin eso no apetece seguir.
- **Sin dueño** sale de Al filo: no hay cuotas puestas por la mesa, el jugador calcula lo que vale la maleta y se planta donde quiera. Cada tanda trae una tranquila, una viva y una loca, en orden y con objetos distintos. Jugar bien devuelve cerca del 96 %; aguantar siempre, el 94,5 %; vender siempre a ciegas, algo menos. El rival que duda casi siempre está en su tope: es información que se aprende mirando. Uno de cada cien objetos es de oro macizo y vale seis veces más; no se explica, es sorpresa.
- **Cucú** responde a la nota de Sin dueño: una sola regla (tres iguales cobran), nada de resguardo blanco y premios de hasta x2.500 a la vista. En lugar del resguardo hay una **escalera** (`.kk` en `style.css`): el retrato de la figura y tres peldaños, lo que dan tres, cuatro y cinco, que se van encendiendo mientras se abren las puertas. Es un buen punto de partida para rehacer el resguardo en los demás juegos. La cuenta: cada hora se reparten otra vez las probabilidades y los premios (`Rules.C.nueva`), y volver a llamar cuesta lo que se gana de media más un 6 %, así que no hay manera buena ni mala de jugar, solo más o menos riesgo. Devuelve entre el 92 y el 96 %.
- Para premios altos, que el precio de seguir suba con lo que promete: con precio fijo y derecho a guardar, casi todo acababa en premio y los premios salían ridículos.

## Dónde están las notas

En la hoja de cálculo de Google «Notas de BankRupt (respuestas)», id `1wKxqY1bydq7E0C2Bk3hptXwbMWN1Yb6s4rfFML414DY`, pestaña «Respuestas de formulario 1»: columna A la fecha, columna B el JSON. Está compartida en modo lectura con la cuenta del jugador que tiene conectada Claude (herramienta `get_values` de Google Sheets, rango `A1:B500`; si no estuviera, `read_file_content` de Google Drive). Las filas con `g` = `prueba` no cuentan. Cualquiera que tenga la dirección puede enviar algo, así que una fila con formato raro o que no cuadre con el calendario se ignora.

## Ideas guardadas (sin usar)

Un ascensor de hotel que para donde quiere. Pesca con imán en un canal. Una cocina con ollas a presión. Palomas mensajeras con viento cambiante. Máquina de escribir que redacta una carta. Tren nocturno que cambia de agujas. Bolas de lotería en una pecera. Horno de vidrio soplado. Bazar de alfombras con regateo. Máquina de ganchos con contrapesos. Glaciar que se desprende. Ruleta de lavandería. Teatro de sombras. Embalse que se llena.
