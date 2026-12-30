# BankRupt

`juego/` es el juego, `android/` la app y `canal/` lo que la app consulta para actualizarse.

**Sacar un parche:** cambiar lo que haga falta en `juego/`, subir el número y las notas en `juego/version.js`, ejecutar `python3 tools/construir.py parche` y subir los cambios. La app lo aplica sola al abrirse.

**Juego nuevo:** un archivo en `juego/` que se apunta en `Core.games`, su `<script>` en `index.html`, su cartel en `ui.js` y su nombre al final de `ORDER` en `main.js`.

**App nueva** (solo si cambia `android/`): `tools/app.sh CODIGO NOMBRE` con la llave de siempre, y después `python3 tools/construir.py app CODIGO NOMBRE salida/BankRupt-NOMBRE.apk`. La llave no se sube nunca aquí.
