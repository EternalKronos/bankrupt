#!/usr/bin/env python3
"""Texturas del casino de la entrada: alfombra (un tramo entero, 3,5 x 8), mármol (4 x 4), papel (2 x 2), madera y tapete de ruleta. Las usan el juego y casino.py.
python3 tools/modelos/casino_arte.py"""
import os, io, base64, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import map_coordinates, gaussian_filter
from playwright.sync_api import sync_playwright
AQ = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(AQ, '..', '..', 'juego', 'img', ''); L = os.path.join(AQ, '..', 'lib', 'fuentes')
rng = np.random.default_rng(5)
def ruido(h, w, f, oct=5, per=.55):
    """ruido fractal que casa por los bordes"""
    o = np.zeros((h, w)); a = 1; s = 0
    for k in range(oct):
        fy, fx = f[0] * 2 ** k, f[1] * 2 ** k; g = rng.random((fy, fx)); y, x = np.mgrid[0:h, 0:w]; o += a * map_coordinates(g, [y * fy / h, x * fx / w], order=3, mode='grid-wrap'); s += a; a *= per
    return o / s
def guarda(a, n, q=86): im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')); im.save(IMG + n + '.webp', quality=q, method=6); print(n, im.size, os.path.getsize(IMG + n + '.webp') // 1024, 'KB')
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
JS = r'''()=>{const out={},P=Math.PI,mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]};
const poly=(x,p)=>{x.beginPath();p.forEach((q,i)=>x[i?'lineTo':'moveTo'](...q));x.closePath()};
{ // alfombra: 896 x 2048
const [c,x]=mk(896,2048),W=896,H=2048,gold='#c8913a',dk='#3c0710',md='#6b0f1f',lt='#8a1a2a',nv='#0e2b36',cr='#e8c98e';x.fillStyle=md;x.fillRect(0,0,W,H);
const u=64;for(let j=-1;j<H/(u*.5)+2;j++)for(let i=-1;i<W/u+2;i++){const X=i*u+(j%2?u/2:0),Y=H-j*u*.5;}
for(let j=Math.ceil(H/32)+2;j>=-2;j--){const Y=j*32;for(let i=-1;i<=14;i++){const X=i*64+(j&1?32:0)+W/2-448;for(let k=0;k<4;k++){x.beginPath();x.arc(X,Y,32-k*8,P,0);x.closePath();x.fillStyle=[dk,md,lt,md][k];x.fill()}x.beginPath();x.arc(X,Y,31,P,0);x.strokeStyle='#a4702c55';x.lineWidth=2;x.stroke()}}
const med=(cy,R,big)=>{x.save();x.translate(W/2,cy);const st=(n,r0,r1,f,o=0)=>{x.beginPath();for(let i=0;i<n*2;i++){const a=(i+o)*P/n-P/2,r=i%2?r0:r1;x[i?'lineTo':'moveTo'](r*Math.cos(a),r*Math.sin(a))}x.closePath();x.fillStyle=f;x.fill()};const ci=(r,f)=>{x.beginPath();x.arc(0,0,r,0,7);x.fillStyle=f;x.fill()};
st(16,R*.9,R*1.06,gold);st(16,R*.87,R*1.02,dk);ci(R*.86,gold);ci(R*.83,nv);st(24,R*.52,R*.8,gold);st(24,R*.5,R*.76,md);ci(R*.54,gold);ci(R*.51,dk);if(big){for(let i=0;i<32;i++){x.save();x.rotate(i*P/16);x.fillStyle=gold;x.fillRect(-2,-R*.49,4,R*.07);x.restore()}ci(R*.4,gold);ci(R*.375,md);const z=[[.1,-.7],[-.12,-.26],[.12,-.1],[-.14,.28],[.02,.7]].map(([a,b])=>[a*R*.4,b*R*.46]),w=R*.034;poly(x,[...z.map(([a,b])=>[a+w,b]),...z.map(([a,b])=>[a-w,b]).reverse()]);x.fillStyle=gold;x.fill()}else{st(8,R*.16,R*.44,gold);st(8,R*.13,R*.38,md);ci(R*.12,cr)}x.restore()};
for(const Y of [0,1024,2048]){for(const s of [-1,1]){x.save();x.translate(W/2,Y);poly(x,[[0,-430*1],[300,0],[0,430],[-300,0]]);x.restore()}}
const rombo=(cy,a,b,f)=>{poly(x,[[W/2,cy-b],[W/2+a,cy],[W/2,cy+b],[W/2-a,cy]]);x.fillStyle=f;x.fill()};
for(const Y of [512,1536]){rombo(Y,318,470,gold);rombo(Y,308,455,nv);rombo(Y,286,423,gold);rombo(Y,281,416,md);for(let k=0;k<7;k++){x.save();x.translate(W/2,Y);x.strokeStyle=gold;x.lineWidth=3;const q=1-k*.07;poly(x,[[0,-400*q],[270*q,0],[0,400*q],[-270*q,0]]);x.globalAlpha=.5-.06*k;x.stroke();x.restore()}med(Y,212,1)}
for(const Y of [0,1024,2048])med(Y,120,0);
for(const s of [0,1]){x.save();if(s){x.translate(W,0);x.scale(-1,1)}x.fillStyle=nv;x.fillRect(0,0,118,H);x.fillStyle=gold;x.fillRect(0,0,9,H);x.fillRect(16,0,3,H);x.fillRect(100,0,3,H);x.fillRect(109,0,9,H);for(let y=0;y<H;y+=64){poly(x,[[24,y],[60,y+32],[24,y+64]]);x.fillStyle=md;x.fill();poly(x,[[96,y],[60,y+32],[96,y+64]]);x.fillStyle=md;x.fill();poly(x,[[60,y+8],[78,y+32],[60,y+56],[42,y+32]]);x.fillStyle=gold;x.fill();poly(x,[[60,y+16],[72,y+32],[60,y+48],[48,y+32]]);x.fillStyle=cr;x.fill()}x.restore()}
out.alf=c.toDataURL()}
{ // papel: 768 x 768, abanicos con filo dorado
const [c,x]=mk(768,768),u=192;x.fillStyle='#0c3b46';x.fillRect(0,0,768,768);for(let j=10;j>=-1;j--)for(let i=-1;i<=5;i++){const X=i*u+(j&1?u/2:0),Y=j*u*.5;x.save();x.beginPath();x.arc(X,Y,u/2,P,0);x.closePath();x.fillStyle='#0d4451';x.fill();x.lineWidth=5;x.strokeStyle='#d09a45';x.stroke();x.clip();for(const [r,f] of [[.82,'#0a333d'],[.62,'#0e4b59']]){x.beginPath();x.arc(X,Y,u/2*r,0,7);x.fillStyle=f;x.fill();x.lineWidth=1.6;x.strokeStyle='#b98436';x.stroke()}x.strokeStyle='#c08c3c';x.lineWidth=1.8;for(let k=1;k<9;k++){const a=P+k*P/9;x.beginPath();x.moveTo(X+Math.cos(a)*u*.09,Y+Math.sin(a)*u*.09);x.lineTo(X+Math.cos(a)*u*.31,Y+Math.sin(a)*u*.31);x.stroke()}x.beginPath();x.arc(X,Y,u*.075,0,7);x.fillStyle='#d8a552';x.fill();x.restore()}
out.pap=c.toDataURL()}
{ // tapete: 1024 (a lo largo) x 448
const [c,x]=mk(1024,448),g='#f0dfae';x.fillStyle='#0b4a38';x.fillRect(0,0,1024,448);x.strokeStyle=g;x.fillStyle=g;x.lineWidth=3;const x0=300,y0=70,cw=52,ch=72,rojo=[1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36];x.textAlign='center';x.textBaseline='middle';
for(let i=0;i<12;i++)for(let j=0;j<3;j++){const n=i*3+3-j,X=x0+i*cw,Y=y0+j*ch;x.strokeRect(X,Y,cw,ch);x.fillStyle=rojo.includes(n)?'#a3141f':'#0d0f12';x.beginPath();x.ellipse(X+cw/2,Y+ch/2,20,28,0,0,7);x.fill();x.fillStyle=g;x.save();x.translate(X+cw/2,Y+ch/2);x.rotate(-P/2);x.font='400 26px "Rozha One"';x.fillText(n,0,2);x.restore()}
x.beginPath();x.moveTo(x0,y0);x.lineTo(x0-40,y0);x.quadraticCurveTo(x0-74,y0+ch*1.5,x0-40,y0+ch*3);x.lineTo(x0,y0+ch*3);x.stroke();x.font='400 34px "Rozha One"';x.save();x.translate(x0-28,y0+ch*1.5);x.rotate(-P/2);x.fillText('0',0,0);x.restore();
['1-12','13-24','25-36'].forEach((t,i)=>{x.strokeRect(x0+i*cw*4,y0+ch*3,cw*4,44);x.font='400 24px "Rozha One"';x.fillText(t,x0+cw*(i*4+2),y0+ch*3+23)});['Falta','Par','','','Impar','Pasa'].forEach((t,i)=>{const X=x0+i*cw*2,Y=y0+ch*3+44;x.strokeRect(X,Y,cw*2,48);if(t)x.fillText(t,X+cw,Y+25);else{x.fillStyle=i==2?'#a3141f':'#0d0f12';poly(x,[[X+cw,Y+7],[X+cw*1.7,Y+24],[X+cw,Y+41],[X+cw*.3,Y+24]]);x.fill();x.fillStyle=g}});x.lineWidth=5;x.strokeRect(14,14,996,420);out.tap=c.toDataURL()}
return out}'''
with sync_playwright() as P:
    b = P.chromium.launch(); p = b.new_page(); f = base64.b64encode(open(os.path.join(L, 'rozha-one-latin-400-normal.woff2'), 'rb').read()).decode(); p.set_content(f"<style>@font-face{{font-family:'Rozha One';src:url(data:font/woff2;base64,{f})}}</style><p style=\"font-family:'Rozha One'\">1</p>"); p.evaluate("document.fonts.load('30px \"Rozha One\"')"); r = {k: np.asarray(Image.open(io.BytesIO(base64.b64decode(v.split(',')[1]))).convert('RGB')) / 255. for k, v in p.evaluate(JS).items()}; b.close()
