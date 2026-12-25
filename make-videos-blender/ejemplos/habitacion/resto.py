"""lo que la foto no muestra: las otras tres paredes, el resto de la cama, suelo, techo y objetos"""
from obra import *
rs=np.random.RandomState(77)
AZ=lambda s=3: T(f'azul{s}',lambda: acua('#2f50a6',1200,1500,s,.075,.012,.10,.02,2.1)); VE=T('verdeosc',lambda: acua('#1f5a45',700,700,41,.10)); VM=T('verdemesa',lambda: acua('#5d7a2e',700,700,42,.10)); VT=T('verdetapa',lambda: acua('#8f9a34',500,500,43,.06))
MZ=T('mostaza',lambda: acua('#d8932c',800,800,44,.08)); RO=T('rojo_p',lambda: acua('#c2432f',600,600,45,.09)); CR=T('crema_p',lambda: acua('#f0e4cc',700,700,46,.035)); RS=T('rosa_p',lambda: acua('#ea8f8a',700,700,47,.06)); TU=T('turq_p',lambda: acua('#3f8f8c',700,700,48,.08)); NG=T('negro_p',lambda: acua('#2a2230',400,400,49,.10)); MO=T('morado_p',lambda: acua('#7a4a86',500,500,50,.08)); TE=T('terra_p',lambda: acua('#c0633a',600,600,51,.08)); MD=T('madera_p',lambda: acua('#8a4f2c',600,600,52,.10)); LI=T('lila_p',lambda: acua('#8f93cf',500,500,53,.07))
tela=lambda k,px=256: T('tela_'+k,lambda: np.vstack([np.hstack([NIT[k],NIT[k][:,::-1]]),np.hstack([NIT[k][::-1],NIT[k][::-1,::-1]])]))
def sombra(p,u,v): plano('sombra',p,u,v,None,sub=1.,tipo='sombra')
# ---- suelo de tablas, techo, zocalos, molduras
def piso():
    h,w=2000,2000; I=np.zeros((h,w,3),np.float32); a=92; r=np.random.RandomState(4); cs=['#b4552a','#c4672f','#a34a28','#bd5b2b','#cf7a3a']
    for i,x in enumerate(range(0,w,a)):
        y=-r.randint(0,500)
        while y<h:
            L=r.randint(420,900); y0,y1=max(0,y),min(h,y+L)
            if y1-y0>4:
                b=acua(cs[r.randint(5)],y1-y0,min(a,w-x),r.randint(9999),.06,.01,.05,.015,.8); yy_,xx_=np.mgrid[0:y1-y0,0:b.shape[1]].astype(np.float32); ph=r.rand()*9; v=np.sin((xx_+7*np.sin(yy_/95.+ph)+3*np.sin(yy_/31.+ph*2))/(4.2+2*r.rand())+ph); b=b*(1-.10*np.clip(v-.35,0,1)[...,None]*1.3); I[y0:y1,x:x+b.shape[1]]=b; linea(I,(x,y1),(x+a,y1),(.07,.07,.13),2,.6,i)
            y+=L
        linea(I,(x,0),(x,h),(.07,.07,.13),2,.9,i)
    return I
Q0=len(OBJ); plano('suelo',(XW-.02,YS-.02,0),(XE-XW+.04,0,0),(0,YN+1.4-YS,0),T('piso',piso),.06,esc=.42,ext='MIRROR')
plano('techo',(XW,YN,ZT),(XE-XW,0,0),(0,YS-YN,0),CR,.09,esc=.6,ext='MIRROR')
caja('mold_e',XE-.05,XE,YS,YN,ZT-.10,ZT,VE,.05); caja('mold_s',XW,XE,YS,YS+.05,ZT-.10,ZT,VE,.05); caja('mold_o',XW,XW+.05,YS,YN,ZT-.10,ZT,VE,.05); caja('mold_n',XW,XE,YN-.05,YN,ZT-.10,ZT,VE,.05)
caja('zoc_e',XE-.025,XE,YS,YN,0,.14,VE,.05); caja('zoc_s1',-.56,XE,YS,YS+.025,0,.14,VE,.05); caja('zoc_s0',XW,-1.44,YS,YS+.025,0,.14,VE,.05); caja('zoc_o',XW,XW+.025,YS,YN,0,.14,VE,.05); caja('zoc_n',-.37,XE,YN-.025,YN,0,.14,VE,.05)
# ---- pared este y sur
plano('este',(XE,YN,0),(0,YS-YN,0),(0,0,ZT),AZ(3),.045,esc=.62,ext='MIRROR'); plano('sur',(XE,YS,0),(XW-XE,0,0),(0,0,ZT),AZ(5),.045,esc=.62,ext='MIRROR')
# ---- pared norte a la izquierda: puerta-ventana oscura
XA,XB=-1.42,-.541; caja('marco_n1',XA-.13,XA,YN-.045,YN+.03,0,2.42,VE,.045); caja('marco_n2',XB,-.371,2.236,YN+.03,0,2.42,VE,.045); caja('marco_n3',XA-.13,-.371,YN-.05,YN+.03,2.42,2.56,VE,.045)
plano('norte_izq',(XW,YN,0),(XA-.13-XW,0,0),(0,0,ZT),AZ(3),.06,esc=.62); plano('norte_arr',(XW,YN,2.56),(-.371-XW,0,0),(0,0,ZT-2.56),AZ(3),.06,esc=.62)
def callejon():
    c=ciudad(900,1400,31); y,x=np.mgrid[0:900,0:1400].astype(np.float32); k=np.clip(1-x/980,0,1)[...,None]**.8; neg=np.array([.060,.034,.040]); return np.clip(c*.50*k+neg*(1-k)+.2*neg,0,1)
