"""tela.py — ropa para tambores (lavadora, secadora, centrífuga). Prendas de malla cuadrada, simulación en tela.c.
P=prendas([...]) → S=Sim(P,R=.245,y=(-.17,.13)) → S.paso(dt,th,om,al,nivel) → S.x  ·  lote(S,...) guarda una caché .npz que la escena lee por cuadro"""
import ctypes as C,numpy as np,os,subprocess
A=os.path.dirname(os.path.abspath(__file__))
def _lib():
    so,src=A+'/libtela.so',A+'/tela.c'
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(src): subprocess.run(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC',src,'-o',so,'-lm'],check=True)
    return C.CDLL(so)
fp=C.POINTER(C.c_float)
class _T(C.Structure): _fields_=[('n',C.c_int),('m',C.c_int),('x',fp),('v',fp),('p',fp),('ci',C.POINTER(C.c_int)),('cl',fp),('ck',fp),('R',C.c_float),('y0',C.c_float),('y1',C.c_float),('rho',C.c_float),('lh',C.c_float),('lw',C.c_float),('nl',C.c_int),('fr',C.c_float)]
def silueta(tipo,w,h,s):
    """máscara de celdas de la prenda; w,h en metros"""
    nx,ny=round(w/s),round(h/s); u,v=np.meshgrid((np.arange(nx)+.5)/nx*2-1,(np.arange(ny)+.5)/ny,indexing='ij'); a=np.abs(u)
    if tipo=='toalla': return np.ones((nx,ny),bool)
    if tipo=='camiseta': return ((a<.62)|((v>.62)&(v<.98-.18*(a-.62)/.38+.0)&(v>.62+.10*(a-.62)/.38)))&~((a<.24)&(v>.95-.0*a))
    if tipo=='pantalon': return ((v>.62)|(a>.10+.14*(.62-v)))&(a<.72+.28*(1-v)*.4+.0)
    if tipo=='media': return ((a>.0)&(u<-.05)|(v<.38))
    raise ValueError(tipo)
class Prendas:
    """lista de (tipo, ancho, alto, color, rigidez de doblez). s = paso de la malla (m)"""
    def __init__(p,lst,s=.016,rho=.0068,seed=5):
        X=[];F=[];E=[];p.ran=[];p.uv=[];p.id=[];n=0;r=np.random.RandomState(seed);p.s=s;p.rho=rho;p.lst=lst
        for k,(tipo,w,h,col,bd) in enumerate(lst):
            M=silueta(tipo,w,h,s);nx,ny=M.shape;doble=tipo!='toalla';V=np.zeros((nx+1,ny+1),bool);V[:-1,:-1]|=M;V[1:,:-1]|=M;V[:-1,1:]|=M;V[1:,1:]|=M
            borde=np.zeros_like(V);pad=np.pad(M,1);cnt=pad[:-1,:-1].astype(int)+pad[1:,:-1]+pad[:-1,1:]+pad[1:,1:];borde=V&(cnt<4)
            capas=[];n0=n
            for c in range(2 if doble else 1):
                I=-np.ones((nx+1,ny+1),int);ij=np.argwhere(V)
                for i,j in ij:
                    if c and borde[i,j]: I[i,j]=capas[0][i,j];continue
                    I[i,j]=n;n+=1;X.append((i*s-w/2,(c*2-1)*rho*1.05 if doble else 0.,j*s-h/2));p.uv.append((i*s+c*3.1+k*.7,j*s));p.id.append(k)
                capas.append(I)
                for i,j in np.argwhere(M): q=(I[i,j],I[i+1,j],I[i+1,j+1],I[i,j+1]);F.append(q if c or not doble else q[::-1])
                def con(a,b,L,kk):
                    if a>=0 and b>=0 and a!=b: E.append((a,b,L,kk))
                for i in range(nx+1):
                    for j in range(ny+1):
                        if I[i,j]<0: continue
                        for di,dj,kk in ((1,0,.95),(0,1,.95),(1,1,.35),(1,-1,.35),(2,0,bd),(0,2,bd)):
                            a,b=i+di,j+dj
                            if a<=nx and 0<=b<=ny and I[a,b]>=0 and (max(di,abs(dj))<2 or I[(i+a)//2,(j+b)//2]>=0): con(I[i,j],I[a,b],s*np.hypot(di,dj),kk)
            p.ran.append((n0,n))
        p.X=np.array(X,np.float32);p.F=np.array(F,np.int32);E=list({(min(a,b),max(a,b)):(a,b,l,k) for a,b,l,k in E}.values());r.shuffle(E);p.ci=np.array([(a,b) for a,b,_,_ in E],np.int32);p.cl=np.array([e[2] for e in E],np.float32);p.ck=np.array([e[3] for e in E],np.float32);p.uv=np.array(p.uv,np.float32);p.id=np.array(p.id);p.n=n
class Sim:
    def __init__(s,P,R=.245,y=(-.17,.13),aletas=3,alto=.055,grueso=.016,roce=.55,seed=3):
        s.P=P;r=np.random.RandomState(seed);s.x=np.zeros((P.n,3),np.float32);k=len(P.ran)
        from scipy.spatial.transform import Rotation as Ro
        for i,(a,b) in enumerate(P.ran):                       # arranca arrugada y encogida en el centro; la presión entre prendas la abre
            q=P.X[a:b]-P.X[a:b].mean(0);w=q@Ro.random(random_state=r).as_matrix().T.astype(np.float32);an=6.283*i/k*1.7;w*=np.array([.55,.5,.55],np.float32);c=np.array([.09*np.cos(an),np.mean(y)+.05*np.sin(an*2.3),.09*np.sin(an)]);w+=c;rr=np.hypot(w[:,0],w[:,2]);f=np.minimum(1,(R-.075)/np.maximum(rr,1e-6));w[:,0]*=f;w[:,2]*=f;w[:,1]=np.clip(w[:,1],y[0]+.01,y[1]-.01);s.x[a:b]=w
        s.v=np.zeros_like(s.x);s.p=np.zeros_like(s.x);s.L=_lib();f=lambda a:a.ctypes.data_as(fp);s.t=_T(P.n,len(P.cl),f(s.x),f(s.v),f(s.p),P.ci.ctypes.data_as(C.POINTER(C.c_int)),f(P.cl),f(P.ck),R,y[0],y[1],P.rho,alto,grueso,aletas,roce)
    def paso(s,dt,th,om,al=0.,nivel=-9.,cap=13.,ns=None,amort=.4): ns=ns or max(4,int(np.ceil(dt/.0012)));s.L.paso(C.byref(s.t),C.c_float(dt),ns,C.c_float(th%6.283185307),C.c_float(om),C.c_float(al),C.c_float(cap),C.c_float(nivel),C.c_float(amort))
