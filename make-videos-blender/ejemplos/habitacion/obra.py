"""geometria de la habitacion completa, en metros. Lo que muestra la foto usa la foto; el resto se construye"""
import cv2,numpy as np,math,os
from scipy import ndimage as nd
from scipy.interpolate import RBFInterpolator
from pintura import *
f_,VX,VY,ZC=1171.,371.,470.,1.15; XW,XE,YN,YS,ZT=-1.6,2.75,2.28,-2.2,2.7
K=np.load('capas.npz'); Mk=lambda k:K['m_'+k]; Ck=lambda k:K['c_'+k]; W,H=928,1232
os.makedirs('tex',exist_ok=True); OBJ=[]; TIN=[]; CAS=[]                                                                  # mallas, trazos de tinta, cascaras de contorno
def tex(n,I): p=f'tex/{n}.png'; cv2.imwrite(p,(np.clip(I,0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1]); return p
_T={}
def T(n,fn):
    if n not in _T: _T[n]=tex(n,fn())
    return _T[n]
def add(n,V,F,uv,t,ext='REPEAT',tipo='pintura',**k): OBJ.append(dict(n=n,V=np.asarray(V,float),F=np.asarray(F,int),uv=np.asarray(uv,float),t=t,ext=ext,tipo=tipo,**k))
def rej(nx,ny): i=np.arange((nx+1)*(ny+1)).reshape(ny+1,nx+1); return np.stack([i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel()],1)
def plano(n,p,u,v,t,sub=.06,uvs=None,ext='REPEAT',esc=1.,tipo='pintura',**k):
    p,u,v=[np.array(q,float) for q in (p,u,v)]; lu,lv=np.linalg.norm(u),np.linalg.norm(v); nx,ny=max(1,int(np.ceil(lu/sub))),max(1,int(np.ceil(lv/sub))); a,b=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1)); V=p+a.reshape(-1,1)*u+b.reshape(-1,1)*v; uv=np.stack([a.ravel(),b.ravel()],1) if uvs=='uno' else np.stack([a.ravel()*lu*esc,b.ravel()*lv*esc],1)+(np.array([p@u/max(lu,1e-9)*esc,p@v/max(lv,1e-9)*esc])+(np.array([round(abs(np.cross(u,v)@p)/max(lu*lv,1e-9)*7.31,3),round(abs(np.cross(u,v)@p)/max(lu*lv,1e-9)*3.17,3)])) if uvs is None else 0); add(n,V,rej(nx,ny),uv,t,ext,tipo,**k)
