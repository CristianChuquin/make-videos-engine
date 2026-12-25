"""bl.py - escena de Blender (Cycles, CPU) alrededor de una imagen proyectada. Probado en la ciudad del 25-dic-2026.
Metros, Z arriba, la camara mira a +Y. La foto es emision pura (sin ruido); lo nuevo (gente, autos, cercas) lleva luz, reflejos y niebla.
    from bl import *;  C=Camara.lee();  inicia(C,1080,1920)
    plano('fondo','t_fondo.png',330.,alfa=False);  plano('casa','t_casa.png',70.,caja=(0,430,300,1100));  piso('t_piso.png',-20,6,10,120,mojado=1)
    mundo();  animada(lambda t: ((0,5-t/4,C.HC),(90,0,0)),20);  rinde(sys.argv,20)"""
import bpy,bmesh,cv2,math,os,sys,time,numpy as np
from camara import Camara
AQ=os.getcwd()+'/'; sc=None; col=None; C=None; FPS=24; MAN=[]; NIE=[(.105,.110,.082),235.,1.6]          # niebla: color lineal, distancia, forma
ss=lambda x,a,b: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
s2l=lambda a: np.where(np.asarray(a,float)<=.04045,np.asarray(a,float)/12.92,((np.asarray(a,float)+.055)/1.055)**2.4)   # color de pantalla 0-1 -> lineal
def inicia(cam,ancho=1080,alto=1920,fps=24,niebla=None):
    """arranca la escena. Entorno: SPP muestras, DN=1 limpia ruido, MB=0 sin desenfoque, PC % de tamano, FMT EXR|PNG, DEV CPU|OPTIX, TH hilos"""
    global sc,col,C,FPS,NIE
    C=cam; FPS=fps; e=os.environ.get
    if niebla: NIE[:]=niebla
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'
    c.samples=int(e('SPP',16)); c.use_adaptive_sampling=False; c.max_bounces=3; c.diffuse_bounces=0; c.glossy_bounces=2; c.transmission_bounces=0; c.transparent_max_bounces=14; c.volume_bounces=0; c.caustics_reflective=c.caustics_refractive=False; c.pixel_filter_type='BLACKMAN_HARRIS'; c.filter_width=1.35; c.sample_clamp_indirect=3.
    c.use_denoising=e('DN','0')=='1'; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'
    if e('DEV','CPU')!='CPU':                                                             # GPU alquilada: DEV=OPTIX (docs/gpu.md)
        pf=bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type=e('DEV'); pf.get_devices(); on=[]
        for d in pf.devices: d.use=d.type==e('DEV'); on+=[d.name] if d.use else []
        print('DISPOSITIVO',e('DEV'),on,flush=True); assert on,'sin GPU '+e('DEV'); c.device='GPU'; c.denoising_use_gpu=True
    if e('TH'): sc.render.threads_mode='FIXED'; sc.render.threads=int(e('TH'))
    r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=ancho,alto,int(e('PC',100)); r.fps=fps; r.use_persistent_data=True; r.use_motion_blur=e('MB','1')=='1'; r.motion_blur_shutter=.5; sc.view_settings.view_transform='Standard'
    i=r.image_settings
    if e('FMT','EXR')=='EXR': i.file_format='OPEN_EXR'; i.color_mode='RGB'; i.color_depth='16'; i.exr_codec='DWAA'
    else: i.file_format='PNG'; i.color_mode='RGB'
    bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
