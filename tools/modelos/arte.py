"""Dibujo vectorial a relieve: se dibuja en SVG, Chromium lo pasa a píxeles y aquí se convierte en alturas con bordes trabajados.
  svg(cuerpo, w, h, vista)   lista de cuerpos -> lista de arrays RGBA 0..1
  alza(mascara, alto, borde, perfil)   de silueta a relieve: 'bisel', 'redondo' o 'plano'"""
import os, math, base64, glob
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); FU = os.path.join(AQUI, '..', 'lib', 'fuentes'); LE = os.path.join(AQUI, '..', 'lib', 'letras'); pi = math.pi
def _css():
    r = ''
    for f in sorted(glob.glob(os.path.join(FU, '*.woff2')) + glob.glob(os.path.join(LE, '*.woff2'))):
        b = os.path.basename(f)
        if 'ext' in b: continue
        n = b.split('-latin')[0]; p = b.split('-latin-')[1].split('-')[0] if '-latin-' in b else '400'
        r += f"@font-face{{font-family:'{n}';font-weight:{p};src:url(data:font/woff2;base64,{base64.b64encode(open(f, 'rb').read()).decode()})}}"
    return r
def svg(cuerpos, w, h, vista=None, fondo=None):
    from playwright.sync_api import sync_playwright
    uno = isinstance(cuerpos, str); cuerpos = [cuerpos] if uno else cuerpos; vista = vista or (0, 0, w, h); out = []
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport=dict(width=w, height=h)); g.set_content(f'<style>{_css()}*{{margin:0}}body{{background:{fondo or "transparent"}}}svg{{display:block}}</style><div id=d></div>')
        for c in cuerpos:
            g.evaluate("async s=>{document.getElementById('d').innerHTML=s;await document.fonts.ready;await Promise.all([...document.fonts].map(f=>f.load()))}", f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{" ".join(map(str, vista))}">{c}</svg>')
            a = cv2.imdecode(np.frombuffer(g.screenshot(omit_background=not fondo), np.uint8), cv2.IMREAD_UNCHANGED); a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA if a.shape[2] == 4 else cv2.COLOR_BGR2RGBA); out.append(a.astype(np.float32) / 255)
        b.close()
    return out[0] if uno else out
def alza(m, alto, borde, perfil='bisel'):
    """m: silueta 0..1 (o RGBA). borde en píxeles"""
    m = m[..., 3] if m.ndim == 3 else m; d = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) - .5 + m * (m < .999); d = np.clip(d / max(borde, 1e-3), 0, 1)
    h = {'bisel': lambda x: x * x * (3 - 2 * x), 'redondo': lambda x: np.sqrt(np.clip(1 - (1 - x) ** 2, 0, 1)), 'recto': lambda x: x, 'plano': lambda x: (x > 0).astype(np.float32)}[perfil](d); return (h * alto).astype(np.float32)
def desenfoque(a, s): return cv2.GaussianBlur(a, (0, 0), s)
def hueco(h, s=(3, 9, 27)):
    """cuánto está hundido cada punto respecto a lo que tiene alrededor: ahí se queda la suciedad"""
    r = 0
    for q in s: r = r + np.clip(desenfoque(h, q) - h, 0, None) / (np.abs(desenfoque(h, q) - h).max() + 1e-6)
    return np.clip(r / len(s) * 2, 0, 1)
def poli(ps, extra=''): return f'<polygon points="{" ".join(f"{x:.4f},{y:.4f}" for x, y in ps)}" {extra}/>'
def aro(r0, r1, extra=''): return f'<path fill-rule="evenodd" d="M{r1},0A{r1},{r1} 0 1 0 {-r1},0A{r1},{r1} 0 1 0 {r1},0M{r0},0A{r0},{r0} 0 1 0 {-r0},0A{r0},{r0} 0 1 0 {r0},0" {extra}/>'
def curvo(id, r, t, tam, arriba=True, esp=0, fam='cinzel', peso=900, fill='#000'):
    """texto en círculo centrado arriba o abajo"""
    d = f'M{-r},0A{r},{r} 0 0 1 {r},0' if arriba else f'M{-r},0A{r},{r} 0 0 0 {r},0'
    return f'<path id="{id}" d="{d}" fill="none"/><text font-family="{fam}" font-weight="{peso}" font-size="{tam}" letter-spacing="{esp}" text-anchor="middle" fill="{fill}"><textPath href="#{id}" startOffset="50%">{t}</textPath></text>'
