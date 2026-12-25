"""acabado de cada cuadro EXR: humo, neblina, balizas, resplandor, grano. Todo en luz lineal, BGR, y despues del render: se ajusta en minutos sin volver a rendir.
    A=Acabado(C,1080,1920,camY); o=A.junta([('A/%04d.exr',0),('B/%04d.exr',1010)],f,30); A.neblina(o,t,mascara); A.humo(o,HU[0][f],t,297,836,69,112,-34); A.baliza(o,t,65,224,60,1.,0)
    img=A.cierra(o,f)     # uint8 listo para guardar"""
import cv2,numpy as np,OpenEXR
cv2.setNumThreads(1)
def exr(p): c=OpenEXR.File(p).channels(); q=c['RGB'].pixels if 'RGB' in c else np.dstack([c[k].pixels for k in 'RGB']); return np.ascontiguousarray(q[...,2::-1]).astype(np.float32)
s2l=lambda a: np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)
l2s=lambda a: np.where(a<=.0031308,a*12.92,1.055*np.power(np.maximum(a,1e-6),1/2.4)-.055).astype(np.float32)
class Acabado:
    def __init__(s,cam,W,H,camY=lambda t:0.,grano=1.9):
        "camY(t): cuanto avanzo la camara en Y; con eso humo y balizas siguen pegados a su sitio"
        s.c,s.W,s.H,s.camY,s.g=cam,W,H,camY,grano; s.E=W/cam.W; s.OY=(cam.H*s.E-H)/2; r=np.random.RandomState(7); s.NB=[(lambda n:n/n.std())(cv2.GaussianBlur(r.normal(size=(512,1024)).astype(np.float32),(0,0),k)) for k in (14,34)]; s.GR=[]
        for k in range(6): g=cv2.GaussianBlur(np.random.RandomState(50+k).normal(size=(H+80,W+80)).astype(np.float32),(0,0),.62); q=cv2.GaussianBlur(np.random.RandomState(80+k).normal(size=(H+80,W+80,3)).astype(np.float32),(0,0),.9); s.GR.append((g/g.std())[...,None]*.85+q/q.std()*.38)
    def pant(s,x,y,D,t): k=D/(D-s.camY(t)); return ((s.c.VX+(x-s.c.VX)*k)+.5)*s.E-.5,((s.c.VY+(y-s.c.VY)*k)+.5)*s.E-.5-s.OY,s.E*k     # pixel de la foto a profundidad D -> pantalla
    def junta(s,franjas,f,solape=30):
        "franjas de arriba abajo: [(patron de archivo, y donde empieza)]; cada una debe llegar 'solape' pixeles mas abajo del inicio de la siguiente"
        o=None
        for p,y in franjas:
            b=exr(p%f)
            if o is None: o=np.zeros((s.H,s.W,3),np.float32); o[y:y+len(b)]=b; continue
            w=np.linspace(0,1,solape,dtype=np.float32)[:,None,None]; o[y:y+solape]=o[y:y+solape]*(1-w)+b[:solape]*w; o[y+solape:y+len(b)]=b[solape:]
        return o
    def neblina(s,o,t,mascara,color=(.150,.205,.150),fuerza=.055):
        "deriva lenta. mascara (H,W) 0-1: solo el aire lejano, nunca lo que esta en primer plano"
        n=0
        for k,(v,a,z) in enumerate(((5.5,.6,1.35),(9.,.4,.8))): n=n+a*cv2.warpAffine(s.NB[k],np.array([[z*.62/s.E,0,v*t],[0,z*.62/s.E,-1.2*t]],np.float32),(s.W,s.H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_WRAP)
        v=np.clip(fuerza*n,-.10,.13)*mascara; o+=np.maximum(v,0)[...,None]*(np.array(color,np.float32)*1.15-o*.9)+np.minimum(v,0)[...,None]*o*.55
    def humo(s,o,dens,t,x,y,D,alto,ladeo,opaco=.8,color=(.50,.58,.50)):
        "dens: cuadro de humo.sim. (x,y) base en pixeles de la foto, D profundidad, alto y ladeo en pixeles de la foto"
        q=cv2.GaussianBlur(dens,(0,0),2.0).astype(np.float32); q=np.power(np.clip(q/255.-.035,0,1),.74)*1.7; h,w=q.shape; X,Y,e=s.pant(x,y,D,t); k=alto/h*e; Hh,Ww=int(h*k)+2,int(w*k*3.6)+4; ox,oy=int(X-Ww*.66),int(Y-(h-16)*k); gy,gx=np.mgrid[0:Hh,0:Ww].astype(np.float32); sy=(gy+oy-(Y-(h-16)*k))/k; hh=np.clip((h-16-sy)/h,0,1); sx=(gx+ox-X-ladeo*e*hh**1.35)/(k*(1.45+.75*hh))+w*.72; d=cv2.remap(q,sx,sy,cv2.INTER_LINEAR,borderValue=0); a=(1-np.exp(-d*2.3*(1-.5*hh)))*opaco*np.clip((1-hh)*3.2,0,1); y0,x0,y1,x1=max(0,oy),max(0,ox),min(s.H,oy+Hh),min(s.W,ox+Ww)
        if y1<=y0 or x1<=x0: return
        a=a[y0-oy:y1-oy,x0-ox:x1-ox,None]; so=np.clip(cv2.GaussianBlur(d,(0,0),3)[y0-oy:y1-oy,x0-ox:x1-ox,None],0,1.2); o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-a)+np.array(color,np.float32)*(.62+.55*so)*a
    def baliza(s,o,t,x,y,D,fuerza=1.,fase=0.,periodo=2.6,color=(.035,.10,1.)):
        X,Y,e=s.pant(x,y,D,t); p=(.5+.5*np.cos(2*np.pi*(t/periodo+fase)))**3; R=int(34*s.E); xi,yi=int(X),int(Y); y0,y1,x0,x1=max(0,yi-R),min(s.H,yi+R),max(0,xi-R),min(s.W,xi+R)
        if y1<=y0 or x1<=x0: return
        gy,gx=np.mgrid[y0:y1,x0:x1].astype(np.float32); r2=(gx-X)**2+(gy-Y)**2; g=(np.exp(-r2/(2*(2.3*s.E)**2))*1.6+np.exp(-r2/(2*(8*s.E)**2))*.20)*fuerza; o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-.35*np.exp(-r2/(2*(3*s.E)**2))*(1-p)*min(1,fuerza))[...,None]+(g*p)[...,None]*np.array(color,np.float32)
    def cierra(s,o,f,fuera=None,umbral=.62):
        """resplandor + curva suave en altas luces + grano. fuera: (H,240,3) con las luces que acaban de salir por la izquierda; sin eso su halo desaparece de golpe"""
        o=np.minimum(o,30.); W,H=s.W,s.H; P=240 if fuera is not None else 0; br=np.minimum(np.maximum(o-umbral,0),14.); so=np.minimum(o,1.5)
        if P: br=np.concatenate([fuera.astype(np.float32),br],1); so=np.concatenate([so[:,:P][:,::-1],so],1)
        W2=W+P; q=cv2.resize(br,(W2//4,H//4),interpolation=cv2.INTER_AREA); q0=cv2.resize(so,(W2//4,H//4),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(q,(0,0),1.6)*.30+cv2.GaussianBlur(q,(0,0),5)*.26+cv2.GaussianBlur(q,(0,0),16)*.20+cv2.GaussianBlur(q0,(0,0),20)*.035; g=cv2.resize(g,(W2,H),interpolation=cv2.INTER_CUBIC)[:,P:]; o=o*.985+np.maximum(g,0)+cv2.GaussianBlur(br,(0,0),1.5)[:,P:]*.18; o=np.where(o>.75,.75+.25*(1-np.exp(-(o-.75)/.25)),o); i=l2s(np.clip(o,0,1))
        if s.g: r=np.random.RandomState(f); a,b=r.randint(0,80,2); L=i.mean(2,keepdims=True); i=i+s.GR[f%6][a:a+H,b:b+W]*(s.g/255)*(.55+1.1*np.sqrt(np.clip(L,0,1))*(1-L*.6))
        return np.clip(i*255+.5,0,255).astype(np.uint8)
