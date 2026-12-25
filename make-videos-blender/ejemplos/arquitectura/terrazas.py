"""EJEMPLO · terrazas ajardinadas junto al mar (diseño inventado para probar el motor, NO es una reconstrucción de los Jardines Colgantes).
Muestra: muros con arcos, solado, cascadas, estanque, salpicaduras, mar, palmeras, enredaderas, niebla, cielo. 0-4 s seco, 4-8 s con lluvia; 4 cámaras de 1 s.
FR=0.5,1.5,2.5,3.5,5.5 PC=30 SPP=8 python3 terrazas.py ver 1 0"""
import sys,os; sys.path[:0]=[os.environ.get('MEC',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../arq'))]
from arq3d import *
SI=pbr('sillar','large_sandstone_blocks_01',tam=6.,musgo=.28,chorreo=.6,tinte='#f0e6d6',var=.2)
LO=pbr('losa',charco=1.,id='large_sandstone_blocks_01',tam=3.,musgo=.15,var=.22,tinte='#e6dccb'); MA=pbr('madera','rough_wood',charco=.6,eje='x',tinte='#c79a68',var=.3); VI=pbr('viga','rough_wood',eje='z',tinte='#a87c50'); RO=pbr('roca','rock_face_03',tam=7.,musgo=.4,isla=False,tinte='#b9b2a8',sat=.6)
VE=[hoja_mat('h1','#3f6428','#7f9a3a'),hoja_mat('h2','#2f5a34','#5e8f4a'),hoja_mat('h3','#55702f','#a3a94a')]; TR=pbr('tronco','bark_willow_02',uv=False,tam=1.,isla=False)
# tres terrazas que retroceden
N=[(26,0.,6.0),(20,7.,5.2),(14,13.5,4.6)]; z=0.; P_=[]
for i,(L,y,h) in enumerate(N):
    n=5-i; hu=[(-L/2+L*(k+.5)/n-1.1,-L/2+L*(k+.5)/n+1.1,0,h*.42,'medio') for k in range(n)]
    obj(f'm{i}',*mueve(muro(L,h,.9,.44,1.05,huecos=hu,semilla=i),(0,y,z)),SI); D=N[i+1][1]-y if i<2 else 7.
    for q in hu: obj('a%d%.1f'%(i,q[0]),*mueve(arco(2.2,1.,.55,semilla=int(q[0]*9)%50),((q[0]+q[1])/2,y-.06,z+q[3])),SI)
    for s in(-1,1): V,F=muro(D,h,.9,.44,1.05,semilla=i*7+s+3); V=rot(V,'z',90*s); obj(f'l{i}{s}',V+np.array([s*L/2,y+D/2+.1,z]),F,SI)
    obj(f'fondo{i}',*mueve(caja(L-1.,.3,h,.01),(0,y+3.,z+h/2)),SI); z+=h; obj(f'p{i}',*mueve(solado(L+.5,D+1.2,.75),(0,y+D/2,z+.12)),LO); obj(f'pr{i}',*mueve(muro(L+.4,.7,.35,.35,1.2,semilla=i+20),(0,y-.15,z+.1)),SI); P_.append((L,y,z))
r=RND(4); C=[obj('c%d'%k,*colgante(4.2,1.7,34,semilla=k),VE[k%3]) for k in range(4)]; M=[obj('b%d'%k,*mata(.8,1.1,520,(.11,.06),semilla=k,cae=.2),VE[k%3]) for k in range(4)]
PC=[(x+r.uniform(-.4,.4),y-.18,zz+.82) for L,y,zz in P_ for x in np.arange(-L/2+.6,L/2,1.15) if abs((x+50)%6.5-3.2)>1.0]; siembra('col',PC,C,giro=0.,esc=r.uniform(.5,1.25,len(PC)))
PM=[(r.uniform(-L/2+.4,L/2-.4),y+r.uniform(.25,1.1),zz+.55+r.uniform(0,.3)) for L,y,zz in P_ for _ in range(int(L*2.6))]; siembra('mat',PM,M,esc=r.uniform(.6,1.5,len(PM)))
for k,(x,y,zz) in enumerate([(-9,4,6.1),(8,4.4,6.1),(-6,10.5,11.3),(6.5,10,11.3),(0,16.5,15.9),(-4,17,15.9)]):
    T,H=palma(5.5+k%3,24,2.7,semilla=k); obj(f't{k}',T[0]+np.array([x,y,zz]),T[1],TR); obj(f'h{k}',H[0]+np.array([x,y,zz]),H[1],VE[1])
CA=[cascada((-1.3,-.35,6.8),(1.3,-.35,6.8),6.6,1.1,.75,frente=(0,-1,0)),cascada((-1.,6.6,12.),(1.,6.6,12.),5.2,.9,.65,semilla=3,frente=(0,-1,0))]
obj('galeria',*mueve(solado(25.6,3.6,.8,semilla=5),(0,1.6,.04)),LO); AG=agua_clara(turbio=.35); obj('vaso',*mueve(solado(16,9,.8),(0,-5,-.9)),LO); lamina(np.array([(-8,-9.4),(8,-9.4),(8,-.05),(-8,-.05)]),-.25,AG); obj('borde',*mueve(muro(16.8,.95,.5,.32,1.1,semilla=9),(0,-9.9,-.95)),SI)
for s in(-1,1): V,F=muro(9.6,.95,.5,.32,1.1,semilla=11+s); V=rot(V,'z',90*s); obj('b%d'%s,V+np.array([s*8.2,-4.8,-.95]),F,SI); obj('an%d'%s,*mueve(solado(6,10,.8),(s*11.6,-5,-.02)),LO)
f=lambda x,y: -2.6-1.1*np.clip((-y-10)/6,0,9)-.8*np.clip((np.abs(x)-14)/5,0,9)**1.3+3.4*(fbm(x,y,7,.11,3,.52,True)-.5)*np.clip((np.hypot(x/1.5,y+3)-9)/6,0,1); obj('roca',*terreno(lambda x,y:np.minimum(f(x,y),-.35-.0*x),90,70,360,(0,2)),RO,ang=60)
sal=Gotas(1500,lambda R,n:np.c_[R.uniform(-1.4,1.4,n),R.uniform(-1.9,-1.3,n),np.full(n,-.25)],lambda R,n:np.c_[R.normal(0,.9,n),R.normal(-.5,.9,n),R.uniform(.8,3.4,n)],.55,.006)
MR=Mar(11,1.4,130,13,3,z=-3.2,espuma=.25); AV=Aves(16,lambda t:(-20+t*7,30,34),8.)
for i in range(4): madero(f'v{i}',(9.2+i*1.3,-8.,0),(9.2+i*1.3,-8.,2.9),(.2,.2),VI)
madero('vt',(8.6,-8.,3.),(13.8,-8.,3.),(.2,.26),VI); obj('tb',*mueve(tablas(5.4,2.6,.18),(11.2,-7.,.25)),MA)
cielo('wasteland_clouds_puresky',.9,giro=60,sat=.9); s,d=sol(215,24,2.6,'#ffdcae',1.2)
K=[CamA([(0,(-19,-31,2.2),(0,4,8.2),None,30,5.6)],recta=True),CamA([(0,(5.6,-8.4,1.1),(-.6,0,2.2),None,28,4)]),CamA([(0,(-10.5,-3.2,8.4),(6,-20,4.),None,28,5.6)]),CamA([(0,(14.6,-10.4,1.7),(9.8,-6.6,1.1),None,32,4)])]
def frame(t):
    i=int(t)%4; C=K[i](t); MR(t); sal(t); AV(t)
    if quieto(): return
    ll=0. if t<4 else 1.; clima(t=t,mojado=.25+.75*ll,lluvia=ll,charco=.2+.8*ll); return aire(C,t,niebla=.0035+.004*ll,alto=26,base=-4,cn='#a9b7bd',sol_=d,halo=.5*(1-.6*ll),lluvia=ll,viento=(2.5,0),contraste=1.28,sat=1.12,sombras='#0b1418',luces='#fff8ec',pts=dict(arco=(-7.8,-.1,4.),imp=(-7.8,0,2.6),b0=(-13.3,0,0),b1=(-13.3,0,6.9),salto=(0,-.6,5.),veg=(5,-.3,6.),a0=(9.1,-.1,.0),a1=(11.3,-.1,.0),palma=(-9,4,11)))
if __name__=='__main__': run(frame,[(0,8)])
