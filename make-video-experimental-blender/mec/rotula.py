"""rotula.py — pone textos y transiciones sobre las escenas reveladas y escribe el video final.
python3 rotula.py <guion.py> <salida.mp4> [t0 t1] · FR=seg,seg → fotos en vez de video · PASO=k (borrador)  · PREV=.5
guion.py define: FUENTES={'A':'carpeta o mp4',…}, PISTA=[(t0,t1,'A'),…], textos(st,t,d) y, si quiere, compone(t,img)->imagen (transiciones)"""
import sys,os; A=os.path.dirname(os.path.abspath(__file__)); SOMA=os.environ.get('SOMA',os.path.join(A,'..','..','soma')); G_=os.path.abspath(sys.argv[1]); OUT=os.path.abspath(sys.argv[2]); DIRG=os.path.dirname(G_); sys.path[:0]=[A,DIRG,SOMA]; os.chdir(SOMA)
from piezas import *; import revela as rv,glob,json,subprocess,cv2,numpy as np,cairo
from soma import face,gpath
os.environ.setdefault('FRASES',DIRG+'/frases.json'); from tiempos import V
FPS=30; PASO=int(os.environ.get('PASO','1')); PREV=float(os.environ.get('PREV','1')); AC,AC2='#ff9a3a','#55e0cf'
def _inv(x): x=np.clip(x,0,.985); y=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); a=2.43*y-2.51; b=.59*y-.03; c=.14*y; return ((-b-np.sqrt(np.maximum(b*b-4*a*c,0)))/(2*a)).astype(np.float32)
LUT=_inv(np.linspace(0,1,4097))
def pon(st,rgb): q=np.clip(rgb,0,1)*4096; i=q.astype(np.int32).clip(0,4095); f=q-i; st.S[...,:3]=(LUT[i]*(1-f)+LUT[i+1]*f)/st.expo; st.S[...,3]=1
class Fuente:
    """lee cuadros por número: carpeta de EXR (los revela al vuelo) o mp4 de 10 bits con su .json"""
    def __init__(s,p):
        s.p=p; s.c={}; s.v=None
        if p.endswith('.mp4'): s.D={d['f']:d for d in json.load(open(p[:-4]+'.json'))}; s.F=sorted(s.D)
        else: s.D={int(f[-9:-4]):f for f in glob.glob(p+'/*.exr')}; s.F=sorted(s.D)
    def cerca(s,f): i=int(np.searchsorted(s.F,f)); i=min(i,len(s.F)-1); return s.F[i-1] if i and abs(s.F[i-1]-f)<=abs(s.F[i]-f) else s.F[i]
    def __call__(s,f):
        f=s.cerca(f)
        if f in s.c: return s.c[f]
        if s.p.endswith('.mp4'):
            k=s.F.index(f)
            if s.v is None or k<s.k or k>s.k+60:
                if s.v: s.v.kill()
                s.v=subprocess.Popen(['ffmpeg','-v','error','-ss',str(max(0,k/FPS-.001)),'-i',s.p,'-vf','scale=in_color_matrix=bt709','-f','rawvideo','-pix_fmt','rgb48le','-'],stdout=subprocess.PIPE); s.k=k
            while s.k<=k: b=s.v.stdout.read(1920*1080*6); s.k+=1
            r=(np.frombuffer(b,np.uint16).reshape(1080,1920,3).astype(np.float32)/65535,s.D[f])
        else: r=rv.revela(s.D[f])
        s.c={**{k:v for k,v in list(s.c.items())[-2:]},f:r}; return r
def capas_(F,f):
    """las tres capas (alambre, color, reflejos) del cuadro f"""
    if not F.p.endswith('.mp4'): return rv.capas(F.D[F.cerca(f)])
    if not hasattr(F,'kc'): F.kc=[Fuente(F.p[:-4]+f'_c{k}.mp4') for k in range(3)]
    return [q(f)[0] for q in F.kc]
