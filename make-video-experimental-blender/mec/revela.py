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
def revela(p,wh=(1920,1080)):
    c=lee(p); d=json.load(open(p[:-3]+'json')); re=d.get('real',0); H,W=c.shape[:2]
    if (W,H)!=wh: c=np.maximum(cv2.resize(c,wh,interpolation=cv2.INTER_AREA if W>wh[0] else cv2.INTER_LANCZOS4),0); W,H=wh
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
