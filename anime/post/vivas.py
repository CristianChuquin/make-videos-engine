"""vivas — letreros que actuan. Cada letra es una pieza suelta pintada a pincel (mismo acabado que capa+pinta) con peso, giro 3D real,
deformacion y desenfoque de movimiento. El tamano y el dibujo no cambian: cambia como llega, como vive y como se va.
    S=pieza('ざ',120,col='#f3d9d2',grueso=2,seco=.5,cont=4,corre=2)
    fr=actua(fr,t,[S],lambda t:(P3(x,y,ry=ang),opacidad,0),mask=...,sombra=.4,luz=.3)
La pose es una funcion del tiempo: devuelve (matriz, opacidad, cual pieza) o None. Se muestrea dentro del obturador, asi el movimiento rapido se barre solo."""
from post import *
import letras as LT
rad=math.radians
class Pieza:
    def __init__(s,im): s.im=im; s.h,s.w=im[0].shape[:2]
_PZ={}
def pieza(ch,z,f='boku',col='#f4e6cc',grueso=0,seco=.5,tinta_=(30,12,26),sd=0,cont=0,corre=0,gotas=0.,cgotas=(20,10,24),abajo=0.):
    K=(ch,z,f,col,grueso,seco,tinta_,sd,cont,corre,gotas,cgotas,abajo)
    if K in _PZ: return _PZ[K]
    w,h=int(min(W,z*1.5+2*cont+40)),int(min(H,z*(1.6+2*abajo)+2*cont+40)); x0,y0=(W-w)//2,(H-h)//2; st.S[:]=0; st.begin(50.); st.cam(0,0,1); st.alpha=1.; text(st,ch,W/2,H/2+z*.36,z,50.,0.,999.,f=f,fx='focus',col=col); st.ov.flush(); O=np.frombuffer(st.ov.get_data(),np.uint8).reshape(H,W,4)[y0:y0+h,x0:x0+w].copy(); I=[]
    for b in range(4):
        Z=pintar(O,b/8+.01,x0%60,y0%60,grueso=grueso,seco=seco,tinta_=tinta_,sd=sd,cont=cont,corre=corre)
        if gotas: Z=salpica(Z,sd*7+3,gotas,cgotas,n=int(max(5,min(44,34*z/500))))
        I.append(Z)
    _PZ[K]=Pieza(I); return _PZ[K]
def suelta(fn,i=0,bl=.5): return Pieza([fn(i,bl)])                       # petalo, hoja, pluma... como pieza
def P3(x,y,e=1.,rx=0.,ry=0.,rz=0.,ex=1.,ey=1.,sk=0.,px=0.,py=0.,f=1500.,z=0.):
    """pose en el espacio: grados; (px,py) = punto fijo del giro, medido desde el centro de la pieza"""
    a,b,c=rad(rx),rad(ry),rad(rz); Rx=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); Ry=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); Rz=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
    R=Rz@Ry@Rx@np.array([[e*ex,sk*e,0],[0,e*ey,0],[0,0,1.]]); T=np.array([0,0,f+z])-R@np.array([px,py,0.]); return np.array([[f,0,x+px],[0,f,y+py],[0,0,1.]])@np.c_[R[:,0],R[:,1],T]
def _caja(M,w,h):
    Q=M@np.array([[-w/2,w/2,w/2,-w/2],[-h/2,-h/2,h/2,h/2],[1,1,1,1.]]); 
    if (Q[2]*np.sign(Q[2].sum())<=abs(Q[2]).max()*.04).any(): return None
    return Q[:2]/Q[2]
def _luzcara(M):
    """se oscurece al ponerse de canto"""
    J=M/M[2,2]; A=J[:2,:2]-np.outer(J[:2,2],J[2,:2]); n=max(np.hypot(*A[:,0]),np.hypot(*A[:,1]),1e-6); return .60+.40*min(1,abs(np.linalg.det(A))/n**2*1.15)