# ------------------------------------------------------------------ la moneda
GRIETA = [(.07, -.78), (-.13, -.27), (.12, -.09), (-.14, .3), (.03, .8)]   # el rayo que la parte (y hacia abajo)
def grieta(w, z=GRIETA):
    """el rayo con grosor que muere en las puntas"""
    n = len(z); g = [.25, 1, 1, 1, .2]; return [(x + w * k, y - w * .35 * k) for (x, y), k in zip(z, g)] + [(x - w * k, y + w * .35 * k) for (x, y), k in list(zip(z, g))[::-1]]
def laurel(s, r=.79, a0=34, a1=156, n=16):
    o = ''
    for i in range(n):
        for lado in (-1, 1):
            a = math.radians(a0 + (a1 - a0) * i / (n - 1)); x, y = s * r * math.sin(a), r * math.cos(a); k = .115 * (1 - .35 * i / n); giro = math.degrees(math.atan2(-math.sin(a) * 1, s * math.cos(a))); o += f'<path transform="translate({x:.4f},{y:.4f}) rotate({giro + s * lado * 24 + (180 if s < 0 else 0) * 0:.2f}) scale({s * k:.4f},{lado * k:.4f})" d="M0,0C.25,.42 .8,.5 1.15,.18C.8,-.04 .3,-.1 0,0Z"/>'
    o += f'<path d="M{s * r * math.sin(math.radians(a0 - 6)):.4f},{r * math.cos(math.radians(a0 - 6)):.4f}A{r},{r} 0 0 {1 if s < 0 else 0} {s * r * math.sin(math.radians(a1 + 4)):.4f},{r * math.cos(math.radians(a1 + 4)):.4f}" fill="none" stroke="#000" stroke-width=".014"/>'; return o
