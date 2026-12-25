"""versiones con la lampara apagada: quita los charcos de luz y pone la luna que entra por la ventana del oeste"""
from resto import *
def luna(X,Y,Z,pared=False):
    d=np.array([1.,.72,-.15]); s=(X-XW)/d[0]; y=Y-d[1]*s; z=Z-d[2]*s; h,w=X.shape; j1,j2=ru(h,w,46,5,2)*.0036,ru(h,w,46,6,2)*.0036; y=y+j1; z=z+j2; e=.010
    def b(v,a,c): return np.clip((v-a)/e+.5,0,1)*np.clip((c-v)/e+.5,0,1)
    cy=[(WY0+k*(WY1-WY0)/3+.024,WY0+(k+1)*(WY1-WY0)/3-.024) for k in range(3)]; cz=[(WZ0+.01,WZ0+.50),(WZ0+.54,WZ0+1.03),(WZ0+1.07,WZ1-.01)]; m=sum(b(y,*q) for q in cy)*sum(b(z,*q) for q in cz)
    if pared:                                                                          # sombra de la lampara sobre la pared
        s2=(Y-2.05)/d[1]; x2=X-s2+j1*.6; z2=Z-d[2]*s2+j2*.6; sh=cv2.remap(Mk('lamp'),(VX+x2*f_/2.05).astype(np.float32),(VY-(z2-ZC)*f_/2.05).astype(np.float32),cv2.INTER_LINEAR,borderValue=0); m=m*(1-sh)
    return m.astype(np.float32)
def noche(o):
    C=o['C'].astype(np.float32); h,w=C.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); px,py=x+o['px'][0],y+o['px'][1]; Y=np.full((h,w),o['Yp'],np.float32) if np.isscalar(o['Yp']) else o['Yp']; X=(px-VX)/f_*Y; Z=ZC-(py-VY)/f_*Y; n=o['n']; A=C.copy()
    if n=='norte':
        L=C.mean(2); lib=np.ones((h,w),np.float32)
        for q in ((275,117,396,268),(446,30,674,350),(714,-305,1142,304),(212,484,264,556)): lib[max(0,q[1]+326):q[3]+326,max(0,q[0]-155):q[2]-155]=0
        ws=cv2.GaussianBlur(lib,(0,0),9)[...,None]+1e-4; LF=cv2.GaussianBlur(C*lib[...,None],(0,0),9)/ws; obj=np.array([.62,.36,.24]); fl=np.clip(C*obj/np.maximum(LF,.06),0,1); m=cv2.GaussianBlur(lib,(0,0),1.5)[...,None]; A=A*(1-m)+fl*m
    if n in ('moldura','mesa','cabec'): L=cv2.GaussianBlur(C,(0,0),22).mean(2,keepdims=True); A=A*np.clip(np.median(L)/np.maximum(L,.08),.6,1.5)**.7
    gr=A.mean(2,keepdims=True); A=A*.66+gr*.34; tin=np.array([.52,.285,.205])*.80
    if n=='lamp': A=np.where((py<492)[...,None],A*.62,A*.9)
    m=luna(X,Y,Z,n=='norte')[...,None]; f=dict(norte=.95,moldura=0,oscuro=0,suelo_f=0,mesa=.35,cabec=.95).get(n,.85)
    if n=='lamp': f=.75*np.clip((px-250)/-60+.2,0,1)[...,None]*0+.25
    I=A*tin+A*m*f*np.array([.50,.40,.33]); I=I+m*f*np.array([.05,.035,.02])
    if n=='oscuro': I=C*.8
    return tex(n+'_off',np.dstack([np.clip(I,0,1),o['A']]))
for o in OBJ:
    if o['tipo']=='foto': o['toff']=noche(o)
if __name__=='__main__':
    # comprobacion: recomponer la foto en 2D, encendida y apagada
    for k,s in (('t','on'),('toff','off')):
        I=np.zeros((H,W,3),np.float32)
        for o in sorted([o for o in OBJ if o['tipo']=='foto'],key=lambda o:-float(np.mean(o['Yp']))):
            T_=cv2.imread(o[k],-1).astype(np.float32)/255; T_=T_ if T_.shape[2]==4 else np.dstack([T_,np.ones(T_.shape[:2],np.float32)]); x0,y0=o['px']; h,w=T_.shape[:2]; xa,ya,xb,yb=max(0,x0),max(0,y0),min(W,x0+w),min(H,y0+h); q=T_[ya-y0:yb-y0,xa-x0:xb-x0]; I[ya:yb,xa:xb]=I[ya:yb,xa:xb]*(1-q[...,3:])+q[...,:3]*q[...,3:]
        cv2.imwrite(f'comp_{s}.png',(I*255).astype(np.uint8))
    a,b=cv2.imread('comp_on.png'),cv2.imread('comp_off.png'); print('dif con la foto',np.abs(a.astype(int)-(foto*255).astype(int)).mean()); cv2.imwrite('v.jpg',np.hstack([a,b]))