plano('callejon',(-2.55,3.05,-.15),(2.45,0,0),(0,0,2.75),T('callejon',callejon),.3,uvs='uno',tipo='luz'); plano('umbral',(XA,YN,.004),(XB-XA,0,0),(0,.8,0),NG,.1)
for x in (XA+.44,): caja('mont',x-.018,x+.018,YN+.0,YN+.03,0,2.42,VE,.1)
for z in (.80,1.61): caja('trav',XA,XA+.44,YN+.002,YN+.028,z-.015,z+.015,VE,.1)
# ---- pared oeste con ventana grande
WY0,WY1,WZ0,WZ1=-.62,1.18,.66,2.24
for a in (((XW,YS,0),(0,WY0-YS,0),(0,0,ZT)),((XW,WY1,0),(0,YN-WY1,0),(0,0,ZT)),((XW,WY0,0),(0,WY1-WY0,0),(0,0,WZ0)),((XW,WY0,WZ1),(0,WY1-WY0,0),(0,0,ZT-WZ1))): plano('oeste',*a,AZ(5),.045,esc=.62)
plano('ciudad',(XW-1.15,-2.7,.12),(0,6.2,0),(0,0,3.41),T('ciudad',lambda: ciudad(1500,2727,5)),.4,uvs='uno',tipo='luz')
g=.085; caja('mv1',XW-.09,XW+.045,WY0-g,WY0,WZ0-g,WZ1+g,VE,.04); caja('mv2',XW-.09,XW+.045,WY1,WY1+g,WZ0-g,WZ1+g,VE,.04); caja('mv3',XW-.09,XW+.045,WY0-g,WY1+g,WZ1,WZ1+g,VE,.04); caja('mv4',XW-.09,XW+.14,WY0-g-.03,WY1+g+.03,WZ0-.05,WZ0,VE,.04,desg=False)
for y in (WY0+(WY1-WY0)/3,WY0+2*(WY1-WY0)/3): caja('mvv',XW-.05,XW-.01,y-.022,y+.022,WZ0,WZ1,VE,.04)
for z in (WZ0+.52,WZ0+1.05): caja('mvh',XW-.048,XW-.012,WY0,WY1,z-.018,z+.018,VE,.04)
# cortinas
def cortina(y0,y1,t,sem,z0=.10,z1=2.44):
    r=np.random.RandomState(sem); n=110; m=34; a,b=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,m+1)); k=2*np.pi*5.5; am=.036*(1-.35*b); X=XW+.10+am*np.sin(a*k+.5*np.sin(b*3+sem))+.010*np.sin(a*k*2.3+b*4); Y=y0+(y1-y0)*(a+.02*np.sin(b*5+a*9))+(.045*(1-b)*(a-.5)); Z=z0+(z1-z0)*b+.006*np.sin(a*k); V=np.stack([X,Y,Z],-1).reshape(-1,3); s=np.r_[0,np.cumsum(np.hypot(np.diff(X[0]),np.diff(Y[0])))]; uv=np.stack([np.tile(s,(m+1,1)).ravel()*1.5,Z.ravel()*1.5],1); add('cortina',V,rej(n,m),uv,t,'MIRROR',sm=True)
    for i in range(0,12): j=int((i+.25)/5.5*n); j<=n and trazo(V.reshape(m+1,n+1,3)[:,j]+[.004,0,0],.0017)
    trazo(V.reshape(m+1,n+1,3)[0]+[.002,0,0]); trazo(V.reshape(m+1,n+1,3)[:,0]); trazo(V.reshape(m+1,n+1,3)[:,-1])
cortina(WY0-.42,WY0+.06,tela('palitos'),1); cortina(WY1-.06,WY1+.40,tela('palitos'),2)
torno('barra',[(.0,-.98),(.017,-.98),(.017,.98),(0,.98)],(XW+.11,(WY0+WY1)/2,2.47),MD,14,eje='y'); [torno('bola',[(0,-.04),(.028,-.03),(.04,0),(.028,.03),(0,.04)],(XW+.11,(WY0+WY1)/2+s*1.0,2.47),MZ,20,eje='y') for s in (-1,1)]
# asiento de ventana
caja('banco',XW,XW+.46,WY0-.02,WY1+.02,0,.40,VM,.06,desg=False); caja('banco_t',XW,XW+.49,WY0-.05,WY1+.05,.40,.43,VT,.06)
for j in range(3): y0=WY0+.03+j*.60; caja('panel',XW+.46,XW+.468,y0,y0+.54,.07,.35,VM,.06,caras='XyYzZ'); caja('panel2',XW+.468,XW+.474,y0+.05,y0+.49,.12,.30,VT,.06,caras='XyYzZ'); torno('pomo',[(0,.03),(.013,.028),(.017,.018),(.012,.006),(.007,0),(0,0)],(XW+.474,y0+.27,.21),RO,16,eje='x')
def colchoneta(n,x0,x1,y0,y1,z0,z1,t):
    a,b=np.meshgrid(np.linspace(-1,1,25),np.linspace(-1,1,61)); e=np.maximum((1-np.abs(a)**6)*(1-np.abs(b)**16),0)**.3; X=(x0+x1)/2+a*(x1-x0)/2; Y=(y0+y1)/2+b*(y1-y0)/2; V=np.stack([X,Y,z0+(z1-z0)*e],-1).reshape(-1,3); add(n,V,rej(24,60),np.stack([X.ravel()*2,Y.ravel()*2],1),t,'MIRROR',sm=True); CAS.append((V,rej(24,60)))
colchoneta('colchoneta',XW+.01,XW+.47,WY0,WY1,.43,.525,tela('rojo'))
cojin('c1',(XW+.20,WY0+.26,.70),.42,.38,.17,tela('espiga'),math.radians(62),-.22,(1.2,1.1)); cojin('c2',(XW+.17,WY0+.60,.69),.40,.36,.16,tela('jardin'),math.radians(80),-.25,(1,1),'#e8a02c'); cojin('c3',(XW+.18,WY1-.30,.70),.44,.40,.17,tela('verde'),math.radians(110),-.24,(1.1,1)); cojin('c4',(XW+.25,WY1-.62,.67),.34,.31,.14,T('liso_mz',lambda: acua('#e6a83a',500,500,61,.05)),math.radians(94),-.3,(1,1),'#d9472b')
# ---- cama completa
BX0,BX1,BY0,BY1,BZ=.085,2.035,.20,2.17,.648
def cama():
    r_=.075; s=np.linspace(BX0-.66,BX1+.66,150); t=np.linspace(BY0-.66,BY1,120); S_,T_=np.meshgrid(s,t); 
    def dob(d):                                                                       # distancia fuera del borde -> (avance, caida)
        a=np.clip(d,0,r_*np.pi/2)/r_; r=np.maximum(d-r_*np.pi/2,0); return r_*np.sin(a),r_*(1-np.cos(a))+r
    dx=np.maximum(BX0+r_-S_,0)+np.maximum(S_-(BX1-r_),0); sg=np.where(S_<(BX0+BX1)/2,-1,1); dy=np.maximum(BY0+r_-T_,0); ax,cx=dob(dx); ay,cy=dob(dy); X=np.where(dx>0,np.where(sg<0,BX0+r_-ax,BX1-r_+ax),S_); Y=np.where(dy>0,BY0+r_-ay,T_); c=np.maximum(cx,cy)
    k=np.clip((c-.05)/.4,0,1); ond=.030*k*np.sin(np.where(cx>cy,T_,S_)*17+1.2*np.sin(np.where(cx>cy,T_,S_)*5)); X=X+np.where(cx>=cy,sg*(ond+.10*k*0+.09*k),0); Y=Y-np.where(cy>cx,ond+.05*k,0); Z=BZ-c+.007*np.sin(S_*9+T_*4)*(1-k)+.005*np.sin(S_*21-T_*13)*(1-k); Z=np.maximum(Z,.035+.02*np.sin(S_*13+T_*11)); esc_=np.clip((Y-.80)/.20,0,1); esc_=esc_*esc_*(3-2*esc_); lat=np.clip((BX0+.16-S_)/.10,0,1); X=X+esc_*lat*np.clip(.16+.10*k,0,.3); Z=Z-esc_*.020*np.clip((BX0+1.1-S_)/.3,0,1); V=np.stack([X,Y,Z],-1).reshape(-1,3); return V,rej(149,119),np.stack([(S_.ravel()-BX0)/2.9+.03,(T_.ravel())/2.9+.02],1)
