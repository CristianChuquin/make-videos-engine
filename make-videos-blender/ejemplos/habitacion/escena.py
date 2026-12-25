from noche import *
import bpy,sys,time
from mathutils import Matrix,Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.use_denoising=False
IM={}
def imagen(p):
    if p not in IM: i=bpy.data.images.load(os.path.abspath(p)); i.alpha_mode='CHANNEL_PACKED'; i.colorspace_settings.name='sRGB'; IM[p]=i
    return IM[p]
MIX=[]                                                                                 # nodos que apagan la lampara
def base(nm): m=bpy.data.materials.new(nm); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); return m,nt,nt.nodes.new,nt.links.new
def vm(X,op,a=None,b=None,s=None):
    n=X('ShaderNodeVectorMath'); n.operation=op; return n
RAMPA=[(0,(.24,.25,.46)),(.20,(.29,.30,.51)),(.255,(.47,.47,.68)),(.41,(.53,.52,.72)),(.465,(.74,.73,.85)),(.62,(.80,.785,.875)),(.68,(.96,.955,.975)),(.85,(1.,.99,.975)),(.91,(1.12,1.07,.94)),(1,(1.18,1.11,.95))]
NOCHE=(.045,.065,.19)
_rn=np.random.RandomState(4).normal(0,1,(512,512)).astype(np.float32); _rn=sum(a_*(lambda q:q/q.std())(np.real(np.fft.ifft2(np.fft.fft2(_rn)*np.fft.fft2(np.fft.ifftshift(np.exp(-(((np.mgrid[0:512,0:512]-256)**2).sum(0))/(2*s_**2))))))) for s_,a_ in ((14,1.),(6,.6),(2.5,.3))); RUI=tex('ruido',np.repeat(np.clip(.5+_rn/_rn.std()*.17,0,1)[...,None],3,2))
def m_pintura(t,ext,alfa):
    m,nt,X,L=base('p_'+os.path.basename(t)); o=X('ShaderNodeOutputMaterial'); e=X('ShaderNodeEmission'); im=X('ShaderNodeTexImage'); im.image=imagen(t); im.interpolation='Cubic'; im.extension={'REPEAT':'REPEAT','MIRROR':'MIRROR','EXTEND':'EXTEND'}[ext]
    a=X('ShaderNodeAttribute'); a.attribute_name='lum'; uv_=X('ShaderNodeTexCoord'); n=X('ShaderNodeTexImage'); n.image=imagen(RUI); n.image.colorspace_settings.name='Non-Color'; n.interpolation='Linear'; k=X('ShaderNodeMath'); k.operation='MULTIPLY_ADD'; k.inputs[1].default_value=.16; k.inputs[2].default_value=-.08; L(uv_.outputs['UV'],n.inputs['Vector']); L(n.outputs[0],k.inputs[0]); s=X('ShaderNodeMath'); s.operation='ADD'; L(a.outputs['Fac'],s.inputs[0]); L(k.outputs[0],s.inputs[1]); r=X('ShaderNodeValToRGB'); L(s.outputs[0],r.inputs[0]); el=r.color_ramp.elements
    while len(el)<len(RAMPA): el.new(.5)
    for q,(p,c) in zip(el,RAMPA): q.position=p; q.color=(*c,1)
    v=vm(X,'MULTIPLY'); L(im.outputs[0],v.inputs[0]); L(r.outputs[0],v.inputs[1]); mx=X('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['A'].default_value if 0 else None; mx.inputs[6].default_value=(*NOCHE,1); mx.inputs[7].default_value=(1,1,1,1); MIX.append(mx.inputs[0]); w=vm(X,'MULTIPLY'); L(v.outputs[0],w.inputs[0]); L(mx.outputs[2],w.inputs[1]); L(w.outputs[0],e.inputs[0]); q=e.outputs[0]
    if alfa: tr=X('ShaderNodeBsdfTransparent'); z=X('ShaderNodeMixShader'); L(im.outputs[1],z.inputs[0]); L(tr.outputs[0],z.inputs[1]); L(q,z.inputs[2]); q=z.outputs[0]
    L(q,o.inputs[0]); return m
def m_foto(t,toff):
    m,nt,X,L=base('f_'+os.path.basename(t)); o=X('ShaderNodeOutputMaterial'); e=X('ShaderNodeEmission'); a=X('ShaderNodeTexImage'); b=X('ShaderNodeTexImage'); a.image=imagen(t); b.image=imagen(toff); a.interpolation=b.interpolation='Cubic'; a.extension=b.extension='EXTEND'; mx=X('ShaderNodeMix'); mx.data_type='RGBA'; L(b.outputs[0],mx.inputs[6]); L(a.outputs[0],mx.inputs[7]); MIX.append(mx.inputs[0]); L(mx.outputs[2],e.inputs[0]); q=e.outputs[0]
    if 'norte' not in t: tr=X('ShaderNodeBsdfTransparent'); z=X('ShaderNodeMixShader'); L(a.outputs[1],z.inputs[0]); L(tr.outputs[0],z.inputs[1]); L(q,z.inputs[2]); q=z.outputs[0]
    L(q,o.inputs[0]); return m
def m_luz(t): m,nt,X,L=base('l_'+os.path.basename(t)); o=X('ShaderNodeOutputMaterial'); e=X('ShaderNodeEmission'); a=X('ShaderNodeTexImage'); a.image=imagen(t); a.interpolation='Cubic'; a.extension='EXTEND'; L(a.outputs[0],e.inputs[0]); L(e.outputs[0],o.inputs[0]); return m
def m_plano(c,alfa=1.,atrib=False,dorso=False):
    m,nt,X,L=base('c'); o=X('ShaderNodeOutputMaterial'); e=X('ShaderNodeEmission'); mx=X('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*NOCHE,1); mx.inputs[7].default_value=(1,1,1,1); MIX.append(mx.inputs[0]); v=vm(X,'MULTIPLY'); L(mx.outputs[2],v.inputs[1])
    if atrib: a=X('ShaderNodeAttribute'); a.attribute_name='col'; L(a.outputs['Color'],v.inputs[0])
    else: v.inputs[0].default_value=c
    L(v.outputs[0],e.inputs[0]); q=e.outputs[0]
    if alfa<1 or dorso:
        tr=X('ShaderNodeBsdfTransparent'); z=X('ShaderNodeMixShader'); z.inputs[0].default_value=alfa; L(tr.outputs[0],z.inputs[1]); L(q,z.inputs[2])
        if dorso: g=X('ShaderNodeNewGeometry'); L(g.outputs['Backfacing'],z.inputs[0])
        q=z.outputs[0]
    L(q,o.inputs[0]); return m
def malla(nm,V,F,uv=None,mats=(),mi=None,sm=None):
    me=bpy.data.meshes.new(nm); nv,nf=len(V),len(F); me.vertices.add(nv); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(nf*4); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(nf); me.polygons.foreach_set('loop_start',np.arange(0,nf*4,4,dtype=np.int32)); 
    [me.materials.append(m) for m in mats]
    if mi is not None: me.polygons.foreach_set('material_index',mi.astype(np.int32))
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[F.ravel()].astype(np.float32).ravel())
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(nf,bool)) if sm is None else None; o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); return o
def junta(L):
    o=0; V,F,U=[],[],[]
    for q in L: V.append(q['V']); F.append(q['F']+o); U.append(q['uv']); o+=len(q['V'])
    return np.concatenate(V),np.concatenate(F),np.concatenate(U)