def num(st,txt,x,y,size,a=1.,col='#ffffff',w=700,anchor='l',tab=True):
    """número en vivo: sin animación de entrada, cifras de ancho fijo para que no baile"""
    if a<=.01: return 0
    F=face('s',w); k=size/F.u; L=[]; X=0; W0=F.g('0')[2]*k
    for ch in txt: n,p,wd=F.g(ch); wd*=k; ww=W0 if tab and ch.isdigit() else wd; L.append((p,X+(ww-wd)/2)); X+=ww
    x0=x-(X if anchor=='r' else X/2 if anchor=='m' else 0); cx=st.cx; r,g,b=hexrgb(col); cx.save(); cx.scale(st.k,st.k); cx.new_path()
    for p,dx in L: cx.save(); cx.translate(x0+dx,y); gpath(cx,p,k); cx.restore()
    cx.set_source_rgba(0,0,.02,.35*a); cx.set_line_width(size*.07); cx.set_line_join(cairo.LINE_JOIN_ROUND); cx.stroke_preserve(); cx.set_source_rgba(r,g,b,a); cx.fill(); cx.restore(); return X
def dato(st,t,a,b,valor,unidad,rot='',x=110,y=940,size=150,col='#ffffff',acc=AC,anchor='l'):
    """medidor en vivo: rótulo arriba, número grande y unidad; entra deslizando y con una barra que se dibuja"""
    if t<a or t>b+.4: return
    e=eo(t,a,a+.5); o=e*(1-ss(t,b,b+.35)); X=num(st,valor,x,y+22*(1-e),size,o,col,750,anchor); xx=x+X+16 if anchor=='l' else x+18
    num(st,unidad,xx,y+22*(1-e),size*.36,o,acc,650,tab=False)
    cx=st.cx; cx.save(); cx.scale(st.k,st.k); r,g,bb=hexrgb(acc); L=(X+16+twidth(unidad,size*.36,'s',650))*eio(t,a+.1,a+.7,2); x0=x if anchor=='l' else x-X; cx.rectangle(x0,y+24,L,5); cx.set_source_rgba(r,g,bb,.95*o); cx.fill(); cx.restore()
    if rot: num(st,rot,x if anchor=='l' else x-X,y-size*.84,size*.27,o*.95,'#dfeaf0',550,tab=False)
def tit(st,t,txt,a,b,y=930,size=118,x=960,acc=AC,fx='focus',out='evaporate',anchor='m',w=700): T(st,txt,x,y,size,t,a,b,f='s',w=w,anchor=anchor,fx=fx,out=out,acc=acc)
def sub(st,t,txt,a,b,y=1000,size=50,x=960,anchor='m',col='#dfeaf0'): S_(st,txt,x,y,size,t,a,b,col=col,anchor=anchor,w=500)
def eti(st,t,txt,p,dx,dy,a,b,s=None,acc=AC,size=50,fija=None):
    """etiqueta con guía; si no cabe en pantalla se voltea sola. fija=(x,y): el texto se queda quieto ahí y solo la guía sigue a la pieza (piezas que giran)"""
    if t<a-.02 or t>b+.7: return
    if fija: return label(st,txt,p[0],p[1],fija[0]-p[0],fija[1]-p[1],t,a,b,size=size,acc=acc,world=False,w=650,sub=s,plate=.42)
    w=max(twidth(txt,size,'s',650),twidth(s,size*.74,'s',500) if s else 0)+40; lado=eti.m.get((txt,a))
    if lado is None: lado=eti.m[(txt,a)]=(-1 if dx>0 and p[0]+dx+w>1880 else 1 if dx<0 and p[0]+dx-w<40 else (1 if dx>0 else -1))
    m=1870-w-p[0] if lado>0 else p[0]-w-50; label(st,txt,p[0],p[1],lado*max(30,min(abs(dx),m)),dy if 70<p[1]+dy<1000 else -dy,t,a,b,size=size,acc=acc,world=False,w=650,sub=s,plate=.42)
eti.m={}
def banda_(st,y0,y1,a):
    if a<=0: return
    cx=st.cx; cx.save(); cx.scale(st.k,st.k); g=cairo.LinearGradient(0,y0,0,y1); g.add_color_stop_rgba(0,.01,.02,.03,0); g.add_color_stop_rgba(1,.01,.02,.03,a); cx.set_source(g); cx.rectangle(0,y0,1920,y1-y0); cx.fill(); cx.restore()
# ── transiciones
YY,XX=np.mgrid[0:1080,0:1920].astype(np.float32); DIA=(XX+.32*(1080-YY))/(1920+.32*1080)
def franjas(cap,p):
    """cap: imágenes de fondo a frente; p: posición (0-1) de cada frontera, de izquierda a derecha"""
    o=cap[0]
    for c,q in zip(cap[1:],p): m=np.clip((q-DIA)*900,0,1)[...,None]; o=o*(1-m)+c*m
    for q in p:
        if -.01<q<1.01: l=np.exp(-((DIA-q)*1500)**2)[...,None]; o=o*(1-l)+np.array([1.,.66,.28],np.float32)*l
    return o
