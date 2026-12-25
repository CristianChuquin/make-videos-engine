"""arq3d — motor de ARQUITECTURA sobre mec3d (Blender, Cycles). METROS reales, Z arriba, todo función pura de t.
Materiales escaneados CC0 (pbr) con desgaste, musgo, humedad y charcos con ondas de lluvia · mar, estanques y cascadas · cielo y sol · sillares, arcos, columnas, escaleras, tablas, vigas · vegetación · cámara de arquitectura con verticales rectas.
La niebla, la lluvia que cae y la gradación de color se aplican en revela.py con datos exactos del cuadro (aire(), ver más abajo)."""
from mec3d import *; import mec3d as _m3, glob, re
_l=os.path.join(os.path.dirname(os.path.abspath(__file__)),'mat'); MATS=E('MATS',_l); RND=lambda k: np.random.RandomState(int(k)%2**32)
# ───────────── valores globales animables (nodos Value repartidos por los materiales) ─────────────
_G={}; G_={'t':0.,'mojado':0.,'lluvia':0.,'charco':0.}
def _g(nt,k): n=nt.nodes.new('ShaderNodeValue'); n.outputs[0].default_value=G_[k]; _G.setdefault(k,[]).append(n.outputs[0]); return n.outputs[0]
def clima(**k):
    """clima(t=t, mojado=0-1, lluvia=0-1, charco=0-1): afecta a toda la piedra, madera y agua de la escena"""
    for a,v in k.items():
        v=float(v)
        if G_[a]!=v:
            G_[a]=v
            for s in _G.get(a,()): s.default_value=v
# ───────────── nodos ─────────────
def _n(nt,ty,**k): n=nt.nodes.new('ShaderNode'+ty); [setattr(n,a,v) for a,v in k.items()]; return n
def _in(nt,s,x):
    if isinstance(x,bpy.types.NodeSocket): nt.links.new(x,s)
    elif hasattr(x,'__len__'): s.default_value=tuple(float(v) for v in x) if len(x)==len(s.default_value) else (*[float(v) for v in x],1.)
    else: s.default_value=x
def _v(nt,op,a,b=None,esc=None):
    n=_n(nt,'VectorMath',operation=op); _in(nt,n.inputs[0],a)
    if b is not None: _in(nt,n.inputs[1],b)
    if esc is not None: _in(nt,n.inputs['Scale'],esc)
    return n.outputs['Value' if op in('LENGTH','DOT_PRODUCT','DISTANCE') else 'Vector']
def _ru(nt,co,e,det=5,ru=.55,dis=0.,w=None):
    n=_n(nt,'TexNoise'); 
    if w is not None: n.noise_dimensions='4D'; _in(nt,n.inputs['W'],w)
    _in(nt,n.inputs['Vector'],co); n.inputs['Scale'].default_value=e; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=ru; n.inputs['Distortion'].default_value=dis; return n.outputs[0]
def _rg(nt,x,a,b,c=0.,d=1.,suave=True):
    n=_n(nt,'MapRange',interpolation_type='SMOOTHSTEP' if suave else 'LINEAR'); _in(nt,n.inputs[0],x)
    for i,q in enumerate((a,b,c,d)): _in(nt,n.inputs[i+1],q)
    return n.outputs[0]
def _fm(nt,f,a,b): return _m3._m(nt,'MULTIPLY_ADD',_m3._m(nt,'SUBTRACT',b,a),f,c=a)      # mezcla de escalares
_M,_X=_m3._m,_m3._mix; _im={}
def imagen(id,k):
    if (id,k) in _im: return _im[id,k]
    L=[p for p in glob.glob(os.path.join(MATS,f'{id}_{k}.*'))]
    if not L: _im[id,k]=None; return None
    i=bpy.data.images.load(L[0]); i.colorspace_settings.name='sRGB' if k=='col' else 'Non-Color'; _im[id,k]=i; return i
def medida(id):
    """lado real en metros del material escaneado"""
    try: return float(open(os.path.join(MATS,id+'.txt')).read().split('x')[0].replace(',','.').strip())
    except Exception: return 2.
def ondas_lluvia(nt,xy,capas=4,esc=3.4,cuantas=.62):
    """altura de los anillos que dejan las gotas: celdas al azar, cada gota con su propia edad. xy en metros"""
    t=_g(nt,'t'); tot=None
    for k in range(capas):
        fa=_M(nt,'MULTIPLY_ADD',t,1.35+.13*k,c=k*.37+.11); ed=_M(nt,'FRACT',fa); se=_M(nt,'FLOOR',fa)
        cb=_n(nt,'CombineXYZ'); _in(nt,cb.inputs[0],_M(nt,'MULTIPLY_ADD',_M(nt,'MODULO',se,97.),7.317,c=3.7*k)); _in(nt,cb.inputs[1],_M(nt,'MULTIPLY_ADD',_M(nt,'MODULO',se,89.),4.731,c=1.9*k)); xk=_v(nt,'ADD',xy,cb.outputs[0]); v=_n(nt,'TexVoronoi',voronoi_dimensions='2D'); _in(nt,v.inputs['Vector'],xk); v.inputs['Scale'].default_value=esc*(1+.22*k)     # 2D con desfase por gota: 9 veces más rápido que 4D
        d=_v(nt,'LENGTH',_v(nt,'MULTIPLY',_v(nt,'SUBTRACT',xk,v.outputs['Position']),(1,1,0)))
        rr=_M(nt,'MULTIPLY',ed,.16); x=_M(nt,'SUBTRACT',d,rr); en=_M(nt,'EXPONENT',_M(nt,'MULTIPLY',_M(nt,'MULTIPLY',x,x),-3800.)); o=_M(nt,'MULTIPLY',_M(nt,'SINE',_M(nt,'MULTIPLY',x,330.)),en); o=_M(nt,'MULTIPLY',o,_M(nt,'POWER',_M(nt,'SUBTRACT',1.,ed),2.)); sg=_n(nt,'SeparateColor'); L_=nt.links.new; L_(v.outputs['Color'],sg.inputs[0]); o=_M(nt,'MULTIPLY',o,_M(nt,'LESS_THAN',sg.outputs[0],cuantas)); tot=o if tot is None else _M(nt,'ADD',tot,o)
    return _M(nt,'MULTIPLY',tot,_g(nt,'lluvia'))
