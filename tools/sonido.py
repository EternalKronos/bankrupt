# Recorta un efecto de Epidemic Sound y lo deja en juego/snd. Antes hay que buscarlo con SearchSoundEffects guardando el resultado en un archivo.
# python3 sonido.py "titulo exacto" nombre inicio duracion [volumen] [bucle]
import sys,json,glob,subprocess,os
t,n,s,d=sys.argv[1:5]; s=str(float(s)); v=sys.argv[5] if len(sys.argv)>5 else '1'
for f in glob.glob('/tmp/claude-tool-results/*/*.txt'):
    try: j=json.load(open(f))
    except Exception: continue
    for q in (j.get('data',{}).get('soundEffects') or {}).get('nodes',[]):
        q=q['soundEffect']
        if q['title']==t:
            os.makedirs('/tmp/snd',exist_ok=True); r=f'/tmp/snd/{q["id"]}.mp3'
            if not os.path.exists(r): subprocess.run(['curl','-sL','-o',r,q['audioFile']['lqmp3Url']],check=True)
            o=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','juego','snd',n+'.mp3'); d=float(d); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',s,'-t',str(d),'-i',r,'-af',f'volume={v},afade=t=out:st={max(0,d-.12)}:d=0.12','-ac','1','-b:a','80k',o],check=True); print(n,os.path.getsize(o)//1024,'KB',q['id']); sys.exit()
print('NO',t)