V,F,uv=cama(); add('cama',V,F,uv,T('patch',lambda: patch(10,360,3)[::-1]),'MIRROR',sm=True); CAS.append((V,F)); caja('colchon',BX0+.42,BX1-.08,BY0+.12,BY1,.10,BZ-.05,CR,.1,ink=0)
caja('respaldo_b',BX0+.16,BX1+.03,2.215,2.27,.05,.62,VM,.08,ink=0)
# ---- mesas de noche
def mesa(x0,rep=1):
    x1=x0+.555; caja('m_tapa',x0,x1,1.845,2.27,.594,.621,VT,.05,desg=True); a,b=x0+.03,x1-.035; caja('m_cuerpo',a,b,1.872,2.26,.115,.594,VM,.05); 
    for z0,z1 in ((.375,.565),(.165,.355)) if rep else (): caja('m_caj',a+.045,b-.045,1.858,1.874,z0,z1,VM,.05,caras='xXyzZ',desg=True); caja('m_caj2',a+.07,b-.07,1.852,1.86,z0+.025,z1-.025,VT if rep else VM,.05,caras='xXyzZ',ink=.0016); rep and torno('m_pomo',[(0,-.034),(.013,-.032),(.018,-.022),(.012,-.008),(.007,0),(0,0)],((a+b)/2,1.852,(z0+z1)/2),RO,18,eje='y')
    for x in (a,b-.06): 
        for y in (1.872,2.20): caja('m_pata',x,x+.06,y,y+.06,0,.12,VM,.05)
    caja('m_faldon',a,b,1.866,1.88,.10,.15,VM,.05,desg=True)
mesa(-.527,0); mesa(2.115)
# libro apilado, florero y taza de la segunda mesa
def libro(x,y,z,w,d,h,c,rot,lomo=None): t=T('libro'+c,lambda: acua(c,260,260,abs(hash(c))%999,.07)); q=(rot,(x,y)); caja('lb',x-w/2,x+w/2,y-d/2,y+d/2,z,z+h,t,.06,.0016,rot=q); caja('lbp',x-w/2+.006,x+w/2-.004,y-d/2-.0005,y-d/2+.004,z+h*.14,z+h*.86,CR,.06,0,rot=q); caja('lbp',x+w/2-.004,x+w/2+.0006,y-d/2+.004,y+d/2-.004,z+h*.14,z+h*.86,CR,.06,0,rot=q)
def pila(x,y,z,cs,sem,w=.24,d=.17):
    r=np.random.RandomState(sem)
    for c in cs: h=r.uniform(.024,.042); libro(x+r.normal(0,.006),y+r.normal(0,.006),z,w*r.uniform(.86,1.05),d*r.uniform(.88,1.05),h,c,r.normal(0,.16)); z+=h
    return z
_FL=None
def flor_tex():
    """flores recortadas del cuadro de la foto"""
    q=[(868,42,34),(815,55,24),(880,118,33),(822,138,31),(905,145,30),(830,190,32)]; o=[]
    for x,y,r in q:
        r2=r+7; I=cv2.resize(foto[y-r2:y+r2,max(0,x-r2):min(W,x+r2)],(256,256),interpolation=cv2.INTER_CUBIC); lab=(I[...,2]>I[...,0]*1.7)&(I[...,2]>.55)|(np.hypot(*(np.mgrid[0:256,0:256]-128))<34); lab=nd.binary_opening(lab&(np.hypot(*(np.mgrid[0:256,0:256]-128))<124),iterations=3); l,n=nd.label(lab); s=nd.sum(lab,l,range(1,n+1)); lab=nd.binary_fill_holes(l==(1+np.argmax(s))); o.append(np.dstack([I,cv2.GaussianBlur(lab.astype(np.float32),(0,0),1.3)]))
    return o
FLT=[tex(f'flor{i}',a) for i,a in enumerate(flor_tex())]
def disco(n,c,r,t,nor,giro=0.,cop=.25,tipo='recorte'):
    a,b=np.meshgrid(np.linspace(-1,1,13),np.linspace(-1,1,13)); nor=np.array(nor,float); nor/=np.linalg.norm(nor); u=np.cross([0,0,1.],nor); u=u/np.linalg.norm(u) if np.linalg.norm(u)>1e-3 else np.array([1.,0,0]); v=np.cross(nor,u); ca,sa=math.cos(giro),math.sin(giro); u,v=u*ca+v*sa,v*ca-u*sa; V=np.array(c)+r*(a.reshape(-1,1)*u+b.reshape(-1,1)*v+cop*((a**2+b**2)/2).reshape(-1,1)*nor); add(n,V,rej(12,12),np.stack([(a.ravel()+1)/2,(b.ravel()+1)/2],1),t,'EXTEND',tipo)