def nodos(nom): m=bpy.data.materials.new(nom); m.use_nodes=True; m.node_tree.nodes.clear(); m.cycles.emission_sampling='NONE'; return m,m.node_tree.nodes,m.node_tree.links
# ------------------------------------------------------------ la imagen en el espacio
def mat_foto(nom,arch,alfa=False,viento=0.):
    "viento: amplitud del vaiven en fraccion de la imagen (.011 = follaje)"
    m,N,K=nodos(nom); im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.abspath(arch)); im.interpolation='Linear'; im.extension='EXTEND'; im.image.alpha_mode='CHANNEL_PACKED'; e=N.new('ShaderNodeEmission'); K.new(im.outputs[0],e.inputs[0]); o=N.new('ShaderNodeOutputMaterial'); uv=N.new('ShaderNodeUVMap'); uv.uv_map='UVMap'
    if viento:
        n=N.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=9.; n.inputs['Detail'].default_value=1.; K.new(uv.outputs[0],n.inputs['Vector']); MAN.append(n.inputs['W']); s=N.new('ShaderNodeVectorMath'); s.operation='SUBTRACT'; s.inputs[1].default_value=(.5,.5,.5); K.new(n.outputs['Color'],s.inputs[0]); g=N.new('ShaderNodeVectorMath'); g.operation='SCALE'; g.inputs[3].default_value=viento; K.new(s.outputs[0],g.inputs[0]); a=N.new('ShaderNodeVectorMath'); K.new(uv.outputs[0],a.inputs[0]); K.new(g.outputs[0],a.inputs[1]); K.new(a.outputs[0],im.inputs[0])
    else: K.new(uv.outputs[0],im.inputs[0])
    if alfa: t=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader'); K.new(im.outputs[1],x.inputs[0]); K.new(t.outputs[0],x.inputs[1]); K.new(e.outputs[0],x.inputs[2]); K.new(x.outputs[0],o.inputs[0])
    else: K.new(e.outputs[0],o.inputs[0])
    return m
def rejilla(nom,px,py,X,Y,Z,mat,mask=None):
    "malla n x m; su uv es el pixel de la foto que le toca"
    n,m=X.shape; v=np.stack([X,Y,Z],-1).reshape(-1,3).astype(np.float32); i=np.arange(n-1)[:,None]*m+np.arange(m-1)[None]; q=np.stack([i,i+1,i+m+1,i+m],-1).reshape(-1,4)
    if mask is not None: q=q[mask[:-1,:-1].ravel()]
    me=bpy.data.meshes.new(nom); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(len(q)*4); me.loops.foreach_set('vertex_index',q.ravel().astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start',(np.arange(len(q))*4).astype(np.int32)); me.update(calc_edges=True)
    U=np.stack([(px+.5)/C.W,1-(py+.5)/C.H],-1).reshape(-1,2); me.uv_layers.new(name='UVMap').data.foreach_set('uv',U[q.ravel()].astype(np.float32).ravel()); me.materials.append(mat); o=bpy.data.objects.new(nom,me); col.objects.link(o); o.visible_diffuse=o.visible_shadow=False; return o
def visible(arch,px,py,margen=2):
    "caras con algo de alfa: tirar las vacias ahorra mucho render"
    a=cv2.imread(arch,-1)
    if a.shape[2]<4: return None
    a=cv2.dilate(a[...,3],np.ones((9,9)))>0; e=a.shape[1]/C.W; n,m=px.shape; k=np.zeros((n,m),bool)
    for i in range(n-1):
        for j in range(m-1): x=px[i:i+2,j:j+2]*e; y=py[i:i+2,j:j+2]*e; k[i,j]=a[int(max(0,y.min()-margen)):int(max(0,y.max()+margen))+1,int(max(0,x.min()-margen)):int(max(0,x.max()+margen))+1].any()
    return k
def plano(nom,arch,D,caja=None,nx=40,ny=50,alfa=True,viento=0.):
    "capa de la foto a profundidad D: numero en metros o funcion D(px,py). caja=(x0,y0,x1,y1) en pixeles"
    x0,y0,x1,y1=caja or (-60,-60,C.W+60,C.H+60); px,py=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); d=D(px,py) if callable(D) else np.full(px.shape,float(D)); X,Y,Z=C.en(px,py,d); return rejilla(nom,px,py,X,Y,Z,mat_foto(nom,arch,alfa,viento),visible(arch,px,py,14 if viento else 2) if alfa else None)
