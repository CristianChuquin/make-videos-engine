"""postproduccion de anime. Uso (escenas.py = tu archivo, base.mov = montaje sin letras):
 python3 hacer.py preparar
 python3 hacer.py golpes base.mov                                   cortes y golpes reales, de imagen y de sonido
 python3 hacer.py cola   base.mov base2.mov 7                       alarga el ultimo plano, en silencio, para el logotipo
 python3 hacer.py ver    escenas.py base.mov hoja.jpg 2.3,7.9,15.2 [columnas] [ancho]    cuadros sueltos ya terminados
 python3 hacer.py sonido escenas.py base.mov mezcla.wav
 python3 hacer.py film   escenas.py base.mov final.mp4 [mezcla.wav]  render por partes; si se corta, repite la orden y sigue
 python3 hacer.py tira   final.mp4 tira.jpg 52-72,158-182            fotogramas seguidos, para revisar cada efecto"""
import sys,os,subprocess,time,glob
A=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,A)
def info(f):
    r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-count_packets','-show_entries','stream=width,height,avg_frame_rate,nb_read_packets','-of','default=nw=1:nk=1',f],capture_output=True,text=True,check=True).stdout.split(); a,b=map(int,r[2].split('/')); return int(r[0]),int(r[1]),a/b,int(r[3])
def entorno(b): w,h,f,n=info(b); os.environ['POST_TAM']=f'{w}x{h}'; os.environ['POST_FPS']=str(f); os.environ['POST_BASE']=os.path.abspath(b); return n
def escenas(p): import importlib.util as u; sys.path.insert(0,os.path.dirname(os.path.abspath(p))); s=u.spec_from_file_location('escenas_',p); m=u.module_from_spec(s); s.loader.exec_module(m); return m
def preparar():
    try: import numpy,scipy,cv2,cairo,fontTools
    except ImportError: subprocess.run([sys.executable,'-m','pip','install','-q','--break-system-packages','numpy','scipy','opencv-python-headless','pycairo','fonttools'],check=True)
    if not os.path.exists(A+'/soma/eng.so'): subprocess.run('gcc -O3 -march=native -mprefer-vector-width=256 -ffast-math -shared -fPIC -o eng.so eng.c -lm',shell=True,cwd=A+'/soma',check=True)