def caras(N=2048):
    """(alturas de la cara, de la cruz), en unidades de radio; máscaras de grieta"""
    v = (-1.0, -1.0, 2.0, 2.0); g = [poli(grieta(.052))]
    ray = lambda n, r0, r1, k=.5: ''.join(poli([(r * math.cos(2 * pi * (i + t) / n), r * math.sin(2 * pi * (i + t) / n)) for r, t in ((r0, -k / 2), (r1, -k / 2), (r1, k / 2), (r0, k / 2))]) for i in range(n))
    comun = [aro(.945, 1.0), ''.join(f'<circle cx="{.905 * math.cos(2 * pi * i / 96):.4f}" cy="{.905 * math.sin(2 * pi * i / 96):.4f}" r=".0205"/>' for i in range(96)), aro(.862, .874) + aro(.655, .668)]
    # cara: un banco partido
    col = ''.join(f'<rect x="{x - .036:.4f}" y="-.115" width=".072" height=".35"/>' for x in (-.33, -.165, 0, .165, .33)); cap = ''.join(f'<rect x="{x - .054:.4f}" y="{y}" width=".108" height=".03" rx=".008"/>' for x in (-.33, -.165, 0, .165, .33) for y in (-.147, .232))
    cara = [curvo('a', .715, 'BANKRUPT', .15, True, .028) + curvo('b', .812, 'TODO · O · NADA', .125, False, .012) + ''.join(f'<path transform="translate({s * .763},0) scale(.045)" d="M0,-1L.24,-.24L1,0L.24,.24L0,1L-.24,.24L-1,0L-.24,-.24Z"/>' for s in (-1, 1)), ray(90, .43, .625, .42), ''.join(f'<rect x="{-w}" y="{y}" width="{2 * w}" height="{h}" rx=".006"/>' for w, y, h in ((.5, .33, .05), (.455, .295, .036), (.42, .262, .034), (.43, -.225, .078))), poli([(-.47, -.23), (0, -.47), (.47, -.23)]), poli([(-.33, -.258), (0, -.425), (.33, -.258)]), col, cap, '<circle cx="0" cy="-.325" r=".052"/>', poli([(-.42, -.2), (.42, -.2), (.42, .3), (-.42, .3)])]
    cruz = [laurel(1) + laurel(-1), ray(48, .2, .625, .5), aro(.0, .37), aro(.335, .352), curvo('c', .815, 'MMXXVI', .085, False, .02)]
    m = [a[..., 3] for a in svg(comun + cara + cruz + g, N, N, v)]; e = N / 2; c, m = m[:3], m[3:]; ca, m = m[:9], m[9:]; cr, gr = m[:5], m[5]
    y, x = np.mgrid[0:N, 0:N].astype(np.float32); R = np.hypot(x - N / 2 + .5, y - N / 2 + .5) / e; base = np.maximum(alza(c[0], .058, .03 * e, 'redondo'), 0) + alza(c[1], .026, .02 * e, 'redondo') + alza(c[2], .012, .005 * e, 'redondo') + .012 * np.clip(R / .65, 0, 1) ** 4 * (R < .65) + .012 * (R >= .65) * (R < .945)
    H = base + alza(ca[0], .028, .012 * e, 'bisel') + alza(ca[1], .007, .006 * e, 'redondo') * (alza(ca[3], 1, 1, 'plano') + alza(ca[8], 1, 1, 'plano') < .5)
    t = np.maximum.reduce([alza(ca[2], .036, .008 * e), alza(ca[3], .038, .012 * e) - alza(ca[4], .02, .01 * e), .026 * 0 + alza(ca[5], .036, .036 * e, 'redondo'), alza(ca[6], .04, .009 * e, 'redondo'), alza(ca[7], .045, .05 * e, 'redondo')]); H = np.maximum(H, t + .006 * (t > 0))
    Z = base + alza(cr[0], .026, .012 * e, 'redondo') + alza(cr[1], .012, .03 * e, 'recto') * (R > .365) + alza(cr[2], .03, .02 * e) - .012 * np.clip(1 - (R / .335) ** 2, 0, 1) + alza(cr[3], .01, .006 * e, 'redondo') + alza(cr[4], .02, .008 * e)
    G = alza(gr, 1, .022 * e, 'recto'); lab = desenfoque((gr > .5).astype(np.float32), .012 * e); return [q + .012 * lab * (gr < .5) for q in (H, Z)], G