def pbr(nombre,id,tam=None,eje=None,var=.18,rompe=.6,tinte=None,sat=1.,luz=1.,relieve=1.,rug=1.,musgo=0.,sucio=.35,chorreo=.4,canto=.35,poroso=1.,charco=0.,real=0.,uv=False,isla=True,metal=0.,oxido=0.,cmusgo='#3d4a1c',ccanto='#cfc2a4',mundo_=False):
    """material escaneado listo para arquitectura.
    id: material de Poly Haven en MATS · tam: metros que ocupa (por defecto, su medida real) · eje: 'x'|'y'|'z' a lo largo del que corre la veta (madera)
    var: cuánto cambia de tono cada pieza · rompe: rompe la repetición a gran escala · musgo, sucio, chorreo (marcas de agua), canto (bordes gastados) 0-1 · poroso: cuánto oscurece al mojarse · charco: 0-1, SOLO en suelos (cuesta tiempo en lo demás) · real: metros de desplazamiento verdadero (necesita malla densa)
    isla=True: cada bloque o tabla de una misma malla toma otro trozo del material"""
    T=tam or medida(id); M=bpy.data.materials.new(nombre); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; I=b.inputs; out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; L=nt.links.new
    geo=_n(nt,'NewGeometry'); tc=_n(nt,'TexCoord'); oi=_n(nt,'ObjectInfo'); P_=geo.outputs['Position']; co=tc.outputs['UV'] if uv else (P_ if mundo_ else tc.outputs['Object']); az=_M(nt,'FRACT',_M(nt,'ADD',geo.outputs['Random Per Island'] if isla else 0.,oi.outputs['Random']))
    q=co
    if eje and not uv:      # veta a lo largo del eje en todas las caras; en las testas, corte del tronco
        e_=[_v(nt,'DOT_PRODUCT',co,d) for d in {'x':((0,1,1),(1,0,0),(0,1,0),(0,0,1)),'y':((1,0,1),(0,1,0),(1,0,0),(0,0,1)),'z':((1,1,0),(0,0,1),(1,0,0),(0,1,0))}[eje]]; tn=_n(nt,'SeparateXYZ'); L(tc.outputs['Normal'],tn.inputs[0]); te=_M(nt,'GREATER_THAN',_M(nt,'ABSOLUTE',tn.outputs['xyz'.index(eje)]),.8)
        cb=_n(nt,'CombineXYZ'); _in(nt,cb.inputs[0],_fm(nt,te,e_[0],e_[2])); _in(nt,cb.inputs[1],_fm(nt,te,e_[1],_M(nt,'MULTIPLY',e_[3],.35))); q=cb.outputs[0]
    of=_n(nt,'CombineXYZ'); 
    for i,k in enumerate((17.3,29.7,11.9)): _in(nt,of.inputs[i],_M(nt,'MULTIPLY',az,k))
    q1=_v(nt,'ADD',_v(nt,'SCALE',q,esc=1/T),of.outputs[0]); q2=_v(nt,'ADD',_v(nt,'SCALE',q,esc=.618/T),(.37,.71,.13)) if not eje else _v(nt,'ADD',q1,(.41,.23,.67)); q2=_v(nt,'ADD',q2,of.outputs[0])
    mez=_rg(nt,_ru(nt,co,.55/T,3),.5-.12,.5+.12) if rompe else 0.
    def tex(k):
        im=imagen(id,k)
        if im is None: return None
        r=[]
        for c in ((q1,q2) if rompe else (q1,)):
            n=_n(nt,'TexImage',image=im,interpolation='Linear'); 
            if not uv and not eje: n.projection='BOX'; n.projection_blend=.22
            L(c,n.inputs[0]); r.append(n.outputs[0])
        return r[0] if len(r)<2 else _X(nt,_M(nt,'MULTIPLY',mez,min(1.,rompe*1.5)),r[0],r[1])
    c=tex('col'); r=tex('rug'); h=tex('alt'); h=h if h is not None else .5; r=r if r is not None else .7
    if not isinstance(h,float): s=_n(nt,'SeparateColor'); L(h,s.inputs[0]); h=s.outputs[0]
    if not isinstance(r,float): s=_n(nt,'SeparateColor'); L(r,s.inputs[0]); r=s.outputs[0]
    # variación grande y por pieza
    hs=_n(nt,'HueSaturation'); L(c,hs.inputs['Color']); hs.inputs['Saturation'].default_value=sat; mac=_ru(nt,co,.23,4); _in(nt,hs.inputs['Value'],_M(nt,'MULTIPLY',_M(nt,'MULTIPLY_ADD',az,var*2,c=1-var),_M(nt,'MULTIPLY_ADD',mac,.5,c=.75*luz if luz==1. else .75*luz))); _in(nt,hs.inputs['Hue'],_M(nt,'MULTIPLY_ADD',az,.022*var/.18,c=.5-.011*var/.18)); c=hs.outputs[0]
    if tinte: mu=_n(nt,'Mix',data_type='RGBA',blend_type='MULTIPLY'); R=[x for x in mu.inputs if x.type=='RGBA']; mu.inputs[0].default_value=1.; L(c,R[0]); R[1].default_value=(*(srgb(tinte)/max(srgb(tinte).max(),1e-3)),1); c=[x for x in mu.outputs if x.type=='RGBA'][0]
    nz=_n(nt,'SeparateXYZ'); L(geo.outputs['True Normal'],nz.inputs[0]); up=nz.outputs[2]; px=_n(nt,'SeparateXYZ'); L(P_,px.inputs[0]); hueco=_M(nt,'SUBTRACT',1.,_rg(nt,h,.18,.62))
    if canto:
        bv=_n(nt,'Bevel',samples=3); bv.inputs[0].default_value=.02; e=_M(nt,'SUBTRACT',1.,_v(nt,'DOT_PRODUCT',bv.outputs[0],geo.outputs['Normal'])); e=_rg(nt,_M(nt,'MULTIPLY',e,_M(nt,'MULTIPLY_ADD',_ru(nt,co,9,6),1.6,c=.1)),.03,.22); e=_M(nt,'MULTIPLY',e,_M(nt,'MULTIPLY',canto,_rg(nt,_ru(nt,P_,2.3,4),.36,.62))); c=_X(nt,e,c,srgb(ccanto)); 
    if sucio: c=_X(nt,_M(nt,'MULTIPLY',_M(nt,'MULTIPLY',hueco,_rg(nt,_ru(nt,co,1.1,6),.35,.65)),sucio),c,srgb('#2a241b'))
    ver_=_M(nt,'SUBTRACT',1.,_rg(nt,_M(nt,'ABSOLUTE',up),.25,.7))
    if chorreo:   # marcas verticales de agua
        st=_v(nt,'MULTIPLY',P_,(1.,1.,.07)); f=_M(nt,'MULTIPLY',_rg(nt,_ru(nt,st,2.6,7,.62),.5,.68),_M(nt,'MULTIPLY',ver_,chorreo)); c=_X(nt,_M(nt,'MULTIPLY',f,.72),c,srgb('#241f18'))
    if musgo:
        mk=_M(nt,'ADD',_M(nt,'MULTIPLY',_ru(nt,P_,.9,8,.62),1.),_M(nt,'ADD',_M(nt,'MULTIPLY',up,.16),_M(nt,'MULTIPLY',hueco,.16))); mk=_rg(nt,mk,1.02-.62*musgo,1.16-.62*musgo); cm=_X(nt,_rg(nt,_ru(nt,P_,14,5),.3,.7),srgb(cmusgo)*.55,srgb(cmusgo)*1.5); c=_X(nt,mk,c,cm); r=_fm(nt,mk,r,.92); h=_M(nt,'ADD',h,_M(nt,'MULTIPLY',mk,_M(nt,'MULTIPLY',_ru(nt,P_,55,4),.6)))
    if oxido: ox=_rg(nt,_M(nt,'ADD',_ru(nt,P_,1.4,8,.6),_M(nt,'MULTIPLY',hueco,.12)),.72-.4*oxido,.86-.4*oxido); c=_X(nt,ox,c,_X(nt,_ru(nt,P_,7,6),srgb('#2f6f62'),srgb('#6fae9a'))); r=_fm(nt,ox,r,.85); metal=_M(nt,'MULTIPLY',_M(nt,'SUBTRACT',1.,ox),float(metal))
    r=_M(nt,'MULTIPLY',r,rug,cl=True)
    # agua: humedad general + charcos en lo que mira al cielo
    w=_g(nt,'mojado'); wl=_M(nt,'MULTIPLY',w,_rg(nt,_M(nt,'ADD',_M(nt,'MULTIPLY',up,.35),_ru(nt,P_,.8,5)),.25,.75,.45,1.)); hor=_rg(nt,up,.93,.99)
    niv=_M(nt,'ADD',_ru(nt,_v(nt,'MULTIPLY',P_,(1,1,0)),.42,4,.5),_M(nt,'MULTIPLY',_M(nt,'SUBTRACT',.5,h),.10)); ch=_M(nt,'MULTIPLY',hor,_rg(nt,niv,_M(nt,'MULTIPLY_ADD',_g(nt,'charco'),-.36*max(charco,1e-3),c=.80),_M(nt,'MULTIPLY_ADD',_g(nt,'charco'),-.36*max(charco,1e-3),c=.835))) if charco else 0.
    ab=_M(nt,'SUBTRACT',1.,_M(nt,'MULTIPLY',_M(nt,'MAXIMUM',wl,ch),.52*poroso)); sc_=_n(nt,'HueSaturation'); L(c,sc_.inputs['Color']); _in(nt,sc_.inputs['Value'],ab); _in(nt,sc_.inputs['Saturation'],_M(nt,'MULTIPLY_ADD',wl,.18,c=1.)); c=sc_.outputs[0]
    r=_fm(nt,_M(nt,'MULTIPLY',wl,.85),r,_M(nt,'MULTIPLY_ADD',r,.28,c=.05)); r=_fm(nt,ch,r,.015); L(c,I['Base Color']); L(r,I['Roughness']); _in(nt,I['Metallic'],metal)
    bp=_n(nt,'Bump'); bp.inputs['Distance'].default_value=.022*T/2*relieve; _in(nt,bp.inputs['Strength'],_M(nt,'SUBTRACT',1.,_M(nt,'MULTIPLY',ch,.97)) if charco else 1.); _in(nt,bp.inputs['Height'],h); no=bp.outputs[0]
    if charco: b2=_n(nt,'Bump'); b2.inputs['Distance'].default_value=.0016; _in(nt,b2.inputs['Strength'],ch); _in(nt,b2.inputs['Height'],ondas_lluvia(nt,P_)); L(no,b2.inputs['Normal']); no=b2.outputs[0]
    L(no,I['Normal']); I['Specular IOR Level'].default_value=.5
    _in(nt,I['Coat Weight'],_M(nt,'MULTIPLY',wl,.55)); I['Coat Roughness'].default_value=.08; I['Coat IOR'].default_value=1.33; L(no,I['Coat Normal'])
    if real: d=_n(nt,'Displacement'); _in(nt,d.inputs['Height'],h); d.inputs['Midlevel'].default_value=.5; d.inputs['Scale'].default_value=real; L(d.outputs[0],out.inputs['Displacement']); M.displacement_method='BOTH'
    wf=_n(nt,'Wireframe',use_pixel_size=True); ao=_n(nt,'OutputAOV',aov_name='malla'); L(wf.outputs[0],ao.inputs['Value']); return M