def muro(nom,arch,X,z0,z1,Y0,Y1,ny=60,nz=14,alfa=True):
    "plano vertical paralelo a la mirada (barandas, fachadas laterales, muros de pasillo): x = X entre alturas z0 y z1"
    Y,Z=np.meshgrid(np.geomspace(Y0,Y1,ny),np.linspace(z0,z1,nz)); px,py=C.pix(X,Y,Z); return rejilla(nom,px,py,np.full(px.shape,float(X)),Y,Z,mat_foto(nom,arch,alfa),visible(arch,px,py) if alfa else None)
def piso(arch,X0,X1,Y0,Y1,mojado=0.,altura=None,desvio=None,emite=1.03,nx=70,ny=160):
    """suelo con la foto y, si mojado>0, reflejo real de gente, autos y ciudad. altura(Y) y desvio(Y): rampas y curvas"""
    al=altura or (lambda Y:Y*0.); de=desvio or (lambda Y:Y*0.); U,Y=np.meshgrid(np.linspace(X0,X1,nx),np.geomspace(Y0,Y1,ny)); X=U+de(Y); Z=al(Y); px,py=C.pix(X,Y,Z); m,N,K=nodos('piso'); im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.abspath(arch)); im.interpolation='Linear'; u=N.new('ShaderNodeUVMap'); u.uv_map='UVMap'; K.new(u.outputs[0],im.inputs[0]); e=N.new('ShaderNodeEmission'); e.inputs[1].default_value=emite; K.new(im.outputs[0],e.inputs[0]); o=N.new('ShaderNodeOutputMaterial')
    if mojado:
        g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.,.55,1); K.new(g.outputs['Position'],mp.inputs[0]); n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=.55; n1.inputs['Detail'].default_value=5; K.new(mp.outputs[0],n1.inputs['Vector']); cr=N.new('ShaderNodeMapRange'); cr.inputs[1].default_value=.40; cr.inputs[2].default_value=.62; cr.inputs[3].default_value=.10*mojado; cr.inputs[4].default_value=.42*mojado; K.new(n1.outputs[0],cr.inputs[0])
        n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=9.; n2.inputs['Detail'].default_value=3; K.new(g.outputs['Position'],n2.inputs['Vector']); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.05; b.inputs['Distance'].default_value=.05; K.new(n2.outputs[0],b.inputs['Height']); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.20; gl.inputs['Color'].default_value=(.9,.95,.95,1); K.new(b.outputs[0],gl.inputs['Normal'])
        z=N.new('ShaderNodeEmission'); z.inputs[1].default_value=0; x=N.new('ShaderNodeMixShader'); K.new(cr.outputs[0],x.inputs[0]); K.new(z.outputs[0],x.inputs[1]); K.new(gl.outputs[0],x.inputs[2]); a=N.new('ShaderNodeAddShader'); K.new(e.outputs[0],a.inputs[0]); K.new(x.outputs[0],a.inputs[1]); K.new(a.outputs[0],o.inputs[0])
    else: K.new(e.outputs[0],o.inputs[0])
    return rejilla('piso',px,py,X,Y,Z,m)
