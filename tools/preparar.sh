#!/usr/bin/env bash
# Deja lista una máquina recién creada para hacer juegos: Blender como módulo de Python, navegador de pruebas y utilidades
set -uo pipefail
P="pip install -q --break-system-packages --root-user-action=ignore"
python3 -c 'import bpy' 2>/dev/null || $P bpy --extra-index-url https://download.blender.org/pypi/ || echo 'FALTA bpy (hace falta la versión de Python que pida su rueda)'
$P playwright fonttools brotli pillow scipy numpy numba mujoco pyoidn scikit-image shapely; python3 -m playwright install chromium >/dev/null 2>&1 || true
mkdir -p "$HOME/m/snd"; for x in ffmpeg node; do command -v $x >/dev/null || echo "FALTA $x"; done
python3 -c "import bpy, scipy, brotli; print('Blender', bpy.app.version_string)"; python3 "$(dirname "$0")/prueba.py" /tmp gota "foto('prueba_ok')"
