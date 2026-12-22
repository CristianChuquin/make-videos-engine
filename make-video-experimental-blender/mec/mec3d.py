"""mec3d — motor de objetos y mecanismos en Blender (módulo bpy, Cycles). Unidades: METROS reales, f reales, eje Z arriba. Todo es función pura de t.
Cada pieza responde a mandos por cuadro:  P(obj, acento=0-1, ac2=0-1, malla=0-1, fan=0-1, rim=0-1, brillo=, barr=1, bar=z)
  acento/ac2 = tiñe de naranja/turquesa · malla = alambre · fan = se desvanece · rim = conserva solo el borde (rayos X) · bar = barrido: lo que está por encima de z desaparece"""
import bpy,bmesh,sys,os,json,time,math,numpy as np,warnings; warnings.filterwarnings('ignore')
from mathutils import Matrix,Vector,Quaternion; from scipy.interpolate import PchipInterpolator,CubicSpline
E=os.environ.get; FPS=30; HD=os.path.dirname(os.path.abspath(__file__))
def srgb(h): h=h.lstrip('#'); c=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
ss=lambda a,b,x: (lambda u:u*u*(3-2*u))(np.clip((np.asarray(x,float)-a)/(np.subtract(b,a)+1e-9),0,1))
def pulso(t,a,b,e=.35): return float(ss(a,a+e,t)*(1-ss(b-e,b,t)))            # 0→1→0 entre a y b
lerp=lambda a,b,k: a+(b-a)*k
AC,AC2='#ff8a1e','#35d6c0'                                                      # acentos: lo que se explica · agua o respuesta
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; COL=sc.collection
sc.unit_settings.system='METRIC'
# ───────────── materiales ─────────────
def _at(nt,n,ty='OBJECT'): a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_type=ty; a.attribute_name=n; return a.outputs['Fac']
def _m(nt,op,a,b=None,cl=False,c=None):
    n=nt.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=cl
    for i,x in enumerate((a,b,c)):
        if x is None: continue
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: nt.links.new(x,n.inputs[i])
    return n.outputs[0]
def _mix(nt,f,a,b):
    n=nt.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; I=[s for s in n.inputs if s.type=='RGBA']
    for s,x in ((n.inputs[0],f),(I[0],a),(I[1],b)):
        if isinstance(x,(int,float)): s.default_value=x
        elif isinstance(x,(tuple,list,np.ndarray)): s.default_value=(*[float(v) for v in x[:3]],1)
        else: nt.links.new(x,s)
    return [s for s in n.outputs if s.type=='RGBA'][0]