R_=np.random.RandomState(12)
def trazo(P,r=.0021,sem=None):
    P=np.asarray(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(4,int(L[-1]/.045)); s=np.linspace(0,L[-1],n); Q=np.stack([np.interp(s,L,P[:,k]) for k in range(3)],1); j=R_.normal(0,.0011,(n,3)); j[0]=j[-1]=0; TIN.append((Q+j,r*np.clip(1+.35*np.interp(np.arange(n),np.arange(0,n+3,3),R_.normal(0,1,len(np.arange(0,n+3,3)))),.35,1.8)))
def giraz(V,a,c): ca,sa=math.cos(a),math.sin(a); q=np.asarray(V,float)-[c[0],c[1],0]; return np.stack([q[...,0]*ca-q[...,1]*sa+c[0],q[...,0]*sa+q[...,1]*ca+c[1],q[...,2]],-1)
def caja(n,x0,x1,y0,y1,z0,z1,t,sub=.06,ink=.0021,rot=None,caras='xXyYzZ',esc=1.,frente=None,desg=False):
    q=dict(x=((x0,y1,z0),(0,y0-y1,0),(0,0,z1-z0)),X=((x1,y0,z0),(0,y1-y0,0),(0,0,z1-z0)),y=((x0,y0,z0),(x1-x0,0,0),(0,0,z1-z0)),Y=((x1,y1,z0),(x0-x1,0,0),(0,0,z1-z0)),z=((x0,y1,z0),(x1-x0,0,0),(0,y0-y1,0)),Z=((x0,y0,z1),(x1-x0,0,0),(0,y1-y0,0)))
    for c in caras:
        k0=len(OBJ); plano(n,*q[c],t,sub,esc=esc)
        if rot: OBJ[k0]['V']=giraz(OBJ[k0]['V'],*rot)
    if ink:
        c=[(a,b,d) for a in (x0,x1) for b in (y0,y1) for d in (z0,z1)]
        for i in range(8):
            for j in range(i+1,8):
                if sum(abs(np.array(c[i])-np.array(c[j]))>1e-9)==1: P=np.array([c[i],c[j]],float); P=giraz(P,*rot) if rot else P; trazo(P,ink)
        if desg:                                                                       # luz seca en el canto
            for y in (y0,): P=np.array([(x0+.1*(x1-x0),y-.001,z1-.006),(x0+(.35+.5*R_.rand())*(x1-x0),y-.001,z1-.006)]); CAN.append((giraz(P,*rot) if rot else P,.0026))
CAN=[]
def torno(n,prof,c,t,seg=48,uvs=(1,1),casc=True,eje='z',rot=None,ext='REPEAT'):
    p=np.array(prof,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; m=max(len(p),int(L[-1]/.02)); s=np.unique(np.r_[np.linspace(0,L[-1],m),L]); r,z=np.interp(s,L,p[:,0]),np.interp(s,L,p[:,1]); a=np.linspace(0,2*np.pi,seg+1); A,S=np.meshgrid(a,np.arange(len(s))); V=np.stack([r[S]*np.cos(A),r[S]*np.sin(A),z[S]],-1).reshape(-1,3)
    if eje=='x': V=V[:,[2,0,1]]
    if eje=='y': V=V[:,[0,2,1]]*[1,1,1]
    V=V+np.array(c); V=giraz(V,*rot) if rot else V; F=rej(seg,len(s)-1); F=F if eje!='y' else F[:,::-1]; uv=np.stack([A.ravel()/(2*np.pi)*uvs[0],(s[S]/max(L[-1],1e-6)).ravel()*uvs[1]],1); add(n,V,F,uv,t,ext); casc and CAS.append((V,F))
def cojin(n,c,w,h,g,t,rot=0.,incl=0.,uvs=(1,1),fleco=None):
    """cojin blando de pie; mira hacia -y antes de girar"""
    a,b=np.meshgrid(np.linspace(-1,1,33),np.linspace(-1,1,27)); e=(1-np.abs(a)**2.6)*(1-np.abs(b)**2.6); th=g/2*np.maximum(e,0)**.42; pin=1-.055*(1-np.abs(b)**2)*np.abs(a)**3; pin2=1-.07*(1-np.abs(a)**2)*np.abs(b)**3; X,Z=a*w/2*pin,b*h/2*pin2; arr=.004*np.sin(a*9+b*5)*np.abs(a*b)
    V=np.concatenate([np.stack([X,-th+arr,Z],-1).reshape(-1,3),np.stack([X,th,Z],-1).reshape(-1,3)]); F0=rej(32,26); F=np.concatenate([F0,F0[:,::-1]+a.size]); uv=np.stack([(a+1)/2*uvs[0],(b+1)/2*uvs[1]],-1).reshape(-1,2); uv=np.concatenate([uv,uv])
    ci,si=math.cos(incl),math.sin(incl); V=np.stack([V[:,0],V[:,1]*ci-V[:,2]*si,V[:,1]*si+V[:,2]*ci],1); V=giraz(V,rot,(0,0))+np.array(c); add(n,V,F,uv,t,'MIRROR'); CAS.append((V,F))
    if fleco is not None:
        k=np.linspace(0,2*np.pi,90,endpoint=False); bx=np.sign(np.cos(k))*np.abs(np.cos(k))**.35*w/2*.99; bz=np.sign(np.sin(k))*np.abs(np.sin(k))**.35*h/2*.99
        for q in range(90): P=np.array([[bx[q],0,bz[q]],[bx[q]*1.055,.004,bz[q]*1.06]]); P=np.stack([P[:,0],P[:,1]*ci-P[:,2]*si,P[:,1]*si+P[:,2]*ci],1); COL.append((giraz(P,rot,(0,0))+np.array(c),.006,fleco))
COL=[]                                                                                 # trazos de color (flecos, tallos)
# =============== 1. LO QUE ESTA EN LA FOTO
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def amplia(C,A,Y,t=0,b=0,d=0):
    """continua la foto en espejo mas alla de su borde y ahi la desvanece"""
    E=lambda M_: cv2.copyMakeBorder(M_.astype(np.float32),t,b,0,d,cv2.BORDER_REFLECT_101); A2=esfuma(E(A),0,d,t,b); return E(C),A2,(Y if np.isscalar(Y) else Y),-t
def carta(n,C,A,Y,x0=0,y0=0,st=4,off=True,dil=3):
    """recorte de la foto puesto a su profundidad; proyectado desde la camara inicial cae exacto. Y: matriz por pixel"""
    h,w=A.shape; d=nd.binary_dilation(A>.02,iterations=dil); gy,gx=np.mgrid[0:h+st:st,0:w+st:st]; yc,xc=np.clip(gy,0,h-1),np.clip(gx,0,w-1); ok=d[yc,xc]; ix=-np.ones(ok.shape,int); ix[ok]=np.arange(ok.sum()); q=ok[:-1,:-1]&ok[1:,:-1]&ok[:-1,1:]&ok[1:,1:]; F=np.stack([ix[1:,:-1][q],ix[1:,1:][q],ix[:-1,1:][q],ix[:-1,:-1][q]],1)
    y=(np.full(A.shape,Y,np.float32) if np.isscalar(Y) else Y)[yc[ok],xc[ok]]; px,py=gx[ok]+x0,gy[ok]+y0; V=np.stack([(px-VX)/f_*y,y,ZC-(py-VY)/f_*y],1); add(n,V,F,np.stack([(gx[ok])/w,1-gy[ok]/h],1),tex(n,np.dstack([C,A])),'EXTEND','foto',px=(x0,y0),C=C,A=A,Yp=Y)
def esfuma(A,izq=0,der=0,arr=0,aba=0):
    h,w=A.shape; y,x=np.mgrid[0:h,0:w].astype(np.float32); m=np.ones_like(A)
    if izq: m*=np.clip(x/izq,0,1)
    if der: m*=np.clip((w-1-x)/der,0,1)
    if arr: m*=np.clip(y/arr,0,1)
    if aba: m*=np.clip((h-1-y)/aba,0,1)
    return (A*m*m*(3-2*m)).astype(np.float32)
infl=lambda A,b,r,g: b-g*np.sqrt(np.maximum(1-(1-np.clip(cv2.GaussianBlur(nd.distance_transform_edt(A>.5).astype(np.float32),(0,0),3)/r,0,1))**2,0))
esp=lambda I: np.concatenate([I,I[:,::-1]],1)
# pared norte: un solo lienzo en coordenadas de la foto
def lienzo_norte():
    x0,x1,y0,y1=155,1784,-326,1062; w,h=x1-x0,y1-y0; p=K['pared']; t=aspero(h,w,55); LF=cv2.GaussianBlur(p,(0,0),30)
    y,x=np.mgrid[0:h,0:w].astype(np.float32); px,py=x+x0,y+y0; sx=np.where(px>705,705+0*px,np.clip(px,196,705)); sy=np.where(px>640,np.clip(py,40,320),np.clip(py,26,900)); b=cv2.remap(LF,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_LINEAR); b=cv2.GaussianBlur(b,(0,0),45); far=np.clip((px-1250)/480,0,1)[...,None]; b=b*(1-far)+b*far*np.array([1.42,1.40,1.12]); arr_=np.clip((-py)/320,0,1)[...,None]; b=b*(1+.10*arr_); n=ru(h,w,4,31,4); s=np.abs(((n*1.1)%1)-.5); I=b*(1+.075*n[...,None]-.07*np.exp(-(s/.045)**2)[...,None])+t*1.05; I=np.clip(I,0,1).astype(np.float32)
    # cuadro grande de flores, completo
    fl=np.zeros((h,w,3),np.float32); src=foto
    A=np.zeros((h,w),np.float32); X0,XM=720,928; yb=299; ytop=-262
    ytop=-yb; L=src[0:yb,X0:XM]; col=np.concatenate([L,L[:,::-1]],1); big_=np.concatenate([col[::-1],col],0); hh=2*yb
    ya,xa=ytop-y0,X0-x0; I[ya:ya+hh,xa:xa+big_.shape[1]]=big_
    # la foto encima
    mt_,md_=90,170; pe=cv2.copyMakeBorder(p,mt_,0,0,md_,cv2.BORDER_REFLECT_101); g=esfuma(np.ones(pe.shape[:2],np.float32),0,md_,mt_,0); Y_,X_=np.mgrid[0:pe.shape[0],0:pe.shape[1]]; g=np.where((Y_-mt_<301)&(X_>718),0,g).astype(np.float32); ph=min(pe.shape[0],h+y0+mt_); m=g[:ph,x0:]; ya=-y0-mt_; S=I[ya:ya+ph,0:m.shape[1]]; I[ya:ya+ph,0:m.shape[1]]=S*(1-m[...,None])+pe[:ph,x0:]*m[...,None]
    return I
NOR=lienzo_norte()
def ptN(px,py): return ((px-VX)*YN/f_,YN,ZC-(py-VY)*YN/f_)
_a,_b=ptN(155,1062),ptN(1784,-326); nx,ny=56,46; g1,g2=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1)); add('norte',np.stack([_a[0]+g1.ravel()*(_b[0]-_a[0]),0*g1.ravel()+YN,_a[2]+g2.ravel()*(_b[2]-_a[2])],1),rej(nx,ny),np.stack([g1.ravel(),g2.ravel()],1),tex('norte',NOR),'EXTEND','foto',px=(155,-326),C=NOR,A=np.ones(NOR.shape[:2],np.float32),Yp=YN)
# profundidades
mm=Mk('mesa'); Ym=np.where(yy<801,.528*f_/np.maximum(yy-VY,1),1.838).astype(np.float32); Ym=np.where(yy<742,.528*f_/(742-VY),Ym).astype(np.float32)
lampA=Mk('lamp'); cxl=310.; ys=np.arange(H); hw=np.array([max(1.,((np.nonzero(lampA[y]>.5)[0].max()-np.nonzero(lampA[y]>.5)[0].min())/2 if (lampA[y]>.5).any() else 1.)) for y in ys]); hw=nd.gaussian_filter1d(hw,2.2); Yl=2.05-np.sqrt(np.maximum(hw[:,None]**2-(xx-cxl)**2,0))/f_*2.05*.92; Yl=Yl.astype(np.float32)
cp=np.array([(600,722,2.10),(520,730,2.06),(470,745,2.02),(440,768,1.98),(410,800,1.90),(385,850,1.80),(355,915,1.70),(335,980,1.62),(310,1030,1.57),(290,1085,1.53),(330,1115,1.49),(362,1160,1.44),(340,1230,1.42),(400,900,1.77),(420,980,1.62),(415,1100,1.44),(400,1220,1.28),(450,1230,1.10),(460,1100,1.27),(445,960,1.52),(455,860,1.66)]+[(x,y,.49*f_/(y-VY)) for x,y in ((560,760),(700,780),(928,790),(540,850),(700,900),(928,900),(520,1000),(640,1050),(928,1050),(540,1180),(700,1232),(928,1232),(545,1232),(800,1140))],float)
gy,gx=np.mgrid[700:1241:12,280:941:12]; di=RBFInterpolator(cp[:,:2]/100,1/cp[:,2],kernel='thin_plate_spline',smoothing=.004)(np.stack([gx.ravel(),gy.ravel()],1)/100).reshape(gx.shape); Yq=np.full((H,W),2.,np.float32); Yq[700:,280:]=1/cv2.remap(di.astype(np.float32),(xx[700:,280:]-280)/12,(yy[700:,280:]-700)/12,cv2.INTER_CUBIC); Yq*=.988
c_,a_,_,o_=amplia(Ck('moldura'),Mk('moldura'),0,t=70); carta('moldura',c_,a_,2.235,0,o_)
C_=esp(Ck('cabec')); A_=esp(Mk('cabec')); ed=cv2.GaussianBlur(nd.distance_transform_edt(np.pad(A_>.5,((0,60),(0,0)),mode='edge'))[:H].astype(np.float32),(0,0),4); br=cv2.GaussianBlur(C_.mean(2),(0,0),7); Yh=2.215-.075*np.sqrt(np.maximum(1-(1-np.clip(ed/46,0,1))**2,0))-.10*np.clip(br-.22,0,.2)
# el respaldo se completa debajo de las almohadas con botones
def completa_respaldo(C):
    C=C.copy(); 
    return C