pin=[o for o in OBJ if o['tipo'] in('pintura','recorte')]; cl=[]; mi=[]; mats=[]
for o in pin:
    k=(o['t'],o['ext'],o['tipo']); 
    if k not in cl: cl.append(k); mats.append(m_pintura(k[0],k[1],k[2]=='recorte'))
    mi.append(np.full(len(o['F']),cl.index(k)))
V,F,U=junta(pin); 
# un quad degenerado (triangulo) no molesta; se separa apenas
cu=malla('cuarto',V,F,U,mats,np.concatenate(mi)); print('cuarto',len(V),'vertices',len(mats),'materiales',flush=True)
def curvas(nm,L,m,col=None):
    c=bpy.data.hair_curves.new(nm); c.add_curves([len(p) for p,_ in L]); P=np.concatenate([p for p,_ in L]).astype(np.float32); R=np.concatenate([np.broadcast_to(np.asarray(r,float),(len(p),)) for p,r in L]).astype(np.float32); c.position_data.foreach_set('vector',P.ravel()); c.attributes.new('radius','FLOAT','POINT').data.foreach_set('value',R)
    if col is not None: q=np.concatenate([np.tile(np.r_[lin(hx(k)[::-1]),1],(len(p),1)) for (p,_),k in zip(L,col)]).astype(np.float32); c.attributes.new('col','FLOAT_COLOR','POINT').data.foreach_set('color',q.ravel())
    c.materials.append(m); o=bpy.data.objects.new(nm,c); sc.collection.objects.link(o); return o
