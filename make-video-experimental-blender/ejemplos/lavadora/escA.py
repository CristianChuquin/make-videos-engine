"""escA.py — la lavadora en su lugar real: 0-14,9 s y 143,2-150 s. Mismo modelo, mismos movimientos, luz de tarde."""
import sys,os; _a=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("MEC",os.path.join(_a,"..","..","mec")),_a]
from lavadora import *; from tomas import CA,CZ; from mec3d import _m,_mix
pases(); L=Lav(real=True); ver(L.FUE,False); ver([L.chas],False)
def ladrillo(sx,sy,junta,c1,c2,cj,off=.5,veta=0.):
    def f(nt):
        N,K=nt.nodes.new,nt.links.new; tc=N('ShaderNodeTexCoord'); b=N('ShaderNodeTexBrick'); b.offset=off; b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=sx; b.inputs['Row Height'].default_value=sy; b.inputs['Mortar Size'].default_value=junta; b.inputs['Mortar Smooth'].default_value=.3; K(tc.outputs['UV'],b.inputs['Vector']); b.inputs['Color1'].default_value=(*srgb(c1),1); b.inputs['Color2'].default_value=(*srgb(c2),1); b.inputs['Mortar'].default_value=(*srgb(cj),1); c=b.outputs[0]
        if veta: mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(2.2,34,1); K(tc.outputs['UV'],mp.inputs[0]); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=8; n.inputs['Distortion'].default_value=.8; K(mp.outputs[0],n.inputs['Vector']); h=N('ShaderNodeHueSaturation'); K(_m(nt,'MULTIPLY_ADD',n.outputs[0],veta*2,c=1-veta),h.inputs['Value']); K(c,h.inputs['Color']); c=h.outputs[0]
        bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.002; bp.invert=True; K(b.outputs[1],bp.inputs['Height']); w=N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=7; K(tc.outputs['UV'],w.inputs['Vector']); b2=N('ShaderNodeBump'); b2.inputs['Strength'].default_value=.10; b2.inputs['Distance'].default_value=.004; K(w.outputs[0],b2.inputs['Height']); K(bp.outputs[0],b2.inputs['Normal']); K(b2.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal']); return c
    return f
def plano(n,p,u,v,m,uv=(1,1)): p,u,v=[np.array(x,float) for x in (p,u,v)]; lu,lv=np.linalg.norm(u),np.linalg.norm(v); return obj(n,[p,p+u,p+u+v,p+v],[[0,1,2,3]],m,uv=[(0,0),(lu,0),(lu,lv),(0,lv)])
K=dict(mandos=False)
plano('piso',(-4,-5,-.012),(8,0,0),(0,5.5,0),mat('piso',colf=ladrillo(1.35,.145,.0016,'#b98d5f','#a67a4e','#4c3521',.37,.28),rough=.38,uv=True,**K))
plano('azul',(-4,.36,-.012),(8,0,0),(0,0,1.16),mat('azulejo',colf=ladrillo(.15,.075,.0022,'#8fa79c','#6f8c82','#cfccc2',.5),rough=.10,coat=.6,uv=True,**K)); plano('pared',(-4,.36,1.148),(8,0,0),(0,0,2),mat('yeso','#e9e2d3',.8,bump=(30,.25,'ruido'),**K)); obj('list',*mueve(caja(8,.022,.03,.006),(0,.352,1.155)),mat('roble',colf=ladrillo(3,.5,0.,'#a9794a','#a9794a','#a9794a',.5,.22),rough=.4,**K))
mad=mat('mad',colf=ladrillo(5,.9,.0,'#b07f4e','#b07f4e','#b07f4e',0,.25),rough=.35,uv=True,**K); bl=mat('lacado','#dcdcd6',.38,bump=(14,.06,'ruido'),**K); lat_=mat('laton','#c49a4e',.25,1.,**K)
def tabla(n,dx,dy,dz,c,b=.004): V,F=caja(dx,dy,dz,b); V=np.asarray(V); return obj(n,V+c,F,mad,uv=np.c_[V[:,0],V[:,1]+V[:,2]])
obj('mueble',*une([mueve(caja(1.20,.56,.80,.004),(-.94,.06,.44)),mueve(caja(.565,.02,.74,.004),(-1.24,-.232,.44)),mueve(caja(.565,.02,.74,.004),(-.655,-.232,.44))]),bl); tabla('tapaM',1.24,.62,.036,(-.94,.05,.858),.005); obj('tir',*une([mueve(torno([(.0001,-.022),(.013,-.022),(.013,-.018),(.006,-.014),(.006,0)],24),(x,-.242,.70)) for x in (-.985,-.91)]),lat_)
tabla('repisa',1.7,.20,.028,(.10,.26,1.33)); obj('mens',*une([mueve(caja(.018,.17,.018,.003),(x,.27,1.307)) for x in (-.6,.8)]),lat_)
def toalla(c,w,d,h,col,k=3):
    n=[]; e=h/k
    for i in range(k): n.append(mueve(caja(w*(1-.012*i),d,e*.96,e*.46,5),(0,.004*(i%2),e*(i+.5))))
    V,F=une(n); V=np.asarray(V); V=V+.0022*np.sin(V@np.array([60,41,90])+1)[:,None]+np.array(c); return obj('toa',V,F,mat('t'+col,col,.95,sheen=.6,bump=(1500,1.,'ruido'),**K))
z=.876; r=np.random.RandomState(2)
for h,col in ((.062,'#d8cdb8'),(.055,'#7f9a6a'),(.060,'#efe9dc'),(.050,'#c98a6a')): toalla((-1.18+r.uniform(-.01,.01),.02,z),.30,.36,h,col); z+=h
bot=lambda P,m,c: obj('bot',*mueve(torno(redondea(P,.012),64,eje='Z'),c),m)
bot([(.0001,0),(.042,0),(.044,.02),(.044,.13),(.018,.17),(.018,.19)],mat('fr1','#d9e6df',.15,coat=.5,**K),(-.80,.10,.876)); bot([(.0001,.19),(.022,.19),(.022,.225),(.0001,.225)],lat_,(-.80,.10,.876)); bot([(.0001,0),(.05,0),(.052,.02),(.052,.10),(.05,.105),(.046,.10),(.046,.02),(.0001,.018)],mat('fr2','#c7b59a',.6,**K),(-.66,.02,.876))
for x,h,c in ((-.42,.16,'#e8dfcf'),(-.28,.12,'#8aa79a'),(-.16,.19,'#d7c4a5')): bot([(.0001,0),(.045,0),(.047,.015),(.047,h),(.03,h+.02),(.0001,h+.02)],mat('j'+c,c,.35,coat=.3,**K),(x,.26,1.344))
def planta(c,R0,n,l,sem,an=.05):
    r=np.random.RandomState(sem); V=[];F=[];m=0
    for i in range(n):
        a=r.uniform(0,6.28); e=r.uniform(.35,1.25); L_=l*r.uniform(.6,1.1); s=np.linspace(0,1,14); rr=.01+L_*(np.sin(e)*s+.25*s*s); zz=L_*(np.cos(e)*s*1.15-.55*s*s*np.sin(e)); w=an*L_*np.sin(np.pi*np.minimum(1,s*1.02)**.75)+.0015; T=np.array([-math.sin(a),math.cos(a)])
        for q,(x,y,ww) in enumerate(zip(rr,zz,w)): V+=[(x*math.cos(a)+T[0]*k*ww,x*math.sin(a)+T[1]*k*ww,y+abs(k)*ww*.35) for k in (-1,-.5,0,.5,1)]
        F+=[[m+q*5+j,m+q*5+j+1,m+(q+1)*5+j+1,m+(q+1)*5+j] for q in range(13) for j in range(4)]; m+=70
    return obj('hojas',np.array(V)+np.array(c)+(0,0,R0*1.7),F,mat('hoja','#3f6a3c',.32,var=.4,coat=.3,sss=.25,sssr=(.4,1,.2),ssss=.004,**K),ang=180)
bot([(.0001,0),(.05,0),(.065,.11),(.068,.115),(.062,.115),(.058,.10),(.0001,.098)],mat('mac','#c9775a',.7,**K),(.62,.255,1.344)); planta((.62,.255,1.344),.062,60,.24,3,.09); bot([(.0001,0),(.13,0),(.16,.27),(.165,.28),(.155,.28),(.15,.25),(.0001,.245)],mat('mac2','#d9d2c4',.6,**K),(1.05,.05,-.012)); planta((1.05,.05,-.012),.15,120,.80,8,.032)
ce=[]
for i in range(22): zz=.012+i*.0165; R1=.185+.045*math.sin(i/22*2.4); a=np.linspace(0,2*math.pi,120,endpoint=False); ce.append(tubo(np.c_[(R1+.004*np.cos(30*a+(i%2)*math.pi))*np.cos(a),(R1+.004*np.cos(30*a+(i%2)*math.pi))*np.sin(a),np.full(120,zz)],.0088,7,cerr=True))
CE=np.array([.62,-.28,-.012]); V,F=une(ce); obj('cesto',V+CE,F,mat('mimbre','#a08763',.6,var=.25,**K)); Z=L.rX[60].astype(float)/1e5
for g,(i,c,s) in enumerate(((0,'#b23a55',1.0),(3,'#efe9dc',1.0),(2,'#2c3f63',.95))): a,b=L.P.ran[i]; q=Z[a:b]-Z[a:b].mean(0); q=q*s; f=[x for x in L.P.F.tolist() if a<=x[0]<b]; o=obj('rc',rot(q,'x',70+40*g)*[.95,.95,.55]+CE+(.05*(g-1),.03*g,.40+.03*g),[[k-a for k in x] for x in f],mat('rc'+c,c,.9,sheen=.4,bump=(420,.3,'tela'),uv=True,**K),ang=0,uv=L.P.uv[a:b]); suaviza(o,2)
# ventana a la izquierda: sol de tarde con sombra de marco
w=mundo('interior',.20,200,ver=True,sat=.25); obj('vent',*mueve(rot_:=(rot(placa(rect(6,4,.01),[rect(.62,.95,.01,c=(x,.35)) for x in (-.70,.0,.70)],.05,.002)[0],'y',90),placa(rect(6,4,.01),[rect(.62,.95,.01,c=(x,.35)) for x in (-.70,.0,.70)],.05,.002)[1]),(-3.6,-2.72,1.62)),bl).rotation_quaternion=Quaternion()
sol=bpy.data.lights.new('sol','SUN'); sol.energy=5.6; sol.color=srgb('#ffdcb0'); sol.angle=math.radians(1.1); so=bpy.data.objects.new('sol',sol); COL.objects.link(so); so.rotation_mode='QUATERNION'; so.rotation_quaternion=Vector((3.6,1.95,-1.22)).to_track_quat('-Z','Y'); area((-2.9,-2.2,1.75),(0,0,.6),1.3,1.9,46,'#dbe9ff'); area((1.8,-3.4,2.6),(0,0,.5),2.6,1.8,9,'#f3f0ff'); la=area((0,-.255,.47+.150),(0,-.02,.42),.05,.02,1.5,'#fff7ea'); la.parent=None
C1,C2=Cam(CA),Cam(CZ)
def frame(t):
    L.pon(t,ex=1.,agua=False); c=C1 if t<60 else C2; c(t if t>60 or t<tq else tq)
    if quieto(): return
    P([L.concT,L.conc],fan=0); return dict(pases=(tq-.2<t<30) or (t2-.2<t<t2+1.4),centro=c.pj((0,-.3,.47)),real=1)
if __name__=='__main__': run(frame,[(0,tq+.04),(t2-.15,150)])