def mat(nombre,col='#6f8794',rough=.45,metal=0.,coat=0.,spec=.5,sheen=0.,sss=0.,sssr=(1,.6,.4),ssss=.01,trans=0.,ior=1.45,bump=None,var=0.,colf=None,rugf=None,emis=0.,aniso=0.,uv=False,vcol=False,mandos=True,alfa=1.,delgado=False):
    """bump=(escala, fuerza, tipo) tipo: 'ruido'|'cepillo'|'tela'|'piel'|'concreto'. colf(nt)->socket de color. vcol: color por vértice 'Col'"""
    M=bpy.data.materials.new(nombre); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; I=b.inputs; L=nt.links.new; N=nt.nodes.new; out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
    I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.06; I['Specular IOR Level'].default_value=spec; I['Sheen Weight'].default_value=sheen; I['Sheen Roughness'].default_value=.4; I['Transmission Weight'].default_value=trans; I['IOR'].default_value=ior; I['Anisotropic'].default_value=aniso; I['Alpha'].default_value=alfa
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=sssr; I['Subsurface Scale'].default_value=ssss
    tc=N('ShaderNodeTexCoord'); co=tc.outputs['UV' if uv else 'Object']
    c=tuple(srgb(col)) if colf is None else colf(nt)
    if vcol: v=N('ShaderNodeVertexColor'); v.layer_name='Col'; c=v.outputs[0]
    if var: n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; n.inputs['Detail'].default_value=5; L(co,n.inputs['Vector']); k=_m(nt,'MULTIPLY_ADD',n.outputs[0],var*2,c=1-var); h=N('ShaderNodeHueSaturation'); L(k,h.inputs['Value']); (L(c,h.inputs['Color']) if not isinstance(c,tuple) else setattr(h.inputs['Color'],'default_value',(*c,1))); c=h.outputs[0]
    if bump:
        es,fu,ty=bump; bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=fu; bp.inputs['Distance'].default_value=.001
        if ty=='cepillo': mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(es*.02,es*.02,es); L(co,mp.inputs[0]); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=3; L(mp.outputs[0],n.inputs['Vector']); h=n.outputs[0]
        elif ty=='tela':
            w=[]
            for dr in ('X','Y'): q=N('ShaderNodeTexWave'); q.bands_direction=dr; q.inputs['Scale'].default_value=es; q.inputs['Distortion'].default_value=.6; q.inputs['Detail'].default_value=1; L(co,q.inputs['Vector']); w.append(q.outputs[1])
            h=_m(nt,'MULTIPLY',w[0],w[1])
        elif ty=='concreto': n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=es; n.inputs['Detail'].default_value=12; n.inputs['Roughness'].default_value=.7; L(co,n.inputs['Vector']); v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=es*.6; L(co,v.inputs['Vector']); p=_m(nt,'LESS_THAN',v.outputs[0],.16); h=_m(nt,'SUBTRACT',n.outputs[0],_m(nt,'MULTIPLY',p,.5)); bp.inputs['Distance'].default_value=.004
        else: n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=es; n.inputs['Detail'].default_value=6 if ty=='ruido' else 2; L(co,n.inputs['Vector']); h=n.outputs[0]
        L(h,bp.inputs['Height']); L(bp.outputs[0],I['Normal'])
        if rugf: L(_m(nt,'MULTIPLY_ADD',h,rugf,c=rough-rugf*.5,cl=True),I['Roughness'])
    # malla (también como pase AOV 'malla')
    wf=N('ShaderNodeWireframe'); wf.use_pixel_size=True; wf.inputs[0].default_value=float(E('WF','1.0'))
    ao=N('ShaderNodeOutputAOV'); ao.aov_name='malla'; L(wf.outputs[0],ao.inputs['Value'])
    if not mandos:
        (L(c,I['Base Color']) if not isinstance(c,tuple) else setattr(I['Base Color'],'default_value',(*c,1)))
        if emis: (L(c,I['Emission Color']) if not isinstance(c,tuple) else setattr(I['Emission Color'],'default_value',(*c,1))); I['Emission Strength'].default_value=emis
        return M
    a1,a2,ma,fa,ri,br=[_at(nt,k) for k in ('acento','ac2','malla','fan','rim','brillo')]
    c=_mix(nt,a1,c,srgb(AC)); c=_mix(nt,a2,c,srgb(AC2))
    geo=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'],sp.inputs[0]); z=sp.outputs[2]
    ba,bz=_at(nt,'barr'),_at(nt,'bar'); dz=_m(nt,'SUBTRACT',z,bz)                       # >0: ya barrido
    corte=_m(nt,'MULTIPLY',ba,_m(nt,'GREATER_THAN',dz,0.)); filo=_m(nt,'MULTIPLY',ba,_m(nt,'SMOOTH_MIN',1.,_m(nt,'MAXIMUM',_m(nt,'MULTIPLY_ADD',dz,70.,c=1.),0.),c=.1)); aM=_m(nt,'MULTIPLY',ba,_m(nt,'MULTIPLY_ADD',dz,4.,c=1.,cl=True))
    ma=_m(nt,'MAXIMUM',ma,aM); hil=_m(nt,'MULTIPLY',wf.outputs[0],ma)
    c=_mix(nt,_m(nt,'MULTIPLY',ma,.75),c,srgb('#22363f')); L(c,I['Base Color'])
    em=_mix(nt,_m(nt,'GREATER_THAN',hil,.02),c,srgb('#8fc4d2')); em=_mix(nt,_m(nt,'MINIMUM',filo,1.),em,srgb(AC)); L(em,I['Emission Color'])
    L(_m(nt,'ADD',_m(nt,'ADD',_m(nt,'ADD',_m(nt,'MULTIPLY',hil,.55),_m(nt,'MULTIPLY',filo,2.2)),br),emis),I['Emission Strength'])
    lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; borde=_m(nt,'POWER',lw.outputs[1],2.2)
    op=_m(nt,'ADD',_m(nt,'SUBTRACT',1.,fa),_m(nt,'MULTIPLY',fa,_m(nt,'MULTIPLY',ri,borde))); op=_m(nt,'MULTIPLY',op,_m(nt,'SUBTRACT',1.,corte),cl=True)
    tr=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); L(op,mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(b.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs['Surface']); return M
_pv={}
def P(o,**k):
    """mandos de una pieza (o lista de piezas)"""
    if isinstance(o,(list,tuple)): [P(x,**k) for x in o]; return
    d=_pv.setdefault(o.name,{}); ch=False
    for a,v in k.items():
        v=float(v)
        if d.get(a)!=v: d[a]=v; o[a]=v; ch=True
    if ch: h=d.get('fan',0)>=.995 and d.get('rim',0)<=.01; o.hide_render=h; o.update_tag()
def ver(o,si):
    if isinstance(o,(list,tuple)): [ver(x,si) for x in o]; return
    if o.hide_render==bool(si): o.hide_render=not si
# ───────────── mallas ─────────────
def obj(nombre,V,F,m,ang=32,uv=None,vc=None,padre=None,suave=True):
    """F: lista de caras o arreglo (n,3|4). uv/vc por vértice"""
    me=bpy.data.meshes.new(nombre); me.from_pydata(np.asarray(V,float).tolist(),[],F.tolist() if isinstance(F,np.ndarray) else [list(map(int,f)) for f in F]); me.update()
    if uv is not None: l=np.zeros(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',l); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,np.float32)[l].ravel())
    if vc is not None: me.color_attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[vc,np.ones(len(vc))].astype(np.float32).ravel())
    if suave:
        me.shade_smooth()
        if ang and ang<180: me.set_sharp_from_angle(angle=math.radians(ang))
    me.materials.append(m); o=bpy.data.objects.new(nombre,me); COL.objects.link(o); o.rotation_mode='QUATERNION'
    if padre: o.parent=padre
    return o
def une(L): V=[];F=[];n=0; [(V.append(np.asarray(v,float)),F.extend([[i+k for i in f] for f in (fc.tolist() if isinstance(fc,np.ndarray) else fc)]),) or None for v,fc,k in _off(L)]; return np.vstack(V),F
def _off(L):
    n=0
    for v,f in L: yield v,f,n; n+=len(v)
def redondea(P,r,k=5):
    """redondea las esquinas de una poligonal (r único o lista)"""
    P=[np.array(p,float) for p in P]; o=[P[0]]
    for i in range(1,len(P)-1):
        ri=r[i] if hasattr(r,'__len__') else r; a,b,c=P[i-1],P[i],P[i+1]; u,v=a-b,c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); d=min(ri,lu*.48,lv*.48)
        if d<1e-6: o.append(b); continue
        p,q=b+u/lu*d,b+v/lv*d
        for s in np.linspace(0,1,k+1): o.append((1-s)**2*p+2*s*(1-s)*b+s*s*q)
    o.append(P[-1]); return np.array(o)
