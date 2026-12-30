# BankRupt

Un juego de apuestas distinto cada día, con monedas ficticias.

`juego/` es el juego, `android/` la app, `canal/` lo que la app consulta para actualizarse y `tools/` las herramientas. **[PROYECTO.md](PROYECTO.md)** es lo primero que hay que leer para seguir trabajando: cómo está todo, por qué y qué queda. **[GUIA.md](GUIA.md)** explica cómo se hace y se publica un juego nuevo; **[JUEGOS.md](JUEGOS.md)** lleva la cuenta de los que han salido y de lo aprendido.

**Parche:** cambiar lo que haga falta en `juego/`, subir número y notas en `juego/version.js`, `python3 tools/construir.py parche` y subir los cambios. La app descarga solo los archivos nuevos.

**App nueva** (solo si cambia `android/`, y hay que evitarlo: obliga a instalar a mano): `tools/app.sh CODIGO NOMBRE` con la llave de siempre y después `python3 tools/construir.py app CODIGO NOMBRE salida/BankRupt-NOMBRE.apk`. La llave no se sube nunca aquí.
