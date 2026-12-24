import ctypes as C, numpy as np, math, cairo, cv2, subprocess, json, os, sys, functools
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.basePen import BasePen
cv2.setNumThreads(1)
HERE=os.path.dirname(os.path.abspath(__file__))
L=C.CDLL(HERE+'/eng.so')
FP=C.POINTER(C.c_float)
class Prim(C.Structure): _fields_=[(n,C.c_float) for n in 'type op k cx cy a b ang r x2 y2 r2'.split()]+[('off',C.c_int),('n',C.c_int)]
BF=[('ox',1),('oy',1),('ang',1),('scl',1),('T',1),('deep',3),('base',3),('rim',3)]+[(n,1) for n in 'ac ae rimk sss spec gloss wob wobf wobt bump bumpf tex texf text gran granf halo halor blur op refr emis stripe stripef stripea Lx Ly Lz shade chrom mode'.split()]
class Body(C.Structure): _fields_=[(n,C.c_float*3 if k==3 else C.c_float) for n,k in BF]
L.eng_body.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.POINTER(Body)]
for f,a in dict(eng_line=[C.c_void_p,C.c_int,C.c_void_p]+[C.c_float]*4, eng_dots=[C.c_void_p,C.c_int], eng_bg=[C.c_void_p]*4+[C.c_float]*5, eng_down=[C.c_void_p], eng_final=[C.c_void_p]+[C.c_float]*4+[C.c_uint32,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p], eng_init=[C.c_int,C.c_int,C.c_void_p,C.c_void_p]).items(): getattr(L,f).argtypes=a; getattr(L,f).restype=None
L.eng_body.restype=None
TAU=math.tau
# ---------- ruido en mosaico
def _noise():
    p=HERE+'/noise.npy'
    if os.path.exists(p): return np.load(p)
    rs=np.random.RandomState(7); n=512; f=np.fft.fftfreq(n)*n; fx,fy=np.meshgrid(f,f); r=np.hypot(fx,fy); r[0,0]=1
    def fbm(b,lo,hi):
        s=np.fft.fft2(rs.randn(n,n)); a=np.where((r>=lo)&(r<=hi),r**-b,0); x=np.fft.ifft2(s*a).real; x=(x-x.mean())/x.std(); return x
    v=fbm(1.75,2,90); v01=np.clip(v*.18+.5,0,1)
    pts=rs.rand(420,2)*n; yy,xx=np.mgrid[0:n,0:n]; best=np.full((n,n),1e9)
    for px,py in pts:
        dx=np.abs(xx-px); dx=np.minimum(dx,n-dx); dy=np.abs(yy-py); dy=np.minimum(dy,n-dy); best=np.minimum(best,dx*dx+dy*dy)
    wor=np.clip(1-np.sqrt(best)/rs.uniform(9,9.01),0,1)
    b=fbm(1.5,3,60); gx=(np.roll(b,-1,1)-np.roll(b,1,1)); gy=(np.roll(b,-1,0)-np.roll(b,1,0)); gx/=gx.std()*2.2; gy/=gy.std()*2.2
    lo=fbm(1.2,2,11); md=fbm(.6,4,16); b2=fbm(1.3,3,18); g2x=(np.roll(b2,-1,1)-np.roll(b2,1,1)); g2y=(np.roll(b2,-1,0)-np.roll(b2,1,0)); g2x/=g2x.std()*2.2; g2y/=g2y.std()*2.2
    o=np.stack([np.stack([v01,wor,gx,gy],-1),np.stack([np.clip(lo*.18+.5,0,1),np.clip(md*.16+.5,0,1),g2x,g2y],-1)]).astype(np.float32); np.save(p,o); return o
N4=np.ascontiguousarray(_noise())
# ---------- color
def lin(h):
    if not isinstance(h,str): return np.array(h,float)
    h=h.lstrip('#'); c=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
