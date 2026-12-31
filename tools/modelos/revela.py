#!/usr/bin/env python3
"""Revelado de la película: resplandor, contraste, color, viñeta y grano.  hoja CARPETA salida ancho cada [desde hasta]   |   video CARPETA salida.webm ancho"""
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import sys, glob, numpy as np, cv2
OBRA = os.path.expanduser('~/m/cine/')
def lee(p):
    import OpenEXR; c = OpenEXR.File(p).channels(); a = c['RGB'].pixels if 'RGB' in c else c['RGBA'].pixels[..., :3] if 'RGBA' in c else np.stack([c[k].pixels for k in 'RGB'], -1); return np.nan_to_num(a.astype(np.float32), nan=0, posinf=50)
def aces(x): return np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)
def revela(a, w, h, f=0, exp=1.25):
    if a.shape[1] != w: a = cv2.resize(np.log1p(np.clip(a, 0, 60)), (w, h), interpolation=cv2.INTER_LANCZOS4 if w > a.shape[1] else cv2.INTER_AREA); a = np.expm1(np.clip(a, 0, None))
    a = np.clip(a, 0, 40) * exp; k = w / 720; b = np.clip(a - .9, 0, 14); g = 0; q = b; esc = 1
    for s, p in ((3, .16), (9, .13), (26, .10), (70, .08)): s *= k; d = max(1, int(s / 3)); m = cv2.resize(b, (max(2, w // d), max(2, h // d)), interpolation=cv2.INTER_AREA); m = cv2.GaussianBlur(m, (0, 0), s / d); g = g + p * cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    a = a + g * np.array([1., .8, .62], np.float32); y, x = np.mgrid[0:h, 0:w].astype(np.float32); r2 = ((x / w - .5) ** 2 * 1.1 + (y / h - .5) ** 2) * 1.; a *= (1 - .85 * np.clip(r2, 0, 1) ** 1.05)[..., None]
    a = a * np.array([1.03, .925, 1.03], np.float32); mx = a.max(2, keepdims=True); d = np.clip((a @ np.array([.22, .68, .1], np.float32) - .55) / 2.6, 0, 1)[..., None] ** .7 * .5; a = a * (1 - d) + mx * d * np.array([1., .93, .8], np.float32); c = aces(a * .8); l = c @ np.array([.25, .65, .1], np.float32); c = np.clip(l[..., None] + (c - l[..., None]) * .99, 0, 1); so = (1 - l[..., None]) ** 3; c = c + so * np.array([-.002, .001, .006], np.float32); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); n = np.random.default_rng(f).normal(0, 1, (h, w, 1)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), .55 * max(k, .6))[..., None]
    return (np.clip(c + n * .016 * (1 - .5 * l[..., None]), 0, 1) * 255 + .5).astype(np.uint8)
def rayos(a, cx, cy, k, n=24):
    """haces de luz que salen de un punto: lo brillante, estirado hacia fuera"""
    h, w = a.shape[:2]; e = 4; b = cv2.resize(np.clip(a - .8, 0, 8), (w // e, h // e), interpolation=cv2.INTER_AREA); r = np.zeros_like(b)
    for i in range(n): z = 1 + .9 * i / n; M = np.float32([[z, 0, cx * w / e * (1 - z)], [0, z, cy * h / e * (1 - z)]]); r += cv2.warpAffine(b, M, (w // e, h // e), flags=cv2.INTER_LINEAR) * (1 - i / n) ** 1.4
    return a + cv2.resize(r / n, (w, h)) * k * np.array([1., .78, .5], np.float32)
EXP = [(0, 1.1), (1.38, 1.1), (1.4, 1.3), (4.8, 1.3), (4.9, 1.75), (6.8, 1.6), (6.83, 1.35), (7.83, 1.35), (13.8, 1.35), (13.83, 1.5), (15.7, 1.4), (15.73, 1.2), (17.4, 1.2)]   # exposición por momentos
def imagen_en(f, w, h, carpeta):
    t = f / 30; a = lee(f'{OBRA}{carpeta}/{f:04d}.exr')
    if a.shape[1] != w: a = cv2.resize(np.log1p(np.clip(a, 0, 60)), (w, h), interpolation=cv2.INTER_LANCZOS4 if w > a.shape[1] else cv2.INTER_AREA); a = np.expm1(np.clip(a, 0, None))
    if 4.83 <= t < 6.: a = rayos(a, .5, .52, 2.6 * np.exp(-(t - 4.83) * 3.2) + .25)
    if 17.05 <= t: a = rayos(a, .42, .47, 1.2)
    e = float(np.interp(t, *zip(*EXP))) * min(1, max(0, (t + .02) / .55)) ** 1.5
    if t > 17.2: e *= 1 + 2.5 * (t - 17.2) / .1
    return revela(a, w, h, f, e)
def _uno(q): return imagen_en(*q).tobytes()
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'video':   # video CARPETA salida.webm ancho [kbps] [parches de prueba]
    import subprocess, multiprocessing as mp; c, out, w = sys.argv[2], sys.argv[3], int(sys.argv[4]); kb = int(sys.argv[5]) if len(sys.argv) > 5 else 4500; h = round(w / .48 / 2) * 2; hay = sorted(int(os.path.basename(p)[:4]) for p in glob.glob(OBRA + c + '/*.exr')); L = [max([x for x in hay if x <= f] or hay[:1]) for f in range(0, 520)]; tmp = '/tmp/peli.mkv'
    fg = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '6', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', tmp], stdin=subprocess.PIPE)
    with mp.Pool(2) as P:
        for b in P.imap(_uno, [(f, w, h, c) for f in L], 4): fg.stdin.write(b)
    fg.stdin.close(); fg.wait(); co = ['-c:v', 'libvpx-vp9', '-b:v', f'{kb}k', '-maxrate', f'{kb * 2}k', '-bufsize', f'{kb * 3}k', '-g', '60', '-tile-columns', '1', '-row-mt', '1', '-threads', '2', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-an']; rap = ['-deadline', 'realtime', '-cpu-used', '7'] if 'rapido' in sys.argv else None
    if rap: subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp] + co + rap + [out], check=True)
    else: [subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp] + co + ['-deadline', 'good', '-cpu-used', '4' if n == 1 else '2', '-pass', str(n), '-passlogfile', '/tmp/peli2p'] + (['-f', 'null', '/dev/null'] if n == 1 else [out]), check=True) for n in (1, 2)]
    print(out, os.path.getsize(out) // 1024, 'KB')
if __name__ == '__main__' and len(sys.argv) > 1:
    if sys.argv[1] == 'hoja':
        c, out, w, cada = sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); a, b = [float(x) for x in sys.argv[6:8]] if len(sys.argv) > 7 else (0, 99); L = [p for p in sorted(glob.glob(OBRA + c + '/*.exr')) if a <= int(os.path.basename(p)[:4]) / 30 < b][::cada]; h = round(w / .48 / 2) * 2; im = []
        for p in L: f = int(os.path.basename(p)[:4]); q = revela(lee(p), w, h, f); cv2.putText(q, f'{f / 30:.2f}', (4, 14), 0, .42, (255, 220, 120), 1, cv2.LINE_AA); im.append(q)
        n = int(sys.argv[8]) if len(sys.argv) > 8 else 10; im += [np.zeros_like(im[0])] * (-len(im) % n); cv2.imwrite(out, cv2.cvtColor(np.vstack([np.hstack(im[i:i + n]) for i in range(0, len(im), n)]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