# ───────────── agua ─────────────
class Mar:
    """mar(viento m/s, alto = altura real de ola en metros, lado): océano de Blender (Phillips/JONSWAP), se mueve con t. Se repite en mosaico hasta el horizonte.
    m=Mar(viento=9, lado=120); m(t) en cada cuadro. z=nivel del agua"""
    def __init__(s,viento=8.,alto=1.,lado=100.,res=16,rep=3,centro=(0,0),z=0.,picos=1.1,direc=35.,espuma=.12,color='#0b2f38',claro='#2f7f7a',semilla=1,turbio=1.):
        s.o=obj('mar',[(0,0,0),(1,0,0),(0,1,0)],[(0,1,2)],s.mat(color,claro,turbio),suave=False); m=s.m=s.o.modifiers.new('mar','OCEAN'); m.geometry_mode='GENERATE'; m.resolution=m.viewport_resolution=res; m.spatial_size=int(lado); m.repeat_x=m.repeat_y=rep; m.wind_velocity=viento; m.wave_scale=alto; m.choppiness=picos; m.wave_direction=math.radians(direc); m.wave_alignment=.35; m.random_seed=semilla; m.use_foam=True; m.foam_layer_name='foam'; m.foam_coverage=espuma; m.wave_scale_min=.01; k=lado*(rep-1)/2; s.o.location=(centro[0]-k,centro[1]-k,z)
        dg=bpy.context.evaluated_depsgraph_get(); e=s.o.evaluated_get(dg); me=e.to_mesh(); q=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',q); q=q.reshape(-1,3); s.xy=(q[:,:2].min(0),q[:,:2].max(0)); m.wave_scale=alto/(4*q[:,2].std()+1e-6); s.alto=alto; e.to_mesh_clear()      # alto = altura significativa real en metros
        s.L=horizonte(s.o.data.materials[0],lado*rep*.5-lado*.02,z-alto*.12,centro)
    def mat(s,color,claro,tu):
        M=bpy.data.materials.new('agua_mar'); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; I=b.inputs; L=nt.links.new; g=_n(nt,'NewGeometry'); P_=g.outputs['Position']; at=_n(nt,'Attribute',attribute_name='foam'); z=_n(nt,'SeparateXYZ'); L(P_,z.inputs[0]); f=_M(nt,'MULTIPLY',_rg(nt,at.outputs['Fac'],.02,.6),_rg(nt,_ru(nt,P_,3.2,9,.65),.36,.62)); c=_X(nt,_rg(nt,z.outputs[2],-.3,1.6,0.,.55*tu),srgb(color),srgb(claro)); c=_X(nt,f,c,(.78,.82,.82)); L(c,I['Base Color']); _in(nt,I['Roughness'],_fm(nt,f,.045,.7)); I['IOR'].default_value=1.333; I['Specular IOR Level'].default_value=.5
        t=_g(nt,'t'); cb=_n(nt,'CombineXYZ'); _in(nt,cb.inputs[0],_M(nt,'MULTIPLY',t,.55)); _in(nt,cb.inputs[1],_M(nt,'MULTIPLY',t,.32)); q=_v(nt,'ADD',P_,cb.outputs[0]); h=_M(nt,'ADD',_M(nt,'MULTIPLY',_ru(nt,q,.9,6,.6,w=_M(nt,'MULTIPLY',t,.35)),.07),_M(nt,'MULTIPLY',_ru(nt,q,6.,4,.6,w=_M(nt,'MULTIPLY',t,.9)),.010)); h=_M(nt,'ADD',h,_M(nt,'MULTIPLY',ondas_lluvia(nt,P_,3,3.),.004)); bp=_n(nt,'Bump'); bp.inputs['Distance'].default_value=1.; bp.inputs['Strength'].default_value=1.; L(h,bp.inputs['Height']); L(bp.outputs[0],I['Normal']); return M
    def __call__(s,t): s.m.time=t*.9
def horizonte(mt,r,z,c=(0,0),R=30000.):
    """anillo plano que continúa el mar hasta el horizonte"""
    a=np.linspace(0,2*math.pi,96,endpoint=False); q=np.array([np.clip(1.4142*np.cos(a),-1,1),np.clip(1.4142*np.sin(a),-1,1)]).T*r; V=[]
    for k in (0,.02,.08,.25,1): V.append(np.c_[c[0]+q[:,0]*(1-k)+np.cos(a)*R*k,c[1]+q[:,1]*(1-k)+np.sin(a)*R*k,np.full(96,z)])
    n=96; return obj('horizonte',np.vstack(V),[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(4) for j in range(n)],mt,suave=False)
def agua_clara(nombre='agua',color='#5fb7ad',ola=.012,esc=1.6,turbio=.25,corre=(0.,0.),rug=.0):
    """agua transparente para estanques, canales y fuentes: se ve el fondo, refleja el cielo, con ondas y anillos de lluvia. corre=(vx,vy) m/s"""
    M=bpy.data.materials.new(nombre); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; I=b.inputs; out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; L=nt.links.new; g=_n(nt,'NewGeometry'); P_=g.outputs['Position']; t=_g(nt,'t'); cb=_n(nt,'CombineXYZ'); _in(nt,cb.inputs[0],_M(nt,'MULTIPLY',t,-corre[0])); _in(nt,cb.inputs[1],_M(nt,'MULTIPLY',t,-corre[1])); q=_v(nt,'ADD',P_,cb.outputs[0])
    h=_M(nt,'ADD',_M(nt,'MULTIPLY',_ru(nt,q,esc,3,.5,.4,w=_M(nt,'MULTIPLY',t,.5)),ola),_M(nt,'MULTIPLY',_ru(nt,q,esc*5.3,3,.5,w=_M(nt,'MULTIPLY',t,1.1)),ola*.14)); h=_M(nt,'ADD',h,_M(nt,'MULTIPLY',ondas_lluvia(nt,P_),.0018)); bp=_n(nt,'Bump'); bp.inputs['Distance'].default_value=1.; bp.inputs['Strength'].default_value=1.; L(h,bp.inputs['Height'])
    I['Base Color'].default_value=(*srgb(color),1); I['Roughness'].default_value=.02; I['IOR'].default_value=1.333; I['Transmission Weight'].default_value=0.; L(bp.outputs[0],I['Normal'])
    fr=_n(nt,'Fresnel'); fr.inputs['IOR'].default_value=1.333; L(bp.outputs[0],fr.inputs['Normal']); gl=_n(nt,'BsdfGlossy'); gl.inputs['Roughness'].default_value=.02+rug; L(bp.outputs[0],gl.inputs['Normal']); rf=_n(nt,'BsdfRefraction'); rf.inputs['IOR'].default_value=1.333; rf.inputs['Roughness'].default_value=0.; rf.inputs['Color'].default_value=(*(srgb(color)**.35),1); L(bp.outputs[0],rf.inputs['Normal']); tr=_n(nt,'BsdfTransparent'); tr.inputs['Color'].default_value=(*(srgb(color)**.35),1); lp=_n(nt,'LightPath'); m0=_n(nt,'MixShader'); L(_M(nt,'MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']),m0.inputs[0]); L(rf.outputs[0],m0.inputs[1]); L(tr.outputs[0],m0.inputs[2]); df=_n(nt,'BsdfDiffuse'); df.inputs['Color'].default_value=(*srgb(color),1); m1=_n(nt,'MixShader'); m1.inputs[0].default_value=turbio; L(m0.outputs[0],m1.inputs[1]); L(df.outputs[0],m1.inputs[2]); m2=_n(nt,'MixShader'); L(fr.outputs[0],m2.inputs[0]); L(m1.outputs[0],m2.inputs[1]); L(gl.outputs[0],m2.inputs[2]); L(m2.outputs[0],out.inputs['Surface']); nt.nodes.remove(b); return M
def lamina(contorno,z,m,nombre='lamina'):
    """superficie plana de agua (contorno xy)"""
    c=np.asarray(contorno,float); return obj(nombre,np.c_[c[:,:2],np.full(len(c),z)],[list(range(len(c)))],m,suave=False)