# ------------------------------------------------------------ luz para lo nuevo
def mundo(cielo=(.60,.86,.78),fuerza=.34,brillo=(1.,.33,.09),fbrillo=.55,hacia=(-.05,.99,.10),reflejo=.52):
    "cielo claro arriba y al frente, oscuro detras de la camara (por eso la gente de espaldas queda en silueta); 'brillo' es la luz de color al fondo"
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N,K=w.node_tree.nodes,w.node_tree.links; N.clear(); tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Generated'],sx.inputs[0])
    def mr(s,a,b,c,d,su=True):
        q=N.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP' if su else 'LINEAR'; q.inputs[1].default_value,q.inputs[2].default_value,q.inputs[3].default_value,q.inputs[4].default_value=a,b,c,d; K.new(s,q.inputs[0]); return q.outputs[0]
    def por(a,b): q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; K.new(a,q.inputs[0]); K.new(b,q.inputs[1]); return q.outputs[0]
    lp=N.new('ShaderNodeLightPath'); lg=mr(lp.outputs['Is Glossy Ray'],0,1,1.,reflejo,False); a=N.new('ShaderNodeBackground'); a.inputs[0].default_value=(*cielo,1); K.new(por(por(mr(sx.outputs['Z'],-.1,.75,.02,fuerza),mr(sx.outputs['Y'],-.7,.8,.22,1.)),lg),a.inputs[1]); d=N.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; h=np.array(hacia,float); d.inputs[1].default_value=tuple(h/np.linalg.norm(h)); K.new(tc.outputs['Generated'],d.inputs[0]); b=N.new('ShaderNodeBackground'); b.inputs[0].default_value=(*brillo,1); K.new(por(mr(d.outputs['Value'],.80,1.,0,fbrillo),lg),b.inputs[1]); s=N.new('ShaderNodeAddShader'); K.new(a.outputs[0],s.inputs[0]); K.new(b.outputs[0],s.inputs[1]); o=N.new('ShaderNodeOutputWorld'); K.new(s.outputs[0],o.inputs[0]); w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=256
def mat(nom,c=(.03,.03,.03),r=.6,metal=0.,emi=0.,laca=0.,esp=.5,ropa=False):
    "material con niebla por distancia. c en color lineal. emi>0 = luz (casi no se refleja, para no ensuciar el piso). ropa=True lee colores por cara y pone pliegues"
    m,N,K=nodos(nom); o=N.new('ShaderNodeOutputMaterial'); cam=N.new('ShaderNodeCameraData'); d=N.new('ShaderNodeMath'); d.operation='DIVIDE'; d.inputs[1].default_value=NIE[1]; K.new(cam.outputs['View Distance'],d.inputs[0]); p=N.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=NIE[2]; K.new(d.outputs[0],p.inputs[0]); ne=N.new('ShaderNodeMath'); ne.operation='MULTIPLY'; ne.inputs[1].default_value=-1 if not emi else -.45; K.new(p.outputs[0],ne.inputs[0]); ex=N.new('ShaderNodeMath'); ex.operation='EXPONENT'; K.new(ne.outputs[0],ex.inputs[0])
    if emi: b=N.new('ShaderNodeEmission'); b.inputs[0].default_value=(*c,1); lp=N.new('ShaderNodeLightPath'); q=N.new('ShaderNodeMapRange'); q.inputs[3].default_value=emi; q.inputs[4].default_value=min(emi,.25); K.new(lp.outputs['Is Glossy Ray'],q.inputs[0]); K.new(q.outputs[0],b.inputs[1])
    else:
        b=N.new('ShaderNodeBsdfPrincipled'); I=b.inputs; I['Base Color'].default_value=(*c,1); I['Roughness'].default_value=r; I['Metallic'].default_value=metal; I['Specular IOR Level'].default_value=esp; I['Coat Weight'].default_value=laca; I['Coat Roughness'].default_value=.06
        if ropa:
            a=N.new('ShaderNodeAttribute'); a.attribute_name='ropa'; K.new(a.outputs['Color'],I['Base Color']); a2=N.new('ShaderNodeAttribute'); a2.attribute_name='rep'; m1=N.new('ShaderNodeMapping'); m1.inputs['Scale'].default_value=(9.,9.,3.4); m1.inputs['Rotation'].default_value=(.35,.2,0); K.new(a2.outputs['Vector'],m1.inputs[0]); nf=N.new('ShaderNodeTexNoise'); nf.inputs['Scale'].default_value=1.; nf.inputs['Detail'].default_value=3.; nf.inputs['Distortion'].default_value=.7; K.new(m1.outputs[0],nf.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.75; bp.inputs['Distance'].default_value=.055; K.new(nf.outputs[0],bp.inputs['Height']); K.new(bp.outputs[0],I['Normal'])
    f=N.new('ShaderNodeEmission'); f.inputs[0].default_value=(*NIE[0],1); x=N.new('ShaderNodeMixShader'); K.new(ex.outputs[0],x.inputs[0]); K.new(f.outputs[0],x.inputs[1]); K.new(b.outputs[0],x.inputs[2]); K.new(x.outputs[0],o.inputs[0]); return m
def malla(nom,V,Q,mats,T=None,mi=None,suave=True):
    "V (n,3), Q cuads (m,4), T triangulos (k,3)"
    V=np.asarray(V,np.float32); Q=np.asarray(Q,np.int32).reshape(-1,4); T=np.zeros((0,3),np.int32) if T is None else np.asarray(T,np.int32); me=bpy.data.meshes.new(nom); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(Q)*4+len(T)*3); me.loops.foreach_set('vertex_index',np.concatenate([Q.ravel(),T.ravel()]).astype(np.int32)); me.polygons.add(len(Q)+len(T)); me.polygons.foreach_set('loop_start',np.concatenate([np.arange(len(Q))*4,len(Q)*4+np.arange(len(T))*3]).astype(np.int32)); me.polygons.foreach_set('use_smooth',np.full(len(Q)+len(T),suave)); [me.materials.append(m) for m in (mats if isinstance(mats,(list,tuple)) else [mats])]
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    me.update(calc_edges=True); o=bpy.data.objects.new(nom,me); col.objects.link(o); return o
def tubos(nom,seg,m,n=6):
    "cercas, postes, cables, tuberias: lista de (p,q,radio)"
    V=[];Q=[];b=0; an=np.arange(n)/n*2*np.pi
    for p,q,r in seg:
        p=np.array(p,float);q=np.array(q,float);d=q-p;d/=np.linalg.norm(d); u=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]);u/=np.linalg.norm(u);v=np.cross(d,u); c=(np.cos(an)[:,None]*u+np.sin(an)[:,None]*v)*r; V+=[p+c,q+c]; Q+=[[b+i,b+(i+1)%n,b+n+(i+1)%n,b+n+i] for i in range(n)]+[list(range(b+n,b+2*n))]; b+=2*n
    me=bpy.data.meshes.new(nom); me.from_pydata(np.concatenate(V).tolist(),[],Q); me.materials.append(m); me.update(); o=bpy.data.objects.new(nom,me); col.objects.link(o); return o
