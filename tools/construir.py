#!/usr/bin/env python3
"""Prepara el juego y los parches de BankRupt.

  construir.py web                       deja en salida/www el juego listo para la app (sin depender de internet)
  construir.py parche                    publica en canal/ lo que ha cambiado y actualiza canal/canal.json (N sale de juego/version.js)
  construir.py app CODIGO NOMBRE APK     anuncia en el canal una versión nueva de la app
"""
import hashlib, json, os, re, shutil, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda *a: os.path.join(R, *a)
FONTS = "".join(f"@font-face{{font-family:'{n}';font-weight:{w};font-display:block;src:url(fuentes/{f}) format('woff2');unicode-range:{u}}}\n" for n, w, f, u in [
    ("Rozha One", "400", "rozha-one-latin-400-normal.woff2", "U+0000-00FF,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212"), ("Rozha One", "400", "rozha-one-latin-ext-400-normal.woff2", "U+0100-02AF,U+1E00-1EFF"),
    ("Limelight", "400", "limelight-latin-400-normal.woff2", "U+0000-00FF"), ("Instrument Sans", "400 700", "instrument-sans-latin-wght-normal.woff2", "U+0000-00FF,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212"), ("Instrument Sans", "400 700", "instrument-sans-latin-ext-wght-normal.woff2", "U+0100-02AF,U+1E00-1EFF")])
def version(): return int(re.search(r"\bv:\s*(\d+)", open(J("juego", "version.js"), encoding="utf-8").read()).group(1))
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def web():
    o = J("salida", "www"); shutil.rmtree(o, ignore_errors=True); shutil.copytree(J("juego"), o); shutil.copytree(J("tools", "lib", "fuentes"), os.path.join(o, "fuentes")); shutil.copy(J("tools", "lib", "three.min.js"), o)
    p = os.path.join(o, "index.html"); h = open(p, encoding="utf-8").read()
    h = re.sub(r'<link rel="preconnect"[^>]*>\n?', "", h); h = re.sub(r'<link rel="stylesheet" href="https://fonts[^>]*>', '<link rel="stylesheet" href="fuentes.css">', h); h = re.sub(r'https://cdn\.jsdelivr\.net/npm/three@[^"]*', "three.min.js", h); h = re.sub(r'<meta name="claude:search"[^>]*>\n?', "", h)
    if re.search(r'(src|href)="https?://', h): sys.exit("Queda algo que se carga de internet en index.html")
    q = os.path.join(o, "style.css"); c = open(q, encoding="utf-8").read()  # los WebView viejos no entienden "inset"
    def lados(m): v = m.group(1).split(); v = v + v[:1] if len(v) == 1 else v; t, r = v[0], v[1]; b = v[2] if len(v) > 2 else t; l = v[3] if len(v) > 3 else r; return f"top:{t};right:{r};bottom:{b};left:{l}"
    c = re.sub(r"(?<![\w-])inset:([^;}]+)", lados, c); open(q, "w", encoding="utf-8").write(c)
    open(p, "w", encoding="utf-8").write(h); open(os.path.join(o, "fuentes.css"), "w").write(FONTS)
    f = {}
    for d, _, fs in sorted(os.walk(o)):
        for n in sorted(fs): q = os.path.join(d, n); f[os.path.relpath(q, o).replace(os.sep, "/")] = [sha(q), os.path.getsize(q)]
    json.dump({"v": version(), "f": f}, open(os.path.join(o, "lista.json"), "w"), separators=(",", ":")); return o
def canal(): 
    p = J("canal", "canal.json"); return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
def guarda(c): json.dump(c, open(J("canal", "canal.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def viejos():
    """los WebView de hace unos años no entienden esto y el juego no abriría"""
    m = [f"{f}: {x}" for f in sorted(os.listdir(J("juego"))) if f.endswith(".js") for x in re.findall(r"\?\?=|\|\|=|&&=|\.replaceAll\(|structuredClone|\.at\(-\d", open(J("juego", f), encoding="utf-8").read())]
    if m: sys.exit("Esto no funciona en WebView viejos: " + ", ".join(m))
def parche():
    """los archivos van a canal/f/ con su sha256 por nombre; la app solo baja los que no tiene"""
    viejos(); v, c = version(), canal(); viejo = c.get("piezas", {}).get("v", 0)
    if v <= viejo: sys.exit(f"El canal ya va por la {viejo}: sube el número en juego/version.js")
    o = web(); F = J("canal", "f"); os.makedirs(F, exist_ok=True); l = json.load(open(os.path.join(o, "lista.json"))); n = J("canal", f"v{v}.json"); shutil.copy(os.path.join(o, "lista.json"), n); nuevos = 0
    for p, (h, t) in l["f"].items():
        if not os.path.exists(os.path.join(F, h)): shutil.copy(os.path.join(o, p), os.path.join(F, h)); nuevos += t
    c["piezas"] = {"v": v, "url": os.path.basename(n), "sha256": sha(n), "minApp": c.get("piezas", {}).get("minApp", 2)}; guarda(c); usa = set()
    for x in os.listdir(J("canal")):   # se conservan las tres ultimas versiones
        m = re.match(r"v(\d+)\.json$", x)
        if m and int(m.group(1)) < v - 2: os.remove(J("canal", x))
        elif m: usa |= {h for h, _ in json.load(open(J("canal", x)))["f"].values()}
    for h in os.listdir(F):
        if h not in usa: os.remove(os.path.join(F, h))
    print(f"Parche {v}: {nuevos // 1024} KB nuevos de {sum(t for _, t in l['f'].values()) // 1024} KB")
def app(code, name, apk): 
    c = canal(); d = J("canal", f"BankRupt-{name}.apk")
    if os.path.abspath(apk) != d: shutil.copy(apk, d)
    c["app"] = {"code": int(code), "nombre": name, "url": os.path.basename(d), "sha256": sha(d)}; guarda(c); print("App", name, "anunciada")
if __name__ == "__main__": {"web": web, "parche": parche, "app": app}[sys.argv[1]](*sys.argv[2:])