def panel(fondo,im,Q,a,borde=1.):
    """pega im en el cuadrilátero Q (px) sobre fondo, con filo naranja y esquinas"""
    Q=np.ascontiguousarray(np.array(Q,np.float32)[:,:2]); M=cv2.getPerspectiveTransform(np.float32([[0,0],[1920,0],[1920,1080],[0,1080]]),Q); w=cv2.warpPerspective(im,M,(1920,1080),flags=cv2.INTER_AREA); m=cv2.warpPerspective(np.ones((1080,1920),np.float32),M,(1920,1080))[...,None]*a; o=fondo*(1-m)+w*m
    if borde>0:
        L=np.zeros((1080,1920),np.float32); q=(Q*16).astype(np.int32); cv2.polylines(L,[q.reshape(-1,1,2)],True,1.,2,cv2.LINE_AA,4)
        for i in range(4):
            for j in (i-1,(i+1)%4): e=Q[i]+(Q[j]-Q[i])*.035; cv2.line(L,tuple((Q[i]*16).astype(int).tolist()),tuple((e*16).astype(int).tolist()),1.,6,cv2.LINE_AA,4)
        L=(L*borde)[...,None]; o=o*(1-L)+np.array([1.,.72,.36],np.float32)*L
    return o
def rayos(o,ojo,Q,a):
    if ojo[2]<.12 or a<=0: return o
    L=np.zeros((1080,1920),np.float32); c=lambda v:tuple(int(np.clip(x,-20000,20000)*16) for x in v[:2]); [cv2.line(L,c(ojo),c(q),1.,2,cv2.LINE_AA,4) for q in Q]; cv2.circle(L,c(ojo),16*9,1.,-1,cv2.LINE_AA,4); L=(L*a)[...,None]; return o*(1-L)+np.array([1.,.62,.24],np.float32)*L
mez=lambda a,b,k: a*(1-k)+b*k
def main():
    ns=globals(); exec(compile(open(G_).read(),G_,'exec'),ns); Fu={k:Fuente(p if os.path.isabs(p) else os.path.join(DIRG,p)) for k,p in FUENTES.items()}; ns['Fu']=Fu
    def cuadro(t):
        f=int(round(t*FPS)); k=[q for a,b,q in PISTA if a-1e-6<=t<b-1e-6]; k=k[0] if k else PISTA[-1][2]; im,d=Fu[k](f); im,d=compone(t,f,im,d,k) if 'compone' in ns else (im,d); return im,d
    st=Stage(prev=PREV); st.vig=0.; st.bloom=.08; R=os.environ.get('FR'); a,b=(float(sys.argv[3]),float(sys.argv[4])) if len(sys.argv)>4 else (PISTA[0][0],PISTA[-1][1])
    def hace(t):
        im,d=cuadro(t); im=im if PREV==1 else cv2.resize(im,(st.W,st.H),interpolation=cv2.INTER_AREA); st.alpha=1.; st.begin(t); st.cam(0,0,1); pon(st,im.astype(np.float32)); textos(st,t,d); return st.end(grain=1.6,fade=float(min(1,(t-PISTA[0][0]+.05)/.5,(PISTA[-1][1]-t)/.7)))
    if R:
        I=[]; 
        for x in R.split(','): o=hace(float(x)).copy(); cv2.putText(o,x,(12,34),0,1,(255,255,255),2); I.append(cv2.resize(o,(960,540),interpolation=cv2.INTER_AREA))
        n=2; I+=[I[0]*0]*(-len(I)%n); cv2.imwrite(OUT,np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,90]); return
    V_=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{st.W}x{st.H}','-r',str(FPS/PASO),'-i','-','-c:v','libx264','-preset','medium','-crf',os.environ.get('CRF','16'),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709',OUT],stdin=subprocess.PIPE)
    for f in range(int(round(a*FPS)),int(round(b*FPS)),PASO): V_.stdin.write(hace(f/FPS).tobytes())
    V_.stdin.close(); assert V_.wait()==0; print('listo',OUT)
if __name__=='__main__': main()