# ------------------------------------------------------------------ la baraja
PALO = {'P': 'M0,-1C.3,-.5 .95,-.2 .95,.28C.95,.68 .4,.78 .12,.42C.12,.72 .22,.88 .42,1L-.42,1C-.22,.88 -.12,.72 -.12,.42C-.4,.78 -.95,.68 -.95,.28C-.95,-.2 -.3,-.5 0,-1Z', 'C': 'M0,.98C-.35,.45 -1,.05 -1,-.42C-1,-.98 -.2,-1.05 0,-.45C.2,-1.05 1,-.98 1,-.42C1,.05 .35,.45 0,.98Z', 'D': 'M0,-1C.2,-.6 .45,-.25 .76,0C.45,.25 .2,.6 0,1C-.2,.6 -.45,.25 -.76,0C-.45,-.25 -.2,-.6 0,-1Z', 'T': 'M0,-.98A.44,.44 0 0 1 .36,-.28A.46,.46 0 1 1 .14,.4C.14,.7 .24,.88 .42,1L-.42,1C-.24,.88 -.14,.7 -.14,.4A.46,.46 0 1 1 -.36,-.28A.44,.44 0 0 1 0,-.98Z'}
TINTA = {'P': '#16222e', 'T': '#16222e', 'C': '#a5121f', 'D': '#a5121f'}; ORO = '#c08a32'; CW, CH = 512, 716
def palo(p, x, y, r, giro=0, c=None): return f'<path transform="translate({x:.1f},{y:.1f}) rotate({giro}) scale({r:.2f})" d="{PALO[p]}" fill="{c or TINTA[p]}"/>'
PIP = {2: [(1, 0), (1, 6)], 3: [(1, 0), (1, 3), (1, 6)], 4: [(0, 0), (2, 0), (0, 6), (2, 6)], 5: [(0, 0), (2, 0), (1, 3), (0, 6), (2, 6)], 6: [(0, 0), (2, 0), (0, 3), (2, 3), (0, 6), (2, 6)], 7: [(0, 0), (2, 0), (1, 1.5), (0, 3), (2, 3), (0, 6), (2, 6)], 8: [(0, 0), (2, 0), (1, 1.5), (0, 3), (2, 3), (1, 4.5), (0, 6), (2, 6)], 9: [(0, 0), (2, 0), (0, 2), (2, 2), (1, 3), (0, 4), (2, 4), (0, 6), (2, 6)], 10: [(0, 0), (2, 0), (1, 1), (0, 2), (2, 2), (0, 4), (2, 4), (1, 5), (0, 6), (2, 6)]}
def busto(q, p):
    """media figura déco, de cuello para arriba, centrada en x=0; y=0 es el eje de la carta"""
    c, c2 = TINTA[p], ('#12424c' if p in 'CD' else '#a5121f'); o = ''; piel = '#f0d3ac'
    o += poli([(-150, 0), (-138, -70), (-84, -118), (84, -118), (138, -70), (150, 0)], f'fill="{c}"') + ''.join(poli([(-18 - 26 * k, 0), (-6 - 22 * k, -118 + 9 * k), (-14 - 26 * k, -118 + 9 * k + 6), (-34 - 28 * k, 0)], f'fill="{ORO if k % 2 else "#efd9a6"}"') + poli([(18 + 26 * k, 0), (6 + 22 * k, -118 + 9 * k), (14 + 26 * k, -118 + 9 * k + 6), (34 + 28 * k, 0)], f'fill="{ORO if k % 2 else "#efd9a6"}"') for k in range(1, 4)) + poli([(-20, 0), (0, -112), (20, 0)], f'fill="{c2}"') + ''.join(f'<circle cx="0" cy="{-20 - 24 * k}" r="5.5" fill="#efc868"/>' for k in range(3))
    o += f'<path d="M-62,-128C-86,-190 -78,-262 0,-262C78,-262 86,-190 62,-128Z" fill="{ORO if q != "J" else c2}"/>' + (''.join(f'<path d="M{s * 58},-240C{s * 104},-200 {s * 92},-140 {s * 70},-104L{s * 44},-120Z" fill="{ORO}"/><path d="M{s * 66},-220C{s * 94},-190 {s * 84},-150 {s * 70},-124" fill="none" stroke="#7a4d12" stroke-width="3"/>' for s in (-1, 1)) if q == 'Q' else '')
    o += f'<path d="M-46,-226L46,-226L44,-160C40,-130 18,-114 0,-112C-18,-114 -40,-130 -44,-160Z" fill="{piel}" stroke="#7b4a24" stroke-width="2.5"/>' + ''.join(f'<path d="M{s * 10},-193Q{s * 22},-203 {s * 34},-192" fill="none" stroke="#2b1a12" stroke-width="4"/><path d="M{s * 12},-182Q{s * 22},-190 {s * 32},-181Q{s * 22},-176 {s * 12},-182Z" fill="#2b1a12"/>' for s in (-1, 1)) + f'<path d="M2,-184L8,-158L-3,-156" fill="none" stroke="#7b4a24" stroke-width="2.6"/><path d="M-12,-143Q0,-150 12,-143Q0,-135 -12,-143Z" fill="#a5121f"/>'
    if q == 'K': o += f'<path d="M-44,-166C-40,-150 -20,-152 0,-152C20,-152 40,-150 44,-166C46,-120 22,-84 0,-78C-22,-84 -46,-120 -44,-166Z" fill="{ORO}"/><path d="M-13,-141Q0,-148 13,-141Q0,-131 -13,-141Z" fill="#a5121f"/>' + ''.join(f'<path d="M{x},-146L{x * .6},-92" stroke="#7a4d12" stroke-width="2.4"/>' for x in (-26, -13, 0, 13, 26))
    if q in 'KQ': o += poli([(-62, -228), (-70, -292), (-40, -262), (-24, -306), (0, -268), (24, -306), (40, -262), (70, -292), (62, -228)] if q == 'K' else [(-56, -228), (-62, -268), (-34, -254), (0, -300), (34, -254), (62, -268), (56, -228)], f'fill="#e0ab45" stroke="#7a4d12" stroke-width="3"') + f'<rect x="-64" y="-240" width="128" height="17" rx="4" fill="{c}" stroke="#7a4d12" stroke-width="2.5"/>' + ''.join(f'<circle cx="{x}" cy="-231.5" r="5" fill="#fbe6a8"/>' for x in (-45, -22, 0, 22, 45))
    else: o += f'<path d="M-70,-226C-66,-282 40,-296 76,-240L66,-222Z" fill="{c}" stroke="#7a4d12" stroke-width="3"/><path d="M40,-262C84,-326 120,-300 112,-248C96,-268 70,-262 40,-262Z" fill="#e0ab45" stroke="#7a4d12" stroke-width="3"/><rect x="-66" y="-236" width="134" height="14" rx="5" fill="#e0ab45" stroke="#7a4d12" stroke-width="2.5"/>'
    return o