def cascada(p0,p1,alto,v0=.8,caudal=.6,nombre='cascada',n=60,frente=None,semilla=0):
    """cortina de agua que cae desde el borde p0-p1. La velocidad crece como en la realidad: el dibujo baja con sqrt(2h/g). caudal 0-1"""
    p0,p1=np.array(p0,float),np.array(p1,float); e=p1-p0; an=np.linalg.norm(e); f=np.array(frente if frente is not None else np.cross(e/an,[0,0,1.]),float); f/=np.linalg.norm(f); T=(-0+math.sqrt(2*alto/9.81)); mx=max(8,int(an/.12)); V=[];U=[];F=[]
    for c,(dl,ds) in enumerate(((0.,0.),(.06,3.1),(.13,7.7))):
        k=len(V)
        for i in range(n+1):
            ta=T*i/n; h=.5*9.81*ta*ta
            for j in range(mx+1): s=j/mx; q=p0+e*(s*(1-.0)-0); V.append(q+f*(v0*ta*(1+.10*math.sin(s*an*2.3+c)+.06*math.sin(s*an*7.1+c*2))+dl)+[0,0,-h]); U.append((s*an+ds,ta))
        F+=[[k+i*(mx+1)+j,k+i*(mx+1)+j+1,k+(i+1)*(mx+1)+j+1,k+(i+1)*(mx+1)+j] for i in range(n) for j in range(mx)]
    M=bpy.data.materials.new(nombre); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; I=b.inputs; L=nt.links.new; tc=_n(nt,'TexCoord'); se=_n(nt,'SeparateXYZ'); L(tc.outputs['UV'],se.inputs[0]); t=_g(nt,'t'); ph=_M(nt,'SUBTRACT',se.outputs[1],t); cb=_n(nt,'CombineXYZ'); L(se.outputs[0],cb.inputs[0]); L(ph,cb.inputs[1]); cb.inputs[2].default_value=semilla*3.3
    a=_ru(nt,_v(nt,'MULTIPLY',cb.outputs[0],(3.4,1.5,1)),1.,3,.6,.15); a2=_ru(nt,_v(nt,'MULTIPLY',cb.outputs[0],(24.,2.4,1)),1.,2,.55); q=_M(nt,'ADD',_M(nt,'MULTIPLY',a,.72),_M(nt,'MULTIPLY',a2,.28)); ro=_rg(nt,se.outputs[1],0.,T,.0,.16); al=_rg(nt,q,_M(nt,'ADD',.58-.34*caudal,ro),_M(nt,'ADD',.74-.34*caudal,ro)); bo=_M(nt,'MULTIPLY',_rg(nt,q,.40,.66),_rg(nt,se.outputs[1],0.,T*.45,.35,1.))
    # agua que cae = aire y gotas: difunde y deja pasar luz. Sin refracción: ruidosa y muy lenta
    out=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]; bp=_n(nt,'Bump'); bp.inputs['Distance'].default_value=.05; L(q,bp.inputs['Height']); df=_n(nt,'BsdfDiffuse'); df.inputs['Color'].default_value=(.78,.85,.87,1); L(bp.outputs[0],df.inputs['Normal']); tl=_n(nt,'BsdfTranslucent'); tl.inputs['Color'].default_value=(.80,.88,.90,1); gl=_n(nt,'BsdfGlossy'); gl.inputs['Roughness'].default_value=.22; L(bp.outputs[0],gl.inputs['Normal'])
    m1=_n(nt,'MixShader'); m1.inputs[0].default_value=.5; L(df.outputs[0],m1.inputs[1]); L(tl.outputs[0],m1.inputs[2]); m2=_n(nt,'MixShader'); m2.inputs[0].default_value=.12; L(m1.outputs[0],m2.inputs[1]); L(gl.outputs[0],m2.inputs[2]); tr=_n(nt,'BsdfTransparent'); m3=_n(nt,'MixShader'); lp=_n(nt,'LightPath'); op=_M(nt,'MULTIPLY',al,_M(nt,'MULTIPLY_ADD',bo,.55,c=.25)); L(_M(nt,'MULTIPLY',op,_M(nt,'SUBTRACT',1.,_M(nt,'MULTIPLY',lp.outputs['Is Shadow Ray'],.6))),m3.inputs[0]); L(tr.outputs[0],m3.inputs[1]); L(m2.outputs[0],m3.inputs[2]); L(m3.outputs[0],out.inputs['Surface']); nt.nodes.remove(b)
    return obj(nombre,V,F,M,uv=U,ang=0)
class Gotas:
    """salpicaduras y rocío: gotas balísticas que nacen al azar en una zona y siguen la gravedad. zona(r,n)->puntos; vel(r,n)->velocidades"""
    def __init__(s,n,zona,vel,vida=.6,r=.004,semilla=5,nombre='gotas',color='#e9f2f3'):
        s.n,s.zona,s.vel,s.vida,s.sem=n,zona,vel,vida,semilla; R=RND(semilla); s.fa=R.rand(n); s.r=r*(.35+R.rand(n)**2*1.4); ic=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float); s.ic=ic; f=[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]; F=(np.array(f)[None]+np.arange(n)[:,None,None]*6).reshape(-1,3); s.o=obj(nombre,np.zeros((n*6,3)),F,mat(nombre,color,rough=.05,spec=.6,mandos=False),ang=0)
    def __call__(s,t):
        ci=np.floor(t/s.vida+s.fa).astype(int); ed=(t/s.vida+s.fa-ci)*s.vida; P0=np.zeros((s.n,3)); V0=np.zeros((s.n,3))
        for c in np.unique(ci): R=RND((s.sem*7919+int(c)*104729)%2**31); k=ci==c; P0[k]=np.asarray(s.zona(R,s.n))[k]; V0[k]=np.asarray(s.vel(R,s.n))[k]
        p=P0+V0*ed[:,None]; p[:,2]-=4.905*ed**2; v=V0.copy(); v[:,2]-=9.81*ed; sp=np.linalg.norm(v,axis=1)[:,None]; d=v/(sp+1e-6); al=(s.ic@np.eye(3))[None]*s.r[:,None,None]; al=al+d[:,None]*((al*d[:,None]).sum(-1,keepdims=True)*np.minimum(sp/120/s.r[:,None],14)[:,None]); pos(s.o,(p[:,None]+al).reshape(-1,3))
# ───────────── cielo y sol ─────────────
def cielo(id=None,f=1.,giro=0.,sat=1.,alt=12.,az=0.,polvo=1.,sol_=0.):
    """id: cielo escaneado (.exr en MATS), se ve de fondo e ilumina. Sin id: cielo físico calculado (alt = altura del sol en grados, polvo 0-10). giro en grados"""
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; L=nt.links.new; tc=_n(nt,'TexCoord'); mp=_n(nt,'Mapping'); mp.inputs['Rotation'].default_value[2]=math.radians(giro); L(tc.outputs['Generated'],mp.inputs[0])
    if id: e=_n(nt,'TexEnvironment'); e.image=bpy.data.images.load(os.path.join(MATS,id+'.exr')); L(mp.outputs[0],e.inputs[0])
    else: e=_n(nt,'TexSky',sky_type='MULTIPLE_SCATTERING'); e.sun_disc=False; e.sun_elevation=math.radians(alt); e.sun_rotation=math.radians(az); e.aerosol_density=polvo; L(mp.outputs[0],e.inputs[0]); f=f*.12
    h=_n(nt,'HueSaturation'); h.inputs['Saturation'].default_value=sat; L(e.outputs[0],h.inputs['Color']); L(h.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=f; w.mist_settings.start=0.; w.mist_settings.depth=DMAX; w.mist_settings.falloff='LINEAR'; w.cycles.sampling_method='AUTOMATIC'; return w
DMAX=20000.
def sol(az=135.,alt=25.,W=4.,col='#fff0d8',ang=.55):
    """sol real: az en grados (0 = +Y norte, 90 = +X este), alt = altura. ang = tamaño aparente (.53 real; más = sombra blanda por bruma). Devuelve (objeto, dirección hacia el sol)"""
    a,h=math.radians(az),math.radians(alt); d=np.array([math.sin(a)*math.cos(h),math.cos(a)*math.cos(h),math.sin(h)]); l=bpy.data.lights.new('sol','SUN'); l.energy=W; l.color=srgb(col); l.angle=math.radians(ang); o=bpy.data.objects.new('sol',l); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(-d).to_track_quat('-Z','Y'); COL.objects.link(o); return o,d
# ───────────── piezas de arquitectura (devuelven V,F; cada bloque es una isla) ─────────────
_cj=None
def bloques(C,D,R=None,bis=.012,golpes=.0,semilla=0):
    """muchos sillares de una vez: C centros (n,3), D medidas (n,3), R giros 3x3 opcionales (n,3,3). Bisel real y esquinas irregulares (golpes en m)"""
    C,D=np.asarray(C,float),np.asarray(D,float); n=len(C); r=RND(semilla); s=np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],float); V=[];q=[]
    # cubo biselado: 24 vértices (3 por esquina)
    T=np.array([[(a if k!=i else 1.) for k in range(3)] for a in (0.,) for i in range(3)]); bi=np.minimum(bis,D.min(1)*.24)[:,None,None]
    for i in range(3): ins=np.ones(3); ins[i]=0; q.append((s,ins))
    P=np.zeros((n,24,3))
    for i,(s_,ins) in enumerate(q): P[:,i*8:i*8+8]=s_[None]*(D[:,None]/2-bi*ins)
    if golpes: g=r.normal(0,golpes,(n,8,3)); P+=np.tile(g,(1,3,1))
    if R is not None: P=np.einsum('nij,nkj->nki',np.asarray(R,float),P)
    P+=C[:,None]; ix=lambda x,y,z: (x>0)*4+(y>0)*2+(z>0); F=[]
    for i in range(3):
        a,b=(i+1)%3,(i+2)%3
        for sg in(-1,1):
            f=[]
            for u,v in((-1,-1),(1,-1),(1,1),(-1,1)): p=[0,0,0]; p[i]=sg; p[a]=u; p[b]=v; f.append(i*8+ix(*p))
            F.append(f if sg>0 else f[::-1])
    for i in range(3):       # cantos
        a,b=(i+1)%3,(i+2)%3
        for u in(-1,1):
            for v in(-1,1):
                p=lambda w: [w if k==i else (u if k==a else v) for k in range(3)]; lo,hi=ix(*p(-1)),ix(*p(1)); f=[a*8+lo,b*8+lo,b*8+hi,a*8+hi]; F.append(f if u*v<0 else f[::-1])
    F4=np.array(F); tr=[]
    for x in(-1,1):
        for y in(-1,1):
            for z in(-1,1): k=ix(x,y,z); f=[k,8+k,16+k]; tr.append(f if x*y*z>0 else f[::-1])
    o=np.arange(n)[:,None,None]*24; FF=(F4[None]+o).reshape(-1,4).tolist()+(np.array(tr)[None]+o).reshape(-1,3).tolist(); return P.reshape(-1,3),FF
