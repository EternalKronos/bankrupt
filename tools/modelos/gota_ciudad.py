# ciudad nevada de noche, tras la ventana de La gota
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, random
R=random.Random(12); W,H=1100,1300; K=2
def sky():
    y=np.linspace(0,1,H*K)[:,None]; a=np.array([7,11,30]);b=np.array([22,34,72]);c=np.array([78,66,92]); k=np.clip(y/.62,0,1); o=a+(b-a)*k**1.2; g=np.exp(-((y-.66)/.13)**2); o=o+(c-o)*g*.75
    return Image.fromarray(np.repeat(o[:,None,:],W*K,1).clip(0,255).astype('uint8'))
im=sky(); d=ImageDraw.Draw(im); 
for _ in range(240): x,y=R.random()*W*K,R.random()*H*K*.5; r=R.choice([1,1,1,2]); v=R.randint(90,200); d.ellipse((x,y,x+r,y+r),fill=(v,v,min(255,v+20)))
# luna con halo
hal=Image.new('RGB',im.size); h=ImageDraw.Draw(hal); mx,my=770*K,250*K; h.ellipse((mx-150*K,my-150*K,mx+150*K,my+150*K),fill=(46,54,84)); im=Image.blend(im,Image.fromarray(np.clip(np.asarray(im).astype(int)+np.asarray(hal.filter(ImageFilter.GaussianBlur(70*K))),0,255).astype('uint8')),1); d=ImageDraw.Draw(im); d.ellipse((mx-38*K,my-38*K,mx+38*K,my+38*K),fill=(246,240,216))
for _ in range(9): x,y,r=mx+R.randint(-24,20)*K,my+R.randint(-24,20)*K,R.randint(4,10)*K; d.ellipse((x,y,x+r,y+r),fill=(226,218,196))
glow=Image.new('RGB',im.size); G=ImageDraw.Draw(glow)
def win(x,y,w,h,c): d.rectangle((x,y,x+w,y+h),fill=c); G.rectangle((x-2,y-2,x+w+2,y+h+2),fill=tuple(int(q*.8) for q in c))
CO=[(255,196,104),(255,176,84),(255,214,140),(255,160,80),(170,200,255)]
def casa(x,w,top,base,col,snow=(150,166,204),kind=0):
    d.rectangle((x,top,x+w,base),fill=col); hi=tuple(min(255,int(c*1.35)+8) for c in col); d.rectangle((x,top,x+5*K,base),fill=hi)
    if kind==0: # tejado a dos aguas con nieve y chimenea
        r=w*.34; d.polygon([(x-6*K,top),(x+w/2,top-r),(x+w+6*K,top)],fill=tuple(int(c*.7) for c in col)); d.polygon([(x-7*K,top+3*K),(x+w/2,top-r-4*K),(x+w+7*K,top+3*K),(x+w-2*K,top-3*K),(x+w/2,top-r+11*K),(x+2*K,top-3*K)],fill=snow); cx=x+w*.72; d.rectangle((cx,top-r*.9,cx+9*K,top-r*.2),fill=col); d.rectangle((cx-2*K,top-r*.9-4*K,cx+11*K,top-r*.9),fill=snow); win(x+w/2-5*K,top-r*.42,10*K,12*K,CO[0])
    elif kind==1: # mansarda
        r=26*K; d.polygon([(x-3*K,top),(x+7*K,top-r),(x+w-7*K,top-r),(x+w+3*K,top)],fill=(34,40,62)); d.rectangle((x+6*K,top-r-4*K,x+w-6*K,top-r+2*K),fill=snow); d.rectangle((x-4*K,top-3*K,x+w+4*K,top+3*K),fill=snow)
        for q in range(int(w/(24*K))): xx=x+12*K+q*24*K; d.rectangle((xx-3*K,top-20*K,xx+12*K,top-4*K),fill=(20,24,40)); (win(xx,top-18*K,9*K,13*K,R.choice(CO)) if R.random()<.6 else None)
    else: d.rectangle((x-3*K,top-4*K,x+w+3*K,top+2*K),fill=snow)
    nx=max(2,int(w/(17*K))); gx=w/nx; y=top+14*K
    while y<base:
        for i in range(nx):
            if R.random()<.42: win(x+gx*(i+.28),y,gx*.44,13*K,R.choice(CO))
            else: d.rectangle((x+gx*(i+.28),y,x+gx*.72+gx*i,y+13*K),fill=tuple(int(c*.6) for c in col))
        y+=24*K