def carta(n, p):
    t = {1: 'A', 11: 'J', 12: 'Q', 13: 'K'}.get(n, str(n)); c = TINTA[p]; o = f'<rect width="{CW}" height="{CH}" rx="34" fill="#fbf3e0"/><rect x="13" y="13" width="{CW - 26}" height="{CH - 26}" rx="24" fill="none" stroke="{ORO}" stroke-width="2.6"/>'
    esq = f'<text x="52" y="88" text-anchor="middle" font-family="rozha-one" font-size="{74 if n != 10 else 62}" letter-spacing="{0 if n != 10 else -5}" fill="{c}">{t}</text>' + palo(p, 52, 128, 25); o += esq + f'<g transform="rotate(180 {CW / 2} {CH / 2})">{esq}</g>'; cx, cy = CW / 2, CH / 2
    if n == 1: o += ''.join(f'<path d="M{cx + 118 * math.cos(a):.1f},{cy + 118 * math.sin(a):.1f}L{cx + (178 if i % 2 else 200) * math.cos(a):.1f},{cy + (178 if i % 2 else 200) * math.sin(a):.1f}" stroke="{ORO}" stroke-width="{5 if i % 2 else 2.4}"/>' for i in range(60) for a in (2 * pi * i / 60,)) + f'<circle cx="{cx}" cy="{cy}" r="112" fill="none" stroke="{ORO}" stroke-width="4"/>' + palo(p, cx, cy, 86) + (f'<path transform="translate({cx},{cy + 6}) scale(52)" d="M.04,-.62L-.13,-.2L.12,-.05L-.12,.22L.02,.55L.2,-.1L-.02,-.24Z" fill="#e0ab45"/>' if p == 'P' else '')
    elif n <= 10:
        for x, y in PIP[n]: o += palo(p, cx + (x - 1) * 112, 128 + y * (CH - 256) / 6, 40, 180 if y > 3 else 0)
    else:
        o += f'<rect x="92" y="62" width="{CW - 184}" height="{CH - 124}" rx="6" fill="#f3e2bb" stroke="{ORO}" stroke-width="4"/><g clip-path="url(#z)">' + ''.join(f'<path d="M{cx},{cy}L{cx + 420 * math.cos(a):.1f},{cy + 420 * math.sin(a):.1f}L{cx + 420 * math.cos(a + .06):.1f},{cy + 420 * math.sin(a + .06):.1f}Z" fill="#e6c985"/>' for i in range(52) for a in (2 * pi * i / 52,)) + '</g><clipPath id="z"><rect x="96" y="66" width="320" height="584"/></clipPath>'; f = busto(t, p); o += f'<g transform="translate({cx},{cy})">{f}<g transform="rotate(180)">{f}</g><rect x="-160" y="-4" width="320" height="8" fill="{ORO}"/></g>' + palo(p, 128, 104, 24) + palo(p, CW - 128, CH - 104, 24, 180)
    return o