carta('cabec',C_,A_,Yh.astype(np.float32))
ros,rA=Ck('rosa'),Mk('rosa'); carta('rosa2',Ck('rosa2'),Mk('rosa2'),2.04); carta('rosa',ros,rA,infl(rA,2.05,46,.075))
fC,fA_=Ck('fleco'),Mk('fleco'); fe=esp(fC); fae=esp(fA_); s_=90; carta('fleco_d',fe[:,W:],fae[:,W:],infl(fae[:,W:],1.975,46,.07),W-s_,0); carta('rosa_d',esp(ros)[:,W:],esp(rA)[:,W:],infl(esp(rA)[:,W:],2.055,46,.07),W-34,0)
carta('fleco',fC,fA_,infl(fA_,1.955,46,.075)); aC,aA=esp(Ck('azul')),esp(Mk('azul')); carta('azul',aC,aA,infl(aA,1.80,70,.11))
c_,a_,_,o_=amplia(Ck('mesa'),Mk('mesa'),0,b=26); carta('mesa',c_,a_,np.pad(Ym-.0015,((0,26),(0,0)),mode='edge')); carta('lamp',Ck('lamp'),lampA,Yl,st=3)
carta('cosas',Ck('cosas'),Mk('cosas'),1.992,st=6); mt=Mk('taza'); carta('taza',Ck('taza'),mt,(1.985-np.sqrt(np.maximum(28**2-(xx-211)**2,0))/f_*1.98).astype(np.float32),st=3); carta('joya',Ck('joya'),Mk('joya'),infl(Mk('joya'),1.95,14,.03),st=3)
MD_,MB_=430,10
def colcha_ext():
    """los parches cortados por el borde derecho de la foto continuan con su misma tela hasta una costura"""
    hh,ww=H+MB_,W+MD_; ye,xe=np.mgrid[0:hh,0:ww].astype(np.float32); Yp_=.49*f_/np.maximum(ye-VY,60); Xp_=(xe-VX)/f_*Yp_; C0=cv2.copyMakeBorder(Ck('colcha'),0,MB_,0,MD_,cv2.BORDER_REFLECT_101); A0=cv2.copyMakeBorder(Mk('colcha'),0,MB_,0,MD_,cv2.BORDER_REPLICATE)
    ban=[(770,833,'azulito',2.2),(833,893,'azulrayas',2.0),(893,912,'noche',2.6),(912,1052,'vino',2.3),(1052,1087,'teja',2.6),(1087,1213,'palitos',2.7),(1213,1260,'rojo',2.7)]; fin=[1.158,1.158,1.158,.868,.868,.578,.578]; I=C0.copy(); al=A0.copy(); on=2.2*np.sin(xe/37.)+1.3*np.sin(xe/13.+1); L=np.zeros((hh,ww),np.float32)
    for (y0,y1,k,e),X1 in zip(ban,fin):
        t=NIT[k]; t=np.vstack([np.hstack([t,t[:,::-1]]),np.hstack([t[::-1],t[::-1,::-1]])]); n=t.shape[0]; u=((Xp_*3.4+.35*np.log(np.maximum(Yp_,.2)))*e*n/2)%n; v=(-np.log(np.maximum(Yp_,.2))*e*1.45*n/2)%n; esc=max(1,int(n/900)); q=cv2.remap(cv2.GaussianBlur(t,(0,0),3.2),u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        m=(ye+on*(xe>W)>=y0)&(ye+on*(xe>W)<y1)&(xe>=W-1); ref=foto[max(y0,806):min(y1,H),W-26:W].reshape(-1,3).mean(0); q=q if k=='teja' else np.clip(q*np.clip(.35+.65*ref/np.maximum(q[m].mean(0),.03),.7,1.35),0,1); I[m]=q[m]; xw=X1+.006*np.sin(ye/11.); al[m]=np.clip((xw-Xp_)[m]*320+.5,0,1); L=np.maximum(L,np.exp(-((ye+on-y0)/1.25)**2)*(xe>W-1)*(Xp_<X1)*(y0>770)); L=np.maximum(L,m*np.exp(-((xw-.004-Xp_)*330)**2))
    bl=np.clip((xe-W-1)/9,0,1)[...,None]; I=np.where((xe>=W-1)[...,None],C0*(1-bl)+I*bl,I); L=np.maximum(L,np.exp(-((ye-(hh-4))/1.3)**2)*(xe>540)); I=I*(1-.86*L[...,None])+.86*L[...,None]*np.array([.09,.07,.08]); iz=np.clip((xe-470)/60,0,1); Ye=np.pad(Yq,((0,MB_),(0,MD_)),mode='edge'); Yt=Yp_*.988; Ye=np.where(xe>=W-1,Yt,np.where(ye>=H-1,Ye*(1-iz)+Yt*iz,Ye)).astype(np.float32); al=np.where((xe<540),al*np.clip((hh-1-ye)/9,0,1),al); al[:804,W:]=0; return I.astype(np.float32),al.astype(np.float32),Ye
c_,a_,Ye=colcha_ext(); carta('colcha',c_,a_,Ye)
# hojas, ventilador y cesta: la foto corta la mitad izquierda; se completan en espejo
def espejo(k,Y,n=None,**q): C,A=Ck(k)[:,:96],Mk(k)[:,:96];  carta(n or k,np.concatenate([C[:,::-1],C],1),np.concatenate([A[:,::-1],A],1),Y,-96,0,**q)
r2=np.hypot((xx[:,:96]),(yy[:,:96]-1010)); 
espejo('hoja1',1.74); espejo('hoja2',1.79); espejo('vent',1.66); espejo('cesta',1.60)
# suelo entre las patas y oscuridad de la izquierda
hue=np.clip(poli_:=cv2.GaussianBlur((((yy>1138)&(xx>92)&(xx<318))|((yy>1138)&(xx<92)))*(1-Mk('mesa')).astype(np.float32),(0,0),1.),0,1); ok_=(hue>.95)&(Mk('cesta')<.02)&(Mk('vent')<.02)&(Mk('colcha')<.02); ix=nd.distance_transform_edt(~ok_,return_distances=False,return_indices=True); sC=foto[ix[0],ix[1]]; Ys=(1.147*f_/np.maximum(yy-VY,1)).astype(np.float32); carta('suelo_f',np.pad(sC,((0,24),(0,0),(0,0)),mode='edge'),np.pad((hue*(xx>86)).astype(np.float32),((0,24),(0,0)),mode='edge')*np.clip((H+23-np.arange(H+24))/24,0,1)[:,None].astype(np.float32),np.pad(Ys,((0,24),(0,0)),mode='edge'))
osc=(xx<91)&(yy<1200); vis=osc&(Mk('hoja1')<.02)&(Mk('hoja2')<.02)&(Mk('vent')<.02)&(Mk('cesta')<.02)&(Mk('mesa')<.02)&(Mk('moldura')<.02); vis=nd.binary_erosion(vis,iterations=2); ix=nd.distance_transform_edt(~vis,return_distances=False,return_indices=True); oC=foto[ix[0],ix[1]]*np.where(vis,1,.55)[...,None]; m0=60; oC=np.pad(oC,((m0,0),(m0,0),(0,0)),mode='edge').astype(np.float32); y_,x_=np.mgrid[0:H+m0,0:W+m0]; carta('oscuro',oC[:,:220],esfuma(np.where(x_<120+m0,1.,0.).astype(np.float32),izq=m0,arr=m0,aba=140)[:,:220],2.62,-m0,-m0)
