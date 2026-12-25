"""columna de humo 2D: fluido con vorticidad. sim(semilla,cuadros,viento=-.22) -> (T,300,170) uint8 de densidad. Unos 5 s por columna de 480 cuadros"""
import sys,numpy as np,cv2
from scipy import fft
def sim(seed,T,h=300,w=170,fuente=7,viento=-.22,boya=.95,pre=420,sub=1):
    r=np.random.RandomState(seed); u=np.zeros((h,w),np.float32);v=u.copy();d=u.copy(); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); kx=np.fft.rfftfreq(w)*2*np.pi; ky=np.fft.fftfreq(h)*2*np.pi; KX,KY=np.meshgrid(kx,ky); K2=KX**2+KY**2; K2[0,0]=1; out=[]; cx=w*.72; src=np.exp(-(((xx-cx)/fuente)**2+((yy-(h-16))/6)**2)).astype(np.float32); bor=np.clip(np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy))/14,0,1)
    n=[r.normal(size=(h//10+2,w//10+2)).astype(np.float32) for _ in range(12)]
    for i in range((pre+T)*sub):
        q=i/70.; a,b=int(q)%12,(int(q)+1)%12; f=q-int(q); ns=cv2.resize(n[a]*(1-f)+n[b]*f,(w,h),interpolation=cv2.INTER_CUBIC); ns2=cv2.resize(n[(a+5)%12]*(1-f)+n[(b+5)%12]*f,(w,h),interpolation=cv2.INTER_CUBIC)
        puff=.75+.35*np.sin(i/31.)+.25*np.sin(i/13.7+1); v-=boya*.055*d+src*.16*puff; alt=(h-yy)/h; u+=(viento*alt-u)*.012*(d>.01)+ns*.020*(.3+d); v+=ns2*.014*d
        U=fft.rfft2(u);V=fft.rfft2(v); dv=(KX*U+KY*V)/K2; u=fft.irfft2(U-KX*dv,s=(h,w)).astype(np.float32); v=fft.irfft2(V-KY*dv,s=(h,w)).astype(np.float32)
        g=cv2.GaussianBlur(u,(0,0),2.2);g2=cv2.GaussianBlur(v,(0,0),2.2); cur=cv2.Sobel(v,cv2.CV_32F,1,0,scale=.125)-cv2.Sobel(u,cv2.CV_32F,0,1,scale=.125); m=np.abs(cur); mx=cv2.Sobel(m,cv2.CV_32F,1,0,scale=.125);my=cv2.Sobel(m,cv2.CV_32F,0,1,scale=.125); L=np.sqrt(mx*mx+my*my)+1e-4; u+=.14*my/L*cur;v-=.14*mx/L*cur
        X=xx-u*1.6;Y=yy-v*1.6; u=cv2.remap(u,X,Y,cv2.INTER_LINEAR)*.996*bor; v=cv2.remap(v,X,Y,cv2.INTER_LINEAR)*.996*bor; d=cv2.remap(d,X,Y,cv2.INTER_CUBIC); d=np.clip(d,0,3)*.9935*(.6+.4*bor)+src*.22*puff
        if i>=pre*sub and i%sub==sub-1: out.append(np.clip(cv2.GaussianBlur(d,(0,0),1.1)*150,0,255).astype(np.uint8))
    return np.array(out)
if __name__=='__main__': np.savez_compressed('humo.npz',*[sim(k+1,int(sys.argv[1]),viento=v) for k,v in enumerate([float(x) for x in sys.argv[2:]])])   # python3 humo.py 482 -.22 -.12 -.30
