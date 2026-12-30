# BankRupt: antes de tocar nada

Juego de apuestas diario con monedas ficticias, en español, para Android. Proyecto largo: se trabaja en él desde muchas sesiones y además una tarea automática publica un juego cada madrugada.

1. `git pull` y lee **PROYECTO.md** entero (cómo está todo, decisiones, trampas y pendientes). Si el trabajo es un juego nuevo, también **GUIA.md** y **JUEGOS.md**.
2. `bash tools/preparar.sh` deja la máquina lista (Blender como módulo, navegador de pruebas).
3. Todo cambio va en un **parche**, nunca en una APK nueva: tocar `juego/`, subir `v` en `juego/version.js`, `python3 tools/construir.py parche`, `python3 tools/paquete.py /tmp`, commit, `git pull --rebase`, push a `main` y `python3 tools/verifica.py`.
4. No cambies el juego de hoy a mitad del día, ni `android/`, ni `canal/` a mano.
5. El repositorio es **público**: ni llaves, ni claves, ni datos o comentarios personales del jugador.
6. Mira tus propias capturas con ojo crítico antes de dar algo por bueno. Aquí se valora más que quede redondo que acabar pronto.
7. Al terminar, deja PROYECTO.md al día: historia, decisiones nuevas, trampas y pendientes.
