"""revela.py — EXR lineal → imagen final sin texto. Resplandor, curva AgX, viñeta. d['real']=1: mezcla de luz natural (más neutra).
python3 revela.py <carpeta> <salida.mp4> [procesos]: empaca una escena entera en video de 10 bits casi sin pérdida, listo para rotular (se hace en la máquina que rinde)"""
import OpenEXR,numpy as np,cv2,json,sys,os,glob,subprocess
MI=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]],np.float32); MO=np.array([[1.19687900512017,-.0980208811401368,-.0990297440797205],[-.0528968517574562,1.15190312990417,-.0989611768448433],[-.0529716355144438,-.0980434501171241,1.15107367264116]],np.float32)
def agx(x,sat=1.2,pw=1.22):
    x=np.maximum(x@MI.T,1e-10); x=np.clip((np.log2(x)+12.47393)/16.5,0,1); x2=x*x; x4=x2*x2; x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232
    x=np.maximum(x,0)**pw; l=(x@np.array([.2126,.7152,.0722],np.float32))[...,None]; x=l+(x-l)*sat; return np.clip(x@MO.T,0,1)
def bloom(c,amt,th):
    s=cv2.resize(c,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); l=s.max(-1,keepdims=True); h=np.minimum(s*np.clip((l-th)/(l+1e-4),0,1),10); o=sum(w*cv2.GaussianBlur(h,(0,0),q*s.shape[1]/480) for q,w in ((2.5,.5),(8,.32),(24,.25))); return c+amt*cv2.resize(o,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_LINEAR)
def lee(p,k='RGB'): f=OpenEXR.File(p); return np.nan_to_num(np.asarray(f.channels()[k].pixels,np.float32))
def _aire(c,d,a):
    """niebla exacta por distancia y altura + lluvia en 3D real (gotas fijas en el mundo que caen con t y se ocultan tras los edificios)"""
    H,W=c.shape[:2]; k=36/(a['L']*W); y,x=np.mgrid[0:H,0:W].astype(np.float32); R=np.array(a['R'],np.float32).reshape(3,3); u=(x+.5-W/2+a.get('sx',0.)*W)*k; v=(H/2+a['sh']*W-y-.5)*k; n=np.sqrt(u*u+v*v+1); cn=np.array(a['cn'],np.float32); D=np.minimum(d,a['D'])
    if a['n']>0:
        dz=(u*R[2,0]+v*R[2,1]-R[2,2])/n; q=dz*D/a['H']; q=np.where(np.abs(q)<1e-3,1e-3,q); T=a['n']*np.exp(-np.clip((a['P'][2]-a['z0'])/a['H'],-3,30))*D*(1-np.exp(-np.clip(q,-12,60)))/q; f=1-np.exp(-np.maximum(T,0)); C=cn[None,None]
        if a['s'] and a['ha']: s=np.array(a['s'],np.float32)@R; mu=(u*s[0]+v*s[1]-s[2])/n; g=.72; ph=(1-g*g)/np.maximum(1+g*g-2*g*mu,1e-3)**1.5/6; C=C+np.array(a['cs'],np.float32)*(a['ha']*ph)[...,None]
        c=c*(1-f)[...,None]+C*f[...,None]
    if a['ll']>0:
        base=cv2.GaussianBlur(cv2.resize(c,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),W/160); base=cv2.resize(base,(W,H)); M=np.zeros((H,W),np.float32); P=np.array(a['P']); vel=np.array([a['v'][0],a['v'][1],-8.2]); ex=1/60.
        for i,(B,N,r) in enumerate(((3.5,520,.0010),(11.,5200,.0012),(34.,24000,.0019))):
            N=int(N*a['ll']); g=np.random.RandomState(91+i); X=(g.rand(N,3)*2*B+(vel*(.85+.3*g.rand(N,1)))*a['t']-(P-B))%(2*B)-B; A=X@R; E=(X-vel*ex)@R; z=-A[:,2]; z2=-E[:,2]; ok=(z>.35)&(z2>.35); A,E,z,z2=A[ok],E[ok],z[ok],z2[ok]; f=1/k; p=np.c_[W/2-a.get('sx',0.)*W+A[:,0]/z*f,H/2+a['sh']*W-A[:,1]/z*f]; q=np.c_[W/2-a.get('sx',0.)*W+E[:,0]/z2*f,H/2+a['sh']*W-E[:,1]/z2*f]; m=(p+q)/2; ok=(m[:,0]>0)&(m[:,0]<W-1)&(m[:,1]>0)&(m[:,1]<H-1); p,q,m,z=p[ok],q[ok],m[ok],z[ok]
            if not len(p): continue
            vis=D[m[:,1].astype(int),m[:,0].astype(int)]>z; p,q,z=p[vis],q[vis],z[vis]; w=2*r*f/z; al=np.clip(w,0,1)**.8*.72*np.clip(1.6-z/B*.7,.25,1); b=np.clip((al*10).astype(int),0,9)
            for j in np.unique(b):
                for th in (1,2,3):
                    kk=(b==j)&(np.clip(np.round(w),1,3)==th)
                    if not kk.any(): continue
                    I=np.zeros((H,W),np.uint8); cv2.polylines(I,(np.stack([p[kk],q[kk]],1)*16).round().astype(np.int32),False,255,th,cv2.LINE_AA,4); I=cv2.GaussianBlur(I,(0,0),.6 if th<2 else 1.3); M=np.maximum(M,I.astype(np.float32)*((j+.6)/2550))
        c=c*(1-M[...,None])+(base*1.15+cn*.30)*M[...,None]
    return c