def _alma(C,D,Q,junta,eje=1,meter=.05):
    """mortero: un bloque interior algo mayor detrás de cada sillar, para que por las juntas no se cuele la luz"""
    d=np.array(D,float); e=d+junta*1.7; e[:,eje]=np.maximum(d[:,eje]-2*meter,.04); return np.vstack([C,C]),np.vstack([d,e]),None if Q is None else np.concatenate([Q,Q])
def muro(L,H,esp=.6,hilada=.42,largo=.9,junta=.008,bis=.014,golpes=.006,salto=.012,semilla=0,huecos=(),caida=None,canto=.55):
    """muro de sillares trabados de L×H (x,z), centrado en x, base en z=0, cara hacia −Y en y=0. caida(x)->altura: para ruinas
    huecos=[(x0,x1,z0,z1)] vano recto · [(x0,x1,z0,imposta,'medio'|'apuntado')] vano con arco: encima va arco(x1-x0, prof=esp+.1, canto=canto) puesto en la imposta"""
    r=RND(semilla); C=[];D=[]; z=0.; mi=min(.16,largo*.3)
    def corta(z0,z1):          # tramos de la hilada libres de huecos
        T=[(-L/2,L/2)]
        for q in huecos:
            p,m,u,v=q[:4]; R=(m-p)/2; cx=(p+m)/2; w=R
            if len(q)>4:
                if z0>=v-1e-3:
                    d=z0-v
                    if q[4]=='apuntado': rr=2*R*.85+canto*.3; w=math.sqrt(max(rr*rr-d*d,0))-(2*R*.85-R)
                    else: rr=R+canto*.3; w=math.sqrt(max(rr*rr-d*d,0))
                    if w<=0: continue
            elif z0>=v-1e-3: continue
            if z1<=u+1e-3: continue
            T=[s for (a,b) in T for s in ((a,min(b,cx-w)),(max(a,cx+w),b)) if s[1]-s[0]>.03]
        return T
    Z=[0.]                    # las hiladas caen justo en dinteles e impostas
    for f in sorted({H,*[min(q[3],H) for q in huecos],*[q[2] for q in huecos if q[2]>.05]}):
        n=max(1,round((f-Z[-1])/hilada)); e=r.uniform(.9,1.1,n); Z+=(Z[-1]+np.cumsum(e/e.sum()*(f-Z[-1]))).tolist() if f-Z[-1]>.03 else []
    for z0,z1 in zip(Z,Z[1:]):
        for a,b in corta(z0,z1):
            n=max(1,round((b-a)/largo+r.uniform(-.35,.35))); w=r.uniform(.6,1.45,n); w=np.maximum(w/w.sum()*(b-a),min(mi,(b-a)/n)); X=np.r_[a,a+np.cumsum(w/w.sum()*(b-a))]
            for m,n_ in zip(X,X[1:]):
                if caida is not None and z0+(z1-z0)*.6>caida((m+n_)/2): continue
                C.append(((m+n_)/2,esp/2+r.uniform(-1,1)*salto,(z0+z1)/2)); D.append((n_-m-junta,esp,z1-z0-junta))
    C,D,_=_alma(C,D,None,junta); return bloques(C,D,None,bis,golpes,semilla)
def arco(luz,prof=.6,canto=.55,n=13,forma='medio',junta=.006,bis=.012,semilla=0,golpes=.004):
    """arco de dovelas sobre la línea de imposta z=0. forma: 'medio' | 'apuntado' | 'herradura' | 'rebajado'. Cara en y=0 → +Y"""
    r=RND(semilla); R=luz/2; C=[];D=[];Q=[]; 
    if forma=='apuntado': rr=luz*.85; am=math.acos((rr-R)/rr); S=[((-R+rr),math.pi,math.pi-am,1),((R-rr),am,0.,1)]
    elif forma=='herradura': rr=R*1.12; S=[(0.,math.pi+.45,-.45,1)]
    elif forma=='rebajado': f=luz*.18; rr=(R*R+f*f)/(2*f); am=math.asin(R/rr); S=[(0.,math.pi/2+am,math.pi/2-am,1)]
    else: rr=R; S=[(0.,math.pi,0.,1)]
    for cx,a0,a1,_ in S:
        m=n if len(S)==1 else n//2+1; A=np.linspace(a0,a1,m+1); z0=(-math.sqrt(max(rr*rr-R*R,0)) if forma=='rebajado' else (math.sin(.45)*rr if forma=='herradura' else 0.))
        for i in range(m):
            a=(A[i]+A[i+1])/2; da=abs(A[i+1]-A[i]); rm=rr+canto/2; C.append((cx+rm*math.cos(a),prof/2+r.uniform(-1,1)*.006,z0+rm*math.sin(a))); D.append((canto*r.uniform(.96,1.06),prof,2*rm*math.tan(da/2)-junta)); Q.append(Ry(a))
    V,F=bloques(C,D,Q,bis,golpes,semilla); n24=len(C); V=V.reshape(n24,24,3)   # dovelas en cuña: el lado interior es más corto
    for k in range(n24): q=np.array(Q[k]); l=(V[k]-C[k])@q; rm=rr+canto/2; l[:,2]*=(rm+l[:,0])/rm; V[k]=l@q.T+C[k]
    return V.reshape(-1,3),F
def columna(h=4.,r=.35,orden='dorico',estrias=20,tambores=5,semilla=0):
    """columna con éntasis. orden: 'dorico' | 'toscano' | 'palma' (capitel vegetal abierto). Base en z=0"""
    H=h*.88; k=72 if estrias else 48; a=np.arange(k)*2*math.pi/k; Z=np.linspace(0,H,41); en=1-.16*(Z/H)**1.7; es=(1-.055*np.abs(np.sin(a*estrias/2))**.7) if estrias else np.ones(k); L=[]; hs=np.linspace(0,40,tambores+1).round().astype(int); rn=RND(semilla)
    for i in range(tambores):
        q=Z[hs[i]:hs[i+1]+1].copy(); e=en[hs[i]:hs[i+1]+1]; q[0]+=.002; q[-1]-=.002; pr=[(e[0]*r-.008,q[0])]+[(x*r,y) for x,y in zip(e,np.r_[q[0]+.008,q[1:-1],q[-1]-.008])]+[(e[-1]*r-.008,q[-1])]; g=rn.uniform(-.004,.004,2); V=np.vstack([np.c_[x*es*np.cos(a)+g[0],x*es*np.sin(a)+g[1],np.full(k,y)] for x,y in pr]); m=len(pr); F=[[u*k+j,u*k+(j+1)%k,(u+1)*k+(j+1)%k,(u+1)*k+j] for u in range(m-1) for j in range(k)]+[list(range(k))[::-1],[(m-1)*k+j for j in range(k)]]; L.append((V,F))
    rt=r*.84; t=h-H
    if orden=='palma': c=redondea([(rt*.98,H),(rt*1.05,H+t*.05),(rt*1.15,H+t*.45),(rt*1.75,H+t*.82),(rt*1.7,H+t*.86),(1e-3,H+t*.86)],t*.1)
    else: c=redondea([(rt*.96,H),(rt*1.02,H+t*.10),(rt*.98,H+t*.16),(rt*1.42,H+t*.52),(rt*1.42,H+t*.56),(1e-3,H+t*.56)],t*.08)
    L.append(torno(c,72,eje='Z')); w=rt*(3.4 if orden=='palma' else 3.05); z1=H+t*(.86 if orden=='palma' else .56); L.append(mueve(caja(w,w,h-z1,.012),(0,0,(h+z1)/2)))
    if orden!='dorico': L.append(mueve(caja(r*2.9,r*2.9,r*.35,.012),(0,0,r*.175)))
    return une(L)
def escalera(n,ancho,huella=.32,contra=.17,sillar=1.1,semilla=0,golpes=.004):
    """sube hacia +Y desde el origen; cada peldaño en varios sillares"""
    r=RND(semilla); C=[];D=[]
    for i in range(n):
        x=-ancho/2-r.uniform(0,.5)*sillar
        while x<ancho/2:
            w=sillar*r.uniform(.7,1.3); a,b=max(x,-ancho/2),min(x+w,ancho/2); x+=w
            if b-a>.08: C.append(((a+b)/2,(i+.5)*huella+.02+r.uniform(-.004,.004),contra*(i+.5)-contra*.5*0)); D.append((b-a-.005,huella+.06,contra-.003))
    return bloques(C,D,None,.012,golpes,semilla)