def mancha(nom,n,luz=None,raya=False):
    "n cuadros pegados al suelo: sombra de contacto (luz=None) o charco de luz ((r,g,b),fuerza); raya=True imita un reflejo en mojado. Se mueven con pon()"
    m,N,K=nodos(nom); u=N.new('ShaderNodeUVMap'); u.uv_map='UVMap'; g=N.new('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'; mp=N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-1,-1,0); mp.inputs['Scale'].default_value=(2,2,2); K.new(u.outputs[0],mp.inputs[0]); K.new(mp.outputs[0],g.inputs[0]); pw=N.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.5 if raya else 1.8 if luz else 1.3; K.new(g.outputs['Fac'],pw.inputs[0]); o=N.new('ShaderNodeOutputMaterial'); t=N.new('ShaderNodeBsdfTransparent'); e=N.new('ShaderNodeEmission')
    if raya: ge=N.new('ShaderNodeNewGeometry'); mz=N.new('ShaderNodeMapping'); mz.inputs['Scale'].default_value=(.5,3.2,1.); K.new(ge.outputs['Position'],mz.inputs[0]); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=3; K.new(mz.outputs[0],nz.inputs['Vector']); q=N.new('ShaderNodeMapRange'); q.inputs[1].default_value,q.inputs[2].default_value,q.inputs[3].default_value,q.inputs[4].default_value=.42,.62,.12,1.35; K.new(nz.outputs[0],q.inputs[0]); y=N.new('ShaderNodeMath'); y.operation='MULTIPLY'; K.new(pw.outputs[0],y.inputs[0]); K.new(q.outputs[0],y.inputs[1]); pw=y
    ml=N.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=luz[1] if luz else .95; K.new(pw.outputs[0],ml.inputs[0]); e.inputs[0].default_value=(*(luz[0] if luz else (.004,.005,.005)),1)
    if luz: K.new(ml.outputs[0],e.inputs[1]); a=N.new('ShaderNodeAddShader'); K.new(t.outputs[0],a.inputs[0]); K.new(e.outputs[0],a.inputs[1]); K.new(a.outputs[0],o.inputs[0])
    else: ml.use_clamp=True; x=N.new('ShaderNodeMixShader'); K.new(ml.outputs[0],x.inputs[0]); K.new(t.outputs[0],x.inputs[1]); K.new(e.outputs[0],x.inputs[2]); K.new(x.outputs[0],o.inputs[0])
    me=bpy.data.meshes.new(nom); me.from_pydata([(0,0,0)]*4*n,[],[[4*i,4*i+1,4*i+2,4*i+3] for i in range(n)]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.tile(np.array([0,0,1,0,1,1,0,1],np.float32),n)); me.materials.append(m); ob=bpy.data.objects.new(nom,me); col.objects.link(ob); ob.visible_glossy=ob.visible_diffuse=ob.visible_shadow=False; return ob
