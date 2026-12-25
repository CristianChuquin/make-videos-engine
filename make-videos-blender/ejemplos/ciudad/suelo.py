"""2. reconstruye el piso mojado: luz suave de la imagen + juntas, grano y lineas nuevos en metros reales; la imagen manda donde se ve limpia -> t_piso.png"""
from mascaras import *
S=2.5; W2,H2=int(W*S),int(H*S); f25=cv2.imread('foto25.png').astype(np.float32)
RP,Y0R,Y1R,SH=.0657,84.,185.,-.041
def mundo(x,y):
    "pixel de la foto -> (carril U, profundidad Y) sobre el puente"
    v=(y-VY)/F; Yf=np.where(v>1e-4,HC/np.maximum(v,1e-4),1e5); Yr=(HC+RP*Y0R)/np.maximum(v+RP,1e-3); Y=np.where(Yf<Y0R,Yf,np.minimum(Yr,400)); X=(x-VX)*Y/F; return X-SH*np.maximum(0,Y-Y0R),Y
def ruido(n,oct,seed,ax=1,ay=1,p=.55):
    r=np.random.RandomState(seed); o=np.zeros((n,n),np.float32); s=1.
    for k in oct:
        g=r.normal(size=(max(2,n//(k*ay)),max(2,n//(k*ax)))).astype(np.float32); g=np.pad(g,2,mode='wrap'); g=cv2.resize(g,(int(g.shape[1]*n/(g.shape[1]-4)),int(g.shape[0]*n/(g.shape[0]-4))),interpolation=cv2.INTER_CUBIC); q=int(2*n/(max(2,n//(k*ax)))); q2=int(2*n/(max(2,n//(k*ay)))); o+=s*g[q2:q2+n,q:q+n]; s*=p**-1 if False else 1.
    return (o-o.mean())/o.std()
def niveles(t,K=7):
    L=[]
    for k in range(K):
        b=cv2.GaussianBlur(np.tile(t,(2,2)) if k<4 else np.tile(t,(2,2)),(0,0),sigmaX=max(.3,2**(k-2.2)),sigmaY=2.**k*.7)[t.shape[0]//2:t.shape[0]//2+t.shape[0],t.shape[1]//2:t.shape[1]//2+t.shape[1]]; b=np.roll(b,(t.shape[0]//2,t.shape[1]//2),(0,1)); L.append(((b-b.mean())/b.std()).astype(np.float32))
    return L
def muestra(L,U,Y,cm=1.):
    "textura de cm por pixel, nivel segun la huella en profundidad"
    foot=Y*Y/(F*S*HC)*100/cm; lv=np.clip(np.log2(np.maximum(foot,1)),0,len(L)-1.001); n=L[0].shape[0]; mx=np.mod(U*100/cm,n).astype(np.float32); my=np.mod(-Y*100/cm,n).astype(np.float32); o=np.zeros_like(mx)
    for k in range(len(L)): w=np.clip(1-np.abs(lv-k),0,1); 
    o=sum(np.clip(1-np.abs(lv-k),0,1)*cv2.remap(L[k],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP) for k in range(len(L))); return o.astype(np.float32)
def suelo():
    y1=int(890*S); ys,xs=np.mgrid[y1:H2,0:W2].astype(np.float32); x=(xs+.5)/S-.5; y=(ys+.5)/S-.5; U,Y=mundo(x,y); U=U.astype(np.float32);Y=Y.astype(np.float32); pie=Y*Y/(F*S*HC); pix=Y/(F*S)
    # luz de baja frecuencia tomada de la foto
    hole=((mg|ma|cerca|izq)>30)|(piso==0); hole=cv2.dilate(hole.astype(np.uint8),np.ones((3,3)))>0
    gy,gx=np.mgrid[0:H,0:W].astype(np.float32); u1,Y1=mundo(gx,np.maximum(gy,890)); val=(~hole)&(gy>=893); la=np.log(a.astype(np.float32)+3); mod=np.zeros_like(la); res=np.zeros_like(la)
    zonas=[(u1>-9.6)&(Y1<Y0R+6),(u1<=-9.6)&(u1>-18.9)&(Y1<Y0R+6),(u1<=-18.9)&(Y1<Y0R+6),(Y1>=Y0R+6)]
    for i,zn in enumerate(zonas):
        l=np.clip(np.log(Y1)-3.3,-1.,1.3); u=np.clip((u1+(6.6 if i==0 else 14 if i in (1,3) else 20.4))/4,-1.3,1.3); o1=np.ones_like(u); m=val&zn
        def ajusta(y_,Fe,lam):
            Fe=np.stack(Fe,-1); A_=Fe[m][::3]; yy_=y_[m][::3]; w=np.ones(len(yy_)); L_=np.diag([0]+[lam*len(yy_)]*(A_.shape[1]-1))
            for _ in range(8): B=A_*w[:,None]; co=np.linalg.solve(B.T@A_+L_,B.T@yy_); r=yy_-A_@co; w=1/(1+(r/.2)**2)
            return (Fe@co)[zn]
        lum=la.mean(2); ml=ajusta(lum,[o1,u,l,l*l] if i!=2 else [o1,l],.02 if i==0 else .003); ml=np.minimum(ml,np.log(56. if i==2 else 74. if i in (1,3) else 95.))
        for c in range(3): mod[...,c][zn]=ml+ajusta(la[...,c]-lum,[o1,l],.01)
    mod=np.clip(mod,np.log(8),np.log(150)); res=la-mod; res[hole|(gy<893)]=0; w=(val).astype(np.float32); num=0;den=1e-3
    for sg,k in ((3,1.),(9,.3),(26,.06)): num=num+k*cv2.GaussianBlur(res*w[...,None],(0,0),sg); den=den+k*cv2.GaussianBlur(w,(0,0),sg)[...,None]
    falta=cv2.GaussianBlur(w,(0,0),22)[...,None]; lo=np.exp(mod+num/den*np.clip(falta*2.2,0,1))-3; lo=np.clip(lo,2,200); lo=cv2.GaussianBlur(lo,(0,0),1.5); hf=(a/np.maximum(cv2.GaussianBlur(a,(0,0),4),4))[1230:1330,130:290].std(); print('contraste foto',hf)
    LO=cv2.resize(lo,(W2,H2),interpolation=cv2.INTER_CUBIC)[y1:]
    g=ruido(1024,(2,3,5,9),1); g=np.sign(g)*np.abs(g)**1.25; G=niveles(g); m=ruido(2048,(24,48,90,160),2); M=niveles(m,6); st=ruido(2048,(5,9,16),3,ax=1,ay=22); ST=niveles(st,7)
    gr=muestra(G,U,Y,1.); me=muestra(M,U,Y,1.); es=muestra(ST,U,Y,1.); me2=muestra(M,U*.33+3,Y*.33,1.)
    linea_=lambda d,w,f: np.clip((w/2+f/2-np.abs(d))/np.maximum(f,1e-3)+0,0,1)*np.minimum(1,w/np.maximum(f,1e-3)*1.3+.0)
    acera=np.clip((U+9.55)/.05,0,1); izqa=np.clip((-18.9-U)/.05,0,1); calz=(1-acera)*(1-izqa)
    # juntas de la acera
    j=np.zeros_like(U); tj=1.483; q=(Y-18.4+.06*(U+7))/tj; dq=(q-np.round(q))*tj; j=np.maximum(j,linea_(dq,.036,pie*1.0)*(q-np.round(q)<9)); p=(U+8.75)/1.045; dp=(p-np.round(p))*1.045; j=np.maximum(j,linea_(dp,.024,pix*1.5)*.9)
    rr=np.random.RandomState(4); lut=rr.normal(0,1,(97,31)).astype(np.float32); iq=np.floor(q+.5).astype(int)%97; ip=np.floor(p+.5).astype(int)%31; tile=lut[iq,ip]*np.clip(1.6-pie/.5,0,1)
    det=1+gr*.085+me*.06+me2*.07+tile*.05
    A=det*(1-j*np.clip(.36+.12*me,.1,.6)*np.clip(1.25-pie/1.2,0,1))
    C=(1+gr*.06+es*.10+me*.05+me2*.07); I=1+gr*.07+me*.07
    k=np.clip((np.abs(U+18.8)<.13)*1.,0,1); 
    D=A*acera+C*calz+I*izqa; D*=1-.45*cv2.GaussianBlur(k.astype(np.float32),(0,0),1.)
    P=LO*np.clip(D,.25,2.4)[...,None]; P=P*(1+(acera*np.clip((60-Y)/30,0,1))[...,None]*(np.array([.96,.93,.84],np.float32)-1))
    nar=acera*np.clip((lut[(iq*7)%97,(ip*5)%31]-.55)*2.,0,1)*np.exp(-((U+6.5)/1.5)**2)*np.clip((Y-13)/6,0,1)*np.clip((52-Y)/14,0,1)*np.clip(.55+.4*me+.2*me2,0,1); P=P*(1+nar[...,None]*np.array([-.35,.05,.85],np.float32))
    # lineas amarillas pintadas, gastadas
    gast=np.clip(.75+.35*me+.2*gr,0.05,1); am=np.array([48,150,196],np.float32); lum=np.clip(LO.mean(2)/60,.35,1.6)[...,None]
    d1=linea_(U+9.85,.13,pix*1.4)*gast; dash=(np.mod(Y+1.3,6.2)<2.1); d2=linea_(U+14.25,.14,pix*1.4)*gast*np.where(Y<76,dash,1.); d3=linea_(U+14.6,.12,pix*1.4)*gast*np.where(Y<76,0,1.)*.9
    for d,q0 in ((d1,.62),(d2,.72),(d3,.6)): dd=(np.clip(d,0,1)*q0)[...,None]; P=P*(1-dd)+am*lum*dd
    # la foto manda donde es valida
    ok=1-cv2.GaussianBlur(cv2.dilate(hole.astype(np.uint8)*255,np.ones((5,5))).astype(np.float32)/255,(0,0),2.2); ok=np.clip(ok*1.3-.3,0,1); OK=cv2.resize(ok,(W2,H2))[y1:]
    OK*=np.where(acera>.5,np.clip((40-Y)/8,0,1),np.where(Y<Y0R,.55,.8)); OK=cv2.GaussianBlur(OK.astype(np.float32),(0,0),3)*0+OK
    R=P*(1-OK[...,None])+f25[y1:]*OK[...,None]; full=f25.copy(); full[y1:]=np.clip(R,0,255); return full,y1,U,Y,OK
if __name__=='__main__': full=suelo()[0]; cv2.imwrite('t_piso.png',full.astype(np.uint8))
