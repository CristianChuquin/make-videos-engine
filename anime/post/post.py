"""post - postproduccion de anime: tipografia Soma dentro de la escena (tapada por personajes y petalos), camara, impactos, luz, petalos y color."""
import sys,os,math,subprocess,functools
_A=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,_A+'/soma')
import numpy as np,cv2,cairo,soma
from soma import Stage,Face,_F,lin,ss,eo,eio,back,ramp,lerp,clamp,h1,flare
import letras; letras.VOL=0.
from letras import text
cv2.setNumThreads(1)
W,H=map(int,os.environ.get('POST_TAM','1080x1920').split('x')); FPS=float(os.environ.get('POST_FPS','24'))   # hacer.py los toma del video
for k,f in dict(boku='YujiBoku',zen='ZenAntique',hina='HinaMincho').items(): _F[(k,600)]=Face(f+'_400Regular.ttf',{})
st=Stage(W,H)
_rs=np.random.RandomState(5)
def _ruido(s,n=1):
    a=cv2.GaussianBlur(_rs.randn(H//4,W//4).astype(np.float32),(0,0),s); return a/a.std()
BOIL=[(cv2.resize(_ruido(9),(W,H)),cv2.resize(_ruido(9),(W,H))) for _ in range(5)]
_a=cv2.resize(_rs.randn(H//2,W//10).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); _b=cv2.GaussianBlur(_rs.randn(H,W).astype(np.float32),(0,0),1.6); _b/=_b.std()
SECO=np.clip(.86+.30*(cv2.GaussianBlur(_a,(0,0),1.2)*.7+_b*.45),.0,1).astype(np.float32)   # tinta seca
_g=np.stack([cv2.GaussianBlur(_rs.randn(H,W).astype(np.float32),(0,0),.75) for _ in range(6)]); GR=np.clip(_g/_g.std()*3.9,-13,13).astype(np.int8)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
# ---------------- mascaras: 1 = se ve la letra
def _hsv(x): q=cv2.resize(x,(W//2,H//2),interpolation=cv2.INTER_AREA); return q,cv2.cvtColor(q,cv2.COLOR_BGR2HSV)
def m_cielo(x,ymax=1.,v=60,s=90,cierra=5):
    q,h=_hsv(x); m=cv2.inRange(h,(103,s,v),(136,255,190)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((cierra,cierra),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,l,e,_=cv2.connectedComponentsWithStats(m,connectivity=4); k=np.zeros(n,np.uint8); k[1:]=(e[1:,4]>900)*255; m=k[l]
    if ymax<1: y=int(ymax*H/2); m[y:]=0
    return cv2.resize(cv2.GaussianBlur(m,(0,0),.9),(W,H)).astype(np.float32)/255
def m_norojo(x,u=62,llena=False):
    q,_=_hsv(x); q=q.astype(np.int16); r=(q[...,2]-np.maximum(q[...,0],q[...,1])>u).astype(np.uint8)*255; r=cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    if llena: c,_=cv2.findContours(r,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(r,c,-1,255,-1)
    return 1-cv2.resize(cv2.GaussianBlur(r,(0,0),1.),(W,H)).astype(np.float32)/255
# ---------------- pintura a mano
def _tex(w,h,s,sd):
    r=np.random.RandomState(sd); a=cv2.resize(cv2.GaussianBlur(r.randn(max(4,int(h)),max(4,int(w))).astype(np.float32),(0,0),s),(W+240,H+240),interpolation=cv2.INTER_CUBIC); return (a-a.mean())/a.std()
_cerda=_tex(26,1100,.9,1)*.75+_tex(60,420,.8,2)*.45                                   # cerdas: vetas largas
_mr=cv2.getRotationMatrix2D((W/2,H/2),24,1.35); CERDA=cv2.warpAffine(_cerda,_mr,(W+240,H+240),borderMode=cv2.BORDER_REFLECT).astype(np.float32)
CRAYON=(_tex((W+240)//2,(H+240)//2,.8,3)*.8+_tex((W+240)//5,(H+240)//5,.8,4)*.5).astype(np.float32)   # diente del papel
MANCHA=(_tex(16,28,1.,5)*.7+_tex(54,96,1.,6)*.45).astype(np.float32)                  # pigmento desigual
D1=[(_tex(150,270,1.,20+i),_tex(150,270,1.,30+i)) for i in range(4)]; D2=[(_tex(26,46,1.,40+i),_tex(26,46,1.,50+i)) for i in range(4)]
_FINO=np.random.RandomState(77).randn(H//2+400,W//2+400).astype(np.float32)
_PC={}
def _cerdas(a,sd):
    """vetas del pincel que siguen la direccion real de cada trazo (convolucion a lo largo del trazo)"""
    h,w=a.shape; q=cv2.resize(a,(max(8,w//2),max(8,h//2)),interpolation=cv2.INTER_AREA); hh,ww=q.shape
    K=(hh,ww,sd,int(q[::7,::7].sum()*2))
    if K in _PC: return _PC[K]
    g=cv2.GaussianBlur(q,(0,0),3.); gx,gy=cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1); f=lambda m:cv2.GaussianBlur(m,(0,0),11.); xx,yy,xy=f(gx*gx),f(gy*gy),f(gx*gy); th=.5*np.arctan2(2*xy,xx-yy)+math.pi/2; vx,vy=np.cos(th),np.sin(th)
    N=cv2.GaussianBlur(_FINO[sd*17%300:sd*17%300+hh,sd*29%300:sd*29%300+ww],(0,0),1.15); acc=N.copy(); X,Y=XX[:hh,:ww],YY[:hh,:ww]
    for sg in (1,-1):
        px,py=X.copy(),Y.copy(); dx,dy=vx*sg,vy*sg
        for _ in range(13):
            px+=dx*2.6; py+=dy*2.6; acc+=cv2.remap(N,px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); nx,ny=cv2.remap(vx,px,py,cv2.INTER_LINEAR),cv2.remap(vy,px,py,cv2.INTER_LINEAR); z=np.sign(nx*dx+ny*dy+1e-6); dx,dy=nx*z,ny*z
    acc=(acc-acc.mean())/(acc.std()+1e-6); r=cv2.resize(acc,(w,h),interpolation=cv2.INTER_LINEAR); _PC[K]=r
    if len(_PC)>14: _PC.pop(next(iter(_PC)))
    return r
def pintar(O,t,x0,y0,grueso=0,seco=.5,tinta_=(30,12,26),sd=0,cont=0,corre=0,base=.0):
    """la letra pasa a ser gouache a pincel: bordes firmes, puntas deshilachadas, trazo seco (kasure), capas de pigmento y una mancha de tinta debajo"""
    b=int(t*8)%4; h,w=O.shape[:2]; oy,ox=(y0+sd*61+b*47)%200,(x0+sd*37+b*71)%200; S=np.s_[oy:oy+h,ox:ox+w]; ex=np.s_[y0+20:y0+20+h,x0+20:x0+20+w]; n0=O[...,3]>0; col=O[...,:3][O[...,3]>200]
    if grueso: O=cv2.dilate(O,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*grueso+1,)*2))
    A=cv2.GaussianBlur(O[...,3],(0,0),1.2+grueso*.16).astype(np.float32)/255; ce=_cerdas(A,sd%9); dx=D1[b][0][ex]*1.7+ce*1.1; dy=D1[b][1][ex]*1.7-ce*1.1; A=cv2.remap(A,XX[:h,:w]+dx,YY[:h,:w]+dy,cv2.INTER_LINEAR)
    C=O[...,:3].astype(np.float32)/np.maximum(O[...,3],6).astype(np.float32)[...,None]*255; C=np.minimum(C,255); cr,ma=CRAYON[S],MANCHA[ex]
    d=cv2.distanceTransform((A>.5).astype(np.uint8),cv2.DIST_L2,3); dm=max(5.,float(np.percentile(d[d>0],95)) if (d>0).any() else 5.); e=np.clip(d/dm,0,1)
    P=np.clip((A-.5+(.17*ce+.05*cr)*(1-.6*e))/.13+.5,0,1)*np.clip(A*9-.35,0,1)                                                    # borde: firme a los lados, deshilachado en las puntas
    av=np.clip((XX[:h,:w]/max(w,1)*.4+YY[:h,:w]/max(h,1)*.6),0,1); q=ce*.80+cr*.34+ma*.42+av*.75*seco; hueco=np.clip((q-lerp(3.4,1.18,seco))/.30,0,1)*P      # el pincel se queda sin tinta
    v=(1+.085*ce+.055*ma+.03*cr)-.10*np.clip((ma-.7),0,1); C=C*v[...,None]; P=P*(1-hueco*(.96-base))
    R=np.dstack([np.clip(C,0,255)*P[...,None],P*255])
    if cont:                                                                                                  # mancha de tinta mas ancha y corrida, como una segunda pasada
        l=cv2.dilate((np.clip(A,0,1)*255).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*cont+1,)*2)); l=cv2.GaussianBlur(cv2.warpAffine(l,np.float32([[1,0,corre],[0,1,corre*1.3]]),(w,h)),(0,0),2.2).astype(np.float32)/255; l=np.clip((l-.5+.19*ce+.07*cr)/.16+.5,0,1)*np.clip(l*9-.35,0,1)*(1-.92*np.clip((ce*.8+cr*.4+ma*.35-1.35)/.3,0,1)); R[...,:3]+=np.float32(tinta_)*(l*(1-P))[...,None]; R[...,3]+=l*(1-P)*255
    return np.clip(R,0,255).astype(np.uint8)
_SP={}
def salpica(O,sd,k,col,n=60,fuerza=1.):
    """gotas de tinta que salen del borde"""
    h,w=O.shape[:2]; a=O[::4,::4,3]
    if k<=0 or a.max()<90: return O
    ys,xs=np.nonzero(cv2.morphologyEx((a>90).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)))
    if len(xs)<9: return O
    my,mx=ys.mean(),xs.mean(); O=O.copy()
    for i in range(n):
        j=int(h1(i,sd)*len(xs)); u=np.array([xs[j]-mx,ys[j]-my]); u=u/(np.hypot(*u)+1e-3); r=(6+90*h1(i,sd+1)**2.4)*fuerza*k; p=(int(xs[j]*4+u[0]*r+(h1(i,sd+2)-.5)*30),int(ys[j]*4+u[1]*r+(h1(i,sd+3)-.5)*30)); z=1.2+7.5*h1(i,sd+4)**3.2; cv2.ellipse(O,p,(max(1,int(z*(1+.9*h1(i,sd+5)))),max(1,int(z))),math.degrees(math.atan2(u[1],u[0])),0,360,(*[int(c) for c in col],255),-1,cv2.LINE_AA)
    return O
# ---------------- papel encerado: translucido, con arrugas, fibras y borde rasgado
_rp=np.random.RandomState(12); _h,_w=(H+240)//2,(W+240)//2; _yy,_xx=np.mgrid[0:_h,0:_w].astype(np.float32); _wx,_wy=cv2.resize(_tex(9,16,1.,60),(_w,_h))*9,cv2.resize(_tex(9,16,1.,61),(_w,_h))*9; _ar=np.zeros((_h,_w),np.float32); _cr=np.zeros((_h,_w),np.float32)
for _i in range(74):      # papel arrugado en la mano y vuelto a alisar: cada pliegue separa dos caras planas
    _a=_rp.rand()*math.pi; _px,_py=_rp.rand()*_w,_rp.rand()*_h; _L=_rp.uniform(90,420); _d=(_xx+_wx-_px)*math.sin(_a)-(_yy+_wy-_py)*math.cos(_a); _s=(_xx-_px)*math.cos(_a)+(_yy-_py)*math.sin(_a); _k=np.clip(1-np.abs(_s)/_L,0,1)**.7; _z=_rp.uniform(28,120); _v=_rp.uniform(.4,1.)*(1 if math.sin(_a-.9)>0 else -1); _ar+=_v*np.sign(_d)*np.exp(-np.abs(_d)/_z)*_k; _cr+=np.exp(-(_d/1.1)**2)*_k*_rp.uniform(.3,1.)*np.sign(_v)
_ar=cv2.GaussianBlur(_ar,(0,0),.7); ARRUGA=cv2.resize(np.clip(_ar/_ar.std()*.8+_cr*1.3,-2.6,2.8),(W+240,H+240)).astype(np.float32)
_fb=np.zeros((H+240,W+240),np.uint8); _rf=np.random.RandomState(8)
for _i in range(900): _p=_rf.rand(2)*(W+240,H+240); _a=_rf.rand()*6.28; _n=20+60*_rf.rand(); _q=[_p+np.array([math.cos(_a+_rf.randn()*.02+u*.5*(_i%3-1)),math.sin(_a+u*.5*(_i%3-1))])*_n*u for u in np.linspace(0,1,7)]; cv2.polylines(_fb,[np.int32(_q)],False,int(90+150*_rf.rand()),1,cv2.LINE_AA)
FIBRA=_fb.astype(np.float32)/255; PAPEL=(CRAYON*.5+FIBRA*1.2-.15+MANCHA*.25).astype(np.float32)
def papel(fr,pol,t,k=1.,tono=(206,226,240),vel=.52,borra=9,rasga=7,sd=0,entra=1.,mask=None):
    """pol: puntos del trozo en px; entra 0..1 lo va pegando; vel = cuanto blanquea"""
    if k<=0 or entra<=0: return fr
    P=np.float32(pol); c=P.mean(0); m=np.zeros((H//2,W//2),np.uint8); cv2.fillPoly(m,[np.int32(P/2)],255); m=cv2.resize(m,(W,H)); o=20+sd*13; S=np.s_[o:o+H,o:o+W]
    j=np.s_[20:20+H,20:20+W]; dx,dy=D1[sd%4][0][j]*rasga*.55+D2[sd%4][0][j]*rasga*1.5+CRAYON[j]*1.2,D1[sd%4][1][j]*rasga*.55+D2[sd%4][1][j]*rasga*1.5+CRAYON[j]*1.2; m=cv2.remap(m,XX+dx,YY+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255
    if entra<1: u=((XX-P[:,0].min())/max(1,np.ptp(P[:,0]))*.35+(YY-P[:,1].min())/max(1,np.ptp(P[:,1]))*.65); m*=np.clip((entra*1.25-u-.03*MANCHA[j])/.03,0,1)
    if mask is not None: m*=mask
    x,y,w,h=cv2.boundingRect((m[::4,::4]>.02).astype(np.uint8))
    if w==0: return fr
    x0,y0,x1,y1=max(0,x*4-30),max(0,y*4-30),min(W,(x+w)*4+30),min(H,(y+h)*4+30); R=np.s_[y0:y1,x0:x1]; m=m[R]*k; B=fr[R].astype(np.float32); so=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,7],[0,1,11]]),(x1-x0,y1-y0)),(0,0),9)*(1-m); B*=(1-.55*so)[...,None]
    q=cv2.GaussianBlur(cv2.resize(fr[R],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),max(.5,borra/4)); q=cv2.resize(q,(x1-x0,y1-y0)).astype(np.float32); ar,pa=ARRUGA[S][R],PAPEL[S][R]
    g=q*(1-vel)+np.float32(tono)*vel; g*=(1+.078*ar+.045*pa)[...,None]; g+=np.clip(ar-1.2,0,2)[...,None]*np.float32([26,28,30])                                                     # brillo de cera en las crestas
    bo=np.clip(1-cv2.erode(m,np.ones((7,7),np.uint8))/max(k,.01),0,1)*(m>.03); g+=(np.float32([228,238,246])-g)*(bo*.75)[...,None]; B+=(g-B)*m[...,None]; out=fr.copy(); out[R]=np.clip(B,0,255).astype(np.uint8); return out
# ---------------- letra
def V(s,txt,x,y,size,t,a,b,paso=.09,alto=1.02,**k):
    """vertical: x = centro, y = parte alta"""
    for i,c in enumerate(txt): text(s,c,x,y+size*(.88+i*alto),size,t,a+i*paso,b+i*paso*.5,**k)
def suelo(cx,z,ancho,alto_cam=.42,hor=.42,foco=1.15,larg=1.):
    """homografia: el cuadrado de 1080 px del centro del lienzo puesto en el piso, a distancia z de la camara"""
    P=[(-.5,z+larg),(.5,z+larg),(.5,z),(-.5,z)]; Q=[]
    for X,Z in P: Z=max(Z,.05); Q.append((W/2+(cx+X*ancho)*foco*W/Z, H*hor+alto_cam*foco*W/Z))
    return cv2.getPerspectiveTransform(np.float32([(W/2-540,H/2-540),(W/2+540,H/2-540),(W/2+540,H/2+540),(W/2-540,H/2+540)]),np.float32(Q))
def sim(cx,cy,esc=1.,giro=0.,dx=0.,dy=0.):
    M=cv2.getRotationMatrix2D((cx,cy),giro,esc); M[:,2]+=(dx,dy); return np.vstack([M,[0,0,1]]).astype(np.float64)
TL=(np.where(np.arange(256)/255<=.04045,np.arange(256)/255/12.92,((np.arange(256)/255+.055)/1.055)**2.4)).astype(np.float32)
TS=(255*np.where(np.arange(4097)/4096<=.0031308,np.arange(4097)/4096*12.92,1.055*(np.arange(4097)/4096)**(1/2.4)-.055)).astype(np.float32)
def capa(fr,fn,t,mask=None,M=None,boil=0.,sombra=.5,trazo=0,ctrazo=(10,6,8),seco=0.,op=1.,luz=1.,trazo2=0,ctrazo2=(255,255,255),pinta=None,gotas=0.,cgotas=(20,10,24)):
    st.S[:]=0; st.begin(t); st.cam(0,0,1); st.alpha=1.; fn(st); st.ov.flush()
    O=np.frombuffer(st.ov.get_data(),np.uint8).reshape(H,W,4); L=st.S[...,:3]
    luz*=.42   # la luz acompana, no convierte la letra en neon
    if pinta is not None:
        x,y,w,h=cv2.boundingRect((O[::4,::4,3]>3).astype(np.uint8))
        if w:
            p_=46+int(pinta.get('grueso',0)); x0,y0,x1,y1=max(0,x*4-p_),max(0,y*4-p_),min(W,(x+w)*4+p_),min(H,(y+h)*4+p_); Z=pintar(O[y0:y1,x0:x1],t,x0,y0,**pinta)
            if gotas>0: Z=salpica(Z,pinta.get('sd',0)*7+3,gotas,cgotas)
            O=np.zeros((H,W,4),np.uint8); O[y0:y1,x0:x1]=Z
    hayL=float(L[::4,::4].max())>.004; al=O[...,3]
    if M is not None:
        O=cv2.warpPerspective(O,M,(W,H),flags=cv2.INTER_LINEAR if abs(np.linalg.det(M[:2,:2]))>.45 else cv2.INTER_AREA); al=O[...,3]
        if hayL: q=cv2.resize(L,(W//4,H//4),interpolation=cv2.INTER_AREA); E=np.diag([.25,.25,1.]); L=cv2.resize(cv2.warpPerspective(q,E@M@np.linalg.inv(E),(W//4,H//4)),(W,H))
    m=None if mask is None else mask(fr) if callable(mask) else mask
    if hayL:   # la letra ilumina la escena (luz lineal)
        l=L*(luz*op)
        if m is not None: l=l*(.35+.65*m[...,None])
        q=TL[fr]+l[...,::-1]; fr=TS[(np.clip(q/(1+np.maximum(q-.8,0)),0,1)*4096).astype(np.int16)].astype(np.uint8)
    x,y,w,h=cv2.boundingRect((al[::4,::4]>3).astype(np.uint8)); 
    if w==0: return fr
    pd=int(30+trazo+trazo2); x0,y0,x1,y1=max(0,x*4-pd),max(0,y*4-pd),min(W,(x+w)*4+pd),min(H,(y+h)*4+pd); O=O[y0:y1,x0:x1]
    if boil>0:   # redibujado a mano, 8 veces por segundo
        bx,by=BOIL[int(t*8)%5]; hh,ww=O.shape[:2]; O=cv2.remap(O,XX[:hh,:ww]+bx[y0:y1,x0:x1]*boil,YY[:hh,:ww]+by[y0:y1,x0:x1]*boil,cv2.INTER_LINEAR)
    A=O[...,3].astype(np.float32)/255; C=O[...,:3].astype(np.float32); R=fr[y0:y1,x0:x1].astype(np.float32); mm=(1. if m is None else m[y0:y1,x0:x1])*op
    if seco>0: d=1-seco*(1-SECO[y0:y1,x0:x1]); A=A*d; C=C*d[...,None]
    if sombra>0: s=np.minimum(.85,cv2.GaussianBlur(A,(0,0),16)*.8+cv2.GaussianBlur(A,(0,0),5)*.5)*sombra*mm; R*=(1-s[...,None]*np.float32([.72,.88,.92]))
    a8=O[...,3]
    for g,c in ((trazo+trazo2,ctrazo2),(trazo,ctrazo)):
        if g>0 and (g!=trazo or c is ctrazo): e=cv2.dilate(a8,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*g+1,2*g+1))); e=cv2.GaussianBlur(e,(0,0),.8).astype(np.float32)/255*mm; R+=(np.float32(c)-R)*e[...,None]
    A*=mm; R=R*(1-A[...,None])+C*(mm[...,None] if m is not None else op); fr=fr.copy() if not fr.flags.writeable else fr; fr[y0:y1,x0:x1]=np.clip(R,0,255).astype(np.uint8); return fr
# ---------------- camara y optica
def camara(fr,z=1.,dx=0.,dy=0.,rot=0.,cx=W/2,cy=H/2):
    if abs(z-1)<1e-4 and abs(dx)+abs(dy)+abs(rot)<1e-3: return fr
    M=cv2.getRotationMatrix2D((cx,cy),rot,z); M[:,2]+=(dx,dy); return cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def sacude(t,t0,amp,dur=.45,sd=0):
    """temblor de impacto que se apaga; cambia cada fotograma"""
    if not t0<=t<t0+dur: return 0,0,0
    k=(1-(t-t0)/dur)**2; n=round(t*24); return (h1(n,sd)-.5)*2*amp*k,(h1(n,sd+1)-.5)*2*amp*k,(h1(n,sd+2)-.5)*amp*.05*k
def zoomblur(fr,f,cx=W/2,cy=H/2,n=8):
    if f<.004: return fr
    q=cv2.resize(fr,(W//2,H//2),interpolation=cv2.INTER_AREA); a=np.zeros((H//2,W//2,3),np.float32)
    for i in range(n): M=cv2.getRotationMatrix2D((cx/2,cy/2),0,1+f*i/(n-1)); a+=cv2.warpAffine(q,M,(W//2,H//2),borderMode=cv2.BORDER_REFLECT)
    b=cv2.resize(np.clip(a/n,0,255).astype(np.uint8),(W,H)); return cv2.addWeighted(fr,max(0,1-f*9),b,min(1,f*9),0)
def dirblur(fr,px,py):
    n=int(max(abs(px),abs(py)))
    if n<4: return fr
    k=np.zeros((n|1,n|1),np.float32); c=(n|1)//2; u=np.array([px,py])/max(n,1)*c; cv2.line(k,(int(c-u[0]),int(c-u[1])),(int(c+u[0]),int(c+u[1])),1,1); k/=k.sum(); q=cv2.resize(fr,(W//2,H//2),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.filter2D(q,-1,k,borderType=cv2.BORDER_REFLECT),(W,H))
def aberra(fr,a,cx=W/2,cy=H/2):
    if a<.0006: return fr
    b,g,r=cv2.split(fr); f=lambda c,z:cv2.warpAffine(c,cv2.getRotationMatrix2D((cx,cy),0,z),(W,H),borderMode=cv2.BORDER_REFLECT); return cv2.merge([f(b,1+a),g,f(r,1-a) if a<0 else f(r,1+2.2*a)])
def lineas(fr,t,cx,cy,k,col=(255,255,255),r0=520,n=90,sd=0):
    """lineas de concentracion de manga, redibujadas cada 2 fotogramas"""
    if k<=.02: return fr
    s=cairo.ImageSurface(cairo.FORMAT_A8,W//2,H//2); c=cairo.Context(s); c.scale(.5,.5); q=int(t*12)+sd
    for i in range(n):
        a=(i+h1(i,q))/n*math.tau; w=.004+.016*h1(i,q+3)**2; r=r0*(1+.55*h1(i,q+7))/max(k,.25)**.5; ca,sa=math.cos(a),math.sin(a); e=1.5; c.move_to(cx+ca*r,cy+sa*r*e)
        for u in (-w,w): c.line_to(cx+math.cos(a+u)*2600,cy+math.sin(a+u)*2600*e)
        c.close_path(); c.set_source_rgba(1,1,1,.92); c.fill()
    s.flush(); m=cv2.resize(np.frombuffer(s.get_data(),np.uint8).reshape(H//2,-1)[:,:W//2],(W,H)).astype(np.float32)/255*min(1,k); return np.clip(fr+(np.float32(col)-fr)*m[...,None],0,255).astype(np.uint8)
def tinta(fr,neg=False,cx=W/2,cy=H/2,t=0,rojo=True,lin_=True):
    """fotograma de impacto: papel, tinta y rojo"""
    q=cv2.GaussianBlur(fr,(0,0),1.6); g=cv2.cvtColor(q,cv2.COLOR_BGR2GRAY); T=float(np.percentile(g,58)); hi=1/(1+np.exp(-(g.astype(np.float32)-T)/3.)); e=cv2.adaptiveThreshold(g,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY,23,6).astype(np.float32)/255; v=hi*(.25+.75*e)
    if neg: v=1-v
    o=v[...,None]*np.float32([226,238,244])+(1-v[...,None])*np.float32([22,8,12])
    if rojo: i=q.astype(np.int16); r=np.clip((i[...,2]-np.maximum(i[...,0],i[...,1])-55)/40.,0,1).astype(np.float32)[...,None]; o=o*(1-r)+(np.float32([28,18,214]) if not neg else np.float32([214,226,240]))*r*(.35+.65*e[...,None])+o*0*r
    o=np.clip(o,0,255).astype(np.uint8); return lineas(o,t,cx,cy,.9,(12,8,22) if not neg else (240,240,240),r0=640,n=70) if lin_ else o
def destello(fr,k,col=(255,255,255)): return fr if k<=.01 else cv2.addWeighted(fr,1-k,np.full_like(fr,col),k,0)
# ---------------- petalos en primer plano
@functools.lru_cache(None)
def _petalo(i,bl):
    n=420; s=cairo.ImageSurface(cairo.FORMAT_ARGB32,n,n); c=cairo.Context(s); c.translate(n/2,n/2); r=lambda j:h1(i,j)-.5
    c.move_to(-12,120); c.curve_to(-150+r(1)*40,70,-135+r(2)*40,-110,-30+r(3)*30,-122); c.curve_to(10,-100+r(4)*20,40,-135,85+r(5)*25,-108); c.curve_to(150,-60,120+r(6)*40,80,12,122); c.close_path()
    g=cairo.LinearGradient(-90,-120,60,130); g.add_color_stop_rgb(0,.95,.13,.10); g.add_color_stop_rgb(.55,.80,.05,.06); g.add_color_stop_rgb(1,.36,.01,.05); c.set_source(g); c.fill(); c.set_line_width(3); c.set_source_rgba(.25,0,.03,.55)
    for j in range(5): c.move_to(0,112); c.curve_to(-60+30*j,30,-80+40*j,-40,-85+42*j+r(9+j)*16,-98); c.stroke()
    s.flush(); a=np.frombuffer(s.get_data(),np.uint8).reshape(n,n,4).copy(); return cv2.GaussianBlur(a,(0,0),bl) if bl>.4 else a
petalo=_petalo
def _obj(fn):
    """lo que flota en la historia: 420x420, centrado. fn(c, r) dibuja; r(j) es azar de -.5 a .5"""
    @functools.lru_cache(None)
    def f(i,bl):
        n=420; s=cairo.ImageSurface(cairo.FORMAT_ARGB32,n,n); c=cairo.Context(s); c.translate(n/2,n/2); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); fn(c,lambda j:h1(i,j)-.5); s.flush(); a=np.frombuffer(s.get_data(),np.uint8).reshape(n,n,4).copy(); return cv2.GaussianBlur(a,(0,0),bl) if bl>.4 else a
    return f
def _hoja(c,r):
    b=(.93,.42,.08) if r(1)>.12 else (.86,.20,.07) if r(1)>-.2 else (.92,.66,.14); c.move_to(0,150); c.curve_to(-120+r(2)*40,80,-110+r(3)*30,-50,6,-160); c.curve_to(120+r(4)*30,-40,112+r(5)*40,84,0,150); c.set_source_rgb(*b); c.fill_preserve(); c.save(); c.clip(); c.set_source_rgba(b[0]*.55,b[1]*.35,.04,.75); c.move_to(2,-170); c.line_to(220,-170); c.line_to(220,170); c.line_to(0,170); c.curve_to(14,60,-8,-40,2,-170); c.fill(); c.restore(); c.set_source_rgba(.28,.07,.03,.9); c.set_line_width(5); c.move_to(4,-150); c.curve_to(-8,-40,12,60,-6,186); c.stroke(); c.set_line_width(3)
    for j in range(5): y=-92+44*j; [(c.move_to(0,y+26),c.curve_to(k*24,y+8,k*44,y-4,k*(74-6*abs(j-2)),y-26),c.stroke()) for k in (-1,1)]
def _pluma(c,r):
    k=r(1)*.5; c.move_to(0,190); c.curve_to(-30,120,-88,60,-74,-60); c.curve_to(-66,-130,-20,-176,22,-190); c.curve_to(70,-120,74,-20,52,60); c.curve_to(40,110,16,140,0,190); c.set_source_rgb(.95+k*.08,.95,.99); c.fill_preserve(); c.save(); c.clip(); c.set_source_rgba(.52,.56,.78,.6); c.move_to(20,-200); c.curve_to(0,-60,4,60,0,200); c.line_to(140,200); c.line_to(140,-200); c.fill(); c.set_source_rgba(.44,.48,.68,.55); c.set_line_width(2)
    for j in range(17): y=-150+18*j; [(c.move_to(4,y+34),c.curve_to(q*26,y+14,q*50,y+2,q*92,y-12),c.stroke()) for q in (-1,1)]
    c.restore(); c.set_source_rgb(.36,.34,.50); c.set_line_width(5); c.move_to(18,-176); c.curve_to(-4,-60,6,60,0,204); c.stroke(); c.set_operator(cairo.OPERATOR_CLEAR); c.set_line_width(7)
    for y,q in ((-20+r(3)*60,-1),(70+r(4)*50,1)): c.move_to(q*100,y-22); c.line_to(q*26,y+10); c.stroke()
def _copo(c,r):
    c.set_source_rgb(.90,.96,1.)
    for i in range(6):
        c.save(); c.rotate(i*math.pi/3); c.set_line_width(15); c.move_to(0,0); c.line_to(0,-168); c.stroke(); c.set_line_width(11)
        for y,l in ((-60,40+r(1)*20),(-104,54+r(2)*20),(-140,26)): [(c.move_to(0,y),c.line_to(k*l,y-l*.75),c.stroke()) for k in (-1,1)]
        c.restore()
    c.arc(0,0,26,0,math.tau); c.fill()
def _brasa(c,r):
    g=cairo.RadialGradient(0,20,4,0,0,190)
    for u,q in ((0,(1,.95,.70,1)),(.20,(1,.72,.22,1)),(.42,(1,.34,.06,.85)),(.7,(.8,.10,.02,.28)),(1,(.5,.02,0,0))): g.add_color_stop_rgba(u,*q)
    c.move_to(0,130); c.curve_to(-120+r(1)*50,100,-96+r(2)*40,-20,-34+r(3)*40,-64); c.curve_to(-30,-110,6,-150,20+r(4)*40,-186); c.curve_to(26,-110,110+r(5)*30,-40,92,40); c.curve_to(84,104,50,130,0,130); c.set_source(g); c.fill()
hoja,pluma,copo,brasa=map(_obj,(_hoja,_pluma,_copo,_brasa))
def petalos(fr,t,L,op=1.,que=_petalo):
    """L: (t0,dur,x0,y0,x1,y1,tam,desenfoque,semilla)"""
    for t0,d,x0,y0,x1,y1,z,bl,sd in L:
        u=(t-t0)/d
        if not 0<u<1: continue
        im=que(sd%7,bl); a=sd*1.7+t*(2.2+h1(sd,2)*2.5); fl=.25+.75*abs(math.cos(t*(2.6+h1(sd,4)*2)+sd)); x=lerp(x0,x1,u)*W+math.sin(t*2.3+sd)*46; y=lerp(y0,y1,u)*H+math.cos(t*1.9+sd)*30; s=z/250; R=np.array([[math.cos(a)*s*fl,-math.sin(a)*s],[math.sin(a)*s*fl,math.cos(a)*s]]); M=np.c_[R,np.array([x,y])-R@np.array([210,210])]
        r=int(z*1.15)+8; X0,Y0,X1,Y1=max(0,int(x)-r),max(0,int(y)-r),min(W,int(x)+r),min(H,int(y)+r)
        if X1-X0<3 or Y1-Y0<3: continue
        M[:,2]-=(X0,Y0); p=cv2.warpAffine(im,M,(X1-X0,Y1-Y0),flags=cv2.INTER_LINEAR if s>.6 else cv2.INTER_AREA).astype(np.float32); k=op*min(1,u*6,(1-u)*6); q=fr[Y0:Y1,X0:X1]; q[:]=np.clip(q*(1-p[...,3:]/255*k)+p[...,:3]*k,0,255).astype(np.uint8)
    return fr
# ---------------- acabado
@functools.lru_cache(None)
def curva(ct,sat,frio,rojo,luz_=0.):
    """tabla 1D por canal"""
    x=np.arange(256)/255; y=x+ct*(x-.42)*x*(1-x)*4+luz_*x*(1-x); y=np.clip(y,0,1); b=np.clip(y+frio*(1-y)*y*.6+frio*.018*(1-y),0,1); g=np.clip(y-abs(rojo)*y*(1-y)*.18,0,1); r=np.clip(y+rojo*y*(1-y)*.5-frio*y*(1-y)*.22,0,1); return np.dstack([b*255,g*255,r*255]).astype(np.uint8)
_r=np.sqrt(((XX[::4,::4]-W/2)/(W*.72))**2+((YY[::4,::4]-H/2)/(H*.62))**2); VIG=np.clip(1-.42*np.clip(_r-.45,0,None)**1.6*1.6,0,1).astype(np.float32); VIG=(cv2.resize(VIG,(W,H))*255).astype(np.uint8)
PMUL8=cv2.merge([np.clip(240*(1+.020*PAPEL[60:60+H,60:60+W]+.016*ARRUGA[60:60+H,60:60+W]),200,255).astype(np.uint8)]*3)   # todo el cuadro comparte el mismo papel
def acabado(fr,n,ct=.35,sat=1.,frio=.12,rojo=.10,halo=.42,vig=1.,grano=1.,luz_=0.):
    fr=cv2.LUT(cv2.merge([fr[...,0],fr[...,1],fr[...,2]]),curva(ct,sat,frio,rojo,luz_))
    q=cv2.resize(fr,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); l=(q@np.float32([.24,.50,.26]))[...,None]*1.12; h=q*np.clip((l-196)/60,0,1); b=cv2.GaussianBlur(h,(0,0),7)*.6+cv2.GaussianBlur(h,(0,0),26)*.7; b*=np.float32([.75,.72,1.15])*halo; b=cv2.resize(np.clip(b,0,255).astype(np.uint8),(W,H)); fr=255-cv2.multiply(255-fr,255-b,scale=1/255.)
    if vig>0: fr=cv2.multiply(fr,cv2.merge([VIG]*3),scale=1/255.) if vig>=1 else cv2.addWeighted(fr,1-vig,cv2.multiply(fr,cv2.merge([VIG]*3),scale=1/255.),vig,0)
    if grano>0: fr=cv2.multiply(fr,PMUL8,scale=1/240.); g=GR[(n//2)%6]; g=np.roll(g,(n*37)%200,1); fr=cv2.add(fr,cv2.merge([g]*3).astype(np.int16),dtype=cv2.CV_8U)
    return fr

# ================ ayudas para las escenas
CR,RJ,TN='#efdab6','#d3201b','#1a0e14'; pi=math.pi
T_=lambda s,txt,x,y,z,t,a,b,f='boku',**k: text(s,txt,x,y,z,t,a,b,f=f,**k)
def pulso(t,a,tau=.12): return math.exp(-(t-a)/tau) if t>=a else 0.
def elipse(cx,cy,rx,ry,b=14): return lambda fr: 1-cv2.GaussianBlur(cv2.ellipse(np.zeros((H//4,W//4),np.float32),((cx/4,cy/4),(rx/2,ry/2),0),1,-1),(0,0),b/4)[:, :].repeat(4,0).repeat(4,1)
def partida(fr,fn,t,ta,cy,ang,sep,**k):
    """la letra se parte por un tajo: dos mitades que se deslizan"""
    u=eo(t,ta,ta+.5); g=ramp(t,ta+.05,ta+.75)**2
    for s_ in (-1,1):
        d=(XX-W/2)*math.sin(ang)-(YY-cy)*math.cos(ang); m=np.clip(d*s_+.5,0,1).astype(np.float32); Mv=sim(W/2,cy,1,-s_*7*u*sep,s_*70*u*sep,-s_*34*u*sep+520*g*g)
        def f2(st_,m=m):
            fn(st_); st_.ov.flush(); O=np.ndarray((H,W,4),np.uint8,st_.ov.get_data()); O[:]=(O*m[...,None]).astype(np.uint8); st_.ov.mark_dirty(); st_.S[...,:3]*=m[...,None]
        fr=capa(fr,f2,t,M=Mv,op=1-ss(t,ta+.35,ta+.8),**k)
    return fr
def tajo(fr,t,ta,cy,ang,col=(28,18,225)):
    """pincelada que cruza la palabra"""
    u=eo(t,ta-.06,ta+.12); o=1-ss(t,ta+.35,ta+.7)
    if u<=0 or o<=0: return fr
    s=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(s); c.translate(W/2,cy); c.rotate(ang); a,b=-560,-560+1120*u; c.move_to(a,0); N=40
    for i in range(N+1): x=lerp(a,b,i/N); c.line_to(x,-(4+24*math.sin(pi*min(1,(i/N)**.7)))*(.8+.4*h1(i,3)))
    for i in range(N,-1,-1): x=lerp(a,b,i/N); c.line_to(x,(3+16*math.sin(pi*min(1,(i/N)**.7)))*(.8+.4*h1(i,8)))
    c.close_path(); c.fill(); s.flush(); m=np.frombuffer(s.get_data(),np.uint8).reshape(H,-1)[:,:W].astype(np.float32)/255*SECO*o
    return np.clip(fr+(np.float32(col)-fr)*m[...,None],0,255).astype(np.uint8)
def motas(s,t,n,y0,y1,col,op,sd=0,v=26):
    P=[]
    for i in range(n): z=h1(i,sd+3); x=(h1(i,sd)*W+math.sin(t*.7+i)*40+t*v*(.3+z))%W; y=y0+((h1(i,sd+1)*(y1-y0)-t*v*(.6+z))%(y1-y0)); P.append((x,y,1.4+3*z*z,1+5*z,*(lin(col)*(.5+1.2*z)),op*(.4+.6*math.sin(t*2+i)**2),0))
    s.dots(P,world=False)
PET=lambda t0,n,d,z0,z1,bl,sd,dirx=1,y0=-.1,y1=1.1: [(t0+i*d/n,.8+.7*h1(i,sd),-.2 if dirx>0 else 1.2,y0+(y1-y0)*h1(i,sd+1)*.8,1.2 if dirx>0 else -.2,y0+(y1-y0)*(.3+.7*h1(i,sd+2)),lerp(z0,z1,h1(i,sd+3)),bl*(.6+.8*h1(i,sd+4)),sd+i) for i in range(n)]
def parada(n,L):
    """detencion en el golpe. L: [(fotograma, cuantos se queda)]; luego alcanza en 4"""
    for a,h_ in L:
        if a<=n<a+h_: return a
        if a+h_<=n<a+h_+4: return a+round((n-a-h_+1)/4*(h_+3))
    return n
def impactos(fr,n,t,L):
    """fotogramas de tinta. L: [(fotograma, (0,1), (cx,cy))]; 0 = tinta, 1 = negativo. Maximo dos seguidos y nunca mas de dos golpes por segundo"""
    for f0,md,c_ in L:
        if f0<=n<f0+len(md): return tinta(fr,bool(md[n-f0]),*c_,t=t)
    return fr