lin=lambda c: np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
ti=curvas('tinta',TIN,m_plano((.016,.010,.012))); ca_=curvas('canto',CAN,m_plano((.62,.70,.58))); co_=curvas('color',[(p,r) for p,r,_ in COL],m_plano(None,atrib=True),[c for *_,c in COL])
# cascaras de contorno
def cascara():
    Vs,Fs=[],[]; o=0
    for V,F in CAS:
        V=np.asarray(V,float); F=np.asarray(F); fn=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]); n=np.stack([np.bincount(F.ravel(),np.repeat(fn[:,k],4),len(V)) for k in range(3)],1); r=np.round(V,5); _,inv=np.unique(r,axis=0,return_inverse=True); inv=inv.ravel(); ns=np.stack([np.bincount(inv,n[:,k]) for k in range(3)],1)[inv]; ns/=np.linalg.norm(ns,axis=1,keepdims=True)+1e-9; s=np.sign(((V-V.mean(0))*ns).sum(1).mean()) or 1.
        Vs.append(V+s*ns*.0030); Fs.append((F if s>0 else F[:,::-1])+o); o+=len(V)
    return np.concatenate(Vs),np.concatenate(Fs)
VC,FC=cascara(); cas=malla('contorno',VC,FC,None,[m_plano((.016,.010,.012),dorso=True)])
fo=[malla(o['n'],o['V'],o['F'],o['uv'],[m_foto(o['t'],o['toff'])]) for o in OBJ if o['tipo']=='foto']; lu=[malla(o['n'],o['V'],o['F'],o['uv'],[m_luz(o['t'])]) for o in OBJ if o['tipo']=='luz']
SO=[o for o in OBJ if o['tipo']=='sombra']; so=malla('sombras',*junta(SO),[m_plano((.010,.016,.07),alfa=.46)])
# ---------- luz horneada por vertice
def hornea():
    d,nt,X,L=base('d'); o=X('ShaderNodeOutputMaterial'); b=X('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=(.62,.62,.62,1); L(b.outputs[0],o.inputs[0]); keep=[(q,[s.material for s in q.material_slots]) for q in [cu]+fo]
    for q,ms in keep:
        for s in q.material_slots: s.material=d
    esc=[ti,ca_,co_,cas,so]+lu+[q for q in fo if q.name in('colcha','cama','suelo_f','oscuro','moldura','mesa','lamp','hoja1','hoja2','vent','cesta','cosas','taza','joya')]
    for q in esc: q.hide_render=True
    a=np.linspace(0,2*np.pi,49); r,z=np.array([.105,.238]),np.array([1.447,1.1325]); A,S=np.meshgrid(a,[0,1]); pv=malla('pant',np.stack([-.107+r[S]*np.cos(A),2.05+r[S]*np.sin(A),z[S]],-1).reshape(-1,3),rej(48,1),None,[d])
    def foco(p,w,rad,c=(1,1,1)): l=bpy.data.lights.new('l','POINT'); l.energy=w; l.shadow_soft_size=rad; l.color=c; q=bpy.data.objects.new('l',l); q.location=p; sc.collection.objects.link(q); return q
    fs=[foco((-.107,2.05,1.27),20,.03),foco((.4,-.3,2.15),52,.45),foco((-.7,-1.2,2.0),20,.4),foco((1.7,.7,2.15),34,.45),foco((-.7,1.0,2.1),22,.4),foco((1.3,-1.2,2.1),22,.4)]
    me=cu.data; me.color_attributes.new(name='horno',type='FLOAT_COLOR',domain='POINT'); me.color_attributes.active_color=me.color_attributes['horno']; me.color_attributes.render_color_index=me.color_attributes.find('horno') if hasattr(me.color_attributes,'render_color_index') else 0
    cy.samples=int(os.environ.get('HSPP',192)); cy.max_bounces=3; cy.diffuse_bounces=3; bpy.ops.object.select_all(action='DESELECT'); cu.select_set(True); bpy.context.view_layer.objects.active=cu; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS'); c=np.empty(len(me.vertices)*4,np.float32); me.color_attributes['horno'].data.foreach_get('color',c)
    for q in esc: q.hide_render=False
    for q,ms in keep:
        for s,m in zip(q.material_slots,ms): s.material=m
    for q in fs+[pv]: bpy.data.objects.remove(q)
    return c.reshape(-1,4)[:,:3].mean(1)
hp=f'lum_{len(V)}.npy'
if os.path.exists(hp): lum=np.load(hp)
else: a=time.time(); lum=hornea(); np.save(hp,lum); print('horno',round(time.time()-a),'s  percentiles',np.percentile(lum,[2,10,25,50,75,90,98]).round(3),flush=True)
vis=lum>1e-4; Fq=F; 
for it_ in range(6):                                                                     # suaviza entre vecinos
    c=(lum*vis)[Fq]; w=vis[Fq].astype(float); m_=c.sum(1)/np.maximum(w.sum(1),1e-6); ac=np.bincount(Fq.ravel(),np.repeat(m_*(w.sum(1)>0),4),len(lum)); nc=np.bincount(Fq.ravel(),np.repeat((w.sum(1)>0)*1.,4),len(lum)); su=ac/np.maximum(nc,1e-6); lum=np.where(np.abs(lum-su)>.14,su,lum) if it_<2 else lum; lum=np.where(vis,.35*lum+.65*su,su*.35)
ref=np.percentile(lum,60); L_=np.clip(.74*(lum/ref)**.55,0,1.2); from mathutils import noise as _no
L_=np.clip(L_+.075*np.array([_no.noise((v[0]*4.4,v[1]*4.4,v[2]*4.4))+.5*_no.noise((v[0]*9.3+7,v[1]*9.3,v[2]*9.3)) for v in V]),0,1.2); cu.data.attributes.new('lum','FLOAT','POINT').data.foreach_set('value',L_.astype(np.float32))
# ---------- camara
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_start=.03; cam.clip_end=60
FPS,DUR=24,18.; N=int(FPS*DUR); T0,T1=.55,14.75; TOFF=16.15
def avance(t):                                                                         # 0-1, arranque y frenada suaves, velocidad pareja en medio
    u=np.clip((t-T0)/(T1-T0),0,1); a=.20; v=1/(1-a); 
    def F(u): return np.where(u<a,v*(u/2-a/(2*np.pi)*np.sin(np.pi*u/a)),np.where(u<1-a,v*(u-a/2),1-v*((1-u)/2-a/(2*np.pi)*np.sin(np.pi*(1-u)/a))))
    return float(F(u))
def camara(t):
    p=avance(t); psi=2*np.pi*p; k=.42; w=.5-.5*math.cos(psi); w=w**.75 if w>0 else 0; f=f_*(1-.27*np.clip(w*1.6,0,1)**1.0*1.); z=float(np.clip((t-T1+.35)/(18.4-T1+.35),0,1)); z=z*z*(3-2*z); pos=np.array([-k*math.sin(psi),k*(1-math.cos(psi)),ZC]); f=f*(1+.075*z); pos=pos+z*np.array([-.02,.10,.0]); return pos,psi,f
def pon(t,clave=None):
    p,psi,f=camara(t); q=.5+.5*math.cos(psi) if True else 1; co.location=p; co.rotation_mode='XYZ'; co.rotation_euler=(math.pi/2,0,-psi); cam.lens=24*f/H; cam.shift_x=(W/2-VX)/H*q*(f/f_ if 0 else 1); cam.shift_y=-(H/2-VY)/H
    if clave is not None: co.keyframe_insert('location',frame=clave); co.keyframe_insert('rotation_euler',frame=clave); cam.keyframe_insert('lens',frame=clave); cam.keyframe_insert('shift_x',frame=clave)
def luzon(t): return float(np.clip(1-(t-TOFF)/.13,0,1))**1.6
def prende(v):
    for s in MIX: s.default_value=v
sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; [setattr(n.inputs[0],'default_value',(.004,.005,.012,1)) for n in sc.world.node_tree.nodes if n.type=='BACKGROUND']
cy.samples=int(os.environ.get('SPP',24)); cy.max_bounces=0; cy.diffuse_bounces=0; cy.transparent_max_bounces=24; cy.use_adaptive_sampling=False; cy.pixel_filter_type='BLACKMAN_HARRIS'; cy.filter_width=1.4; sc.view_settings.view_transform='Standard'; r=sc.render; r.resolution_x,r.resolution_y=1080,1434; r.resolution_percentage=int(os.environ.get('PC',100)); r.image_settings.file_format='PNG'; r.image_settings.compression=12; r.use_persistent_data=True; sc.cycles_curves.shape='RIBBONS'
if os.environ.get('LINEAL'):
    for m_ in bpy.data.materials:
        for n_ in m_.node_tree.nodes:
            if n_.type=='TEX_IMAGE' and not any(q in n_.image.filepath for q in ('patch','colcha','alfombra')): n_.interpolation='Linear'
if os.environ.get('NT'): r.threads_mode='FIXED'; r.threads=int(os.environ['NT'])
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); L=[]
    for p in sys.argv[2].split(','): a=[int(x) for x in p.split('-')]; L+=list(range(a[0],a[1])) if len(a)>1 else a
    if os.environ.get('MB'):
        bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
        for i in range(-1,N+2): pon(max(0,i/FPS),i)
        [setattr(k,'interpolation','LINEAR') for ob in (co,cam) if ob.animation_data and hasattr(ob.animation_data.action,'fcurves') for fc in ob.animation_data.action.fcurves for k in fc.keyframe_points]; r.use_motion_blur=True; r.motion_blur_shutter=.36; r.motion_blur_position='CENTER'
    for i in L:
        f=os.path.abspath(f'{out}/{i:04d}.png')
        if os.path.exists(f) and not os.environ.get('RE'): continue
        a=time.time(); sc.frame_set(i) if os.environ.get('MB') else pon(i/FPS); prende(luzon(i/FPS)); r.filepath=f; bpy.ops.render.render(write_still=True); print('cuadro',i,round(time.time()-a,1),'s',flush=True)