def solado(L,W,lado=.6,esp=.12,aparejo='trabado',junta=.008,semilla=0,golpes=.003,desnivel=.004,prop=1.5):
    """piso de losas L(x)×W(y), cara superior en z=0"""
    r=RND(semilla); C=[];D=[];Q=[]; y=-W/2
    while y<W/2-.02:
        h=min(lado*r.uniform(.85,1.15),W/2-y); x=-L/2-r.uniform(0,.8)*lado*prop
        while x<L/2:
            w=lado*prop*r.uniform(.7,1.35); a,b=max(x,-L/2),min(x+w,L/2); x+=w
            if b-a>.05: C.append(((a+b)/2,y+h/2,-esp/2+r.uniform(-1,1)*desnivel)); D.append((b-a-junta,h-junta,esp)); Q.append(Rx(r.normal(0,.0025))@Ry(r.normal(0,.0025)))
        y+=h
    return bloques(C,D,Q,.010,golpes,semilla)
def tablas(L,W,ancho=.16,esp=.035,rend=.006,largo=3.2,semilla=0,alabeo=.004,puntas=0.):
    """tablas a lo largo de X (veta en X: usa pbr(..., eje='x')), cara superior en z=0. puntas: cuánto sobresalen desparejas"""
    r=RND(semilla); C=[];D=[];Q=[]; y=-W/2
    while y<W/2-.02:
        h=min(ancho*r.uniform(.8,1.2),W/2-y); x=-L/2-(r.uniform(0,.8)*largo if largo<L else 0)
        while x<L/2-.01:
            w=largo*r.uniform(.75,1.2) if largo<L else L*1.001; a,b=max(x,-L/2),min(x+w,L/2); x+=w
            if b-a>.08: C.append(((a+b)/2+r.uniform(-1,1)*puntas,y+h/2,-esp/2+r.uniform(-1,1)*alabeo)); D.append((b-a-.004,h-rend,esp)); Q.append(Rx(r.normal(0,.012))@Rz(r.normal(0,.0015)))
        y+=h
    return bloques(C,D,Q,.004,.0012,semilla)
