"""rotula.py — pone textos y transiciones sobre las escenas reveladas y escribe el video final.
python3 rotula.py <guion.py> <salida.mp4> [t0 t1] · FR=seg,seg → fotos en vez de video · PASO=k (borrador)  · PREV=.5
guion.py define: FUENTES={'A':'carpeta o mp4',…}, PISTA=[(t0,t1,'A'),…], textos(st,t,d) y, si quiere, compone(t,img)->imagen (transiciones)"""
import sys,os; A=os.path.dirname(os.path.abspath(__file__)); SOMA=os.environ.get('SOMA',os.path.join(A,'../../soma')); G_=os.path.abspath(sys.argv[1]); OUT=os.path.abspath(sys.argv[2]); DIRG=os.path.dirname(G_); sys.path[:0]=[A,DIRG,SOMA]; os.chdir(SOMA)
from piezas import *; import revela as rv,glob,json,subprocess,cv2,numpy as np,cairo
from soma import face,gpath
os.environ.setdefault('FRASES',DIRG+'/frases.json'); from tiempos import V
FPS=30; PASO=int(os.environ.get('PASO','1')); PREV=float(os.environ.get('PREV','1')); AC,AC2='#ff9a3a','#55e0cf'; ACENTO='#f0c987'   # cada obra define su ACENTO en guion.py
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
def dato(st,t,a,b,valor,unidad,rot='',x=110,y=940,size=150,col='#ffffff',acc=None,anchor='l'):
    """medidor en vivo: rótulo arriba, número grande y unidad; entra deslizando y con una barra que se dibuja"""
    if t<a or t>b+.4: return
    acc=acc or ACENTO; e=eo(t,a,a+.5); o=e*(1-ss(t,b,b+.35)); X=num(st,valor,x,y+22*(1-e),size,o,col,750,anchor); xx=x+X+16 if anchor=='l' else x+18
    num(st,unidad,xx,y+22*(1-e),size*.36,o,acc,650,tab=False)
    cx=st.cx; cx.save(); cx.scale(st.k,st.k); r,g,bb=hexrgb(acc); L=(X+16+twidth(unidad,size*.36,'s',650))*eio(t,a+.1,a+.7,2); x0=x if anchor=='l' else x-X; cx.rectangle(x0,y+24,L,5); cx.set_source_rgba(r,g,bb,.95*o); cx.fill(); cx.restore()
    if rot: num(st,rot,x if anchor=='l' else x-X,y-size*.84,size*.27,o*.95,'#dfeaf0',550,tab=False)
def tit(st,t,txt,a,b,y=930,size=118,x=960,acc=None,fx='focus',out='evaporate',anchor='m',w=700): T(st,txt,x,y,size,t,a,b,f='s',w=w,anchor=anchor,fx=fx,out=out,acc=acc or ACENTO)
def sub(st,t,txt,a,b,y=1000,size=50,x=960,anchor='m',col='#dfeaf0'): S_(st,txt,x,y,size,t,a,b,col=col,anchor=anchor,w=500)
def eti(st,t,txt,p,dx,dy,a,b,s=None,acc=None,size=50,fija=None):
    """etiqueta con guía; si no cabe en pantalla se voltea sola. fija=(x,y): el texto se queda quieto ahí y solo la guía sigue a la pieza (piezas que giran)"""
    if t<a-.02 or t>b+.7: return
    acc=acc or ACENTO
    if fija: return label(st,txt,p[0],p[1],fija[0]-p[0],fija[1]-p[1],t,a,b,size=size,acc=acc,world=False,w=650,sub=s,plate=.42)
    w=max(twidth(txt,size,'s',650),twidth(s,size*.74,'s',500) if s else 0)+40; lado=eti.m.get((txt,a))
    if lado is None: lado=eti.m[(txt,a)]=(-1 if dx>0 and p[0]+dx+w>1880 else 1 if dx<0 and p[0]+dx-w<40 else (1 if dx>0 else -1))
    m=1870-w-p[0] if lado>0 else p[0]-w-50; label(st,txt,p[0],p[1],lado*max(30,min(abs(dx),m)),dy if 70<p[1]+dy<1000 else -dy,t,a,b,size=size,acc=acc,world=False,w=650,sub=s,plate=.42)