def torno(perfil,n=96,cerrado=False,arco=6.283185307,eje='Y'):
    """gira un perfil [(r,y)…] alrededor del eje Y (o Z)"""
    p=np.array(perfil,float); full=abs(arco-2*math.pi)<1e-6; m=n if full else n+1; a=np.linspace(0,arco,m,endpoint=not full); k=len(p)
    V=np.stack([np.outer(np.cos(a),p[:,0]),np.repeat(p[None,:,1],m,0),np.outer(np.sin(a),p[:,0])],-1).reshape(-1,3); F=[]
    for i in range(n):
        j=(i+1)%m
        for q in range(k if cerrado else k-1): r=(q+1)%k; F.append([i*k+q,i*k+r,j*k+r,j*k+q])
    if eje=='Z': V=V[:,[0,2,1]]*np.array([1,1,1]); F=[f[::-1] for f in F]
    return V,F
def curva(P,k=12):
    """camino suave que pasa por los puntos"""
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5)]; n=(len(P)-1)*k+1; return CubicSpline(d,P,bc_type='natural')(np.linspace(0,d[-1],n))
def marco(C,cerr=False):
    T=np.gradient(C,axis=0) if not cerr else np.roll(C,-1,0)-np.roll(C,1,0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-12; n=np.cross(T[0],[0,0,1.]); n=n if np.linalg.norm(n)>.1 else np.cross(T[0],[0,1.,0]); n/=np.linalg.norm(n); N=[n]
    for i in range(1,len(C)): n=N[-1]-T[i]*np.dot(N[-1],T[i]); N.append(n/np.linalg.norm(n))
    N=np.array(N); return T,N,np.cross(T,N)
def tubo(C,r,n=16,tapas=True,cerr=False):
    C=np.asarray(C,float); T,N,B=marco(C,cerr); a=np.linspace(0,2*math.pi,n,endpoint=False); r=np.broadcast_to(r,(len(C),)); V=(C[:,None]+(N[:,None]*np.cos(a)[None,:,None]+B[:,None]*np.sin(a)[None,:,None])*r[:,None,None]).reshape(-1,3); m=len(C); F=[[i*n+j,i*n+(j+1)%n,((i+1)%m)*n+(j+1)%n,((i+1)%m)*n+j] for i in range(m if cerr else m-1) for j in range(n)]
    if tapas and not cerr: F+=[list(range(n))[::-1],[(m-1)*n+j for j in range(n)]]
    return V,F
def helice(p0,p1,R,vueltas,k=22,plano=.9):
    """eje de un resorte entre p0 y p1, con extremos apoyados"""
    p0,p1=np.array(p0,float),np.array(p1,float); L=np.linalg.norm(p1-p0); z=(p1-p0)/L; x=np.cross(z,[0,1.,0.]); x/=np.linalg.norm(x); y=np.cross(z,x); n=int(vueltas*k); u=np.linspace(0,vueltas,n+1); h=np.interp(u,[0,plano,vueltas-plano,vueltas],[0,.035,.965,1])*L; a=2*math.pi*u; return p0+h[:,None]*z+R*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y)