def dorso(c0, c1):
    g = '#dba84e'; cx, cy = CW / 2, CH / 2; o = f'<rect width="{CW}" height="{CH}" rx="34" fill="#fbf3e0"/><rect x="17" y="17" width="{CW - 34}" height="{CH - 34}" rx="20" fill="{c0}"/><clipPath id="dd"><rect x="40" y="40" width="{CW - 80}" height="{CH - 80}" rx="8"/></clipPath><g clip-path="url(#dd)">'
    o += ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{g}" stroke-width="1.6" opacity=".5"/>' for j in range(19) for i in range(11) for x, y in ((i * 52 - 4 + (26 if j % 2 else 0), j * 40),) for r in (16, 30, 44)) + '</g>'
    o += ''.join(f'<rect x="{d}" y="{d}" width="{CW - 2 * d}" height="{CH - 2 * d}" rx="{26 - d * .4}" fill="none" stroke="{g}" stroke-width="{w}"/>' for d, w in ((24, 3), (40, 5)))
    pet = ''.join(f'<path transform="translate({cx},{cy}) rotate({i * 15})" d="M0,-126C17,-148 15,-176 0,-196C-15,-176 -17,-148 0,-126Z" fill="{c1 if i % 2 else c0}" stroke="{g}" stroke-width="3"/>' for i in range(24)); o += f'<circle cx="{cx}" cy="{cy}" r="160" fill="{c0}" stroke="{g}" stroke-width="4"/>' + pet + f'<circle cx="{cx}" cy="{cy}" r="124" fill="{c1}" stroke="{g}" stroke-width="6"/><circle cx="{cx}" cy="{cy}" r="108" fill="{g}"/>' + ''.join(f'<path d="M{cx + 60 * math.cos(a):.1f},{cy + 60 * math.sin(a):.1f}L{cx + 100 * math.cos(a):.1f},{cy + 100 * math.sin(a):.1f}" stroke="{c0}" stroke-width="2.6"/>' for i in range(60) for a in (2 * pi * i / 60,)) + f'<g transform="translate({cx},{cy}) scale(112)">{poli(grieta(.09), f"""fill="{c0}" """)}</g>'
    for s in (-1, 1): o += f'<g transform="translate({cx},{cy}) scale(1,{s})">' + ''.join(f'<path d="M0,-{212 + 0 * k}L{-46 + 0 * k},-{300 - 10 * k}A60,60 0 0 1 {46},-{300 - 10 * k}Z" fill="{c1 if k == 0 else "none"}" stroke="{g}" stroke-width="3"/>' for k in range(1)) + ''.join(f'<path d="M0,-216L{70 * math.sin(a):.1f},{-216 - 96 * math.cos(a):.1f}" stroke="{g}" stroke-width="2.4"/>' for a in np.linspace(-.42, .42, 7)) + '</g>'
    return o
def baraja():
    """tira con las 52 cartas y dos dorsos: 9 columnas x 6 filas"""
    L = [(n, p) for p in 'PCTD' for n in range(1, 14)]; im = [a for a in svg([carta(*q) for q in L] + [dorso('#0d3b46', '#7d1020'), dorso('#7d1020', '#0d3b46')], CW, CH)]; H = np.zeros((6 * CH, 9 * CW, 4), np.float32)
    for i, a in enumerate(im): r, c = divmod(i, 9); H[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW] = a
    return H