def actua(fr,t,piezas,pose,mask=None,G=None,sombra=.5,luz=0.,op=1.,onda=None,borra=None,cluz=None,obt=1/44):
    """onda(u,v,t)->(dx,dy) en px, u y v de -1 a 1: deforma la pieza 0. borra: mascara (h,w) 0..1 que la va pintando o deshaciendo"""
    p0=pose(t)
    if p0 is None or op<=0: return fr
    def caja(p): q=piezas[p[2]]; M=p[0] if G is None else G@p[0]; return M,_caja(M,q.w,q.h)
    M0,c0=caja(p0); p1=pose(t-obt); v=0.
    if c0 is None: return fr
    if p1 is not None and p1[2]==p0[2]:
        c1=caja(p1)[1]
        if c1 is not None: v=float(np.hypot(*(c1-c0)).max())
    ns=1 if v<2.5 else int(min(22,2+v/3.2)); L=[]
    for j in range(ns):
        p=p0 if j==0 else pose(t-obt*j/ns)
        if p is None or p[1]<=0: continue
        M,c=caja(p)
        if c is not None: L.append((M,c,p[1],p[2]))
    if not L: return fr
    x0,y0=np.min([c.min(1) for _,c,_,_ in L],0); x1,y1=np.max([c.max(1) for _,c,_,_ in L],0); x0,y0,x1,y1=int(max(0,x0-34)),int(max(0,y0-34)),int(min(W,x1+34)),int(min(H,y1+34))
    if x1-x0<3 or y1-y0<3: return fr
    Z=np.zeros((y1-y0,x1-x0,4),np.float32); lista={}
    for M,_,o,k in L:
        q=piezas[k]
        if k not in lista:
            im=q.im[int(t*8)%len(q.im)]
            if k==0 and onda is not None:
                gx,gy=np.meshgrid(np.arange(0,q.w+8,8,np.float32),np.arange(0,q.h+8,8,np.float32)); dx,dy=onda(gx/q.w*2-1,gy/q.h*2-1,t); f=lambda d:cv2.resize(np.float32(np.broadcast_to(d,gx.shape)),(gx.shape[1]*8,gx.shape[0]*8),interpolation=cv2.INTER_LINEAR)[4:4+q.h,4:4+q.w] if gx.shape[0]*8>=q.h+4 and gx.shape[1]*8>=q.w+4 else cv2.resize(np.float32(np.broadcast_to(d,gx.shape)),(q.w,q.h)); im=cv2.remap(im,XY(q.w,q.h)[0]-f(dx),XY(q.w,q.h)[1]-f(dy),cv2.INTER_LINEAR)
            if k==0 and borra is not None: im=(im*borra[...,None]).astype(np.uint8)
            lista[k]=im
        T=np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]])@M@np.array([[1,0,-q.w/2],[0,1,-q.h/2],[0,0,1.]]); d=abs(np.linalg.det(T[:2,:2]/T[2,2])); a=cv2.warpPerspective(lista[k],T,(x1-x0,y1-y0),flags=cv2.INTER_AREA if d<.35 else cv2.INTER_LINEAR).astype(np.float32); a[...,:3]*=_luzcara(M); Z+=a*(o/len(L))
    R=np.s_[y0:y1,x0:x1]; mm=np.float32(1.) if mask is None else mask[R]; A=Z[...,3]/255*op; B=fr[R].astype(np.float32)
    if sombra>0: s=cv2.resize(cv2.GaussianBlur(cv2.resize(A,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),3.4),(x1-x0,y1-y0)); B*=1-(np.minimum(.85,s*1.25)*sombra*mm)[...,None]*np.float32([.72,.88,.92])
    A=A*mm; B=B*(1-A[...,None])+Z[...,:3]*((mm[...,None] if mask is not None else 1.)*op); fr=fr if fr.flags.writeable else fr.copy(); fr[R]=np.clip(B,0,255).astype(np.uint8)
    if luz>0 and min(x1-x0,y1-y0)>=16:
        q=cv2.resize(Z[...,:3]*(A/np.maximum(Z[...,3]/255,.02))[...,None],None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA); g=np.zeros((H//8+1,W//8+1,3),np.float32); a_,b_=y0//8,x0//8; h_,w_=min(q.shape[0],g.shape[0]-a_),min(q.shape[1],g.shape[1]-b_); g[a_:a_+h_,b_:b_+w_]=q[:h_,:w_]; fr=cv2.add(fr,np.clip(cv2.resize(cv2.GaussianBlur(g,(0,0),9),(W+8-W%8 if W%8 else W+8,H+8 if H%8==0 else H+8-H%8))[:H,:W]*(.045*luz),0,255).astype(np.uint8))
    return fr
@functools.lru_cache(64)
def XY(w,h): y,x=np.mgrid[0:h,0:w].astype(np.float32); return x,y
def reves(M): J=M/M[2,2]; return np.linalg.det(J[:2,:2]-np.outer(J[:2,2],J[2,:2]))<0
muelle=lambda q,f=13.,d=6.: math.exp(-q*d)*math.cos(q*f) if q>=0 else 1.
def sitio(txt,x,y,z,tr=0.): n=len(txt); return [(c,x+(i-(n-1)/2)*z*(1+tr),y-.36*z) for i,c in enumerate(txt)]            # misma posicion que text() centrado
def columna(txt,x,y,z,alto=1.02): return [(c,x,y+z*(.88+i*alto)-.36*z) for i,c in enumerate(txt)]                                 # misma posicion que V()
def brocha(S,u,sd=0):
    """se escribe con cerdas: el frente recorre solo la letra, no el aire que la rodea"""
    if not hasattr(S,'fr'): x,y=XY(S.w,S.h); v=(x/S.w*.42+y/S.h*.58)[S.im[0][...,3]>120]; S.fr=(float(v.min()),float(v.max()))
    a,b=S.fr; return LT._rev((S.h,S.w),(lerp(a-.02,b+.15,clamp(u))+.12)/1.32,sd)
@functools.lru_cache(None)
def _ruido(w,h,sd): n=cv2.resize(np.random.RandomState(sd).rand(max(4,h//22),max(4,w//22)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*.6+cv2.resize(np.random.RandomState(sd+1).rand(max(4,h//7),max(4,w//7)).astype(np.float32),(w,h))*.4; return n
def deshace(S,u,sd=0,dx=1.,dy=0.,fino=1):
    """se va en jirones, en la direccion del viento"""
    x,y=XY(S.w,S.h); a=(x/S.w-.5)*dx+(y/S.h-.5)*dy; n=_ruido(S.w,S.h,sd) if fino==1 else cv2.GaussianBlur(_ruido(S.w*2,S.h*2,sd)[::2,::2],(0,0),1.); return np.clip((n*.62+a*1.5+.62-u*1.75)/.10,0,1)
def cae_en(t,T,D,x,y,sd=0,vai=1.,alto=1000.,giros=1.5,sen=1.,ini=0.,cola=5.):
    """vuelo de petalo que termina siendo letra: pose para actua con piezas [letra, petalo]"""
    if t<T-D: return None
    r=max(0.,1-(t-T+D)/D); q=max(0.,t-T); ph=h1(sd,3)*6.28; l=1 if h1(sd,5)>.5 else -1; th=180*giros*r**1.15; fi=7.8*r+ph; am=r**.75
    dx=l*vai*(150+70*h1(sd,7))*(math.sin(fi)-math.sin(ph)*(1-r))*am; dy=-sen*alto*(1+.2*h1(sd,8))*r**1.18+34*math.cos(2*fi)*am*r**.3; rz=l*(42*math.cos(fi)*am+cola*math.exp(-q*3.2)*math.sin(q*8.5)*(q>0))
    letra_=th<180*(giros-.99); return (x+dx,y+dy,1+.16*r,16*am*math.sin(fi*1.3),th,rz,letra_)
def se_va(t,T,D,sd=0,vx=900.,vy=-500.):
    """la letra se pone de canto y sigue como petalo, llevada por el viento. Devuelve (dx,dy,e,rx,ry,rz,sigue siendo letra) o None"""
    if t<T: return (0,0,1,0,0,0,True)
    u=(t-T)/D
    if u>=1: return None
    k=u*u*(3-u)/2; return (vx*k*(.8+.5*h1(sd,1)),vy*k*(.7+.6*h1(sd,2))+60*math.sin(u*7+sd)*u,1-.45*u,18*math.sin(u*6+sd)*u,250*u**1.25*(1 if h1(sd,4)>.5 else -1),50*(h1(sd,6)-.5)*2*u,250*u**1.25<90)
def trozos(S,n,sd=0):
    """rompe la pieza como vidrio. [(pieza, cx, cy)] medidos desde el centro"""
    K=(id(S),n,sd)
    if K in _PZ: return _PZ[K]
    rs=np.random.RandomState(sd+5); P=np.c_[rs.uniform(.16,.84,n)*S.w,rs.uniform(.2,.8,n)*S.h]; x,y=XY(S.w,S.h); wx=(_ruido(S.w,S.h,sd+9)-.5)*26; D=np.stack([(x+wx-a)**2+(y-wx-b)**2 for a,b in P]); l=D.argmin(0); R=[]
    for i in range(n):
        m=(l==i).astype(np.uint8); a,b,w,h=cv2.boundingRect(m*(S.im[0][...,3]>20))
        if w<6 or h<6: continue
        m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3),np.uint8))*255,(0,0),.7)[b:b+h,a:a+w].astype(np.float32)/255; R.append((Pieza([(I[b:b+h,a:a+w]*m[...,None]).astype(np.uint8) for I in S.im]),a+w/2-S.w/2,b+h/2-S.h/2))
    _PZ[K]=R; return R
def mitades(S,ang,filo=(26,20,196)):
    """parte la pieza por una recta que pasa por su centro. El canto queda humedo de rojo"""
    K=(id(S),'m',ang)
    if K not in _PZ:
        x,y=XY(S.w,S.h); d=(x-S.w/2)*math.sin(ang)-(y-S.h/2)*math.cos(ang)+(_ruido(S.w,S.h,3)-.5)*5; k=np.clip(1-np.abs(d)/7,0,1)[...,None]*.85; R=[]
        for s in (-1,1): m=np.clip(d*s-.4,0,1)[...,None]; R.append(Pieza([np.clip(np.dstack([(I[...,:3]*(1-k)+np.float32(filo)*(I[...,3:]/255.)*k),I[...,3]])*m,0,255).astype(np.uint8) for I in S.im]))
        _PZ[K]=R
    return _PZ[K]
def filo(fr,t,ta,cx,cy,ang,largo=1120,ancho=28,col=(28,18,225),entra=.11,queda=.10,sale=.34,sentido=1):
    """tajo a pincel: entra y sale en la misma direccion, como un trazo que se recorre"""
    b=eo(t,ta-.05,ta-.05+entra,2.2); a=eio(t,ta+queda,ta+queda+sale,3)
    if b<=0 or a>=1: return fr
    q=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(q); c.translate(cx,cy); c.rotate(ang); c.scale(sentido,1); N=64; X=[lerp(a,b,i/N) for i in range(N+1)]; g=lambda u:ancho*(math.sin(pi*min(1,max(0,u))**.62))**1.15*min(1,(b-u)*9+.05)*min(1,(u-a)*7+(1 if a<=0 else .05))
    c.move_to((a-.5)*largo,0); [c.line_to((u-.5)*largo,-g(u)*(.92+.16*h1(i,3))) for i,u in enumerate(X)]; [c.line_to((u-.5)*largo,g(u)*.62*(.9+.2*h1(i,8))) for i,u in list(enumerate(X))[::-1]]; c.close_path(); c.fill(); q.flush(); m=np.ndarray((H,q.get_stride()),np.uint8,q.get_data())[:,:W].astype(np.float32)/255*SECO
    return np.clip(fr+(np.float32(col)-fr)*m[...,None],0,255).astype(np.uint8)
def corta(fr,t,S,x,y,ta,ang,te,mask=None,cae=1.,**k):
    """corte limpio: la palabra aguanta un instante intacta, la mitad de arriba resbala por la linea del corte y cae por su peso; la de abajo cede despues"""
    q=t-ta-.08
    if q<=0: return None
    l=1 if ang>0 else -1; ux,uy=l*math.cos(ang),l*math.sin(ang); D=te-ta-.08; ca=.30
    def pose(s):
        def f(tt):
            q=max(0,tt-ta-.08); w=eio(q,0,ca,2.2); g=max(0,q-ca*.74); h=max(0,q-ca*1.02)
            if s>0: return P3(x+ux*96*w+ux*140*g,y+uy*96*w+cae*1500*g*g,1,-34*g,0,l*(5.5*w+46*g*g*2)),1-ss(q,D*.78,D),0
            return P3(x-ux*7*w,y-uy*7*w+cae*1150*h*h,1,26*h,0,-l*(2.2*w+30*h*h*2)),1-ss(q,D*.80,D),0
        return f
    for s,Q in zip((-1,1),mitades(S,ang)): fr=actua(fr,t,[Q],pose(s),mask=mask,**k)
    return fr
def chorrea(S,u,sd=0,n=5,largo=.5,col=None):
    """la tinta escurre desde el borde de abajo de los trazos"""
    if u<=0: return S
    rs=np.random.RandomState(sd+31); a=S.im[0][...,3]>200; c0=S.im[0][...,:3][a]; c0=np.median(c0,0) if col is None else np.array(col); q=cairo.ImageSurface(cairo.FORMAT_A8,S.w,S.h); c=cairo.Context(q); xs=np.nonzero(a.any(0))[0]
    if len(xs)<10: return S
    for i in range(n):
        x=int(np.interp((i+rs.uniform(.2,.8))/n,[0,1],[xs[0]+6,xs[-1]-6])); ys=np.nonzero(a[:,x])[0]; g=rs.uniform(5,10)*S.w/520; v=rs.uniform(.45,1.); ret=rs.uniform(0,.35)
        if len(ys)==0: continue
        y=ys[-1]-5 if rs.rand()<.6 else ys[len(ys)//2]; l=largo*S.w*v*max(0,(u-ret)/(1-ret))**1.4
        if l<3: continue
        c.move_to(x-g*1.5,y-4); c.curve_to(x-g*.5,y+6,x-g*.42,y+l*.4,x-g*.42,y+l); c.arc_negative(x,y+l,g*.72,math.pi,0); c.curve_to(x+g*.42,y+l*.4,x+g*.5,y+6,x+g*1.5,y-4); c.close_path(); c.fill()
    q.flush(); m=cv2.GaussianBlur(np.ndarray((S.h,q.get_stride()),np.uint8,q.get_data())[:,:S.w],(0,0),.8).astype(np.float32)/255; R=[]
    for I in S.im: f=I.astype(np.float32); k=m*(1-f[...,3]/255*0); f=f*(1-k[...,None])+np.dstack([np.full_like(m,v) for v in c0]+[np.full_like(m,255)])*k[...,None]; R.append(np.clip(f,0,255).astype(np.uint8))
    return Pieza(R)
def _careta(c,r):
    c.move_to(0,-168); c.curve_to(82,-168,118,-110,114,-30); c.curve_to(110,70,62,140,0,172); c.curve_to(-62,140,-110,70,-114,-30); c.curve_to(-118,-110,-82,-168,0,-168); c.set_source_rgb(.93,.90,.85); c.fill_preserve(); c.save(); c.clip(); c.set_source_rgba(.42,.36,.52,.55); c.move_to(30,-180); c.curve_to(70,-60,64,60,10,180); c.line_to(130,180); c.line_to(130,-180); c.fill(); c.restore(); c.set_source_rgb(.10,.04,.08); c.set_line_width(7); c.move_to(0,-168); c.curve_to(82,-168,118,-110,114,-30); c.curve_to(110,70,62,140,0,172); c.curve_to(-62,140,-110,70,-114,-30); c.curve_to(-118,-110,-82,-168,0,-168); c.stroke()
    for k in (-1,1): c.move_to(k*22,2); c.curve_to(k*42,-16,k*70,-20,k*88,-14); c.curve_to(k*70,8,k*42,14,k*22,2); c.fill()
    c.set_source_rgb(.80,.08,.08); c.move_to(-14,88); c.curve_to(-6,82,6,82,14,88); c.curve_to(6,98,-6,98,-14,88); c.fill()
from post import _obj
careta=_obj(_careta)
def _ceniza(c,r): c.move_to(-60+r(1)*40,40); c.curve_to(-90,-30+r(2)*40,-20,-90,30+r(3)*30,-70); c.curve_to(90,-40,70+r(4)*30,40,20,64); c.curve_to(0,30,-30,70,-60+r(1)*40,40); c.set_source_rgb(.10,.05,.09); c.fill()
ceniza=_obj(_ceniza)