def ramo(x,y,z,n,sem,alt=.26,hacia=(0,-1),esc=1.):
    r=np.random.RandomState(sem)
    for i in range(n):
        a=r.uniform(0,6.28); d=.03+.13*r.rand()**.7; p=np.array([x+d*np.cos(a),y+d*np.sin(a),z+alt*(.6+.55*r.rand())-d*.5]); q=np.linspace(0,1,9)[:,None]; P=np.array([x,y,z-.05])*(1-q)**2+2*q*(1-q)*np.array([x+.2*d*np.cos(a),y+.2*d*np.sin(a),z+alt*.55])+q*q*p; COL.append((P,.0035,'#2c5a3c')); nr=np.array([.7*np.cos(a)+hacia[0]*.9,.7*np.sin(a)+hacia[1]*.9,.45]); disco('flor',p,(.042+.022*r.rand())*esc,FLT[r.randint(len(FLT))],nr,r.rand()*6.28,-.35)
        if r.rand()<.8: m=P[5]; hoja_simple(m,np.array([np.cos(a+1.3),np.sin(a+1.3),.5]),.075*esc)
def hoja_simple(p,d,L,c='#2f7a4e',w=.36):
    d=np.array(d,float); d/=np.linalg.norm(d); s=np.cross(d,[0,0,1.]); s/=np.linalg.norm(s)+1e-6; u=np.linspace(0,1,9); an=w*L*np.sin(np.pi*u**.8)*.5; e=np.array([p+d*L*k+np.array([0,0,-.30*L*k*k]) for k in u]); V=np.concatenate([e+s*an[:,None],e,e-s*an[:,None]]); V[9:18]-=[0,0,.004]; F=[]; [F.extend([(i,i+1,i+10,i+9),(i+9,i+10,i+19,i+18)]) for i in range(8)]; add('hoja_s',V,F,np.stack([np.tile(u,3),np.repeat([0,.5,1],9)],1)*.3+rs.rand(2),T('hoja'+c,lambda: acua(c,300,300,64,.12)),'MIRROR'); trazo(e+[0,0,.002],.0012); trazo(V[:9],.0014); trazo(V[18:],.0014)
zt=pila(2.27,2.08,.621,['#2f57a6','#d9472b','#e6a83a','#3f8f8c'],3); torno('flor1',[(0,0),(.045,0),(.062,.05),(.066,.10),(.045,.16),(.028,.19),(.034,.215),(.028,.212),(0,.20)],(2.50,2.05,.621),T('jarro1',lambda: np.tile(cv2.resize(TEL['azulrayas'],(256,256)),(1,2,1))),40,(2,1)); ramo(2.50,2.05,.83,11,5,.24)
torno('reloj',[(0,-.035),(.055,-.035),(.062,-.028),(.062,.02),(.055,.028),(0,.028)],(2.26,2.05,zt+.064),RO,40,eje='y'); 
def esfera():
    I=acua('#f6ecd2',400,400,9,.03); c=200; [linea(I,(c+165*np.sin(a),c-165*np.cos(a)),(c+(135 if k%3 else 115)*np.sin(a),c-(135 if k%3 else 115)*np.cos(a)),g=5 if k%3==0 else 3) for k,a in enumerate(np.arange(12)*np.pi/6)]; linea(I,(c,c),(c-70,c-60),g=9); linea(I,(c,c),(c+20,c-130),g=6); cv2.circle(I,(c,c),11,(.1,.1,.6),-1,cv2.LINE_AA); a=np.hypot(*(np.mgrid[0:400,0:400]-200))<190; return np.dstack([I,cv2.GaussianBlur(a.astype(np.float32),(0,0),1)])
disco('esfera',(2.26,2.012,zt+.064),.055,tex('esfera',esfera()),(0,-1,0),0,0)
# ---- pared este: cuadros
def marco(n,pared,a,z,w,h,k,sem,m='#c0502f',pp='#f3ead6',e=.028):
    A=cuadro_art(k,int(700*w*.62),int(700*h*.62),sem); I=enmarca(A,m,pp,.055,.12); t=tex('marco_'+n,I)
    if pared=='e': p,u,sm=(XE-e,a+w/2,z-h/2),(0,-w,0),(XE-.004,a+w/2-.035,z-h/2-.045); caja('mk',XE-e,XE,a-w/2,a+w/2,z-h/2,z+h/2,T('mm'+m,lambda: acua(m,300,300,7,.1)),.1,.0024,caras='xyYzZ'); sombra(sm,(0,-w,0),(0,0,h)); plano('lam',(XE-e-.0012,a+w/2,z-h/2),(0,-w,0),(0,0,h),t,.05,uvs='uno',ext='EXTEND')
    if pared=='s': caja('mk',a-w/2,a+w/2,YS,YS+e,z-h/2,z+h/2,T('mm'+m,lambda: acua(m,300,300,7,.1)),.1,.0024,caras='xXYzZ'); sombra((a+w/2+.035,YS+.004,z-h/2-.045),(-w,0,0),(0,0,h)); plano('lam',(a+w/2,YS+e+.0012,z-h/2),(-w,0,0),(0,0,h),t,.05,uvs='uno',ext='EXTEND')
    if pared=='o': caja('mk',XW,XW+e,a-w/2,a+w/2,z-h/2,z+h/2,T('mm'+m,lambda: acua(m,300,300,7,.1)),.1,.0024,caras='XyYzZ'); sombra((XW+.004,a-w/2+.035,z-h/2-.045),(0,w,0),(0,0,h)); plano('lam',(XW+e+.0012,a-w/2,z-h/2),(0,w,0),(0,0,h),t,.05,uvs='uno',ext='EXTEND')
    if pared=='n': caja('mk',a-w/2,a+w/2,YN-e,YN,z-h/2,z+h/2,T('mm'+m,lambda: acua(m,300,300,7,.1)),.1,.0024,caras='xXyzZ'); sombra((a-w/2+.035,YN-.004,z-h/2-.045),(w,0,0),(0,0,h)); plano('lam',(a-w/2,YN-e-.0012,z-h/2),(w,0,0),(0,0,h),t,.05,uvs='uno',ext='EXTEND')