def pon(o,V): o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); o.data.update()
# ------------------------------------------------------------ camara y render
CAM=None
def camara():
    "camara de Blender con el punto de fuga de la foto. En t donde esta en (0,0,HC) y mira a +Y reproduce el encuadre exacto"
    global CAM
    cd=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',cd); col.objects.link(CAM); sc.camera=CAM; cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.lens=C.F/C.W*36; cd.shift_x=-(C.VX-(C.W-1)/2)/C.W; cd.shift_y=(C.VY-(C.H-1)/2)/C.W; cd.clip_start=.3; cd.clip_end=1500; CAM.rotation_euler=(math.pi/2,0,0); return CAM
def claves(o,pose,dur):
    "pose(t) -> ((x,y,z),(rx,ry,rz) en grados). Claves en todos los cuadros: asi el desenfoque de movimiento es real"
    for f in range(-1,int(dur*FPS)+2): l,r=pose(f/FPS); o.location=l; o.rotation_euler=[math.radians(q) for q in r]; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
def animada(pose,dur): claves(CAM or camara(),pose,dur)
AL_CUADRO=[]                                                                         # funciones(t) que mueven mallas en cada cuadro
def rinde(argv,dur):
    """python3 escena.py CARPETA CUADROS [FRANJA]   CUADROS: 0,24,48 o 0-480   FRANJA: y0:y1 en pixeles de salida (rinde solo esa banda)
    Salta los cuadros hechos: si se corta, se lanza igual. RE=1 los repite"""
    d=argv[1]; os.makedirs(d,exist_ok=True); q=argv[2]; L=[int(x) for x in q.split(',')] if '-' not in q else list(range(*[int(x) for x in q.split('-')])); r=sc.render; ext='.exr' if os.environ.get('FMT','EXR')=='EXR' else '.png'; sc.frame_start,sc.frame_end=0,int(dur*FPS)
    if len(argv)>3: a,b=[int(x) for x in argv[3].split(':')]; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x=0,1; r.border_min_y,r.border_max_y=1-b/r.resolution_y,1-a/r.resolution_y
    for f in L:
        o=os.path.abspath(f'{d}/{f:04d}{ext}')
        if os.path.exists(o) and os.environ.get('RE')!='1': continue
        t0=time.time(); sc.frame_set(f); t=f/FPS; [g(t) for g in AL_CUADRO]
        for n in MAN: n.default_value=t*.42
        sc.cycles.seed=f; r.filepath=o; bpy.ops.render.render(write_still=True); print('cuadro',f,round(time.time()-t0,1),flush=True)
