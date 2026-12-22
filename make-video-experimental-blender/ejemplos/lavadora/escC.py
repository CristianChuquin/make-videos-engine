"""escC.py — 64,2-80,5 s: el detergente a escala microscópica. 1 unidad = 10 µm. Tejido de hilos con fibras, mancha de grasa y moléculas con cabeza y cola."""
import sys,os; _a=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("MEC",os.path.join(_a,"..","..","mec")),_a]
from mec3d import *; from estado import *; from skimage.measure import marching_cubes
import mec3d; fib=mat('fib','#8c3049',.7,sheen=.45,var=.18,bump=(14,.35,'ruido')); Cam.n=0
# tejido: ligamento plano; cada hilo, fibras torcidas
S=1.28; NH=9; rng=np.random.RandomState(6); VF=[]
for d in (0,1):
    for i in range(NH):
        u=np.linspace(-6.6,6.6,150); o=(i-(NH-1)/2)*S; h=.36*np.cos(math.pi*(u/S+(NH-1)/2)+math.pi*(i+d)); 
        for k in range(15):
            r=0 if k==0 else (.26 if k<6 else .47); a=2*math.pi*(k*(1/5 if k<6 else 1/9))+u*.95+rng.uniform(-.2,.2)+.12*np.sin(u*3.1+k); x=r*np.cos(a); y=r*np.sin(a); c=np.c_[u,o+x,h+y] if d==0 else np.c_[o+x,u,h+y]; VF.append(tubo(c,.128+.012*np.sin(u*5+k),7,False))
for k in range(26): p=rng.uniform(-5,5,2); a=rng.uniform(0,6.28); s=np.linspace(0,1,20)[:,None]; L=rng.uniform(.8,2.0); q=np.c_[p[0]+L*s*np.cos(a+s*1.4),p[1]+L*s*np.sin(a+s*1.4),.5+1.15*np.sin(s*2.6)*rng.uniform(.4,1.)]; np.abs((-.388*q[:,1]+.921*q[:,0])).min()>1.5 and VF.append(tubo(q,.034,6))
tej=obj('tejido',*une(VF),fib,ang=0)
C_=np.array([0.,-.02,.62])                                        # centro de la mancha
gra=mat('grasa','#c98a2c',.12,sss=.7,sssr=(1,.55,.15),ssss=.5,coat=1.); G=obj('gra',np.zeros((3,3)),[[0,1,2]],gra,ang=0)
cab=mat('cab','#2cc7b6',.25,sss=.35,sssr=(.3,1,.9),ssss=.05,coat=.6); col=mat('col','#ffd38a',.4,coat=.3)
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=.082); cv=np.array([v.co for v in bm.verts]); cf=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); z=np.linspace(-.06,-.52,30); q=.022*np.sin(np.linspace(0,15,30)); cola=tubo(np.c_[q,np.zeros(30),z],.0165,8); mc=obj('mc',cv,cf,cab,ang=0); ml=obj('ml',*cola,col,ang=0)
N=300; H=[vacio(f'v{i}') for i in range(N)]; [setattr(copia(o,f'{o.name}{i}',H[i]),'hide_render',False) for i in range(N) for o in (mc,ml)]; ver([mc,ml],False)
i=np.arange(N)+.5; ph=np.arccos(1-2*i/N); th_=np.pi*(1+5**.5)*i; D=np.c_[np.cos(th_)*np.sin(ph),np.sin(th_)*np.sin(ph),np.cos(ph)]; NM=int(N*.62); sel=np.argsort(rng.uniform(size=N)); usa=np.zeros(N,bool); usa[sel[:NM]]=True
tq_=V(21); tcab=V(21,'cabeza'); tcola=V(21,'cola'); tcl=V(22,'clavan'); tro=V(22,'rodean'); tar=V(22,'arrancan'); t0,t1=V(19),V(23)
P0=np.c_[rng.uniform(-6,6,N),rng.uniform(-6,6,N),rng.uniform(1.2,5.5,N)]; F=rng.uniform(.04,.16,(3,N,3)); Q=rng.uniform(0,6.28,(3,N,3)); wob=lambda t: np.sin(6.283*F*t+Q).sum(0)/1.7
lleg=np.where(D[:,2]>-.25,tcl-1.2+rng.uniform(0,2.6,N)+(1-D[:,2])*.6,tro+.2+rng.uniform(0,1.6,N)); hero=int(np.where(usa)[0][np.argmax((D[usa]@np.array([-.45,-.6,.66])))]); lleg[hero]=tcl-.1
rotR=Ry; O0=rng.normal(size=(N,3)); O0/=np.linalg.norm(O0,axis=1)[:,None]
par=mat('par','#bff3f0',.2,emis=.25); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bv=np.array([v.co for v in bm.verts]); bf=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); NB=420; BP=np.c_[rng.uniform(-7,7,NB),rng.uniform(-7,7,NB),rng.uniform(0,7,NB)]; BS=rng.uniform(.012,.045,NB); bur=obj('bur',(BP[:,None]+bv*BS[:,None,None]).reshape(-1,3),(bf[None]+np.arange(NB)[:,None,None]*len(bv)).reshape(-1,3),par,ang=0)
sube=lambda t: 1.9*float(ss(tar-.1,t1+.9,t))**1.15
def centro(t): k=sube(t); return C_+np.array([.28*k,.12*k,.42*float(ss(tcl,tar,t))+k])+np.array([.03*math.sin(1.3*t),.02*math.sin(1.7*t+1),.015*math.sin(2.1*t)])
gx=np.stack(np.meshgrid(*[np.linspace(-1.5,1.5,62)]*3,indexing='ij'),-1)
def grasa(t):
    c=centro(t); w=float(ss(tcl-.5,tar+.5,t)); X=gx+np.array([c[0],c[1],c[2]]); rx=lerp(1.02,.80,w); rz=lerp(.52,.80,w); e=(X-c)/np.array([rx,rx*lerp(.86,1,w),rz]); d=(np.linalg.norm(e,axis=-1)-1)*min(rx,rz); n=.05*np.sin(4*X[...,0]+t)*np.sin(3.3*X[...,1]-1.2*t)*np.sin(3.7*X[...,2]+.7*t); d=d+n; pie=float(1-ss(tar-.4,tar+1.0,t)); 
    if pie>0:
        for qx,qy,qr in ((.5,.3,.34),(-.55,.1,.36),(.1,-.55,.32),(-.2,.5,.3)): f=np.linalg.norm((X-(C_+np.array([qx*1.25,qy*1.25,-.12])))/np.array([1,1,.75]),axis=-1)-qr*pie; k=.22; h=np.clip(.5+.5*(f-d)/k,0,1); d=f*(1-h)+d*h-k*h*(1-h)
    V_,F_,_,_=marching_cubes(d.astype(np.float32),0.,spacing=(3/61,)*3); return V_-1.5+c,F_[:,::-1]