marco('e1','e',1.66,1.62,.54,.68,'sol',1); marco('e2','e',1.08,1.83,.40,.40,'arcos',2,'#2f6b52'); marco('e3','e',1.08,1.36,.40,.42,'fruta',3,'#d8932c'); marco('e4','e',.48,1.63,.56,.72,'jarron',4,'#3f5fae','#f0d9c4'); marco('e5','e',1.68,2.20,.44,.32,'espiga',6,'#d8932c'); marco('n1','n',2.40,1.62,.40,.50,'verde',7,'#c0502f'); marco('e6','e',.48,2.23,.40,.30,'escama',8,'#c0502f')
# ---- comoda mostaza con espejo
DY0,DY1,DX=-1.72,-.30,2.27; caja('com',DX,XE,DY0,DY1,.12,.84,MZ,.05); caja('com_t',DX-.03,XE,DY0-.03,DY1+.03,.84,.872,RO,.05)
for y in (DY0+.02,DY1-.08): [caja('com_p',x,x+.06,y,y+.06,0,.12,RO,.05) for x in (DX+.01,XE-.08)]
for i in range(3):
    for j in range(2):
        z0=.15+i*.228; y0=DY0+.035+j*.70; caja('cj',DX-.014,DX,y0,y0+.65,z0,z0+.205,MZ,.05,caras='xyYzZ'); caja('cj2',DX-.020,DX-.014,y0+.03,y0+.62,z0+.028,z0+.177,T('mz2',lambda: acua('#ecb04a',600,600,66,.06)),.05,.0015,caras='xyYzZ')
        [torno('tir',[(0,-.03),(.013,-.028),(.018,-.018),(.012,-.006),(.008,0),(0,0)],(DX-.020,y0+q,z0+.10),TU,18,eje='x') for q in (.16,.49)]
EY,EZ,ER=-1.02,1.50,.40
torno('esp_marco',[(ER-.01,0),(ER,-.028),(ER+.045,-.036),(ER+.082,-.020),(ER+.085,0)],(XE-.004,EY,EZ),RO,72,(6,1),eje='x')
for a in np.arange(18)*2*np.pi/18: torno('esp_b',[(0,-.052),(.02,-.05),(.032,-.036),(.032,-.02)],(XE-.004,EY+(ER+.045)*np.cos(a),EZ+(ER+.045)*np.sin(a)),MZ,16,eje='x')
def espejo_tex():
    I=acua('#a9c4dc',700,700,71,.06,.01,.06); y,x=np.mgrid[0:700,0:700].astype(np.float32); d=(x+y)/2
    for c,w in ((210,46),(290,14),(470,70)): I=I+(.17*np.exp(-(np.maximum(np.abs(d-c)-w/2,0)/3)**2))[...,None]
    I[430:]=I[430:]*.62+.38*acua('#3a5cb0',270,700,72); a=np.hypot(x-350,y-350)<346; return np.dstack([np.clip(I,0,1),cv2.GaussianBlur(a.astype(np.float32),(0,0),1)])
disco('espejo',(XE-.02,EY,EZ),ER+.004,tex('espejo',espejo_tex()),(-1,0,0),0,0)
torno('fl2',[(0,0),(.07,0),(.10,.06),(.105,.13),(.07,.22),(.045,.27),(.058,.30),(.05,.295),(0,.28)],(2.50,-.52,.872),T('jarro2',lambda: np.tile(cv2.resize(TEL['cuadros'],(256,256)),(1,2,1))),44,(2,1)); ramo(2.50,-.52,1.16,17,8,.36,(-1,0),1.35)
for y,h,c in ((-1.42,.20,'#d9472b'),(-1.54,.13,'#2f6b52')): torno('cand',[(0,0),(.045,0),(.05,.012),(.02,.025),(.014,.05),(.02,.07),(.014,.09),(.024,h),(0,h)],(2.47,y,.872),NG,28); torno('vela',[(0,0),(.0125,0),(.0115,.17),(0,.172)],(2.47,y,.872+h),T('vela'+c,lambda: acua(c,200,200,9,.05)),18)
pila(2.50,-1.20,.872,['#8b3a62','#e6a83a','#2f57a6'],9,.17,.24)
torno('cuenco',[(0,0),(.05,0),(.055,.01),(.10,.05),(.12,.075),(.112,.073),(.05,.022),(0,.02)],(2.42,-.86,.872),TU,40); [torno('fr',[(0,-.036),(.022,-.03),(.036,0),(.024,.03),(.006,.034),(0,.03)],(2.42+dx,-.86+dy,.948+dz),T('fr'+c,lambda: acua(c,200,200,5,.07)),20) for dx,dy,dz,c in ((-.035,.02,0,'#e8622c'),(.04,.03,0,'#f0b03c'),(0,-.045,0,'#d9472b'),(.005,.005,.045,'#e8622c'))]
# ---- pared sur: librero
LX0,LX1,LD=-.36,1.22,.30; LZ=2.16; caja('lib_i',LX0,LX0+.035,YS,YS+LD,0,LZ,TU,.05); caja('lib_d',LX1-.035,LX1,YS,YS+LD,0,LZ,TU,.05); caja('lib_t',LX0-.03,LX1+.03,YS,YS+LD+.03,LZ,LZ+.045,TU,.05); plano('lib_f',(LX1,YS+.012,0),(LX0-LX1,0,0),(0,0,LZ),T('lib_f',lambda: acua('#235f60',800,800,81,.09)),.05)
zs=[.10,.50,.90,1.30,1.71]; 
for z in zs: caja('balda',LX0+.035,LX1-.035,YS,YS+LD-.005,z-.028,z,TU,.05)
caja('lib_z',LX0+.035,LX1-.035,YS+LD-.02,YS+LD-.01,0,.072,TU,.05)
PAL=['#c2432f','#2f57a6','#e6a83a','#2f6b52','#8b3a62','#f0e0bc','#ea8f8a','#3f8f8c','#7a4a86','#d9772b','#1f3a70','#a3b04a','#e9c46a','#5a2f3f']
def lomo(c,sem):
    r=np.random.RandomState(sem); I=acua(c,360,72,sem,.06); q=hx(['#f4e7cf','#f0b03c','#1f2a4a','#d9472b'][r.randint(4)]); k=r.randint(4)
    if k==0: [cv2.rectangle(I,(0,y),(72,y+7),[float(v) for v in q],-1) for y in (34,50,300,316)]
    elif k==1: cv2.rectangle(I,(12,70),(60,170),[float(v) for v in q],-1); caja2(I,12,70,60,170,2); [linea(I,(20,y),(52,y),g=2) for y in (95,115,135)]
    elif k==2: [linea(I,(36+d,60),(36+d,290),q,3) for d in (-9,0,9)]
    else: [cv2.circle(I,(36,y),11,[float(v) for v in q],-1,cv2.LINE_AA) for y in (70,110,290)]
    return I