def revela(p,wh=(1920,1080)):
    c=lee(p); d=json.load(open(p[:-3]+'json')); re=d.get('real',0); H,W=c.shape[:2]
    a=d.get('aire'); D=lee(p,'dis.V')*a['D'] if a else None
    if (W,H)!=wh: D=cv2.resize(D,wh,interpolation=cv2.INTER_LINEAR) if a else None; c=np.maximum(cv2.resize(c,wh,interpolation=cv2.INTER_AREA if W>wh[0] else cv2.INTER_LANCZOS4),0); W,H=wh
    if a:
        c=bloom(_aire(c.astype(np.float32),D,a),a['br'],1.4); y,x=np.mgrid[0:H,0:W].astype(np.float32); c=c*(a['ex']*(1-a['vi']*(((x/W-.5)*1.1)**2+(y/H-.5)**2)*2))[...,None]*np.array(a['lu'],np.float32); l=(c@np.array([.2126,.7152,.0722],np.float32))[...,None]; return agx(c+np.array(a['so'],np.float32)*.25*np.exp(-l*9),a['sa'],a['co']),d
    c=bloom(c,.30 if re else .45,1.6 if re else 1.15); y,x=np.mgrid[0:H,0:W].astype(np.float32); v=1-(.30 if re else .42)*(((x/W-.5)*1.1)**2+((y/H-.5)*1.0)**2)*2; c=c*(d.get('expo',1.)*(1.25 if re else 1.9))*v[...,None]; return agx(c,*((1.12,1.28) if re else (1.22,1.2))),d
def capas(p,wh=(1920,1080)):
    """(alambre, color plano, reflejos) para la revelación por capas"""
    r=lambda x: cv2.resize(x,wh,interpolation=cv2.INTER_AREA if x.shape[1]>wh[0] else cv2.INTER_CUBIC); a,m,b=[np.clip(r(lee(p,k)),0,1e3) for k in ('alb.RGB','malla.V','bri.RGB')]; b=cv2.bilateralFilter(cv2.medianBlur(np.minimum(b,3.).astype(np.float32),5),9,.25,5); a=cv2.medianBlur(a.astype(np.float32),3); a=np.clip(a,0,1); l=a.mean(-1,keepdims=True); fr=np.array([.035,.075,.10],np.float32); al=fr+l*np.array([.05,.10,.13],np.float32); m=np.clip(m,0,1)[...,None]; return al*(1-m)+np.array([.36,.62,.70],np.float32)*m,np.clip(a,0,1)**(1/2.2)*.92+.03,np.clip(1-np.exp(-2.2*b),0,1)**(1/2.2)
def _uno(a):
    p,k=a; cv2.setNumThreads(1); g=revela(p)[0] if k<0 else capas(p)[k]; return (np.clip(g,0,1)*65535+.5).astype(np.uint16).tobytes()
def empaca(F,out,n,k=-1):
    from concurrent.futures import ProcessPoolExecutor
    V=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb48le','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset',os.environ.get('PRE','veryfast'),'-crf',os.environ.get('CRF','12'),'-pix_fmt','yuv444p10le','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
    with ProcessPoolExecutor(n) as ex:
        for i in range(0,len(F),n*3): [V.stdin.write(b) for b in ex.map(_uno,[(p,k) for p in F[i:i+n*3]])]
    V.stdin.close(); assert V.wait()==0; json.dump([dict(json.load(open(p[:-3]+'json')),f=int(p[-9:-4])) for p in F],open(out[:-4]+'.json','w')); print(len(F),'cuadros',out,'%.0f MB'%(os.path.getsize(out)/1e6),flush=True)
if __name__=='__main__' and len(sys.argv)>2:
    D,out=sys.argv[1:3]; n=int(sys.argv[3]) if len(sys.argv)>3 else os.cpu_count(); F=sorted(glob.glob(D+'/*.exr')); empaca(F,out,n); C=[p for p in F if json.load(open(p[:-3]+'json')).get('pases')]
    if C: [empaca(C,out[:-4]+f'_c{k}.mp4',n,k) for k in range(3)]          # capas: 0 alambre · 1 color · 2 reflejos