def caja(dx,dy,dz,b=.004,seg=3):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); [setattr(v,'co',Vector((v.co.x*dx,v.co.y*dy,v.co.z*dz))) for v in bm.verts]
    if b: bmesh.ops.bevel(bm,geom=list(bm.edges),offset=b,segments=seg,profile=.5,affect='EDGES')
    bm.verts.index_update(); V=np.array([v.co for v in bm.verts]); F=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); return V,F
def placa(fuera,huecos=(),h=.004,bis=.0008,res=2):
    """contorno 2D (x,y) con huecos → sólido de espesor h centrado en z=0, con bisel"""
    c=bpy.data.curves.new('p','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=h/2-bis; c.bevel_depth=bis; c.bevel_resolution=res; c.offset=-bis
    for q in (fuera,*huecos): s=c.splines.new('POLY'); s.points.add(len(q)-1); s.points.foreach_set('co',np.c_[np.asarray(q,float)[:,:2],np.zeros(len(q)),np.ones(len(q))].astype(np.float32).ravel()); s.use_cyclic_u=True
    o=bpy.data.objects.new('p',c); COL.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V=np.array([v.co for v in me.vertices]); F=[list(p.vertices) for p in me.polygons]; q=np.asarray(fuera,float)[:,:2]; V[:,:2]=V[:,:2].clip(q.min(0),q.max(0)); bpy.data.objects.remove(o); bpy.data.curves.remove(c); bpy.data.meshes.remove(me); return V,F
def barra(poly,h,bis=.004,k=4):
    """perfil cerrado (x,y) extruido en z con extremos redondeados; sirve para perfiles con puntas donde placa() falla"""
    P=np.asarray(poly,float)[:,:2]; c=P.mean(0); n=len(P); L=np.abs(P-c).max(); a=np.linspace(0,math.pi/2,k+1); cp=[(-h/2+bis*(1-math.sin(x)),1-bis/L*(1-math.cos(x))) for x in a[::-1]]; cp=[(-h/2+bis*(1-math.cos(x)),1-bis/L*(1-math.sin(x))) for x in a]+[(h/2-bis*(1-math.cos(x)),1-bis/L*(1-math.sin(x))) for x in a[::-1]]; V=np.vstack([np.c_[c+(P-c)*f,np.full(n,z)] for z,f in cp]); m=len(cp); F=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(m-1) for j in range(n)]; return V,F+[list(range(n))[::-1],[(m-1)*n+j for j in range(n)]]
def circ(r,n=48,c=(0,0),a0=0.): a=np.linspace(0,2*math.pi,n,endpoint=False)+a0; return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)]
def rect(w,h,r=.01,k=6,c=(0,0)):
    o=[]
    for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for a in np.radians(np.linspace(a0,a0+90,k+1)): o.append((c[0]+sx*(w/2-r)+r*math.cos(a),c[1]+sy*(h/2-r)+r*math.sin(a)))
    return np.array(o)