# ------------------------------------------------------------------ la tragaperras: placas de esmalte con hilos de oro
TECLAS = dict(banco=('BANCO', '#064a34', '#0f8f63', '#053224'), racha=('RACHA', '#7c2207', '#d9640f', '#4a1204'), correo=('CORREO', '#3c1157', '#8436b4', '#280a3c'), juegos=('JUEGOS', '#0b2c6b', '#2a6fd6', '#071c47')); TW, TH = 1020, 800
def rayos(cx, cy, r0, r1, n, k=.5, extra='', fase=0): return ''.join(poli([(cx + r * math.cos(2 * pi * (i + fase + t) / n), cy + r * math.sin(2 * pi * (i + fase + t) / n)) for r, t in ((r0, -k / 2), (r1, -k / 2), (r1, k / 2), (r0, k / 2))], extra) for i in range(n))
def tecla(n):
    """capas de una tecla: (color, hilos de oro, letras, marco, hueco del marcador)"""
    t, c0, c1, c2 = TECLAS[n]; cx, cy = TW / 2, 330; dentro = f'<clipPath id="q"><path d="M70,120L120,70H{TW - 120}L{TW - 70},120V596H70Z"/></clipPath>'
    col = dentro + f'<defs><radialGradient id="g" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="620"><stop offset="0" stop-color="{c1}"/><stop offset=".45" stop-color="{c1}"/><stop offset="1" stop-color="{c0}"/></radialGradient></defs><rect width="{TW}" height="{TH}" fill="{c2}"/><g clip-path="url(#q)"><rect width="{TW}" height="{TH}" fill="{c0}"/><g fill="url(#g)">{rayos(cx, cy, 150, 900, 22, .5)}</g><circle cx="{cx}" cy="{cy}" r="232" fill="{c2}"/><circle cx="{cx}" cy="{cy}" r="206" fill="{c1}"/><circle cx="{cx}" cy="{cy}" r="176" fill="{c0}"/></g><rect x="70" y="622" width="{TW - 140}" height="122" fill="#06080c"/>'
    lin_ = lambda w: f'fill="none" stroke="#000" stroke-width="{w}"'
    hil = dentro + f'<g clip-path="url(#q)">' + ''.join(f'<path d="M{cx + 232 * math.cos(a):.1f},{cy + 232 * math.sin(a):.1f}L{cx + 900 * math.cos(a):.1f},{cy + 900 * math.sin(a):.1f}" {lin_(5)}/>' for i in range(44) for a in (2 * pi * (i + .5) / 44,)) + ''.join(f'<circle cx="{cx}" cy="{cy}" r="{r}" {lin_(w)}/>' for r, w in ((232, 9), (206, 5), (176, 7))) + ''.join(f'<path d="M{x},{596}A{r},{r} 0 0 1 {x + 2 * r},{596}" {lin_(5)}/>' for r in (34, 22) for k in range(13) for x in (70 + 34 + k * 68 - r,)) + '</g>' + ''.join(f'<circle cx="{cx + 219 * math.cos(2 * pi * i / 36):.1f}" cy="{cy + 219 * math.sin(2 * pi * i / 36):.1f}" r="7"/>' for i in range(36))
    let = f'<text x="{cx}" y="726" text-anchor="middle" font-family="limelight" font-size="128" letter-spacing="15" stroke="#000" stroke-width="7" stroke-linejoin="round">{t}</text>' + ''.join(f'<g transform="translate({x},683)">' + ''.join(poli([(s * a, -b), (s * (a + 20), -b * .25), (s * (a + 20), b * .25), (s * a, b)]) for a, b in ((0, 33), (30, 24))) + '</g>' for s, x in ((-1, 150), (1, TW - 150)))
    mar = ''.join(f'<path fill-rule="evenodd" d="M{a},{a + q}L{a + q},{a}H{TW - a - q}L{TW - a},{a + q}V{TH - a - q}L{TW - a - q},{TH - a}H{a + q}L{a},{TH - a - q}ZM{b},{b + q2}V{TH - b - q2}L{b + q2},{TH - b}H{TW - b - q2}L{TW - b},{TH - b - q2}V{b + q2}L{TW - b - q2},{b}H{b + q2}Z"/>' for a, b, q, q2 in ((6, 40, 60, 52), (54, 66, 50, 46))) + f'<rect x="66" y="594" width="{TW - 132}" height="12"/><rect x="66" y="614" width="{TW - 132}" height="7"/><rect x="66" y="746" width="{TW - 132}" height="6"/>'
    return [col, hil, let, mar]