def madero(nombre,a,b,sec,m,bis=.012):
    """viga o poste entre a y b como objeto propio: la veta (pbr eje='z') sigue siempre el largo"""
    a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); o=obj(nombre,*caja(sec[0],sec[1],l,bis),m); q=Vector(d).to_track_quat('Z','Y') if abs(d[2])<l*.999 else Vector((0,0,1)).to_track_quat('Z','Y'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q; o.location=(a+b)/2; return o
def torre(r,h,esp=.6,hilada=.42,largo=.8,talud=0.,junta=.008,semilla=0,huecos=(),caida=None,golpes=.006):
    """torre redonda de sillares, base en z=0. talud: cuánto se estrecha el radio por metro. huecos=[(ángulo°, ancho m, z0, z1)] · caida(ángulo rad)->altura"""
    R_=RND(semilla); C=[];D=[];Q=[]; n=max(1,round(h/hilada)); hh=h/n; pi2=2*math.pi
    for i in range(n):
        z=(i+.5)*hh; q=r-talud*z; f=R_.uniform(0,pi2); T=[(f,f+pi2)]
        for g,b,u,v in huecos:
            if z>u and z<v:
                for k in(-1,0,1,2): c=math.radians(g)+k*pi2; w=b/2/q; T=[s_ for x,y in T for s_ in((x,min(y,c-w)),(max(x,c+w),y)) if s_[1]-s_[0]>.02]
        for x,y in T:
            m=max(1,round((y-x)*q/largo)); 
            if y-x>pi2-.01: m=max(8,m)
            da=(y-x)/m
            for j in range(m):
                a=x+(j+.5)*da
                if caida is not None and z>caida(a): continue
                C.append(((q-esp/2+R_.uniform(-.008,.008))*math.cos(a),(q-esp/2)*math.sin(a),z)); D.append((esp,2*q*math.tan(da/2)-junta,hh-junta)); Q.append(Rz(a))
    C,D,Q=_alma(C,D,Q,junta,0); return bloques(C,D,Q,.014,golpes,semilla)
def cupula(r,esp=.35,hilada=.5,largo=.8,alto=1.,ojo=0.,junta=.006,semilla=0):
    """cúpula de dovelas en anillos, arranque en z=0. alto: 1 media esfera, >1 apuntada, <1 rebajada · ojo: radio del óculo (0 = clave cerrada)"""
    R_=RND(semilla); C=[];D=[];Q=[]; n=max(4,round(math.pi/2*r/hilada)); fm=math.acos(min(.999,max(ojo,.12*r)/r)); d=fm/n
    for i in range(n):
        f=(i+.5)*d; q=r*math.cos(f); m=max(6,round(2*math.pi*q/largo)); g=R_.uniform(0,6.283); w=2*q*math.tan(math.pi/m)
        for j in range(m): a=g+j*2*math.pi/m; nr=np.array([math.cos(f),0,math.sin(f)*1.]); C.append((q*math.cos(a),q*math.sin(a),r*alto*math.sin(f))); D.append((esp,w-junta,r*d*max(1,alto)*1.02-junta)); Q.append(Rz(a)@Ry(math.atan2(math.sin(f),alto*math.cos(f))))
    if not ojo: C.append((0,0,r*alto*math.sin(fm))); D.append((.27*r,.27*r,esp)); Q.append(np.eye(3))
    C,D,Q=_alma(C,D,Q,junta,0); return bloques(C,D,Q,.010,.003,semilla)
def tejado(L,W,ancho=.24,teja=.42,solape=.10,semilla=0,k=7):
    """faldón de teja curva L (x, a lo largo del alero) × W (y, pendiente arriba), plano en z=0: se inclina con mueve(tejado(..),d,'x',grados)"""
    r=RND(semilla); a=np.linspace(0,math.pi,k); nx,ny=int(L/ancho),int(W/(teja-solape)); V=[];F=[]; b=0
    for sg,dz,rr in((-1,.035,.52),(1,.05,.56)):
        for i in range(nx+(sg<0)):
            x=-L/2+(i+(.5 if sg>0 else 0.))*ancho
            for j in range(ny):
                y=j*(teja-solape)+r.normal(0,.006); g=r.normal(0,.012); P=[]
                for u,e in((0,1.06),(teja,.92)):
                    for c in(rr,rr-.07): P.append(np.c_[x+np.cos(a)*ancho*c*e+g*u,np.full(k,y+u),dz+sg*np.sin(a)*ancho*c*.62*e+(.030 if u==0 else 0)+.012*(sg<0)])
                V+=P; o=b; b+=4*k; q=np.arange(k-1); F+=[f for w in q for f in ([o+w,o+w+1,o+2*k+w+1,o+2*k+w],[o+k+w,o+3*k+w,o+3*k+w+1,o+k+w+1],[o+w,o+k+w,o+k+w+1,o+w+1],[o+2*k+w,o+2*k+w+1,o+3*k+w+1,o+3*k+w])]
    return np.vstack(V),F
def escultura(partes,res=.05,suave=.12,pliegues=None):
    """figura o relieve tallado fundiendo volúmenes (figuras colosales, ménsulas, animales de piedra). partes: ('cono',a,b,ra,rb) segmento que cambia de radio · ('elip',c,(rx,ry,rz)[,R]) · ('caja',c,(x,y,z),redondeo[,R]) · con 'menos' delante, resta. suave: radio de fusión en m.
    pliegues(X,Y,Z)->metros: relieve fino (paños, surcos). Malla por marching cubes: baja res (m) para más detalle"""
    from skimage.measure import marching_cubes
    lo=np.full(3,1e9); hi=-lo
    for p in partes:
        q=[x for x in p if x!='menos']; 
        if q[0]=='cono': r_=max(q[3],q[4]); lo=np.minimum(lo,np.minimum(q[1],q[2])-r_); hi=np.maximum(hi,np.maximum(q[1],q[2])+r_)
        elif p[0]!='menos': r_=np.max(q[2]); lo=np.minimum(lo,np.array(q[1])-r_); hi=np.maximum(hi,np.array(q[1])+r_)
    lo-=res*4; hi+=res*4; G=np.meshgrid(*[np.arange(a,b,res,dtype=np.float32) for a,b in zip(lo,hi)],indexing='ij'); P_=np.stack(G,-1); d=np.full(G[0].shape,1e3,np.float32)
    for p in partes:
        m=p[0]=='menos'; q=p[1:] if m else p
        if q[0]=='cono': a,b=np.array(q[1],np.float32),np.array(q[2],np.float32); v=b-a; h=np.clip(((P_-a)@v)/float(v@v),0,1); e=np.linalg.norm(P_-a-h[...,None]*v,axis=-1)-(q[3]+(q[4]-q[3])*h)
        else:
            X=P_-np.array(q[1],np.float32); R=q[-1] if isinstance(q[-1],np.ndarray) and q[-1].shape==(3,3) else None; X=X@R.astype(np.float32) if R is not None else X; s_=np.array(q[2],np.float32)
            if q[0]=='elip': k0=np.linalg.norm(X/s_,axis=-1); k1=np.linalg.norm(X/s_**2,axis=-1); e=k0*(k0-1)/np.maximum(k1,1e-5)
            else: w=np.abs(X)-s_/2+q[3]; e=np.linalg.norm(np.maximum(w,0),axis=-1)+np.minimum(w.max(-1),0)-q[3]
        if m: e=-e; h=np.clip(.5-.5*(d-e)/suave,0,1); d=d*(1-h)+e*h+suave*h*(1-h)
        else: h=np.clip(.5+.5*(d-e)/suave,0,1); d=d*(1-h)+e*h-suave*h*(1-h)
    if pliegues is not None: d=d-np.asarray(pliegues(*G),np.float32)
    V,F,_,_=marching_cubes(d,0.,spacing=(res,)*3); return V+lo,F[:,::-1].tolist()
def terreno(f,L,W,n=220,c=(0,0)):
    """relieve z=f(x,y) (vectorizado)"""
    x=np.linspace(-L/2,L/2,n)+c[0]; y=np.linspace(-W/2,W/2,int(n*W/L)+1)+c[1]; X,Y=np.meshgrid(x,y,indexing='ij'); m=len(y); V=np.c_[X.ravel(),Y.ravel(),np.asarray(f(X,Y)).ravel()]; i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij'); k=(i*m+j).ravel(); return V,np.c_[k,k+m,k+m+1,k+1]
def fbm(x,y,oct=6,esc=1.,semilla=0,ru=.5,cresta=False):
    """ruido fractal en numpy para terrenos"""
    r=RND(semilla); o=np.zeros(np.broadcast(x,y).shape); a=1.; q=0.
    for k in range(oct):
        p=r.rand(256,256); u,v=np.asarray(x)*esc*2**k+r.rand()*99,np.asarray(y)*esc*2**k+r.rand()*99; i,j=np.floor(u).astype(int),np.floor(v).astype(int); fu,fv=u-i,v-j; fu,fv=fu*fu*(3-2*fu),fv*fv*(3-2*fv); g=lambda a_,b_: p[(i+a_)%256,(j+b_)%256]; z=(g(0,0)*(1-fu)+g(1,0)*fu)*(1-fv)+(g(0,1)*(1-fu)+g(1,1)*fu)*fv; z=1-abs(2*z-1) if cresta else z; o+=a*z; q+=a; a*=ru
    return o/q
# ───────────── vegetación y reparto ─────────────
def hoja_mat(nombre='hoja',col='#4b6b2a',col2='#8a9a3c',seca=.12):
    M=bpy.data.materials.new(nombre); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; I=b.inputs; L=nt.links.new; oi=_n(nt,'ObjectInfo'); g=_n(nt,'NewGeometry'); az=_M(nt,'FRACT',_M(nt,'ADD',g.outputs['Random Per Island'],oi.outputs['Random'])); c=_X(nt,az,srgb(col)*.75,srgb(col2)); c=_X(nt,_M(nt,'GREATER_THAN',_M(nt,'FRACT',_M(nt,'MULTIPLY',az,37.7)),1-seca),c,srgb('#8b6a35')); w=_g(nt,'mojado'); L(c,I['Base Color']); _in(nt,I['Roughness'],_M(nt,'MULTIPLY_ADD',w,-.32,c=.48)); I['Specular IOR Level'].default_value=.45; tl=_n(nt,'BsdfTranslucent'); h=_n(nt,'HueSaturation'); h.inputs['Value'].default_value=1.6; h.inputs['Saturation'].default_value=1.15; L(c,h.inputs['Color']); L(h.outputs[0],tl.inputs[0]); mx=_n(nt,'MixShader'); mx.inputs[0].default_value=.35; L(b.outputs[0],mx.inputs[1]); L(tl.outputs[0],mx.inputs[2]); L(mx.outputs[0],[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); return M
def _hojas(P,D,U,l,w,r,dobla=.25):
    """hojas de 6 vértices con nervio doblado. P base, D dirección, U normal"""
    n=len(P); D=D/np.linalg.norm(D,axis=1)[:,None]; S=np.cross(D,U); S/=np.linalg.norm(S,axis=1)[:,None]+1e-9; U=np.cross(S,D); l=np.broadcast_to(l,(n,))[:,None]; w=np.broadcast_to(w,(n,))[:,None]; V=np.stack([P,P+D*l*.45+S*w*.5+U*w*dobla,P+D*l*.45-S*w*.5+U*w*dobla,P+D*l*.42,P+D*l-U*l*.22],1).reshape(-1,3); k=np.arange(n)[:,None]*5; return V,np.vstack([k+[0,3,1],k+[0,2,3],k+[1,3,4],k+[3,2,4]])
def mata(alto=.5,ancho=.5,n=260,hoja=(.075,.04),semilla=0,cae=0.):
    """arbusto redondo de hojas. cae>0: rebosa y cuelga"""
    r=RND(semilla); u=r.normal(size=(n,3)); u/=np.linalg.norm(u,axis=1)[:,None]; u[:,2]=np.abs(u[:,2])*1.0-.05; ra=(.55+.45*r.rand(n)**.5)[:,None]; P=u*ra*[ancho/2,ancho/2,alto]; P[:,2]-=cae*(np.hypot(P[:,0],P[:,1])/(ancho/2))**2*alto*1.6; D=u+r.normal(0,.45,(n,3))-[0,0,cae*.9]; s=r.uniform(.7,1.35,n); return _hojas(P,D,u+r.normal(0,.35,(n,3)),hoja[0]*s,hoja[1]*s,r)
def colgante(largo=2.,ancho=1.,guias=30,paso=.05,hoja=(.11,.075),semilla=0):
    """cortina de guías que cuelgan de un borde (a lo largo de X), por delante del muro (−Y)"""
    r=RND(semilla); P=[];D=[];U=[]
    for g in range(guias):
        x=r.uniform(-ancho/2,ancho/2); l=largo*r.uniform(.3,1.)*(.5+.5*r.rand()); m=int(l/paso); s=np.arange(m)/max(m,1); X=x+np.cumsum(r.normal(0,.010,m)); Y=-.05-.16*np.sqrt(s)-r.uniform(0,.10)+np.cumsum(r.normal(0,.004,m)); Z=.06*np.sin(np.minimum(s*9,3.1))-s*l; P.append(np.c_[X,Y,Z]); a=r.uniform(0,6.28,m); D.append(np.c_[np.cos(a)*.8,-np.abs(np.sin(a))*.7-.1,r.uniform(-1.,-.1,m)]); U.append(np.c_[r.normal(0,.3,m),-np.ones(m),r.uniform(.2,.9,m)])
    P,D,U=map(np.vstack,(P,D,U)); s=r.uniform(.6,1.3,len(P)); return _hojas(P,D,U,hoja[0]*s,hoja[1]*s,r)
def palma(alto=6.,frondas=22,largo=2.6,semilla=0):
    """palmera: devuelve (tronco, copa)"""
    r=RND(semilla); Z=np.linspace(0,alto,60); cur=np.c_[.10*alto*(Z/alto)**2*r.uniform(-1,1),.10*alto*(Z/alto)**2*r.uniform(-1,1),Z]; tr=tubo(cur,.20*(1-.35*Z/alto)*(1+.10*(np.arange(60)%2)),14); P=[];D=[];U=[];l=[]
    for i in range(frondas):
        a=i*2.39996+r.uniform(-.2,.2); e=r.uniform(-.35,1.15); m=46; s=np.linspace(0,1,m); L=largo*r.uniform(.8,1.1); h=np.array([math.cos(a),math.sin(a),0]); R=L*np.cumsum(np.cos(e-s*1.75))/m; Zz=L*np.cumsum(np.sin(e-s*1.75))/m; Q=cur[-1]+h*R[:,None]+np.c_[0*s,0*s,Zz]; T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; S=np.cross(h,[0,0,1.])
        for sg in(-1,1): P.append(Q[4:]); D.append(T[4:]*.75+S*sg-[0,0,.35]); U.append(np.cross(T[4:],S*sg)*sg+[0,0,.4]); l.append(L*.24*np.sin(np.pi*np.clip(s[4:]*.93+.07,0,1))**.6)
    P,D,U,l=np.vstack(P),np.vstack(D),np.vstack(U),np.hstack(l); return tr,_hojas(P,D,U,l+.02,.035,r,.1)
def cipres(alto=7.,ancho=1.3,n=5200,semilla=0):
    r=RND(semilla); z=r.rand(n)**.85; ra=ancho/2*np.sin(np.pi*np.clip(z*.93+.05,0,1)**.62)**.8*(.72+.28*r.rand(n)); a=r.uniform(0,6.283,n); P=np.c_[ra*np.cos(a),ra*np.sin(a),.25+z*(alto-.25)]; D=np.c_[np.cos(a)*.5,np.sin(a)*.5,np.full(n,1.1)]+r.normal(0,.25,(n,3)); return _hojas(P,D,np.c_[np.cos(a),np.sin(a),0*a],r.uniform(.12,.24,n),.07,r,.1)
def siembra(nombre,P,objetos,giro=None,esc=1.,azar=0):
    """reparte copias ligeras de uno o varios objetos en los puntos P (n,3). giro: radianes en Z o (n,3). Miles de copias casi sin memoria"""
    P=np.asarray(P,float); n=len(P); r=RND(azar); objetos=objetos if isinstance(objetos,(list,tuple)) else [objetos]; c=bpy.data.collections.new(nombre+'_p')
    for i,o in enumerate(objetos): o.name=f'{nombre}_{i:02d}'; [q.objects.unlink(o) for q in list(o.users_collection)]; c.objects.link(o)
    g=np.zeros((n,3)); g[:,2]=r.uniform(0,6.283,n) if giro is None else 0
    if giro is not None: g=np.asarray(giro,float) if np.ndim(giro)==2 else np.c_[np.zeros((n,2)),np.broadcast_to(giro,(n,))]
    e=np.broadcast_to(np.asarray(esc,float).reshape(-1,1) if np.ndim(esc)==1 else esc,(n,3)); me=bpy.data.meshes.new(nombre); me.from_pydata(P.tolist(),[],[])
    for k,ty,v in (('giro','FLOAT_VECTOR',g),('esc','FLOAT_VECTOR',e)): me.attributes.new(k,ty,'POINT').data.foreach_set('vector',np.asarray(v,np.float32).ravel())
    me.attributes.new('cual','INT','POINT').data.foreach_set('value',r.randint(0,len(objetos),n).astype(np.int32)); o=bpy.data.objects.new(nombre,me); COL.objects.link(o); o.rotation_mode='QUATERNION'
    t=bpy.data.node_groups.new(nombre,'GeometryNodeTree'); t.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); t.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N,L=t.nodes.new,t.links.new; gi,go=N('NodeGroupInput'),N('NodeGroupOutput'); ip=N('GeometryNodeInstanceOnPoints'); ci=N('GeometryNodeCollectionInfo'); ci.inputs[0].default_value=c; ci.inputs[1].default_value=True; ci.inputs[2].default_value=True; mp=N('GeometryNodeMeshToPoints'); L(gi.outputs[0],mp.inputs[0]); L(mp.outputs[0],ip.inputs[0]); L(ci.outputs[0],ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value=True
    for k,ty,s in (('giro','FLOAT_VECTOR','Rotation'),('esc','FLOAT_VECTOR','Scale'),('cual','INT','Instance Index')):
        a=N('GeometryNodeInputNamedAttribute'); a.data_type=ty; a.inputs[0].default_value=k; so=[x for x in a.outputs if x.enabled][0]
        if s=='Rotation': e2=N('FunctionNodeEulerToRotation'); L(so,e2.inputs[0]); so=e2.outputs[0]
        L(so,ip.inputs[s])
    L(ip.outputs[0],go.inputs[0]); o.modifiers.new('s','NODES').node_group=t; return o
class Aves:
    """bandada lejana que da escala. centro(t)->xyz"""
    def __init__(s,n=14,centro=lambda t:(0,0,30),radio=9.,env=.9,semilla=2): r=RND(semilla); s.n,s.c,s.env=n,centro,env; s.q=r.normal(0,1,(n,3))*[radio,radio,radio*.3]; s.f=r.uniform(2.2,3.1,n); s.h=r.uniform(0,6.28,n); s.o=obj('aves',np.zeros((n*6,3)),(np.array([[0,2,1],[0,3,2],[0,1,4],[0,4,5]])[None]+np.arange(n)[:,None,None]*6).reshape(-1,3).tolist(),mat('ave','#15171a',.8,mandos=False),ang=0)
    def __call__(s,t):
        c=np.array(s.c(t),float); v=np.array(s.c(t+.1),float)-c; v/=np.linalg.norm(v)+1e-9; l=np.cross(v,[0,0,1.]); V=[]
        for i in range(s.n): p=c+s.q[i]+np.array([math.sin(t*.5+s.h[i]),math.cos(t*.4+s.h[i]),math.sin(t*.7+s.h[i])])*.8; a=math.sin(t*s.f[i]*6.283+s.h[i])*.5*(.4+.6*(math.sin(t*.6+s.h[i])>-.3)); w=s.env/2; up=np.array([0,0,1.]); V+=[p+v*.16,p+l*w*.5+up*w*a*.6,p+l*w+up*w*a-v*.12,p-v*.16,p-l*w*.5+up*w*a*.6,p-l*w+up*w*a-v*.12]
        pos(s.o,V)
# ───────────── cámara ─────────────
class CamA(Cam):
    """cámara de arquitectura. recta=True: verticales paralelas (la cámara no se inclina; encuadra desplazando el lente, como una cámara de fuelle). Llaves iguales a Cam"""
    def __init__(s,K,mano=.0012,semilla=3,recta=False): super().__init__(K,mano,semilla); s.recta=recta; Cam.c.clip_start=.02; Cam.c.clip_end=60000.
    def __call__(s,t,extra=None):
        if not s.recta: Cam.c.shift_y=0.; s.sh=0.; return super().__call__(t,extra)
        super().__call__(t,extra); d=-s.R[:,2]; h=math.hypot(d[0],d[1]); Q=Vector((d[0]/h,d[1]/h,0.)).to_track_quat('-Z','Y'); s.R=np.array(Q.to_matrix()); s.sh=(d[2]/h)*s.L/36; o,p,_,e=MB['m']['cam'][MB['fase']]; MB['m']['cam'][MB['fase']]=(o,p,Q,e)
        if MB['fase']==0: Cam.c.shift_y=s.sh
        return s
    def pj(s,x): q=super().pj(x); q[1]+=s.sh*1920; return q
# ───────────── aire: niebla, lluvia y gradación (los lee revela.py) ─────────────
def aire(cam,t,niebla=0.,alto=60.,base=0.,cn='#aebcc4',sol_=None,csol='#ffd9a8',halo=.0,lluvia=0.,viento=(1.5,0.),expo=1.,contraste=1.2,sat=1.1,sombras='#000000',luces='#ffffff',vin=.28,brillo=.28,pts=None):
    """devuelve el diccionario del cuadro. niebla = visibilidad inversa (1/m: .002 bruma ligera, .02 densa) que baja con la altura (alto en m) · halo = resplandor de la niebla hacia el sol · lluvia 0-1 cae en 3D real con viento (m/s) · sombras/luces: tinte de gradación · pts={'nombre':(x,y,z)}: puntos del mundo que rotula.py recibe ya en píxeles en d['p']['nombre'] (etiquetas, flechas y medidas que siguen a la pieza)"""
    return dict(real=1,p={k:[float(q) for q in cam.pj(v)] for k,v in (pts or {}).items()},aire=dict(P=[float(v) for v in cam.P],R=np.asarray(cam.R).ravel().tolist(),L=float(cam.L),sh=float(getattr(cam,'sh',0.)),sx=float(getattr(cam,'sx',0.)),t=float(t),n=float(niebla),H=float(alto),z0=float(base),cn=srgb(cn).tolist(),s=None if sol_ is None else [float(v) for v in sol_],cs=srgb(csol).tolist(),ha=float(halo),ll=float(lluvia),v=[float(v) for v in viento],ex=float(expo),co=float(contraste),sa=float(sat),so=srgb(sombras).tolist(),lu=srgb(luces).tolist(),vi=float(vin),br=float(brillo),D=DMAX))
def calidad(interior=False):
    """más rebotes de luz que en el estudio: la arquitectura vive de la luz indirecta"""
    cy.max_bounces=12; cy.diffuse_bounces=int(E('DB','6' if interior else '4')); cy.glossy_bounces=4; cy.transmission_bounces=8; cy.transparent_max_bounces=48; cy.sample_clamp_indirect=8; cy.denoising_prefilter=E('DP','ACCURATE'); cy.use_light_tree=True
    if interior: cy.sample_clamp_indirect=6
vl.use_pass_mist=True; vl.use_pass_z=True; vl.pass_alpha_threshold=0.; calidad()
_cp=_m3.compacta
def _compacta(p,todo):
    import OpenEXR; f=OpenEXR.File(p); ch={}
    for q in f.parts: ch.update({k:v.pixels for k,v in q.channels.items()})
    m=np.ascontiguousarray(np.squeeze(np.asarray([v for k,v in ch.items() if 'Mist' in k][0],np.float32))).copy(); m=m if m.ndim==2 else m[...,0].copy(); z=np.asarray([v for k,v in ch.items() if 'Depth' in k or k.endswith('.Z') or k=='Z'][0],np.float32).squeeze(); z=z if z.ndim==2 else z[...,0]; import cv2; m=np.minimum(m,cv2.dilate(np.minimum(z/DMAX,1.).astype(np.float32).copy(),np.ones((3,3),np.uint8))); del f;     # el agua translúcida ensucia la distancia media: se acota con la primera superficie
    _cp(p,todo); g=OpenEXR.File(p); o={k:np.ascontiguousarray(v.pixels).copy() for k,v in g.channels().items()}; del g; o['dis.V']=m; OpenEXR.File({'compression':OpenEXR.DWAA_COMPRESSION if todo else OpenEXR.PIZ_COMPRESSION,'type':OpenEXR.scanlineimage},o).write(p+'.tmp'); os.replace(p+'.tmp',p)
_m3.compacta=_compacta