LOM=[tex(f'lomo{i}',lomo(PAL[i%14],100+i)) for i in range(34)]
def libros(x0,x1,z,hm,sem):
    r=np.random.RandomState(sem); x=x0; tum=False
    while x<x1-.018:
        w=r.uniform(.020,.046); h=hm*r.uniform(.70,.96); d=r.uniform(.17,.235); 
        if x+w>x1: break
        a=0. if r.rand()>.07 else r.uniform(.10,.2); i=r.randint(34); y1=YS+.27-r.uniform(0,.035); k0=len(OBJ); q=np.array([(x,y1-d,z),(x+w,y1-d,z),(x+w,y1,z),(x,y1,z),(x,y1-d,z+h),(x+w,y1-d,z+h),(x+w,y1,z+h),(x,y1,z+h)]); 
        c_=T('libro'+PAL[i%14],lambda: acua(PAL[i%14],260,260,i,.07)); caja('lbv',x,x+w,y1-d,y1,z,z+h,c_,.09,.0015,caras='xXZ'); plano('lomo',(x+w,y1,z),(-w,0,0),(0,0,h),LOM[i],.09,uvs='uno',ext='EXTEND'); x+=w+r.uniform(0,.003)
        if r.rand()<.06: x+=.03
L0,L1=LX0+.045,LX1-.045
libros(L0,L0+.90,zs[4],.36,1); libros(L1-.42,L1,zs[4],.36,2); libros(L0+.42,L1,zs[3],.35,3); libros(L0,L0+.62,zs[2],.34,4); libros(L1-.50,L1,zs[2],.34,5); libros(L0+.30,L1-.32,zs[1],.35,6); libros(L0,L0+.98,zs[0],.35,7)
torno('lj1',[(0,0),(.055,0),(.085,.05),(.09,.11),(.05,.18),(.035,.22),(.05,.25),(.042,.246),(0,.23)],(L0+.20,YS+.16,zs[3]),T('jarro3',lambda: np.tile(cv2.resize(TEL['palitos'],(256,256)),(1,2,1))),36,(2,1)); torno('lj2',[(0,0),(.05,0),(.075,.03),(.095,.10),(.08,.17),(.05,.20),(.055,.215),(.045,.21),(0,.20)],(L0+.79,YS+.16,zs[2]),RO,36); pila(L1-.16,YS+.15,zs[1],['#e6a83a','#2f6b52','#c2432f','#2f57a6','#f0e0bc'],14,.23,.18); torno('lj3',[(0,0),(.06,0),(.06,.012),(.015,.02),(.012,.06),(.02,.07)],(L0+.14,YS+.16,zs[1]),NG,28); torno('globo',[(.0001,-.10),(.05,-.0866),(.0866,-.05),(.10,0),(.0866,.05),(.05,.0866),(.0001,.10)],(L0+.14,YS+.16,zs[1]+.17),T('globo',lambda: np.clip(np.where((ru(300,600,5,91,4)>.25)[...,None],acua('#7fa03c',300,600,92),acua('#3f7fb8',300,600,93)),0,1)),36); torno('mac',[(0,0),(.055,0),(.075,.11),(.08,.115),(.07,.115),(0,.10)],(L1-.13,YS+.16,zs[0]),TE,32); [hoja_simple(np.array([L1-.13,YS+.17,zs[0]+.10]),(np.cos(a),abs(np.sin(a))*.8,1.1),.17,'#4c8f4a') for a in np.linspace(0,6,11)]
torno('mac2',[(0,0),(.07,0),(.095,.13),(.10,.135),(.09,.135),(0,.12)],(L0+.18,YS+.17,LZ+.045),TE,32); [hoja_simple(np.array([L0+.18,YS+.18,LZ+.17]),(1.1*np.cos(a),abs(np.sin(a)),.75-.5*(k%3)),.26,'#3b7a44',.42) for k,a in enumerate(np.linspace(0,6.2,16))]; pila(L1-.25,YS+.15,LZ+.045,['#2f57a6','#ea8f8a','#e6a83a'],15,.28,.20)
# ---- puerta rosada
PX0,PX1=-1.40,-.62; caja('pt1',PX0-.10,PX0,YS,YS+.045,0,2.13,VE,.04); caja('pt2',PX1,PX1+.10,YS,YS+.045,0,2.13,VE,.04); caja('pt3',PX0-.10,PX1+.10,YS,YS+.05,2.13,2.25,VE,.04); caja('pta',PX0,PX1,YS,YS+.022,.01,2.13,RS,.05,caras='xXYZ')
for x0 in (PX0+.08,PX0+.42):
    for z0,z1 in ((.14,.72),(.84,1.34),(1.46,2.0)): caja('pp',x0,x0+.28,YS+.022,YS+.031,z0,z1,RS,.05,caras='xXYzZ'); caja('pp2',x0+.035,x0+.245,YS+.031,YS+.036,z0+.035,z1-.035,T('rs2',lambda: acua('#f4aaa2',600,600,95,.05)),.05,.0014,caras='xXYzZ')
torno('manija',[(0,0),(.032,0),(.030,.01),(.012,.018),(.012,.045),(.030,.055),(.036,.075),(.024,.092),(0,.095)],(PX0+.055,YS+.022,1.02),MZ,28,eje='y')
marco('s1','s',1.62,1.80,.42,.54,'vino',11,'#d8932c'); marco('s2','s',2.28,2.02,.62,.44,'sol',2,'#2f6b52','#f0d9c4')
# banderines
r=np.random.RandomState(3); a=np.array([LX1+.10,YS+.05,2.50]); b=np.array([XE-.05,YS+.55,2.46]); q=np.linspace(0,1,40); C=a+(b-a)*q[:,None]; C[:,2]-=.16*4*q*(1-q); trazo(C,.003)
for i in range(9):
    s=(i+.2)/9.2; e=s+.085; p1,p2=[np.array([np.interp(v,q,C[:,k]) for k in range(3)]) for v in (s,e)]; m=(p1+p2)/2-[0,0,.17]; k=list(TEL)[(i*5+2)%len(TEL)]; V=np.array([p1,p2,m,(p1+m)/2]); add('band',np.array([p1,p2,m,m]),[[0,1,2,3]],[(0,1),(1,1),(.5,0),(.5,0)],tela(k),'MIRROR'); trazo([p1,m,p2],.0018)