def placas():
    """(color RGB, altura, máscara de oro, máscara de las letras) de cada tecla"""
    N = list(TECLAS); im = svg([c for n in N for c in tecla(n)], TW, TH); r = {}
    for i, n in enumerate(N):
        col, hil, let, mar = im[i * 4:i * 4 + 4]; mar_m = mar[..., 3]; oro = np.maximum.reduce([hil[..., 3], let[..., 3], mar_m]); h = np.maximum.reduce([alza(hil, .012, 4, 'redondo'), alza(let, .042, 10, 'bisel'), alza(mar, .06, 13, 'redondo')]); le = np.clip(alza(let, 1, 4, 'recto') * 1.4 - .4, 0, 1); r[n] = (col[..., :3], h, np.clip(oro - le, 0, 1), le)
    return r
def rubi(w=1200, h=400):
    """color del cabujón: rayos labrados bajo el esmalte y las letras"""
    a, b = svg([f'<defs><radialGradient id="r" gradientUnits="userSpaceOnUse" cx="600" cy="200" r="620" gradientTransform="translate(0,110) scale(1,.45)"><stop offset="0" stop-color="#ff3a34"/><stop offset=".35" stop-color="#b80a1e"/><stop offset="1" stop-color="#4a010c"/></radialGradient></defs><rect width="{w}" height="{h}" fill="url(#r)"/><g fill="#5c0210" opacity=".6">{rayos(600, 200, 0, 1200, 60, .5)}</g>', f'<text x="607" y="262" text-anchor="middle" font-family="limelight" font-size="176" letter-spacing="14" stroke="#000" stroke-width="7" stroke-linejoin="round">JUGAR</text>'], w, h); return a[..., :3], alza(b, 1, 10, 'bisel'), b[..., 3]
def pecho(w=1590, h=360, cx=795, cy=150):
    """placa entre la ventana y las teclas: sol que sale de detrás del botón"""
    a, b, c = svg([rayos(cx, cy, 240, 1200, 64, .42), ''.join(f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r * .42}" fill="none" stroke="#000" stroke-width="{k}"/>' for r, k in ((500, 12), (540, 5), (700, 5))), f'<path fill-rule="evenodd" d="M0,0H{w}V{h}H0ZM14,14V{h - 14}H{w - 14}V14Z"/>'], w, h); H = np.maximum.reduce([alza(a, .022, 9, 'redondo'), alza(b, .03, 6, 'redondo'), alza(c, .035, 8, 'redondo')]); return H, np.maximum.reduce([a[..., 3] * 1., b[..., 3], c[..., 3]])
def greca(w=1590, h=66):
    a = svg(''.join(poli([(x, 58), (x + 33, 8), (x + 66, 58), (x + 54, 58), (x + 33, 26), (x + 12, 58)]) + poli([(x + 22, 58), (x + 33, 40), (x + 44, 58)]) for x in range(3, w - 60, 66)) + f'<rect y="0" width="{w}" height="5"/><rect y="61" width="{w}" height="5"/>', w, h); return alza(a, .024, 7, 'redondo'), a[..., 3]
if __name__ == '__main__':
    import sys
    if 'placas' in sys.argv: q = placas(); cv2.imwrite('/home/claude/c/placas.png', cv2.resize(cv2.cvtColor((np.vstack([np.hstack([c * (1 - o[..., None]) + o[..., None] * np.array([.88, .66, .3]) * (.5 + 9 * h[..., None]) for c, h, o, _ in list(q.values())[i:i + 2]]) for i in (0, 2)]) * 255).clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), (1020, 800), interpolation=cv2.INTER_AREA))
    if 'baraja' in sys.argv: a = baraja(); cv2.imwrite(os.path.expanduser('~/m/baraja.png'), cv2.cvtColor((a * 255).astype(np.uint8), cv2.COLOR_RGBA2BGRA)); print(a.shape)