def rotulo(cv2,f,x): cv2.putText(f,x,(5,17),0,.5,(0,0,0),4,16); cv2.putText(f,x,(5,17),0,.5,(0,255,255),1,16); return f
def pega(L,col,out): import numpy as np,cv2; h,w=L[0].shape[:2]; r=-(-len(L)//col); S=np.zeros((r*h,col*w,3),np.uint8); [S.__setitem__((slice(i//col*h,i//col*h+h),slice(i%col*w,i%col*w+w)),f) for i,f in enumerate(L)]; cv2.imwrite(out,S,[1,90]); print(out)
def golpes(b):
    import numpy as np,cv2
    w,h,fps,N=info(b); v=cv2.VideoCapture(b); p=None; D=[]
    while True:
        ok,f=v.read()
        if not ok: break
        f=cv2.resize(f,(135,int(135*h/w)),interpolation=3).astype(np.int16); D.append(0 if p is None else float(np.abs(f-p).mean())); p=f
    D=np.array(D); m=np.array([np.median(D[max(0,i-8):i+9]) for i in range(len(D))]); print('cortes o saltos de imagen (segundo, fotograma):',', '.join(f'{i/fps:.2f} f{i}' for i in range(1,len(D)) if D[i]>18 and D[i]>2.6*m[i]))
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',b,'-vn','-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.int16)/32768.; k=320; s=x[:len(x)//k*k].reshape(-1,k); e=20*np.log10(np.sqrt((s**2).mean(1))+1e-5); d=e[3:]-e[:-3]; o=[]
    for i in np.argsort(-d):
        if d[i]<11 or e[i+3]<-34: continue
        if all(abs(i-j)>12 for j in o): o.append(i)
        if len(o)>=40: break
    print('ataques de sonido (segundo, subida en dB):',', '.join(f'{(i+3)*.02:.2f} +{d[i]:.0f}' for i in sorted(o)))
def cola(b,out,seg):
    w,h,f,n=info(b); s=float(seg); subprocess.run(['ffmpeg','-v','error','-y','-i',b,'-filter_complex',f'[0:v]tpad=stop_mode=clone:stop_duration={s}[v];[0:a]apad=pad_dur={s}[a]','-map','[v]','-map','[a]','-t',str(n/f+s),'-c:v','libx264','-preset','medium','-crf','10','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','pcm_s16le',out],check=True); a=info(out); print(f'{out}: {a[3]} fotogramas, {a[3]/a[2]:.2f} s; el logotipo puede empezar en A={n/f-1.5:.2f}')
def ver(p,b,out,T,col=8,w=250):
    entorno(b); E=escenas(p); import cv2; from post import parada,FPS; v=cv2.VideoCapture(b); L=[]; q=time.time()
    for x in T.split(','): n=round(float(x)*FPS); v.set(1,parada(n,getattr(E,'PARADAS',[]))); f=E.cuadro(v.read()[1],n); L.append(rotulo(cv2,cv2.resize(f,(int(w),int(int(w)*f.shape[0]/f.shape[1])),interpolation=3),f'{n/FPS:.2f}'))
    print(f'{(time.time()-q)/len(L):.1f} s por cuadro'); pega(L,int(col),out)
def parte(p,b,x0,x1,o):
    entorno(b); E=escenas(p); import cv2; from post import parada,FPS,W,H; x0,x1=int(x0),int(x1); v=cv2.VideoCapture(b); v.set(1,x0); C={}; nx=x0; P=getattr(E,'PARADAS',[])
    f=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',o+'.tmp.mp4'],stdin=subprocess.PIPE)
    for n in range(x0,x1):
        s=parada(n,P)
        while nx<=s:
            ok,im=v.read()
            if not ok: break
            C[nx]=im; nx+=1; C.pop(nx-14,None)
        f.stdin.write(E.cuadro(C.get(s,C[max(C)]).copy(),n).tobytes())
    f.stdin.close()
    if f.wait()==0: os.replace(o+'.tmp.mp4',o)
def film(p,b,out,wav=None):
    N=entorno(b); d=out+'_partes'; os.makedirs(d,exist_ok=True); k=max(2,-(-N//200)); q=[(i*N//k,(i+1)*N//k,f'{d}/p{i:02d}.mp4') for i in range(k)]; mt=max(os.path.getmtime(p),os.path.getmtime(b)); pend=[x for x in q if not os.path.exists(x[2]) or os.path.getmtime(x[2])<mt]; run=[]; t0=time.time(); mal=0
    while pend or run:
        while pend and len(run)<max(1,os.cpu_count() or 2) and time.time()-t0<400: x=pend.pop(0); run.append((x,subprocess.Popen([sys.executable,__file__,'parte',p,b,str(x[0]),str(x[1]),x[2]])))
        time.sleep(1); fin=[r for r in run if r[1].poll() is not None]; run=[r for r in run if r[1].poll() is None]
        for x,r in fin: ok=r.returncode==0 and os.path.exists(x[2]); mal+=not ok; print('lista' if ok else 'FALLA',x[2],f'{time.time()-t0:.0f} s',flush=True)
        if mal: sys.exit('ERROR: mira el fallo de arriba')
        if pend and not run and time.time()-t0>=400: sys.exit(f'SIGUE: faltan {len(pend)} partes; repite la misma orden')
    open(d+'/l.txt','w').write(''.join(f"file '{os.path.abspath(x[2])}'\n" for x in q)); c=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',d+'/l.txt']+(['-i',wav] if wav else ['-i',b])
    subprocess.run(c+['-map','0:v','-map','1:a?','-c:v','libx264','-preset','medium','-b:v','17M','-maxrate','26M','-bufsize','34M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-af','apad','-shortest','-movflags','+faststart',out],check=True); w,h,f,n=info(out); print(f'{out}: {n} fotogramas de {N}, {w}x{h}, {os.path.getsize(out)/1e6:.0f} MB', 'OK' if n==N else 'REVISA')
def tira(f,out,R):
    import cv2; w,h,_,_=info(f); v=cv2.VideoCapture(f); L=[]; W=134 if h>w else 240
    for r in R.split(','):
        a,b=map(int,r.split('-')); v.set(1,a)
        for n in range(a,b): ok,x=v.read(); L.append(rotulo(cv2,cv2.resize(x,(W,W*h//w),interpolation=3),str(n)))
    pega(L,19 if h>w else 10,out)
if __name__=='__main__':
    if len(sys.argv)<2: sys.exit(__doc__)
    preparar(); o,*r=sys.argv[1:]
    if o=='sonido': p,b,out=r; entorno(b); E=escenas(p); from sonido import mezcla; mezcla(b,out,getattr(E,'SONIDO',{}))
    elif o!='preparar': dict(golpes=golpes,cola=cola,ver=ver,parte=parte,film=film,tira=tira)[o](*r)
    else: import post; print('postproduccion lista')