lin=functools.lru_cache(None)(lin)
def mixc(a,b,t): return lin(a)*(1-t)+lin(b)*t if isinstance(a,str) or isinstance(b,str) else np.asarray(a)*(1-t)+np.asarray(b)*t
def _c(a): return lin(a) if isinstance(a,str) else np.asarray(a,float)
def cmix(a,b,t): return _c(a)*(1-t)+_c(b)*t
# ---------- easing
clamp=lambda x,a=0.,b=1.: a if x<a else (b if x>b else x)
def ss(t,a=0.,b=1.): x=clamp((t-a)/(b-a) if b!=a else float(t>=a)); return x*x*(3-2*x)
def ramp(t,a,b): return clamp((t-a)/(b-a))
def eo(t,a=0.,b=1.,p=3): return 1-(1-ramp(t,a,b))**p
def eio(t,a=0.,b=1.,p=3): x=ramp(t,a,b); return .5*(2*x)**p if x<.5 else 1-.5*(2-2*x)**p
def back(t,a=0.,b=1.,s=1.6): x=ramp(t,a,b)-1; return 1+x*x*((s+1)*x+s)
def spring(t,f=2.2,z=5.): return 1-math.exp(-z*t)*math.cos(TAU*f*t) if t>0 else 0.
def lerp(a,b,t): return a+(b-a)*t
def h1(i,s=0): x=math.sin(i*127.1+s*311.7+1.3)*43758.5453; return x-math.floor(x)
def wob(t,i=0,f=1.): return math.sin(t*f*1.3+i*2.1)*.6+math.sin(t*f*.71+i*5.3)*.4
# ---------- materiales
BASE=dict(deep='#2a0f1c',base='#ff9d7a',rim='#ffd7b8',ac=.62,ae=.95,rimk=1.,sss=.5,spec=.7,gloss=1.,wob=0,wobf=.6,bump=.10,bumpf=1.4,tex=.35,texf=.55,gran=.25,granf=.8,halo=.05,halor=26,refr=0,emis=0,stripe=0,stripef=20,stripea=0,shade=1,chrom=0,T=None)
def M(**k): d=dict(BASE); d.update(k); return d
# ---------- lienzo
class Stage:
    def __init__(s,W=None,H=None,prev=1.):
        if W is None: W,H=(1080,1920) if os.environ.get('SOMA_FORMATO')=='9:16' else (1920,1080)   # vertical: SOMA_FORMATO=9:16, textos en px de 1080×1920
        s.W,s.H=int(W*prev)//4*4,int(H*prev)//4*4; s.k=s.W/W; s.mx,s.my=W/2,H/2; s.S=np.zeros((s.H,s.W,4),np.float32); L.eng_init(s.W,s.H,s.S.ctypes.data,N4.ctypes.data)
        s.dn=np.zeros((s.H//4,s.W//4,3),np.float32); s.out=np.zeros((s.H,s.W,3),np.uint8); s.ov=cairo.ImageSurface(cairo.FORMAT_ARGB32,s.W,s.H); s.cx=cairo.Context(s.ov); s.cam(0,0,1); s.t=0; s.fade=1.; s.expo=.92; s.vig=.50; s.bloom=.50; s.n=0; s.Ldir=(-.50,-.62,.60); s.alpha=1.; s.ovk=1.
    def cam(s,x=0,y=0,z=1.,rot=0.): s.camx,s.camy,s.z,s.rot=x,y,z,rot; s.cr,s.sr=math.cos(rot),math.sin(rot)
    def P(s,x,y,par=1.):
        z=s.z**par if par!=1 else s.z; dx,dy=(x-s.camx*par)*z,(y-s.camy*par)*z
        return ((dx*s.cr-dy*s.sr)+s.mx)*s.k,((dx*s.sr+dy*s.cr)+s.my)*s.k
    def begin(s,t): s.t=t; s.cx.set_operator(cairo.OPERATOR_CLEAR); s.cx.paint(); s.cx.set_operator(cairo.OPERATOR_OVER); s.cx.identity_matrix()
    def bg(s,c0,c1,c2,light=(-.35,-.32,3.2),t=None,ox=0,oy=0,zoom=1.,amt=1.):
        a=[np.ascontiguousarray(_c(c),np.float32) for c in (c0,c1,c2)]; li=np.array(light,np.float32); L.eng_bg(a[0].ctypes.data,a[1].ctypes.data,a[2].ctypes.data,li.ctypes.data,s.t if t is None else t,ox,oy,zoom,amt)
    def body(s,prims,mat,at=None,ang=0.,scl=None,op=1.,blur=0.,par=1.,mode=0,seed=0.,**ov):
        """prims en mundo relativo a `at`. (tipo, op, k, ...)"""
        op*=s.alpha
        if op<=.003: return
        ax,ay=at if at is not None else (0,0); z=(s.z**par if par!=1 else s.z)*s.k; ca,sa=math.cos(ang),math.sin(ang); arr=(Prim*len(prims))(); ex=[]; R=0; rt=s.rot
        def W(x,y): return s.P(ax+x*ca-y*sa,ay+x*sa+y*ca,par)
        for i,p in enumerate(prims):
            q=arr[i]; ty=p[0]; q.op=p[1]; q.k=p[2]*z
            if ty=='e': q.type=0; q.cx,q.cy=W(p[3],p[4]); q.a,q.b=max(p[5]*z,.6),max(p[6]*z,.6); q.ang=(p[7] if len(p)>7 else 0)+ang+rt; r=max(p[5],p[6])
            elif ty=='b': q.type=1; q.cx,q.cy=W(p[3],p[4]); q.a,q.b=p[5]*z,p[6]*z; q.ang=p[7]+ang+rt; q.r=min(p[8],p[5]*.98,p[6]*.98)*z; r=min(p[5],p[6])
            elif ty=='c': q.type=2; q.cx,q.cy=W(p[3],p[4]); q.a=p[5]*z; q.x2,q.y2=W(p[6],p[7]); q.r2=p[8]*z; r=max(p[5],p[8])
            elif ty=='p': # polígono convexo: ('p',op,k,cx,cy,[(x,y)..],round)
                q.type=3; q.cx,q.cy=W(p[3],p[4]); v=[(x*z,y*z) for x,y in p[5]]; c,n_=math.cos(ang+rt),math.sin(ang+rt); v=[(x*c-y*n_,x*n_+y*c) for x,y in v]; q.off=len(ex); m=0; area=sum(v[j-1][0]*v[j][1]-v[j][0]*v[j-1][1] for j in range(len(v))); sg=1 if area>0 else -1; q.n=len(v)
                for j in range(len(v)):
                    x0,y0=v[j-1]; x1,y1=v[j]; l=math.hypot(x1-x0,y1-y0)+1e-6; nx,ny=(y1-y0)/l*sg,-(x1-x0)/l*sg; ex+=[nx,ny,nx*x0+ny*y0]; m=max(m,math.hypot(x0,y0))
                q.a=m; q.r=p[6]*z; r=m/z*.8
            if p[1]==0: R=max(R,r)
        m=dict(mat); m.update(ov); b=Body(); b.ox,b.oy=W(0,0); b.ang=ang+rt; sc=scl or R*2; b.scl=sc*2*z; b.T=(m['T'] or R)*z
        for n in ('deep','base','rim'): getattr(b,n)[:]=[float(v) for v in _c(m[n])]
        for n in 'ac ae rimk sss spec gloss wobf bump bumpf tex texf gran granf emis stripe stripef stripea shade chrom'.split(): setattr(b,n,m[n])
        b.wob=m['wob']*z; b.halor=max(m['halor']*z,1); b.halo=m['halo']; b.refr=m['refr']*z; b.blur=blur*s.k; b.op=op; b.mode=mode; b.wobt=s.t+seed*9.7; b.text=s.t*.6+seed*13.1; b.Lx,b.Ly,b.Lz=s.Ldir
        ox=seed*7.31; b.ox-=0; exa=np.array(ex or [0],np.float32); L.eng_body(C.byref(arr),len(prims),exa.ctypes.data,C.byref(b))
    def line(s,pts,col,w=3.,inten=1.,halo=.25,halor=16.,alpha=0.,par=1.,wi=None):
        if len(pts)<2 or inten*s.alpha<=.003: return
        z=(s.z**par if par!=1 else s.z)*s.k; a=np.zeros((len(pts),4),np.float32)
        for i,p in enumerate(pts): x,y=s.P(p[0],p[1],par); hw=(p[2] if len(p)>2 else w)*.5*z; q=min(1,hw/.62); a[i]=(x,y,max(hw,.62),(p[3] if len(p)>3 else 1)*q)
        c=np.array(_c(col),np.float32); L.eng_line(a.ctypes.data,len(pts),c.ctypes.data,inten*s.alpha,halo*s.alpha,max(halor*z,1),alpha*s.alpha)
    def dots(s,A,world=True,par=1.):
        """A: (n,9) x,y,r,blur,r,g,b,alpha,modo"""
        A=np.array(A,np.float32).reshape(-1,9)
        if not len(A): return
        if world:
            z=s.z**par if par!=1 else s.z; dx=(A[:,0]-s.camx*par)*z; dy=(A[:,1]-s.camy*par)*z; A[:,0]=(dx*s.cr-dy*s.sr+s.mx)*s.k; A[:,1]=(dx*s.sr+dy*s.cr+s.my)*s.k; A[:,2]*=z*s.k; A[:,3]*=s.k
        else: A[:,:4]*=s.k
        q=np.minimum(1,A[:,2]/.75); A[:,7]*=s.alpha*q*q; A[:,2]=np.maximum(A[:,2],.75); A=np.ascontiguousarray(A[A[:,7]>.003]); L.eng_dots(A.ctypes.data,len(A))
    def end(s,grain=2.2,fade=None):
        L.eng_down(s.dn.ctypes.data); k=s.k; s.ov.flush(); al=cv2.resize(np.frombuffer(s.ov.get_data(),np.uint8).reshape(s.H,s.W,4)[:,:,3],(s.W//4,s.H//4),interpolation=cv2.INTER_AREA); sh=None
        if al.max()>8: q=al.astype(np.float32)/255; sh=np.ascontiguousarray(np.minimum(cv2.GaussianBlur(q,(0,0),2.2*s.k+.3)*.55+cv2.GaussianBlur(q,(0,0),7*s.k+.3)*.75,.78),np.float32)
        a=cv2.GaussianBlur(s.dn,(0,0),4*k+.5); sm=cv2.resize(s.dn,(s.W//16,s.H//16),interpolation=cv2.INTER_AREA); b=cv2.resize(cv2.GaussianBlur(sm,(0,0),6*k+.5),(s.W//4,s.H//4),interpolation=cv2.INTER_LINEAR); bl=np.ascontiguousarray(a*.6+b*.75); s.n+=1
        f=np.array([s.fade if fade is None else fade],np.float32); L.eng_final(bl.ctypes.data,s.bloom,s.expo,s.vig,grain,s.n*7919+int(s.t*1000),np.frombuffer(s.ov.get_data(),np.uint8).ctypes.data,sh.ctypes.data if sh is not None else None,f.ctypes.data,s.out.ctypes.data); return s.out
# ---------- tipografía variable
FD=HERE+'/fuentes/'
class _Pen(BasePen):
    def __init__(s,g): super().__init__(g); s.o=[]
    def _moveTo(s,p): s.o.append(('M',p))
    def _lineTo(s,p): s.o.append(('L',p))
    def _curveToOne(s,a,b,c): s.o.append(('C',a,b,c))
    def _closePath(s): s.o.append(('Z',))
class Face:
    def __init__(s,file,axes):
        key=HERE+'/fc_'+file.split('.')[0]+'_'+'_'.join(f'{k}{v}' for k,v in axes.items())+'.ttf'
        if not os.path.exists(key):
            f=TTFont(FD+file); f=instantiateVariableFont(f,axes) if axes else f; f.save(key+str(os.getpid())); os.replace(key+str(os.getpid()),key)
        s.f=TTFont(key); s.gs=s.f.getGlyphSet(); s.cm=s.f.getBestCmap(); s.u=s.f['head'].unitsPerEm; s.c={}; s.k={}
        s.kern=None
        if 'GPOS' in s.f: s._kern()
    def _kern(s):
        G=s.f['GPOS'].table; idx=set(); 
        for fr in G.FeatureList.FeatureRecord:
            if fr.FeatureTag=='kern': idx|=set(fr.Feature.LookupListIndex)
        s.subs=[]
        for i in sorted(idx):
            for st in G.LookupList.Lookup[i].SubTable:
                if st.LookupType==9: st=st.ExtSubTable
                if st.LookupType==2: s.subs.append((st,{g:n for n,g in enumerate(st.Coverage.glyphs)}))
    def kv(s,a,b):
        if (a,b) in s.k: return s.k[a,b]
        v=0
        for st,cov in getattr(s,'subs',[]):
            if a not in cov: continue
            if st.Format==1:
                r=[p for p in st.PairSet[cov[a]].PairValueRecord if p.SecondGlyph==b]
                if r: v=(r[0].Value1.XAdvance if r[0].Value1 and hasattr(r[0].Value1,'XAdvance') else 0); break
            else:
                c1=st.ClassDef1.classDefs.get(a,0); c2=st.ClassDef2.classDefs.get(b,0); r=st.Class1Record[c1].Class2Record[c2].Value1; x=getattr(r,'XAdvance',0) if r else 0
                if x: v=x; break
        s.k[a,b]=v; return v
    def g(s,ch):
        if ch not in s.c:
            n=s.cm.get(ord(ch),'.notdef'); p=_Pen(s.gs); s.gs[n].draw(p); s.c[ch]=(n,p.o,s.gs[n].width)
        return s.c[ch]
    def layout(s,txt,size,track=0.):
        k=size/s.u; x=0; o=[]; prev=None
        for ch in txt:
            n,p,w=s.g(ch)
            if prev: x+=s.kv(prev,n)*k
            o.append((ch,x,w*k)); x+=w*k+track*size; prev=n
        return o,x-track*size
_F={}
def face(name,w=600):
    if name=='d': w=int(round(w/25)*25); key=('d',w); 
    else: key=(name,w)
    if key not in _F:
        _F[key]=Face('Fraunces.ttf',dict(SOFT=100,WONK=0,opsz=144,wght=w)) if name=='d' else Face('Geist.ttf',dict(wght=w))
    return _F[key]
def gpath(cx,ops,k):
    for o in ops:
        if o[0]=='M': cx.move_to(o[1][0]*k,-o[1][1]*k)
        elif o[0]=='L': cx.line_to(o[1][0]*k,-o[1][1]*k)
        elif o[0]=='C': cx.curve_to(o[1][0]*k,-o[1][1]*k,o[2][0]*k,-o[2][1]*k,o[3][0]*k,-o[3][1]*k)
        else: cx.close_path()
def hexrgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def twidth(txt,size,f='d',w=600,track=None): F=face(f,w); return F.layout(txt,size,(-.012 if f=='d' else .005) if track is None else track)[1]
def despeja(st,x0,y0,x1,y1,w=1.,p=26):
    """apaga estrellas y motas alrededor de una ecuación o un número: una mota junto a una cifra se lee como un punto decimal"""
    ci=getattr(st,'_cielo',None)
    if ci is None or ci[0]!=st.t or w<=.01: return
    k=st.k; X0,Y0,X1,Y1=max(0,int((x0-p)*k)),max(0,int((y0-p)*k)),min(st.W,int((x1+p)*k)),min(st.H,int((y1+p)*k))
    if X1-X0<4 or Y1-Y0<4: return
    a,b=ci[1][Y0:Y1,X0:X1],ci[2][Y0:Y1,X0:X1]; S=st.S[Y0:Y1,X0:X1]; d=b-a; m=(d.max(2)>1e-4)&(np.abs(S-b).max(2)<2e-3)
    if m.any():
        h,n=m.shape; q=max(3,p*k*.9); e=lambda n:np.clip(np.minimum(np.arange(n)+1,np.arange(n)[::-1]+1)/q,0,1); W=(np.minimum(*np.meshgrid(e(n),e(h)))*min(w,1.)).astype(np.float32); D_=d*(W*m)[...,None]; S-=D_; b-=D_
import letras; letras._bind(globals()); from letras import text,label,flare,glass,fblur
# ---------- voz
WORDS={int(k):v for k,v in json.load(open('words.json')).items()} if os.path.exists('words.json') else {}
def tw_(b,word,nth=0):
    import re,unicodedata
    n=lambda s: re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()); h=[t for w,t in WORDS[b] if n(w)==n(word)]
    if not h: raise KeyError((b,word,[w for w,_ in WORDS[b]]))
    return h[nth]
def bs(b): return WORDS[b][0][1]-.12
# ---------- salida
def film(render,t0,t1,out,fps=30,prev=1.,crf=16,preset='medium'):
    st=Stage(prev=prev); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{st.W}x{st.H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset',preset,'-crf',str(crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',out],stdin=subprocess.PIPE)
    a,b=round(t0*fps),round(t1*fps); import time; q=time.time()
    for i in range(a,b):
        st.alpha=1.; st.fade=1.; render(st,i/fps); p.stdin.write(st.end().tobytes())
        if (i-a)%60==59: print(f'{i-a+1}/{b-a} {(time.time()-q)/(i-a+1):.3f}s/f',flush=True)
    p.stdin.close(); p.wait()
def still(render,t,out,prev=1.):
    st=Stage(prev=prev); st.fade=1; render(st,t); cv2.imwrite(out,st.end(),[cv2.IMWRITE_JPEG_QUALITY,92]) ; return st

def xfade(st,A,B,k):
    """funde dos escenas en luz lineal"""
    if k<=0: A(); return
    if k>=1: B(); return
    A(); c=st.S.copy(); B(); cv2.addWeighted(c,1-k,st.S,k,0,dst=st.S)
def keys(t,K):
    """K: [(t,x,y,z)] cámara con interpolación suave (Hermite monótona simple)"""
    if t<=K[0][0]: return K[0][1:]
    if t>=K[-1][0]: return K[-1][1:]
    for a,b in zip(K,K[1:]):
        if a[0]<=t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); e=u*u*u*(u*(u*6-15)+10); r=[lerp(p,q,e) for p,q in zip(a[1:],b[1:])]
            if len(r)>2: r[2]=math.exp(lerp(math.log(a[3]),math.log(b[3]),e))
            return tuple(r)

def scrim(st,y0,y1,a,x0=None,x1=None):
    """vela suave bajo un texto: horizontal (y0→y1) o lateral (x0→x1), a = oscuridad"""
    if a<=0: return
    if x0 is None:
        y=(np.arange(st.H)+.5)/st.k; g=np.clip((y-y0)/(y1-y0),0,1); g=(1-a*g*g*(3-2*g)).astype(np.float32)[:,None,None]
    else: x=(np.arange(st.W)+.5)/st.k; g=np.clip((x-x0)/(x1-x0),0,1); g=(1-a*g*g*(3-2*g)).astype(np.float32)[None,:,None]
    st.S*=g