def rot(V,eje,g): a=math.radians(g); c,s=math.cos(a),math.sin(a); R={'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,-s],[0,1,0],[s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[eje]; return np.asarray(V)@np.array(R).T
def mueve(VF,d=(0,0,0),e=None,g=0): V,F=VF; V=rot(V,e,g) if e else np.asarray(V,float); return V+np.array(d),F
def tornillo(d=.008,h=.005,arandela=True):
    L=[mueve(placa(circ(d,6),(),h,.0006),(0,0,h/2+.001))]
    if arandela: L.append(mueve(placa(circ(d*1.5,28),(),.0014,.0003),(0,0,.0007)))
    return une(L)
def engranaje(Z,m,ancho=.01,ap=20,huecos=True,hueco=.0,k=7):
    """engranaje recto de perfil de evolvente: Z dientes, módulo m (m)"""
    rp=Z*m/2; ra=rp+m; rf=rp-1.25*m; rb=rp*math.cos(math.radians(ap)); inv=lambda a: math.tan(a)-a; mid=math.pi/2/Z+inv(math.radians(ap)); pts=[]
    for z in range(Z):
        th=2*math.pi*z/Z; R=np.linspace(max(rb,rf),ra,k); fl=[mid-inv(math.acos(min(1,rb/r))) for r in R]; pts+=[(rf*math.cos(th-mid*1.05),rf*math.sin(th-mid*1.05))]+[(r*math.cos(th-f),r*math.sin(th-f)) for r,f in zip(R,fl)]+[(r*math.cos(th+f),r*math.sin(th+f)) for r,f in zip(R[::-1],fl[::-1])]+[(rf*math.cos(th+mid*1.05),rf*math.sin(th+mid*1.05))]
    H=[circ(hueco or rp*.18,40)]+([circ(rp*.17,28,(rp*.55*math.cos(a),rp*.55*math.sin(a))) for a in np.arange(5)*2*math.pi/5] if huecos and Z>20 else []); return placa(np.array(pts),H,ancho,m*.12)
def banda(c1,r1,c2,r2,ancho,esp,n=260,costillas=5):
    """correa abierta entre dos poleas (centros en x,z; ejes en Y). Devuelve (V,F,uv,largo); uv.x = metros a lo largo"""
    c1,c2=np.array(c1,float),np.array(c2,float); d=np.linalg.norm(c2-c1); u=(c2-c1)/d; b=math.asin((r1-r2)/d); w=np.array([-u[1],u[0]]); D=lambda a: np.cos(a)*u+np.sin(a)*w; p=math.pi/2-b; q1=np.linspace(p,2*math.pi-p,n//2); q2=np.linspace(-p,p,n//4); C=[c1+r1*D(a) for a in q1]; A=c1+r1*D(2*math.pi-p); B=c2+r2*D(-p); C+=[A+(B-A)*s for s in np.linspace(0,1,n//8)[1:-1]]; C+=[c2+r2*D(a) for a in q2]; A=c2+r2*D(p); B=c1+r1*D(p); C+=[A+(B-A)*s for s in np.linspace(0,1,n//8)[1:-1]]; C=np.array(C); T=np.roll(C,-1,0)-np.roll(C,1,0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[T[:,1],-T[:,0]]; N*=np.sign((N[0]*(C[0]-c1)).sum()); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; Lg=s[-1]+np.linalg.norm(C[0]-C[-1])
    y=np.linspace(-ancho/2,ancho/2,costillas*2+1); sec=[(yy,-esp*(.5 if i%2 else 0)) for i,yy in enumerate(y)]+[(ancho/2,esp),(-ancho/2,esp)]; k=len(sec); C2=np.vstack([C,C[:1]]); N2=np.vstack([N,N[:1]]); s2=np.r_[s,Lg]; V=[];UV=[]
    for c,nn,sv in zip(C2,N2,s2):
        for yy,o in sec: V.append((c[0]+nn[0]*o,yy,c[1]+nn[1]*o)); UV.append((sv,yy))
    m=len(C2); return np.array(V),[[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j] for i in range(m-1) for j in range(k)],np.array(UV),Lg
def perforado(R,y0,y1,paso=.02,rh=.0022,esp=.0008,rel=.0):
    """cilindro con agujeros reales (celda cuadrada con agujero de 8 lados), eje Y"""
    nu=int(round(2*math.pi*R/paso)); nv=int(round((y1-y0)/paso)); du,dv=2*math.pi*R/nu,(y1-y0)/nv; k=16; a=np.arange(k)*2*math.pi/k; sq=np.array([(np.clip(1.4142*math.cos(x),-1,1),np.clip(1.4142*math.sin(x),-1,1)) for x in a])/2; ho=np.c_[np.cos(a),np.sin(a)]*rh; V=[];F=[];n=0
    for i in range(nu):
        for j in range(nv):
            sh=.5*(j%2); c=((i+.5+sh)*du,y0+(j+.5)*dv); A=sq*[du,dv]+c; B=ho+c; mid=(ho*1.9)+c; q=np.vstack([A,mid,B]); rr=np.r_[np.full(k,R),np.full(k,R+rel*.6),np.full(k,R+rel)]; th=q[:,0]/R; V.append(np.c_[rr*np.cos(th),q[:,1],rr*np.sin(th)]); F+=[[n+r*k+x,n+r*k+(x+1)%k,n+(r+1)*k+(x+1)%k,n+(r+1)*k+x] for r in (0,1) for x in range(k)]; n+=3*k
    return np.vstack(V),F
def solidifica(o,e,off=0.): m=o.modifiers.new('s','SOLIDIFY'); m.thickness=e; m.offset=off; return o
def suaviza(o,n=1): m=o.modifiers.new('d','SUBSURF'); m.levels=m.render_levels=n; return o
def pos(o,V): o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); o.data.update()
def vacio(n,padre=None): o=bpy.data.objects.new(n,None); COL.objects.link(o); o.rotation_mode='QUATERNION'; o.parent=padre; return o
def copia(o,n,padre=None): q=bpy.data.objects.new(n,o.data); COL.objects.link(q); q.rotation_mode='QUATERNION'; q.parent=padre; return q
def Ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,-s],[0,1,0],[s,0,c]])       # giro antihorario visto desde el frente (−Y)
def Rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def hacia(d,arr='Z'): return np.array(Vector(d).to_track_quat(arr,'Y' if arr!='Y' else 'Z').to_matrix())
MB=dict(fase=0,m={}); _fijo={}
def mtx(o,d=(0,0,0),R=None,s=1.):
    """coloca una pieza (respecto a su padre). El motor la llama tres veces por cuadro para el desenfoque de movimiento"""
    q=Quaternion() if R is None else Matrix(np.asarray(R).tolist()).to_quaternion(); MB['m'].setdefault(o.name,{})[MB['fase']]=(o,tuple(float(x) for x in d),q,(s,)*3 if np.isscalar(s) else tuple(s))