# ---- sillon floreado en la esquina
SC=(2.02,-1.52); SR=math.radians(-128+90); fl=tela('flores'); rt=(SR+math.pi/2*0,SC)
def bl(n,x0,x1,y0,y1,z0,z1,t,rd=.05,uvk=1.05):
    """bloque blando: superelipsoide achatado"""
    a,b=np.meshgrid(np.linspace(-np.pi,np.pi,57),np.linspace(-np.pi/2,np.pi/2,29)); pw=lambda v,e: np.sign(v)*np.abs(v)**e; e1,e2=.28,.28; X=pw(np.cos(b),e1)*pw(np.cos(a),e2); Y=pw(np.cos(b),e1)*pw(np.sin(a),e2); Z=pw(np.sin(b),e1); V=np.stack([(x0+x1)/2+X*(x1-x0)/2,(y0+y1)/2+Y*(y1-y0)/2,(z0+z1)/2+Z*(z1-z0)/2],-1).reshape(-1,3); n_=np.abs(np.stack([np.abs(X)**6,np.abs(Y)**6,np.abs(Z)**6],-1)).reshape(-1,3); k=n_.argmax(1); uv=np.where((k==0)[:,None],V[:,[1,2]],np.where((k==1)[:,None],V[:,[0,2]],V[:,[0,1]]))*uvk; F=rej(56,28); V=giraz(V+[SC[0],SC[1],0],*rt); add(n,V,F,uv,t,'MIRROR',sm=True); CAS.append((V,F))
bl('s_base',-.38,.38,-.36,.36,.14,.36,fl); bl('s_resp',-.38,.38,.20,.42,.20,.98,fl); bl('s_b1',-.47,-.29,-.38,.34,.14,.62,fl); bl('s_b2',.29,.47,-.38,.34,.14,.62,fl); bl('s_as',-.285,.285,-.40,.24,.33,.47,tela('lunar'),uvk=2.4)
for x in (-.36,.30):
    for y in (-.32,.28): p=giraz(np.array([[SC[0]+x+.03,SC[1]+y+.03,0]]),*rt)[0]; torno('s_p',[(0,0),(.018,0),(.030,.15),(0,.15)],p,MD,16)
p=giraz(np.array([[SC[0]+.02,SC[1]+.13,.66]]),*rt)[0]; cojin('s_c',p,.40,.36,.15,tela('cuadros'),SR,-.20,(1.2,1.1),'#d9472b')
# mesita redonda y lampara de pie apagada
torno('mt',[(0,.52),(.20,.52),(.205,.535),(.20,.55),(0,.55)],(1.40,-1.72,0),RO,48); torno('mp',[(0,0),(.13,0),(.135,.02),(.04,.05),(.022,.12),(.03,.26),(.02,.40),(.05,.52),(0,.52)],(1.40,-1.72,0),RO,32); pila(1.38,-1.74,.55,['#3f8f8c','#f0e0bc'],21,.20,.15); torno('tz',[(0,0),(.034,0),(.038,.01),(.040,.075),(.035,.075),(.033,.015),(0,.012)],(1.50,-1.66,.55),MZ,28)
torno('lpp',[(0,0),(.14,0),(.145,.02),(.03,.04),(.013,.06),(.013,1.36),(0,1.36)],(2.52,-1.98,0),NG,24); torno('lps',[(.215,1.28),(.13,1.58)],(2.52,-1.98,0),T('pant2',lambda: np.tile(cv2.resize(TEL['escama'],(256,256)),(1,3,1))),48,(3,1))
# ---- planta de espada en la esquina suroeste, y monstera
torno('pt',[(0,0),(.13,0),(.17,.24),(.18,.27),(.165,.27),(.155,.25),(0,.24)],(-1.33,-1.62,0),T('jarro4',lambda: np.tile(cv2.resize(TEL['azulrayas'],(256,256)),(1,3,1))),40,(3,1))
for i in range(13):
    a=rs.rand()*6.28; d=.02+.09*rs.rand(); L=rs.uniform(.45,.85); u=np.linspace(0,1,14); lean=np.array([np.cos(a),np.sin(a),0])*rs.uniform(.03,.20); tw=rs.rand()*3; c=np.array([-1.33+d*np.cos(a),-1.62+d*np.sin(a),.22]); e=c+u[:,None]*np.array([0,0,L])+(u**2)[:,None]*lean; wd=.034*(1-u**3)*(.6+.4*np.minimum(u*5,1))+.001; s=np.stack([np.cos(tw+u*.8),np.sin(tw+u*.8),0*u],1); V=np.concatenate([e-s*wd[:,None],e+[0,0,0],e+s*wd[:,None]]); F=[]; [F.extend([(k,k+14,k+15,k+1),(k+14,k+28,k+29,k+15)]) for k in range(13)]; add('espada',V,F,np.stack([np.repeat([0,.5,1],14)*.2,np.tile(u*L,3)*1.2],1)+[i*.21,0],T('espada',lambda: np.clip(acua('#4f8a52',500,500,97,.08)*(1-.30*(np.sin(np.arange(500)/7.+2*np.sin(np.arange(500)/31.))>.55)[:,None,None])+0,0,1).astype(np.float32)),'MIRROR'); trazo(V[:14],.0017); trazo(V[28:],.0017)
torno('pm',[(0,0),(.13,0),(.165,.25),(.18,.29),(.165,.29),(.15,.26),(0,.25)],(-.98,1.78,0),TE,44)
hC=np.concatenate([Ck('hoja1')[:,:80][:,::-1],Ck('hoja1')[:,:80]],1)[612:724]; hA=np.concatenate([Mk('hoja1')[:,:80][:,::-1],Mk('hoja1')[:,:80]],1)[612:724]; ht=tex('hojam',np.dstack([cv2.resize(hC,(480,336),interpolation=cv2.INTER_CUBIC),cv2.resize(hA,(480,336),interpolation=cv2.INTER_CUBIC)]))
h2C=np.concatenate([Ck('hoja2')[:,:80][:,::-1],Ck('hoja2')[:,:80]],1)[704:816]; h2A=np.concatenate([Mk('hoja2')[:,:80][:,::-1],Mk('hoja2')[:,:80]],1)[704:816]; h2A=h2A*np.where((np.mgrid[704:816,-80:80][0]>786)&(np.abs(np.mgrid[704:816,-80:80][1])<36),0,1); h2A=np.where((np.mgrid[704:816,-80:80][0]>808)|nd.binary_dilation((h2C[...,1]>.50)&(h2C[...,0]<.42),iterations=1),0,h2A).astype(np.float32); h2A=nd.minimum_filter(h2A,3); ht2=tex('hojam2',np.dstack([np.clip(cv2.resize(h2C,(480,336),interpolation=cv2.INTER_CUBIC)*1.35,0,1),cv2.resize(h2A,(480,336),interpolation=cv2.INTER_CUBIC)])); HJ=[0]
def hojam(c,s,nor,g):
    HJ[0]+=1
    a,b=np.meshgrid(np.linspace(-1,1,13),np.linspace(-1,1,11)); nor=np.array(nor,float); nor/=np.linalg.norm(nor); u=np.cross([0,0,1.],nor); u/=np.linalg.norm(u); v=np.cross(nor,u); ca,sa=math.cos(g),math.sin(g); u,v=u*ca+v*sa,v*ca-u*sa; V=np.array(c)+s*(a.reshape(-1,1)*u+.70*b.reshape(-1,1)*v-(.22*np.abs(a)+.16*b**2).reshape(-1,1)*nor); add('hojam',V,rej(12,10),np.stack([(a.ravel()+1)/2,(b.ravel()+1)/2],1),ht if HJ[0]%3 else ht2,'EXTEND','recorte')