eti.m={}
def flecha(st,t,p,q,a,b,txt=None,s=None,acc=None,curva=.18,gr=9,size=46):
    """flecha que nace en q, crece hasta señalar p (puntos en pantalla) y late suave. Con txt lleva su rótulo en el origen"""
    if t<a or t>b+.45: return
    acc=acc or ACENTO; e=eio(t,a,a+.6,2); o=1-ss(t,b,b+.4); p,q=np.array(p[:2],float),np.array(q[:2],float); v=p-q; l=np.linalg.norm(v)+1e-6; n=np.array([-v[1],v[0]])/l; p=p-v/l*(14+6*math.sin((t-a)*3.2)); c=(p+q)/2+n*l*curva; u=np.linspace(0,e,28)[:,None]; P=(1-u)**2*q+2*u*(1-u)*c+u*u*p; d=P[-1]-P[-3]; d=d/(np.linalg.norm(d)+1e-6); m=np.array([-d[1],d[0]]); h=34*min(1,e*2.5); cx=st.cx; r,g,bb=hexrgb(acc); cx.save(); cx.scale(st.k,st.k); cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.set_line_join(cairo.LINE_JOIN_ROUND)
    for k,(lw,co) in enumerate(((gr+9,(0,0,.02,.45*o)),(gr,(r,g,bb,o)))):
        cx.set_source_rgba(*co); cx.set_line_width(lw); cx.new_path(); cx.move_to(*P[0]); [cx.line_to(*x) for x in P[1:]]; cx.stroke(); A=P[-1]+d*h*.55; B1,B2=P[-1]-d*h*.45+m*h*.62,P[-1]-d*h*.45-m*h*.62; cx.move_to(*A); cx.line_to(*B1); cx.line_to(*(P[-1]-d*h*.18)); cx.line_to(*B2); cx.close_path()
        if not k: cx.set_line_width(9); cx.stroke()
        else: cx.fill()
    cx.restore()
    if txt:
        W=max(twidth(txt,size,'s',650),twidth(s,size*.7,'s',500) if s else 0)
        if abs(v[0])>1.6*abs(v[1]): x=q[0]-W*1.04-34 if v[0]>0 else q[0]+34; y=q[1]+size*(.34-(.36 if s else 0))      # flecha casi horizontal: el rótulo va detrás de la cola
        else: x=q[0]-W/2; y=q[1]+(size*1.05 if q[1]>p[1] else -size*(.45+(.85 if s else 0)))
        x=min(max(x,60),1860-W); S_(st,txt,x,y,size,t,a+.1,b,w=650,fx='lumen'); (S_(st,s,x,y+size*.86,size*.7,t,a+.3,b,w=500,col=acc,fx='glide') if s else None)
def cota(st,t,p0,p1,a,b,txt,lado=1,sep=0,acc=None,size=46):
    """línea de medida entre dos puntos en pantalla, con topes y el valor al lado: da la escala"""
    if t<a or t>b+.45: return
    acc=acc or ACENTO; e=eio(t,a,a+.8,2); o=1-ss(t,b,b+.4); p0,p1=np.array(p0[:2],float),np.array(p1[:2],float); d=p1-p0; l=np.linalg.norm(d)+1e-6; d/=l; n=np.array([-d[1],d[0]])*lado; p0=p0+n*sep; p1=p1+n*sep; m=(p0+p1)/2; A,B=m-d*l/2*e,m+d*l/2*e; r,g,bb=hexrgb(acc); cx=st.cx; cx.save(); cx.scale(st.k,st.k)
    for lw,co in ((9,(0,0,.02,.45*o)),(3.6,(r,g,bb,o))): cx.set_line_width(lw); cx.set_source_rgba(*co); [(cx.move_to(*u),cx.line_to(*v),cx.stroke()) for u,v in ((A,B),(A-n*17,A+n*17),(B-n*17,B+n*17))]
    cx.restore(); W=twidth(txt,size,'s',700); q=m+n*(30 if abs(n[0])>.5 else 44); x=q[0]-(W if n[0]<-.5 else 0 if n[0]>.5 else W/2); banda=eio(t,a+.3,a+.7,2)*o; glass(st,x-16,q[1]-size*.66,W+32,size*1.3,12,min(1,banda*2),dark=.55,edge=acc) if banda>.02 else None; S_(st,txt,x,q[1]+size*.34,size,t,a+.35,b,w=700,fx='lumen')
