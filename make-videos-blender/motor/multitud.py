"""multitud y trafico: junta a toda la gente en una malla que se mueve cada cuadro, con desenfoque real, sin deslizar los pies.
gente: dict(U=carril en metros, Y0=posicion en t=0, d=+1 se aleja|-1 viene, v=m/s, k=dict(abrigo,sexo,sombrero,bolso,mochila,alto,color))"""
import numpy as np,math
import bl
from gente import Persona
from auto import Auto
PAL=[(.016,.017,.017),(.055,.030,.020),(.050,.034,.030),(.15,.012,.012),(.030,.034,.022),(.045,.047,.045)]    # negro, marron, vino, rojo, oliva, gris
def tipo(r):
    sx=int(r.rand()<.4); ab=['largo','largo','largo','medio','medio','corto']; return dict(abrigo=ab[r.randint(6)] if not sx or r.rand()<.6 else 'falda',sexo=sx,alto=r.uniform(1.58,1.70) if sx else r.uniform(1.68,1.84),sombrero=('largo' if r.rand()<.7 else 'capucha') if sx else [None,None,'ala','ala','gorra','capucha'][r.randint(6)],bolso=[None,None,'maletin','bolso'][r.randint(4)],mochila=r.rand()<.13,color=int(r.choice([0,0,0,0,1,2,4,5])))
def llena(P,n,U,Y,dur,ida=.7,vel=(1.02,1.34),semilla=11):
    "agrega n peatones a P con carriles en U=(a,b) y posicion FINAL en Y=(a,b), sin que nadie se atraviese en toda la toma"
    r=np.random.RandomState(semilla); t=np.linspace(0,dur,41); k=q=0
    while k<n and q<9000:
        q+=1; d=1 if r.rand()<ida else -1; m=U[0]+(U[1]-U[0])*.25; u=r.uniform(m,U[1]) if d>0 else r.uniform(U[0],m); v=r.uniform(*vel); p=dict(U=u,Y0=r.uniform(*Y)-d*v*dur,d=d,v=v,k=tipo(r)); y=p['Y0']+d*v*t
        if any(abs(u-o['U'])<.62 and (np.abs(y-o['Y0']-o['d']*o['v']*t)<.85).any() for o in P): continue
        P.append(p); k+=1
    return P