estudio((0,0,.8),2.4,k=.30,hdri=.12); mundo('studio',.10,fondo=('#071a22','#164450','#040d12')); area((0,3.5,-3.),(0,0,1),5,2.5,150,'#5fd8d0')
C1=Cam([(t0-.2,(-4.6,-6.4,5.6),(0,.3,.2),(0,0,.6),40,.30),(V(20),(-2.7,-4.2,3.3),(0,0,.6),(0,-.1,.8),44,.30),(tq_,(-1.85,-3.35,2.35),(-.38,-.45,1.38),(-.62,-1.05,1.72),52,.26),(tcola+1.2,(-1.65,-3.20,2.25),(-.34,-.42,1.33),(-.62,-1.05,1.72),53,.26),(tcl+.8,(-1.5,-3.6,2.1),(0,-.1,.95),(-.1,-.6,1.),46,.30),(tar,(-1.0,-4.1,2.0),(.05,0,1.15),(0,-.6,1.2),44,.34),(t1+.4,(-.5,-6.3,2.7),(.30,0,2.25),(.2,-.9,2.4),42,.34)],mano=.0012)
HP=np.array([-.62,-1.05,1.72]); _v=np.array([1.55,3.0,-1.1]); _v/=np.linalg.norm(_v); _r=np.cross(_v,[0,0,1.]); _r/=np.linalg.norm(_r); _u=np.cross(_r,_v); HO=-_r*.80+_u*.60
def frame(t):
    c=centro(t); w=float(ss(tcl-.5,tar+.5,t)); rx,rz=lerp(1.02,.80,w),lerp(.52,.80,w); fl=wob(t); emp=float(ss(t0,t0+3.6,t)); pos_=P0+fl*.5+np.array([.35*t-24,.1*math.sin(t),-1.1*emp+.0*t]); pos_[:,0]=(pos_[:,0]+6)%12-6; ori=O0+np.sin(6.283*F[0]*t+Q[1])*.6
    tar_=c+D*np.array([rx,rx*lerp(.86,1,w),rz])*1.0+D*.34; k=np.where(usa,ss(lleg-1.5,lleg,t),0.)[:,None]; dir_=D/np.array([rx,rx,rz]); dir_/=np.linalg.norm(dir_,axis=1)[:,None]
    if t<lleg[hero]+.1: m=float(ss(tq_-1.6,tq_-.1,t)); pos_[hero]=lerp(HP+np.array([-2.2,-.6,1.4]),HP,m)+fl[hero]*.03; ori[hero]=HO+.06*fl[hero]
    P_=pos_*(1-k)+tar_*k; O_=ori/np.linalg.norm(ori,axis=1)[:,None]*(1-k)+dir_*k; O_/=np.linalg.norm(O_,axis=1)[:,None]
    C1(t); lj=ss(.9,1.9,np.linalg.norm(P_-C1.P,axis=1))
    for j in range(N): mtx(H[j],P_[j],hacia(O_[j]),1.35 if j==hero and t<lleg[hero]-1.4 else 1.35-.35*float(k[j,0]) if j==hero else max(.001,float(lj[j])))
    if quieto(): return
    V_,F_=grasa(t); me=G.data; me.clear_geometry(); me.from_pydata(V_.tolist(),[],F_.tolist()); me.shade_smooth(); me.update()
    pos(bur,(np.c_[(BP[:,0]+.5*t+7)%14-7,BP[:,1]+.1*np.sin(t+BP[:,0]),BP[:,2]-.25*np.sin(.6*t+BP[:,1]*3)][:,None]+bv*BS[:,None,None]).reshape(-1,3)); ho=np.array(O_[hero]); hp=P_[hero]
    return dict(cabeza=C1.pj(hp),cola=C1.pj(hp-ho*.5),grasa=C1.pj(c+np.array([.5,-.5,.3])),fibra=C1.pj((1.2,-1.3,.5)),centro=C1.pj(c))
if __name__=='__main__': run(frame,[(W0:=t0-.15,t1+.15)])
