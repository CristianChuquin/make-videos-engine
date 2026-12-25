"""relleno por parches: reconstruye lo que tapaba un objeto. rellena(img,hueco,bad=prohibido,plano=N separa la luz suave,kd=castigo a mover en x,ky=castigo a mover en y,ener=conserva grano)"""
import ctypes,os,numpy as np,cv2
L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pm.so')); fp=ctypes.POINTER(ctypes.c_float); up=ctypes.POINTER(ctypes.c_ubyte); ip=ctypes.POINTER(ctypes.c_int)
def membrana(a,hole,it=5):
    "relleno suave (piramide pull-push)"
    a=a.astype(np.float32); w=(~hole).astype(np.float32)
    def pp(x,w):
        if min(x.shape[:2])<=2: return x/np.maximum(w,1e-6)[...,None]
        x2=cv2.pyrDown(x); w2=cv2.pyrDown(w); x2=x2.reshape(*w2.shape,-1); u=pp(x2,w2); u=cv2.resize(u,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR).reshape(x.shape); k=np.clip(w,0,1)[...,None]; return x/np.maximum(w,1e-6)[...,None]*k+u*(1-k)
    r=pp(a*w[...,None],w); r[~hole]=a[~hole]
    for _ in range(it):
        for s in (9,3): g=cv2.GaussianBlur(r,(0,0),s); r[hole]=g[hole]
    return r
def rellena(img,hole,bad=None,plano=True,kd=0.,ky=None,ener=2.5,minl=24,seed=1,iters=(6,3),nit=True):
    """img uint8/float; plano=True separa la luz de baja frecuencia y rellena solo el detalle"""
    a=img.astype(np.float32); hole=hole.astype(bool); bad=np.zeros_like(hole) if bad is None else bad.astype(bool)
    base=None
    if plano:
        m=membrana(a,hole|bad); lo=cv2.GaussianBlur(m,(0,0),max(6,plano if plano>1 else 12)); base=lo; a=(a+4)/(lo+4)*64
    ky=kd if ky is None else ky
    inv=hole|bad; hp=np.abs(a-cv2.GaussianBlur(np.where(inv[...,None],64 if plano else 0,a).astype(np.float32),(0,0),2.)).mean(2); e=cv2.GaussianBlur(np.where(inv,0,hp),(0,0),4)/np.maximum(cv2.GaussianBlur((~inv).astype(np.float32),(0,0),4),.02); far=cv2.erode((~inv).astype(np.uint8),np.ones((5,5)))==0
    e=membrana(np.repeat(e[...,None],3,2),far)[...,:1]*ener; a=np.concatenate([a,e.astype(np.float32)],2)
    a[...,:3][hole]=0; pyr=[(a,hole,bad)]
    while min(pyr[-1][0].shape[:2])>minl*2 and len(pyr)<7:
        x,h,b=pyr[-1]; v=(~(h|b)).astype(np.float32); s=(x.shape[1]//2,x.shape[0]//2); xv=cv2.resize(x*v[...,None],s,interpolation=cv2.INTER_AREA); vv=cv2.resize(v,s,interpolation=cv2.INTER_AREA); hh=cv2.resize(h.astype(np.float32),s,interpolation=cv2.INTER_AREA)>.01; bb=(cv2.resize(b.astype(np.float32),s,interpolation=cv2.INTER_AREA)>.01)&~hh
        y=xv/np.maximum(vv,1e-3)[...,None]; y[...,3]=cv2.resize(x[...,3],s,interpolation=cv2.INTER_AREA); pyr.append((y,hh,bb))
        if (~(cv2.dilate((hh|bb).astype(np.uint8),np.ones((7,7)))>0)).sum()<200: pyr.pop(); break
    cur=None; nx=ny=None
    for k in range(len(pyr)-1,-1,-1):
        x,h,b=pyr[k]; x=np.ascontiguousarray(x.astype(np.float32)).copy(); H,W=h.shape
        if cur is None: x0_=x; x=np.dstack([membrana(x0_[...,:3],h),x0_[...,3]]).astype(np.float32); nx=np.full((H,W),-1,np.int32); ny=nx.copy(); ui=0
        else:
            u=cv2.resize(cur,(W,H),interpolation=cv2.INTER_LINEAR); x[...,:3][h]=u[...,:3][h]; ph,pw=nx.shape; yy,xx=np.mgrid[0:H,0:W]; py=np.minimum(yy//2,ph-1); px=np.minimum(xx//2,pw-1); ok=nx[py,px]>=0; nx2=np.where(ok,nx[py,px]*2+xx%2,-1).astype(np.int32); ny2=np.where(ok,ny[py,px]*2+yy%2,-1).astype(np.int32); nx,ny=nx2,ny2; ui=1
        x=np.ascontiguousarray(x); hu=h.astype(np.uint8); bu=b.astype(np.uint8); it=iters[0] if k>1 else iters[1]+k*2
        L.nivel(x.ctypes.data_as(fp),hu.ctypes.data_as(up),bu.ctypes.data_as(up),W,H,x.shape[2],it,3,ctypes.c_float(kd*4**k),ctypes.c_float(ky*4**k),1,seed+k,nx.ctypes.data_as(ip),ny.ctypes.data_as(ip),ui); cur=x
    cur=cur[...,:3]; p0=pyr[0][0][...,:3]
    if nit: # copia nitida del pixel central del mejor parche, mezclada
        H,W=hole.shape; ok=hole&(nx>=0); ys,xs=np.where(ok); c=cur.copy(); c[ys,xs]=cur[ys,xs]*.2+p0[ny[ys,xs],nx[ys,xs]]*.8; cur=c
    if base is not None: cur=cur/64*(base+4)-4
    r=np.clip(cur,0,255); o=img.astype(np.float32); al=cv2.GaussianBlur(hole.astype(np.float32),(0,0),1.2)[...,None]; al=np.where(hole[...,None],np.maximum(al,.5)*0+1,al*0); return r*al+o*(1-al)