for (x,y,z,s,g) in ((-.80,1.80,.86,.15,.2),(-1.02,1.62,1.02,.17,-.3),(-1.24,1.74,.90,.16,.5),(-1.10,1.92,1.20,.18,.1),(-.86,1.92,1.12,.15,-.4),(-1.32,1.60,.66,.14,.8),(-.98,1.50,.72,.15,-.2),(-1.20,1.98,.66,.14,.3),(-.96,1.86,1.38,.14,-.1),(-.76,1.66,.60,.13,-.6)):
    hojam((x,y,z),s*rs.uniform(.85,1.2),(.25+(x+.98)*2.2+rs.normal(0,.35),-1.0,.45+rs.normal(0,.25)),g*1.9+rs.normal(0,.25)); q=np.linspace(0,1,10)[:,None]; COL.append((np.array([-.98,1.78,.26])*(1-q)**2+2*q*(1-q)*np.array([-.98+(x+.98)*.25,1.78+(y-1.78)*.25,z*.75])+q*q*np.array([x,y+.012,z-.04*s/.15]),.0062,'#9a8a3a'))
for px,py,Y in ((0,700,1.75),(6,800,1.80)): q=np.linspace(0,1,10)[:,None]; e=np.array([(px-VX)/f_*Y,Y+.02,ZC-(py-VY)/f_*Y]); COL.append((np.array([-.98,1.78,.26])*(1-q)**2+2*q*(1-q)*np.array([-.70,1.80,.40])+q*q*e,.006,'#9a8a3a'))
# ventilador y cesta: bases
torno('vb',[(0,0),(.10,0),(.105,.018),(.03,.035),(.014,.05),(.014,.27),(0,.27)],(-.535,1.70,0),NG,28); torno('cb',[(0,0),(.09,0),(.125,.07),(.13,.14),(.12,.14),(0,.10)],(-.57,1.665,0),T('mimbre',lambda: cv2.resize(Ck('cesta')[1152:1226,0:44],(300,300),interpolation=cv2.INTER_CUBIC)),32,(3,1),ext='MIRROR')
# ---- alfombra redonda
def alfombra():
    n=2200; y,x=np.mgrid[0:n,0:n].astype(np.float32); d=np.hypot(x-n/2,y-n/2)/(n/2); a=np.arctan2(y-n/2,x-n/2); d=d+.004*ru(n,n,30,5,2); I=np.zeros((n,n,3),np.float32); an=[(0,.20,'flores'),(.20,.25,'#e6a83a'),(.25,.47,'lunar'),(.47,.52,'#d9472b'),(.52,.74,'palitos'),(.74,.80,'#2f6b52'),(.80,.965,'espiga'),(.965,1.1,'#d9472b')]
    for r0,r1,k in an:
        m=(d>=r0)&(d<r1); 
        if k[0]=='#': t=acua(k,n,n,int(r0*100),.05)
        else: t=NIT[k]; t=np.vstack([np.hstack([t,t[:,::-1]]),np.hstack([t[::-1],t[::-1,::-1]])]); g=np.floor((a+np.pi)/(2*np.pi)*max(6,int(26*(r0+r1)/2))); kk=max(1,round(np.pi*(r0+r1)*n/2*.62/1536)); u=((a+np.pi)/(2*np.pi)*kk*1536)%1536; v=((d-r0)*n/2*2.1)%1536; (u,v)=((x-n/2)*2.2%1536,(y-n/2)*2.2%1536) if r0==0 else (u,v); t=cv2.remap(t,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        I[m]=t[m]
        for q in (r0,): I*=(1-.8*np.exp(-((d-q)*n/2/3.)**2))[...,None] if q>0 else 1
    al=np.clip((1-.004-d)*n/2/2,0,1); return np.dstack([I,al])
ALC=(.30,-.92); a,b=np.meshgrid(np.linspace(-1,1,41),np.linspace(-1,1,41)); V=np.stack([ALC[0]+a.ravel()*1.05,ALC[1]+b.ravel()*1.05,np.full(a.size,.012)],1); add('alfombra',V,rej(40,40),np.stack([(a.ravel()+1)/2,(b.ravel()+1)/2],1),tex('alfombra',alfombra()),'EXTEND','recorte'); q=np.linspace(0,2*np.pi,130); trazo(np.stack([ALC[0]+1.047*np.cos(q),ALC[1]+1.047*np.sin(q),0*q+.014],1),.003)
for k in np.linspace(0,2*np.pi,150,endpoint=False): c,s=math.cos(k),math.sin(k); COL.append((np.array([[ALC[0]+1.045*c,ALC[1]+1.045*s,.012],[ALC[0]+1.095*c,ALC[1]+1.095*s,.005]]),.0045,'#f0e0bc'))
# banco al pie de la cama con libros abiertos y puf
torno('puf',[(0,.02),(.20,.02),(.26,.08),(.275,.19),(.25,.30),(.17,.345),(0,.35)],(1.28,-.72,0),tela('cuadros'),56,(3,.8),ext='MIRROR'); [trazo(np.array([[1.28+r_*np.cos(a),-.72+r_*np.sin(a),z] for r_,z in ((.20,.02),(.262,.08),(.278,.19),(.253,.30),(.172,.347),(.02,.353))]),.0018) for a in np.arange(10)*2*np.pi/10]; torno('puf_b',[(0,-.004),(.022,0),(.022,.010),(0,.014)],(1.28,-.72,.352),MZ,18)
pila(-1.14,-.95,.0,['#2f57a6','#c2432f','#e6a83a','#2f6b52','#ea8f8a','#7a4a86'],31,.27,.20); pila(1.42,-1.18,0,['#e6a83a','#1f3a70','#c2432f'],33,.26,.19)
if __name__=='__main__': print(len(OBJ),'mallas',sum(len(o['V']) for o in OBJ),'vertices',len(TIN),'trazos',len(CAS),'cascaras',len(COL),'color')