quieto=lambda: MB['fase']!=0                                                              # True en las llamadas auxiliares: no recalcules mallas
# ───────────── luz, fondo, cámara ─────────────
def area(p,a,sx,sy,W,col='#ffffff',cam=False,padre=None):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=W; l.color=srgb(col); o=bpy.data.objects.new('luz',l); o.location=p; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(a)-Vector(p)).to_track_quat('-Z','Y'); COL.objects.link(o); o.visible_camera=cam; o.parent=padre; return o
def foco(p,a,W,col='#ffffff',ang=40,rad=.05,ble=.6): l=bpy.data.lights.new('s','SPOT'); l.energy=W; l.color=srgb(col); l.spot_size=math.radians(ang); l.spot_blend=ble; l.shadow_soft_size=rad; o=bpy.data.objects.new('foco',l); o.location=p; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(a)-Vector(p)).to_track_quat('-Z','Y'); COL.objects.link(o); return o
def mundo(hdri='studio',f=.35,giro=0.,fondo=('#0a141b','#1b2f3a','#060b10'),ver=False,sat=1.):
    """hdri incluido en Blender (CC0): studio interior city courtyard forest sunrise sunset night. fondo=(borde alto, centro, abajo): solo lo ve la cámara"""
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; N,L=nt.nodes.new,nt.links.new; bg=nt.nodes['Background']; en=N('ShaderNodeTexEnvironment'); D=os.path.join(bpy.utils.resource_path('LOCAL'),'datafiles','studiolights','world',hdri+'.exr'); en.image=bpy.data.images.load(D); tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2]=math.radians(giro); L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],en.inputs[0]); hs=N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; L(en.outputs[0],hs.inputs['Color']); L(hs.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=f
    if ver: return w
    b2=N('ShaderNodeBackground'); se=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Window'],se.inputs[0]); dx=_m(nt,'SUBTRACT',se.outputs[0],.5); dy=_m(nt,'SUBTRACT',se.outputs[1],.56); r=_m(nt,'SQRT',_m(nt,'ADD',_m(nt,'MULTIPLY',dx,dx),_m(nt,'MULTIPLY',dy,_m(nt,'MULTIPLY',dy,.9)))); k=_m(nt,'SUBTRACT',1.,_m(nt,'DIVIDE',r,.62),cl=True); k=_m(nt,'POWER',k,1.5); c=_mix(nt,k,_mix(nt,se.outputs[1],srgb(fondo[2]),srgb(fondo[0])),srgb(fondo[1])); L(c,b2.inputs[0]); lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixShader'); L(lp.outputs['Is Camera Ray'],mx.inputs[0]); L(bg.outputs[0],mx.inputs[1]); L(b2.outputs[0],mx.inputs[2]); L(mx.outputs[0],nt.nodes['World Output'].inputs[0]); return w