a = r['alf']; h, w = a.shape[:2]; n = ruido(h, w, (64, 28), 5, .8); fib = gaussian_filter(rng.random((h, w)), (1.6, .5), mode='wrap'); fib = (fib - fib.mean()) / fib.std(); guarda(a * (.8 + .4 * n)[..., None] * (1 + .085 * fib)[..., None], 'casino_alfombra', 82)
a = r['pap']; h, w = a.shape[:2]; guarda(a * (.88 + .24 * ruido(h, w, (6, 6), 5))[..., None], 'casino_papel', 84)
a = r['tap']; h, w = a.shape[:2]; guarda(a * (.92 + .16 * rng.random((h, w)))[..., None], 'casino_tapete', 84)
# mármol: losas giradas de dos tonos, vetas de oro, junta de latón y rombos pequeños
N = 1024; y, x = np.mgrid[0:N, 0:N] / N; wx, wy = ruido(N, N, (3, 3), 6), ruido(N, N, (3, 3), 6)
def vetas(f, k, s): n = map_coordinates(ruido(N, N, f, 6, .6), [((y + s * (wy - .5)) * N) % N, ((x + s * (wx - .5)) * N) % N], order=1, mode='grid-wrap'); return np.exp(-np.abs(n - .5) * k)
u = (x + y) * 2; v = (x - y) * 2; iu, iv = np.floor(u), np.floor(v); alt = (iu + iv) % 2; fu, fv = np.abs(u - np.round(u)), np.abs(v - np.round(v)); base = np.where(alt[..., None] > .5, rgb('#12302c'), rgb('#141a1b')); ve = np.where(alt > .5, vetas((4, 4), 55, .35), np.roll(vetas((4, 4), 60, .35), 300, 0)); ve2 = vetas((9, 9), 40, .2) * .35
m = base * (.75 + .5 * ruido(N, N, (8, 8), 5))[..., None]; m = m + (rgb('#c3a676') - m) * np.clip(ve * .5 + ve2 * .35, 0, 1)[..., None]; j = np.clip(1 - np.minimum(fu, fv) / .0065, 0, 1); m = m + (rgb('#c8963f') - m) * np.minimum(1, j * 1.6)[..., None]; d = np.maximum(fu, fv); q = np.clip((.062 - d) / .004, 0, 1); m = m + (rgb('#c8963f') - m) * q[..., None]; q = np.clip((.05 - d) / .004, 0, 1); m = m + (rgb('#6d1220') - m) * q[..., None]; guarda(m, 'casino_marmol', 86)
# madera
h, w = 512, 512; y, x = np.mgrid[0:h, 0:w] / h; g = ruido(h, w, (2, 10), 6, .6); ani = .5 + .5 * np.sin(2 * np.pi * (x * 6 + 2.2 * ruido(h, w, (1, 4), 4) + g)); fi = gaussian_filter(rng.random((h, w)), (14, .7), mode='wrap'); fi = (fi - fi.mean()) / fi.std(); c = rgb('#4a2111') + (rgb('#8a4a26') - rgb('#4a2111')) * (ani * .55 + g * .35)[..., None]; guarda(c * (1 + .09 * fi)[..., None], 'casino_madera', 84)