class Multitud:
    def __init__(s,P,dur,altura=None,desvio=None,cam=None):
        "cam(t) = Y de la camara, para dar mas detalle a quien pasa cerca"
        s.P=P; s.al=altura or (lambda Y:Y*0.); s.de=desvio or (lambda Y:Y*0.); s.Z=[]; rs=np.random.RandomState(3); cy=cam or (lambda t:0.)
        for i,p in enumerate(P):
            k=dict(p['k']); c=k.pop('color',0); cerca=min([abs(p['Y0']+p['d']*p['v']*t-cy(t)) for t in np.linspace(0,dur,9) if p['Y0']+p['d']*p['v']*t-cy(t)>3] or [99]); q=Persona(100+i,nl=18 if cerca<22 else 12 if cerca<45 else 8 if cerca<80 else 6,**k); q.zan=(.62+.36*(p['v']/1.2))*1.42*q.H/1.72; c0=np.array(PAL[c])*rs.uniform(1.2,2.2)
            q.col=np.array([c0,np.array([.018,.019,.021])*rs.uniform(1.,2.2),(.010,.010,.010),np.array([.16,.10,.075])*rs.uniform(.35,1.),(.035,.012,.010) if c==2 else (.018,.016,.014),np.array([.012,.010,.009])*rs.uniform(.6,2.)]); s.Z.append(q)
        V=s.todo(0.); b=0; Q=[];T=[];Cq=[];Ct=[]
        for q in s.Z: n=q.nv; Q.append(q.F[0]+b); T.append(q.F[1]+b); nq=len(q.F[0]); Cq.append(q.col[q.mat[:nq]]); Ct.append(q.col[q.mat[nq:]]); b+=n
        s.o=bl.malla('gente',V,np.concatenate(Q),bl.mat('ropa',r=.62,esp=.35,ropa=True),np.concatenate(T)); me=s.o.data; L=np.concatenate(Cq+Ct); me.attributes.new('ropa','FLOAT_COLOR','FACE').data.foreach_set('color',np.concatenate([L,np.ones((len(L),1))],1).astype(np.float32).ravel()); me.attributes.new('rep','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.concatenate([q.pose(0.,q.zan)+np.array([7.3*i,3.1*i,0]) for i,q in enumerate(s.Z)]).astype(np.float32).ravel()); me.attributes.new('velocity','FLOAT_VECTOR','POINT')
        s.so=bl.mancha('sombras_g',len(P)); bl.AL_CUADRO.append(s.mueve); print('gente',len(P),'vertices',len(V))
    def todo(s,t):
        o=[]
        for p,q in zip(s.P,s.Z): V=q.pose(p['v']*t,q.zan); Y=p['Y0']+p['d']*(p['v']*t+V[:,1]); o.append(np.stack([p['U']+p['d']*V[:,0]+s.de(Y),Y,s.al(Y)+V[:,2]+.012],-1))
        return np.concatenate(o).astype(np.float32)
    def cuadro(s,U,Y,a,b,dz): c=[]; [c.append((U+i*a+float(s.de(np.array(Y+j*b))),Y+j*b,float(s.al(np.array(Y+j*b)))+dz)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]; return c
    def mueve(s,t): d=.02; me=s.o.data; me.vertices.foreach_set('co',s.todo(t).ravel()); me.attributes['velocity'].data.foreach_set('vector',((s.todo(t+d)-s.todo(t-d))/(2*d)).ravel()); me.update(); bl.pon(s.so,sum([s.cuadro(p['U'],p['Y0']+p['d']*p['v']*t,.42,.70,.006) for p in s.P],[]))
class Trafico:
    """autos: dict(U=carril, Y=funcion(t), d=+1|-1, tipo='sedan'|'cupe', c=0..4). Faros, luces traseras y su reflejo en mojado"""
    PIN=[(.007,.008,.009),(.16,.20,.185),(.10,.022,.014),(.20,.19,.16),(.035,.05,.065)]
    def __init__(s,A,dur,cam,HC,altura=None,desvio=None,mojado=True):
        s.A=A; s.cam=cam; s.HC=HC; s.al=altura or (lambda Y:Y*0.); s.de=desvio or (lambda Y:Y*0.); com=[bl.mat('vid',(.002,.002,.002),.03),bl.mat('cro',(.45,.46,.45),.2,1.),bl.mat('lla',(.012,.012,.012),.75),bl.mat('cal',(1.,.05,.012),emi=3.2),bl.mat('far',(1.,.86,.62),emi=26.),bl.mat('pla',(.35,.33,.24),.5),bl.mat('neg',(.008,.008,.008),.6),bl.mat('int',(1.,.30,.03),emi=1.3)]; M={}
        for i,a in enumerate(A):
            k=(a['tipo'],a['c'])
            if k not in M: M[k]=Auto(a['tipo']).malla(bl.bpy,'auto%s%d'%k,[bl.mat('pin%d'%a['c'],s.PIN[a['c']],.34,laca=.8)]+com)
            o=bl.bpy.data.objects.new('auto%d'%i,M[k]); bl.col.objects.link(o); bl.claves(o,lambda t,a=a:s.pose(a,t),dur)
        s.so=bl.mancha('sombras_a',len(A)); s.ch=bl.mancha('charcos',len(A),((1.,.78,.50),.17)); s.f=lambda d:[a for a in A if a['d']==d]; s.r=bl.mancha('rojos',max(1,2*len(s.f(1))),((1.,.055,.012),.42),True) if mojado and s.f(1) else None; s.b=bl.mancha('blancos',2*len(s.f(-1)),((1.,.80,.52),1.),True) if mojado and s.f(-1) else None; bl.AL_CUADRO.append(s.mueve)
    def pose(s,a,t): Y=float(a['Y'](t)); g=float(s.al(np.array(Y+.5))-s.al(np.array(Y-.5))); h=float(s.de(np.array(Y+.5))-s.de(np.array(Y-.5))); return (a['U']+float(s.de(np.array(Y))),Y,float(s.al(np.array(Y)))+.012),(math.degrees(math.atan(g))*a['d'],0,(0 if a['d']>0 else 180)-math.degrees(math.atan(h)))
    def refl(s,t,d,h,an,la):
        c=[]; cy=float(s.cam(t))
        for a in s.f(d):
            Y=float(a['Y'](t))-2.32; D=max(Y-cy,6.); k=s.HC/(s.HC+h); yr=cy+D*k; l=la*(.55+D/60.)
            for sx in (-.6,.6): X=(a['U']+sx+float(s.de(np.array(Y))))*k; c+=[(X*((yr+j*l-cy)/(yr-cy))+i*an,yr+j*l,float(s.al(np.array(yr+j*l)))+.014) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        return c
    def mueve(s,t):
        q=lambda U,Y,a,b,dz:[(U+i*a+float(s.de(np.array(Y+j*b))),Y+j*b,float(s.al(np.array(Y+j*b)))+dz) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]; bl.pon(s.so,sum([q(a['U'],float(a['Y'](t)),1.35,3.1,.008) for a in s.A],[])); bl.pon(s.ch,sum([q(a['U'],float(a['Y'](t))+a['d']*8.2,2.6 if a['d']<0 else 2.,6.4,.010) for a in s.A],[]))
        if s.r: bl.pon(s.r,s.refl(t,1,.67,.20,3.9))
        if s.b: bl.pon(s.b,s.refl(t,-1,.66,.20,3.6))