def suelo(R=3.,col='#18262e',rough=.62,z=0.):
    """piso de estudio que se funde con el fondo"""
    M=bpy.data.materials.new('suelo'); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*srgb(col),1); b.inputs['Roughness'].default_value=rough; N,L=nt.nodes.new,nt.links.new; g=N('ShaderNodeNewGeometry'); ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; L(g.outputs['Position'],ln.inputs[0]); k=_m(nt,'MULTIPLY',_at(nt,'visible'),_m(nt,'POWER',_m(nt,'SUBTRACT',1.,_m(nt,'DIVIDE',ln.outputs['Value'],R),cl=True),1.4)); t=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); L(k,mx.inputs[0]); L(t.outputs[0],mx.inputs[1]); L(b.outputs[0],mx.inputs[2]); L(mx.outputs[0],[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); V,F=torno([(1e-4,z),(R*.3,z),(R*.7,z),(R,z)],96,eje='Z'); o=obj('suelo',V,F,M); o['visible']=1.; return o
def estudio(c=(0,0,.45),R=.6,k=1.,hdri=.35):
    """caja de luz de producto para un objeto de radio R en c: principal fría arriba-izquierda, contraluz cian, borde cálido tenue y cenital"""
    c=np.array(c,float); S=lambda *v: tuple(c+np.array(v)*R); e=R*R*k; mundo('studio',hdri); return [area(S(-2.6,-2.8,2.8),c,2.4*R,2.0*R,210*e,'#eef6ff'),area(S(2.9,2.2,1.6),c,1.0*R,3.0*R,150*e,'#c4e2f4'),area(S(-2.4,2.6,1.0),c,.7*R,2.6*R,120*e,'#d3e8f6'),area(S(.2,-.2,3.4),c,2.4*R,2.4*R,110*e,'#ffffff'),area(S(2.8,-2.2,.2),c,1.2*R,1.6*R,42*e,'#ffd9b0')]
class Cam:
    """llaves [t, posición, objetivo, foco|None, focal mm, f]. Un corte = otra Cam. Movimiento continuo, con respiración mínima"""
    n=0
    def __init__(s,K,mano=.0022,semilla=3):
        if not Cam.n: s.c=bpy.data.cameras.new('cam'); Cam.o=bpy.data.objects.new('cam',s.c); COL.objects.link(Cam.o); sc.camera=Cam.o; Cam.o.rotation_mode='QUATERNION'; s.c.sensor_width=36; s.c.clip_start=.0005; s.c.clip_end=200; s.c.dof.use_dof=True; Cam.c=s.c
        Cam.n+=1; kt=[k[0] for k in K]; f=lambda i,g=lambda x:x: (lambda y: (PchipInterpolator(kt,y) if len(K)>1 else (lambda t:y[0])))(np.array([g(k[i]) for k in K],float)); s.p,s.a=f(1),f(2); s.f=PchipInterpolator(kt,np.array([k[3] if k[3] is not None else k[2] for k in K],float)) if len(K)>1 else (lambda t:np.array(K[0][3] if K[0][3] is not None else K[0][2],float)); s.l,s.st=f(4,math.log),f(5,math.log); s.t0,s.t1=kt[0],kt[-1]; s.mano=mano; r=np.random.RandomState(semilla); s.w=r.uniform(.05,.23,(3,6)); s.q=r.uniform(0,6.28,(3,6))
    def __call__(s,t,extra=None):
        u=min(max(t,s.t0),s.t1); p,a=np.array(s.p(u)),np.array(s.a(u)); d=np.linalg.norm(a-p); n=np.sin(6.283*s.w*t+s.q).sum(0)/3*s.mano*d; p=p+n[:3]; a=a+n[3:]
        if extra is not None: p=p+extra[0]; a=a+extra[1]
        Q=(Vector(a)-Vector(p)).to_track_quat('-Z','Y'); L=math.exp(float(s.l(u))); R=np.array(Q.to_matrix())
        s.P,s.R,s.L=p,R,L
        if MB['fase']==0: Cam.c.lens=L; Cam.c.dof.focus_distance=max(.001,float((np.array(s.f(u))-p)@-R[:,2])); Cam.c.dof.aperture_fstop=math.exp(float(s.st(u)))
        MB['m'].setdefault('cam',{})[MB['fase']]=(Cam.o,tuple(p),Q,(1,1,1)); return s
    def pj(s,x): c=(np.asarray(x,float)-s.P)@s.R; z=max(1e-5,-c[2]); return [float(960+c[0]/z*s.L/36*1920),float(540-c[1]/z*s.L/36*1920),float(-c[2])]
# ───────────── render ─────────────
sc.render.engine='CYCLES'; cy=sc.cycles; DEV=E('DEV','CPU'); cy.device='CPU' if DEV=='CPU' else 'GPU'; cy.samples=int(E('SPP','4')); cy.use_adaptive_sampling=False; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_prefilter=E('DP','FAST'); cy.denoising_quality=E('DQ','HIGH'); cy.max_bounces=6; cy.diffuse_bounces=int(E('DB','2')); cy.glossy_bounces=3; cy.transmission_bounces=6; cy.transparent_max_bounces=24; cy.caustics_reflective=cy.caustics_refractive=False; cy.sample_clamp_indirect=4; cy.sample_clamp_direct=40; cy.blur_glossy=.5
R_=sc.render; R_.use_persistent_data=True; R_.resolution_x=1920; R_.resolution_y=1080; R_.resolution_percentage=int(E('PC','100')); R_.threads_mode='FIXED'; R_.threads=int(E('TH','2')); OBT=float(E('OBT','.5')); R_.use_motion_blur=OBT>0; R_.motion_blur_shutter=1.; vl=sc.view_layers[0]; a_=vl.aovs.add(); a_.name='malla'; a_.type='VALUE'
I_=R_.image_settings; I_.media_type='MULTI_LAYER_IMAGE'; I_.file_format='OPEN_EXR_MULTILAYER'; I_.color_depth='16'; I_.exr_codec='DWAA'; bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
def pases(): vl.use_pass_diffuse_color=True; vl.use_pass_glossy_direct=True; vl.use_pass_normal=True   # para la revelación por capas
if DEV!='CPU':
    pf=bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type=DEV; pf.get_devices(); on=[]
    for d in pf.devices: d.use=d.type==DEV; on+=[d.name] if d.use else []
    print('DISPOSITIVO',DEV,on,flush=True); assert on,'sin GPU '+DEV; cy.denoising_use_gpu=True
def aplica():
    """escribe las posiciones del cuadro; con obturador, dos llaves por pieza que se mueve (180° = .5)"""
    for n,d in MB['m'].items():
        o,p,q,s=d[0]; mv=OBT>0 and -1 in d and 1 in d and (max(abs(a-b) for a,b in zip(d[-1][1]+d[-1][3],d[1][1]+d[1][3]))>1e-6 or abs(d[-1][2].dot(d[1][2]))<1-1e-9)
        if not mv:
            if o.animation_data: o.animation_data_clear()
            o.location=p; o.rotation_quaternion=q; o.scale=s; continue
        if o.animation_data: o.animation_data_clear()
        for f,k in ((9.5,-1),(10.5,1)):
            _,p,Q,s=d[k]; Q=Q.copy()
            if Q.dot(q)<0: Q.negate()
            o.location=p; o.rotation_quaternion=Q; o.scale=s
            for a in ('location','rotation_quaternion','scale'): o.keyframe_insert(a,frame=f)
def compacta(p,todo):
    import OpenEXR; f=OpenEXR.File(p); ch={}
    for q in f.parts: ch.update({k:v.pixels for k,v in q.channels.items()})
    g=lambda s:[v for k,v in ch.items() if s in k][0]; h=lambda x:np.ascontiguousarray(np.nan_to_num(np.asarray(x,np.float32))[...,:3].clip(0,6e4).astype(np.float16)); o={'RGB':h(g('Combined'))}
    if todo: o['alb.RGB']=h(g('Diffuse Color') if any('Diffuse Color' in k for k in ch) else g('DiffCol')); o['malla.V']=np.ascontiguousarray(np.squeeze(np.asarray(g('malla'),np.float16))); o['bri.RGB']=h(g('Glossy Direct') if any('Glossy Direct' in k for k in ch) else g('GlossDir'))
    del f; OpenEXR.File({'compression':OpenEXR.DWAA_COMPRESSION,'type':OpenEXR.scanlineimage},o).write(p+'.tmp'); os.replace(p+'.tmp',p)
def run(frame,tramos):
    """python3 escena.py <carpeta> <paso> <desfase> · tramos=[(t0,t1),…] que rinde esta escena · FR=segundos sueltos (fotos)"""
    out=sys.argv[1]; st,of=int(sys.argv[2]),int(sys.argv[3]); os.makedirs(out,exist_ok=True); todos=[f for a,b in tramos for f in range(math.ceil(a*FPS-1e-6),math.ceil(b*FPS-1e-6))]; fr=[int(round(float(x)*FPS)) for x in E('FR').split(',')] if E('FR') else [f for i,f in enumerate(todos) if i%st==of]
    for f in fr:
        p=os.path.abspath(f'{out}/f{f:05d}.exr')
        if os.path.exists(p[:-3]+'json') and os.path.getsize(p)>3000 and not E('FR'): continue
        a=time.time(); t=f/FPS; MB['m'].clear()
        if OBT>0:
            for k in (-1,1): MB['fase']=k; frame(t+k*OBT/2/FPS)
        MB['fase']=0; d=frame(t) or {}; aplica(); d['t']=t; b=time.time(); sc.frame_set(10); cy.seed=f; R_.filepath=p; bpy.ops.render.render(write_still=True); compacta(p,d.get('pases')); json.dump(d,open(p[:-3]+'json','w')); print(f'f{f} prep {b-a:.2f} render {time.time()-b:.2f}',flush=True)
