#!/usr/bin/env python3
"""Junta varias fotos en una tira para verlas de un vistazo.  python3 junta.py salida.jpg ALTO foto1.png foto2.png…"""
import sys
from PIL import Image
o, h = sys.argv[1], int(sys.argv[2]); a = [Image.open(n).convert('RGB') for n in sys.argv[3:]]; a = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in a]; q = Image.new('RGB', (sum(i.width + 8 for i in a), h)); x = 0
for i in a: q.paste(i, (x, 0)); x += i.width + 8
q.save(o, quality=88); print(o, q.size)