def torre(x,base,h,w,col):
    d.rectangle((x-w/2,base-h,x+w/2,base),fill=col); d.rectangle((x-w/2,base-h,x-w/2+4*K,base),fill=tuple(int(c*1.5) for c in col)); d.rectangle((x-w*.6,base-h-5*K,x+w*.6,base-h),fill=(150,166,204)); y=base-h; d.rectangle((x-w*.36,y-34*K,x+w*.36,y-5*K),fill=col); [win(x-w*.24+i*w*.18,y-28*K,w*.1,20*K,CO[2]) for i in range(3)]; d.pieslice((x-w*.44,y-34*K-w*.42,x+w*.44,y-34*K+w*.42),180,360,fill=(44,62,84)); d.arc((x-w*.44,y-34*K-w*.42,x+w*.44,y-34*K+w*.42),200,300,fill=(170,186,220),width=4*K); d.polygon([(x-3*K,y-34*K-w*.4),(x,y-34*K-w*.4-46*K),(x+3*K,y-34*K-w*.4)],fill=(200,176,110)); d.ellipse((x-4*K,y-38*K-w*.4-46*K,x+4*K,y-30*K-w*.4-46*K),fill=(255,226,150))
    r=w*.33; cy=base-h+w*.55; G.ellipse((x-r,cy-r,x+r,cy+r),fill=(255,214,140)); d.ellipse((x-r-3*K,cy-r-3*K,x+r+3*K,cy+r+3*K),fill=(96,72,34)); d.ellipse((x-r,cy-r,x+r,cy+r),fill=(255,236,190))
    import math
    for i in range(12): a=i*math.pi/6; d.ellipse((x+r*.8*math.cos(a)-K,cy+r*.8*math.sin(a)-K,x+r*.8*math.cos(a)+K,cy+r*.8*math.sin(a)+K),fill=(40,26,14))
    d.line((x,cy,x-2*K,cy-r*.72),fill=(40,26,14),width=2*K); d.line((x,cy,x-r*.28,cy-r*.42),fill=(40,26,14),width=3*K)
# capas de lejos a cerca
B=1000*K
for lay,(n,lo,hi,col) in enumerate([(26,250,350,(38,46,78)),(17,170,270,(27,33,60)),(12,70,190,(17,21,42))]):
    if lay==1: torre(395*K,B,470*K,64*K,(30,37,66)); 
    if lay==2: 
        x=880*K; d.rectangle((x,B-330*K,x+46*K,B),fill=(22,27,50)); d.polygon([(x-5*K,B-330*K),(x+23*K,B-450*K),(x+51*K,B-330*K)],fill=(36,46,74)); d.line((x+23*K,B-330*K,x-4*K,B-332*K),fill=(150,166,204),width=5*K); d.line((x+2*K,B-352*K,x+23*K,B-446*K),fill=(150,166,204),width=4*K); win(x+17*K,B-300*K,12*K,26*K,CO[0])
    x=-20*K
    while x<W*K: w=R.randint(48,96)*K*(1+.18*lay); casa(x,w,B-R.randint(lo,hi)*K,B+400*K,tuple(int(c*R.uniform(.85,1.15)) for c in col),kind=R.choice([0,1,2,0,1])); x+=w+R.randint(-2,5)*K
    hz=Image.new('RGB',im.size,(70,74,116)); m=Image.new('L',im.size,0); M=ImageDraw.Draw(m); M.rectangle((0,B-hi*K,W*K,H*K),fill=[44,24,0][lay]); im.paste(hz,(0,0),m.filter(ImageFilter.GaussianBlur(30*K))); d=ImageDraw.Draw(im)
# farolas
for i in range(16): x=R.random()*W*K; y=B+R.randint(20,150)*K; r=R.randint(3,6)*K; G.ellipse((x-r*2,y-r*2,x+r*2,y+r*2),fill=(255,190,110)); d.ellipse((x-r,y-r,x+r,y+r),fill=(255,230,180))
a=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(float); g=glow.resize((W,H),Image.LANCZOS); a+=np.asarray(g.filter(ImageFilter.GaussianBlur(5))).astype(float)*.4+np.asarray(g.filter(ImageFilter.GaussianBlur(26))).astype(float)*.55
o=Image.fromarray(a.clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.1)); o.save('/tmp/ciudad.png'); o.save('/tmp/gota_ciudad.jpg',quality=84)
