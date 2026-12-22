"""herr — herramientas de producción. Se ejecuta desde la carpeta del video (donde están video.py y words.json):
  herr.py hoja  <modulo|video> t1,t2,… salida.jpg [columnas]     hoja de contactos en tiempos exactos
  herr.py film  <modulo|video> t0 t1 salida.mp4                  un tramo
  herr.py cola  [t0 t1]                                          reparte video.py (o un rango) en tramos de 45 s → jobs.txt
  herr.py montar voz.m4a salida.mp4 [duración]                   une out/*.mp4 sin recomprimir, pone la voz y comprueba
  herr.py ritmo salida.jpg t0 t1 [cada]                          hoja de un tramo YA renderizado, para revisarlo"""
import sys,os,glob,subprocess,importlib
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.getcwd(),AQ]; sys.path.append(AQ+'/ejemplos/clase16')
import cv2,numpy as np
def render_de(n):
    if n!='video': return importlib.import_module(n).render
    E=importlib.import_module('video').ESCENAS
    def r(st,t): importlib.import_module(next((m for a,b,m in E if a<=t<b-1e-6),E[-1][2])).render(st,t)
    return r
def hoja(n,ts,out,c=4):
    from soma import Stage
    R=render_de(n); st=Stage(prev=1/c if c>2 else .5); o=[]
    for t in ts: st.fade=1.; st.alpha=1.; R(st,t); f=st.end().copy(); cv2.putText(f,f'{t:.1f}',(6,18),0,.55,(0,255,255),1); o.append(f)
    while len(o)%c: o.append(o[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]))
def film(n,a,b,out):
    from soma import film as F
    F(render_de(n),a,b,out,crf=20,preset='faster')
def cola(a=None,b=None):
    E=importlib.import_module('video').ESCENAS; F=30; L=[]
    for x,y,m in E:
        x,y=(max(x,a),min(y,b)) if a is not None else (x,y); i,e=round(x*F),round(y*F)
        while i<e: j=min(e,i+45*F); j=e if e-j<10*F else j; L.append(f'{m} {i/F:.6f} {j/F:.6f}'); i=j
    open('jobs.txt','a').write('\n'.join(L)+'\n'); print(len(L),'tramos en cola')
def dur(f,s='format=duration',x=()): return subprocess.run(['ffprobe','-v','error',*x,'-show_entries',s,'-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().split('\n')[0]
def montar(voz,out,D=None):
    fs=sorted((float(os.path.basename(f)[:-4]),f) for f in glob.glob('out/[0-9]*.mp4')); assert os.path.exists('out') and fs,'no hay tramos'
    if os.path.exists('work.log') and 'FALLO' in open('work.log').read(): print('OJO: hay FALLO en work.log')
    n=0
    for i,(a,f) in enumerate(fs):   # sin huecos ni solapes
        assert abs(a*30-round(a*30))<.01 and round(a*30)==n,f'hueco antes de {f}: esperado {n/30:.3f}'; n+=int(dur(f,'stream=nb_frames',('-select_streams','v')).strip(','))
    open('lista.txt','w').write(''.join(f"file '{f}'\n" for _,f in fs)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','lista.txt','-i',voz,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',out],check=True)
    print('video',n/30,'s · voz',dur(voz),'s'); assert abs(n/30-float(dur(voz)))<.12,'el video y la voz no duran lo mismo'
    def fr(f,k): v=cv2.VideoCapture(f); q=int(v.get(7)); v.set(1,k if k>=0 else q+k); return cv2.resize(v.read()[1],(480,270),interpolation=cv2.INTER_AREA).astype(int)
    for (_,f),(b,g) in zip(fs,fs[1:]):
        x,y,z=fr(f,-2),fr(f,-1),fr(g,0); d1,d2=abs(x-y).mean(),abs(y-z).mean()
        if d2>d1*2+1.6: print(f'SALTO en la unión {b:.2f}: {d1:.2f} → {d2:.2f}')
    e=subprocess.run(['ffmpeg','-v','error','-i',out,'-f','null','-'],capture_output=True,text=True).stderr; print('decodifica sin errores' if not e else e[:400])
    s=subprocess.run(['ffmpeg','-i',out,'-vn','-af','silencedetect=n=-42dB:d=1','-f','null','-'],capture_output=True,text=True).stderr.count('silence_start'); print('silencios > 1 s:',s,'· MB:',round(os.path.getsize(out)/1e6))
def ritmo(out,a,b,q=2.5):
    fs=sorted((float(os.path.basename(f)[:-4]),f) for f in glob.glob('out/[0-9]*.mp4')); o=[]; t=a
    while t<b:
        g=[(s,f) for s,f in fs if s<=t+1e-6]
        if g: s,f=g[-1]; v=cv2.VideoCapture(f); v.set(1,round((t-s)*30)); k,z=v.read()
        if g and k: z=cv2.resize(z,(384,216),interpolation=cv2.INTER_AREA); cv2.putText(z,f'{t:.1f}',(5,16),0,.5,(0,255,255),1); o.append(z)
        t+=q
    while len(o)%5: o.append(o[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(o[i:i+5]) for i in range(0,len(o),5)]))
if __name__=='__main__':
    c,*A=sys.argv[1:] or ['']
    if c=='hoja': hoja(A[0],[float(x) for x in A[1].split(',')],A[2],int(A[3]) if len(A)>3 else 4)
    elif c=='film': film(A[0],float(A[1]),float(A[2]),A[3])
    elif c=='cola': cola(*map(float,A))
    elif c=='montar': montar(*A[:2])
    elif c=='ritmo': ritmo(A[0],*map(float,A[1:]))
    else: print(__doc__)