def cuadro(st,t,a,b,titulo,lineas=(),x=90,y=150,w=640,num_=None,acc=None,size=54):
    """cuadro de explicación: placa de vidrio con título y de 1 a 3 ideas cortas que entran una tras otra. lineas=[(segundo,'texto'),…] atadas a la voz"""
    if t<a or t>b+.6: return
    acc=acc or ACENTO; e=eio(t,a,a+.55,2)*(1-eio(t,b+.1,b+.5,2)); n=len(lineas); H=size*1.5+n*size*1.08+26; r,g,bb=hexrgb(acc); glass(st,x,y,w,H*e,18,min(1,e*3),dark=.66,edge=acc); cx=st.cx; cx.save(); cx.scale(st.k,st.k); cx.rectangle(x+28,y+size*1.42,(w-56)*eio(t,a+.3,a+.9,2)*(e>.6),3); cx.set_source_rgba(r,g,bb,.9*e); cx.fill(); cx.restore(); dx=0
    if num_: S_(st,num_,x+28,y+size*1.08,size,t,a+.2,b,col=acc,w=750,fx='glide'); dx=twidth(num_,size,'s',750)+22
    S_(st,titulo,x+28+dx,y+size*1.08,size*min(1,(w-56-dx)/max(1,twidth(titulo,size,'s',700))),t,a+.25,b,w=700,fx='lumen')
    for i,(ta,tx) in enumerate(lineas): yy=y+size*(2.35+1.08*i); k=min(1,(w-90)/max(1,twidth(tx,size*.74,'s',500))); S_(st,tx,x+60,yy,size*.74*k,t,max(ta,a+.5),b,col='#e8edf0',w=500,fx='glide'); st.dots([(x+38,yy-size*.24,7*float(ss(t,ta,ta+.3))+.01,10,*(lin(acc)*1.2),float(ss(t,ta,ta+.3)*(1-ss(t,b,b+.3))),0)],world=False)
def lupa(im,p,r,z,q,a):
    """en compone(): círculo que amplía z veces lo que hay en p (px) y lo muestra en q; a = 0-1"""
    if a<=.01: return im
    R=int(r); y0,x0=int(np.clip(p[1]-R/z,0,1080-2*R/z)),int(np.clip(p[0]-R/z,0,1920-2*R/z)); k=int(2*R/z); c=cv2.resize(im[y0:y0+k,x0:x0+k],(2*R,2*R),interpolation=cv2.INTER_CUBIC); o=im.copy(); D=np.hypot(XX-q[0],YY-q[1]); L=np.zeros((1080,1920),np.float32); col=np.array(hexrgb(ACENTO),np.float32); d=np.array(q,float)-np.array(p[:2],float); l=np.linalg.norm(d)+1e-6; cv2.line(L,tuple((np.array(p[:2])*16).astype(int).tolist()),tuple(((np.array(q)-d/l*R*a)*16).astype(int).tolist()),1.,3,cv2.LINE_AA,4); cv2.circle(L,tuple((np.array(p[:2])*16).astype(int).tolist()),int(R/z*16),1.,3,cv2.LINE_AA,4); o=o*(1-.95*a*L[...,None])+col*(.95*a*L)[...,None]; ys,xs=slice(max(0,int(q[1])-R),min(1080,int(q[1])+R)),slice(max(0,int(q[0])-R),min(1920,int(q[0])+R)); g=c[ys.start-int(q[1])+R:ys.stop-int(q[1])+R,xs.start-int(q[0])+R:xs.stop-int(q[0])+R]; m=np.clip((R*a-D[ys,xs]),0,1)[...,None]; b=np.exp(-((D[ys,xs]-R*a+3)/3.)**2)[...,None]; o[ys,xs]=(o[ys,xs]*(1-m)+g*m)*(1-b)+col*b; return o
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
