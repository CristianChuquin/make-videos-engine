"""lavadora.py — modelo completo de una lavadora de carga frontal de 8 kg, en metros. L=Lav(real=False) · L.pon(t,…) la coloca. Eje del tambor en C0, frente hacia −Y."""
import sys,os; _a=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("MEC",os.path.join(_a,"..","..","mec")),_a]
from mec3d import *; from estado import *; from tela import *; from ropa import prendas
YP=.215; RP,RM=.144,.012; CM=np.array([.10,.115])                       # poleas: 288 mm y 24 mm → 12:1
def vidrio(n,col='#eef6f6',k=.9,op=.03):
    """vidrio fino que deja pasar la luz: transparente + reflejo según el ángulo (sin cáusticas, sin interior negro)"""
    from mec3d import _m; M=bpy.data.materials.new(n); M.use_nodes=True; nt=M.node_tree; L=nt.links.new; N=nt.nodes.new; t=N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*srgb(col),1); g=N('ShaderNodeBsdfAnisotropic'); g.inputs['Roughness'].default_value=.015; f=N('ShaderNodeFresnel'); f.inputs[0].default_value=1.5; lp=N('ShaderNodeLightPath'); k_=_m(nt,'MULTIPLY',_m(nt,'MULTIPLY_ADD',f.outputs[0],k,c=op),_m(nt,'SUBTRACT',1.,lp.outputs['Is Shadow Ray'])); mx=N('ShaderNodeMixShader'); L(k_,mx.inputs[0]); L(t.outputs[0],mx.inputs[1]); L(g.outputs[0],mx.inputs[2]); L(mx.outputs[0],[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0]); return M
class Lav:
    def __init__(L,real=False):
        L.real=real
        chapa=mat('chapa','#e4e7e8' if real else '#8fa3ad',.3,coat=.5,bump=(5,.05,'ruido'),rugf=.18 if real else None); plast=mat('plast','#7e939e',.42,var=.03); osc=mat('osc','#2b3a43',.5); inox=mat('inox','#c4ced3',.24,1.,bump=(900,.05,'cepillo')); acero=mat('acero','#9fb2bc',.3,.85); goma=mat('goma','#1a2126',.55,sheen=.15); conc=mat('conc','#767a78',.9,bump=(70,1.,'concreto'),var=.16); pint=mat('pint','#5f7884',.38,coat=.25); cobre=mat('cobre','#c77b4a',.3,1.); blanco=mat('blanco','#dfe7ea',.4); cromo=mat('cromo','#dfe6ea',.08,1.); negro=mat('negro','#0c1013',.12,coat=.8)
        L.M=dict(chapa=chapa,plast=plast,osc=osc,inox=inox,acero=acero,goma=goma,conc=conc,pint=pint,blanco=blanco,cromo=cromo,negro=negro)
        L.susp=vacio('susp'); L.cub=vacio('cub',L.susp); L.tam=vacio('tam',L.susp); L.gir=vacio('gir',L.tam); add=lambda n,VF,m,p=None,**k: obj(n,VF[0],VF[1],m,padre=p,**k); xz=lambda VF,y=0.: mueve((rot(VF[0],'x',90),VF[1]),(0,y,0))
        # ── cuba (fija, guarda el agua)
        L.cubaS=add('cubaS',torno(redondea([(.262,-.206),(.274,-.206),(.274,.160),(.262,.166)],.012),128),plast,L.cub)
        L.cubaF=add('cubaF',torno(redondea([(.166,-.232),(.172,-.236),(.178,-.232),(.180,-.212),(.262,-.206)],.006),128),plast,L.cub)
        L.cubaB=add('cubaB',torno(redondea([(.262,.166),(.10,.172),(.060,.176),(.056,.200),(.022,.200),(.022,.170)],.006),128),plast,L.cub)
        [solidifica(o,.0035) for o in (L.cubaS,L.cubaF,L.cubaB)]
        nv=[]
        for i in range(18): a=i*math.pi/9; nv.append(mueve(caja(.185,.012,.0045,.001,2),(.160,.176,0)));  v,f=nv[-1]; nv[-1]=(v@Ry(a).T,f)
        for y in (-.17,-.05,.07): nv.append(torno([(.2745,y-.003),(.281,y-.002),(.281,y+.002),(.2745,y+.003)],128))
        for i in range(10): a=i*math.pi/5+.2; v,f=mueve(caja(.018,.02,.03,.003),(.279,-.206,0)); nv.append((v@Ry(a).T,f))
        L.nerv=add('nerv',une(nv),plast,L.cub)
        L.rod=add('rod',une([torno([(.0125,y),(.026,y),(.026,y+.014),(.0125,y+.014),(.0125,y)],64) for y in (.174,.188)]),acero,L.cub)
        # ── tambor (gira, con agujeros)
        V,F=perforado(R,-.168,.128,.0165,.0024,rel=.0008); L.tamS=solidifica(add('tamS',(V,F),inox,L.gir),.0007)
        L.tamF=solidifica(add('tamF',torno(redondea([(R,-.168),(R+.002,-.178),(.232,-.184),(.180,-.180),(.170,-.186),(.166,-.176)],.006),128),inox,L.gir),.0009)
        V,F=torno(redondea([(R,.128),(R-.004,.134),(.17,.134),(.15,.126),(.06,.126),(.045,.134),(.001,.134)],.008),128); L.tamB=solidifica(add('tamB',(V,F),inox,L.gir),.0009)
        br=[mueve(xz(placa(np.array([(.02,-.022),(.12,-.016),(.236,-.013),(.236,.013),(.12,.016),(.02,.022)]),[circ(.0055,20,(.205,0))],.014,.003)),(0,.143,0))]; arm=[(v@Ry(i*2*math.pi/3).T,f) for i in range(3) for v,f in br]
        L.arana=add('arana',une(arm+[torno([(.0125,.134),(.04,.136),(.036,.155),(.0125,.158)],48)]),pint,L.gir)
        L.eje=add('eje',torno(redondea([(.0001,.236),(.011,.236),(.0125,.233),(.0125,.13),(.0001,.13)],.001),48),acero,L.gir)
        lh,lw=.055,.0145; u=np.linspace(0,1,9); pr=[(R-.0005-lh*(1-k),lw*(1+.9*k*k)) for k in u]; c=[(R-lh+lw*math.cos(a),lw*math.sin(a)) for a in np.linspace(math.pi/2,1.5*math.pi,13)]; q=np.array([(x,y) for x,y in pr[::-1]]+c+[(x,-y) for x,y in pr]); hu=[circ(.0032,14,(R-.022,k)) for k in ()]; al=xz(barra(q,.268,.008),-.022); L.alet=[add(f'alet{i}',(al[0]@Ry(i*2*math.pi/3).T,al[1]),plast if not real else inox,L.gir) for i in range(3)]
        # polea y correa
        H=[np.array([((.052+.066*a)*math.cos(th0+s*w*(.8-.12*a)),(.052+.066*a)*math.sin(th0+s*w*(.8-.12*a))) for a,s in ((0,-1),(1,-1),(1,1),(0,1))]) for th0 in np.arange(6)*math.pi/3 for w in (.36,)]; H=[redondea(np.vstack([h,h[:2]]),.008)[4:-4] for h in H]
        L.pol=add('pol',une([mueve(xz(placa(circ(.134,120),[circ(.012,32)]+H,.006,.0015)),(0,YP,0)),torno(redondea([(.130,YP-.011),(RP+.003,YP-.011),(RP+.003,YP-.009),(RP-.003,YP-.0085),(RP-.003,YP+.0085),(RP+.003,YP+.009),(RP+.003,YP+.011),(.130,YP+.011)],.0008),128,cerrado=True),torno([(.012,YP-.012),(.026,YP-.012),(.026,YP+.012),(.012,YP+.012)],48,cerrado=True),mueve((rot(tornillo(.012,.007)[0],'x',-90),tornillo(.012,.007)[1]),(0,YP+.021,0))]),pint,L.gir)
        L.marca=add('marca',mueve(caja(.026,.004,.012,.0015),(.121,YP+.006,0)),mat('mk','#ffffff',.4,emis=.0),L.gir)
        cm=CM-np.array([0,.47]); V,F,UV,L.lg=banda((0,0),RP-.001,cm,RM+.001,.013,.0016)
        def cinta(nt):
            tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'],sp.inputs[0]); x=_f(nt,sp.outputs[0]); return x
        def _f(nt,x):
            from mec3d import _m,_mix,_at; k=_m(nt,'LESS_THAN',_m(nt,'FRACT',_m(nt,'DIVIDE',_m(nt,'SUBTRACT',x,_at(nt,'fase')),L.lg/8)),.10); return _mix(nt,k,srgb('#1b2328'),srgb('#e8eef0'))
        L.cor=add('cor',(V,F),mat('correa',colf=cinta,rough=.6,uv=True),L.cub,uv=UV); L.cor.location=(0,YP,0); L.cor['fase']=0.
        # motor
        L.mot=vacio('mot',L.cub); mp=(cm[0],0,cm[1]); f1=[torno(redondea([(.0001,.055),(.046,.055),(.052,.060),(.052,.082)],.004),72),torno(redondea([(.052,.150),(.052,.172),(.044,.180),(.012,.182),(.012,.186)],.004),72)]; fi=[torno([(.047,y),(.0555,y),(.0555,y+.0035),(.047,y+.0035)],72) for y in np.arange(.085,.147,.0068)]
        L.motC=add('motC',une(f1+fi+[torno([(.047,.08),(.047,.152)],72),mueve(caja(.05,.03,.02,.003),(0,.115,.058)),mueve(caja(.018,.02,.05,.003),(-.03,.09,.055)),mueve(caja(.018,.02,.05,.003),(-.03,.15,.055))]),pint,L.mot); L.mot.location=mp
        L.motG=vacio('motG',L.mot); L.motE=add('motE',une([torno([(.0001,.228),(.006,.228),(.006,.18)],32),torno(redondea([(.004,YP-.010),(RM+.003,YP-.010),(RM+.003,YP-.0085),(RM-.001,YP-.008),(RM-.001,YP+.008),(RM+.003,YP+.0085),(RM+.003,YP+.010),(.004,YP+.010)],.0006),48,cerrado=True)]),acero,L.motG); L.motM=add('motM',mueve(caja(.007,.003,.004,.0008),(.0085,YP+.011,0)),mat('mk2','#ffffff',.4),L.motG)
        # ── contrapesos
        x=np.linspace(-.20,.20,41); q=np.r_[np.c_[x,np.sqrt(.2825**2-x**2)],[(.20,.350),(-.20,.350)]]; L.vol=np.trapezoid(.35-np.sqrt(.2825**2-x**2),x)*.23; q=redondea(np.vstack([q[-2:],q,q[-2:-1]]),[0,.012]+[0]*0+[.012]+[0]*39+[.012,.012,0],4)[1:-1]
        L.conc=add('conc',une([mueve(xz(placa(q,(),.23,.006)),(0,.055,0))]),conc,L.cub); L.concT=add('concT',une([mueve(tornillo(.010,.008),(xx,yy,.350)) for xx in (-.15,.15) for yy in (-.02,.13)]),acero,L.cub)
        a=np.radians(np.linspace(195,345,60)); q=np.r_[np.c_[.258*np.cos(a),.258*np.sin(a)],np.c_[.196*np.cos(a),.196*np.sin(a)][::-1]]; L.conF=add('conF',mueve(xz(placa(q,(),.034,.005)),(0,-.232,0)),conc,L.cub)
        # ── resistencia
        def zc(x,r=.2585): return -math.sqrt(r*r-x*x)
        pts=[(-.075,.205,zc(.075)),(-.075,.15,zc(.075)),(-.075,-.12,zc(.075)),(-.05,-.165,zc(.05)),(-.025,-.12,zc(.025)),(-.025,.09,zc(.025)),(0,.128,zc(0)),(.025,.09,zc(.025)),(.025,-.12,zc(.025)),(.05,-.165,zc(.05)),(.075,-.12,zc(.075)),(.075,.15,zc(.075)),(.075,.205,zc(.075))]
        L.res=add('res',tubo(curva(pts,14),.0042,14),mat('res','#8d9aa1',.35,.8),L.cub)
        # ── resortes y amortiguadores
        L.rs=[]; L.am=[]
        for sx in (-1,1):
            for y in (-.075,.095):
                a=np.array([sx*.262,y,.800]); b=np.array([sx*.214,y,.640]); o=add(f'rs{sx}{y}',tubo(helice(a,b,.0145,11,26),.0026,10),acero); g=add(f'og{sx}{y}',mueve(caja(.02,.016,.012,.003),b-C0-(sx*.006,0,.004)),plast,L.cub); L.rs.append((o,a,b,g))
                p=np.array([sx*.185,y,.258]); q=np.array([sx*.262,y,.045]); c=add(f'amC{sx}{y}',torno(redondea([(.0001,0),(.013,0),(.013,.13),(.0075,.134),(.0075,.13)],.002),36),osc); v=add(f'amV{sx}{y}',torno([(.0055,0),(.0055,.15),(.0001,.15)],24),acero); e1=add(f'amE{sx}{y}',une([mueve(caja(.026,.018,.02,.004),p-C0+(0,0,.004))]),plast,L.cub); e2=add(f'amB{sx}{y}',une([mueve(caja(.03,.024,.03,.004),q-(0,0,.008))]),acero); L.am.append((c,v,p,q,e1,e2))
        # ── carcasa
        U=redondea([(-.297,-.284),(-.297,.290),(.297,.290),(.297,-.284)],.018); I_=redondea([(.291,-.284),(.291,.284),(-.291,.284),(-.291,-.284)],.013); L.lat=add('lat',mueve(placa(np.r_[U,I_],(),.80,.0005),(0,0,.425)),chapa)
        L.fre=add('fre',mueve(xz(placa(rect(.592,.690,.012),[circ(.1745,96,(0,.085))],.008,.003)),(0,-.288,.385)),chapa); L.tapa=add('tapa',mueve(caja(.60,.60,.026,.007,4),(0,0,.838)),chapa); L.pan=add('pan',mueve(caja(.592,.022,.092,.006,4),(0,-.286,.779)),chapa)
        L.zoc=add('zoc',une([mueve(caja(.592,.02,.05,.004),(0,-.27,.022))]+[torno([(.0001,-.012),(.022,-.012),(.022,-.004),(.008,-.002),(.008,.03)],24,eje='Z') for _ in ()]),osc); L.base=add('base',mueve(caja(.588,.56,.012,.003),(0,0,.014)),osc)
        ch=[]
        for y in (-.262,.262): ch.append(tubo(redondea([(-.277,y,.02),(-.277,y,.812),(.277,y,.812),(.277,y,.02)],.03,8),.0075,14))
        for x in (-.277,.277):
            for z in (.812,.035): ch.append(tubo(np.array([(x,-.262,z),(x,0,z),(x,.262,z)]),.0075,14))
            for y in (-.075,.095): ch.append(mueve(caja(.034,.02,.008,.002),(x-math.copysign(.012,x),y,.806)))
        L.chas=add('chas',une(ch),pint)
        ic_=bmesh.new(); bmesh.ops.create_icosphere(ic_,subdivisions=5,radius=1); q=np.array([v.co for v in ic_.verts]); f=[[v.index for v in g.verts] for g in ic_.faces]; ic_.free(); w=sum(a*np.sin(q@np.array(k)*1.+p) for a,k,p in ((.12,(3,5,2),0),(.09,(-6,4,7),1),(.07,(9,-8,5),2),(.045,(15,11,-13),3),(.03,(-22,19,17),4)))-.10*np.abs(np.sin(q@np.array((7,-9,6))+2)); L.bul=add('bul',(q*(1+w)[:,None]*[.040,.062,.050],f),mat('bulto','#f0b070',.85,sheen=.4,bump=(900,.4,'ruido')),L.gir); L.bul.location=(( R-.040)*math.cos(fid),-.02,(R-.040)*math.sin(fid)); L.bul.rotation_quaternion=Matrix(Ry(fid).tolist()).to_quaternion()
        L.fle=add('fle',torno(redondea([(.0001,0),(.0085,0),(.0085,.115),(.024,.115),(.0001,.165)],.0012),40),mat('flecha','#ff8a1e',.35,emis=1.1)); L.FUE=[L.bul,L.fle]
        L.caj=add('caj',mueve(caja(.176,.016,.066,.007,4),(-.192,-.296,.781)),chapa); L.cajT=add('cajT',mueve(caja(.05,.006,.008,.003),(-.192,-.305,.757)),osc)
        L.per=add('per',une([mueve(torno(redondea([(.0001,-.040),(.021,-.040),(.024,-.036),(.026,-.004),(.0001,-.004)],.003),64),(0,-.294,.781))]),cromo); L.perM=add('perM',mueve(caja(.003,.002,.013,.0006),(0,-.3345,.794)),mat('mk3','#ff8a1e',.4,emis=.6)); L.pant=add('pant',mueve(caja(.165,.006,.05,.004),(.165,-.2965,.781)),negro)
        seg=[]; lit='2:30'; sg={'2':'abged','3':'abgcd','0':'abcdef','4':'fgbc','1':'bc','5':'afgcd',':':':'}; xx=.118
        for ch in lit:
            if ch==':': seg+=[mueve(caja(.0026,.001,.0026,.0003),(xx+.004,-.2999,.781+d)) for d in (-.006,.006)]; xx+=.012; continue
            for s_ in sg[ch]: h=s_ in 'adg'; px,pz={'a':(0,.012),'g':(0,0),'d':(0,-.012),'b':(.0065,.006),'c':(.0065,-.006),'e':(-.0065,-.006),'f':(-.0065,.006)}[s_]; seg.append(mueve(caja(.0105 if h else .0022,.001,.0022 if h else .0095,.0004),(xx+.008+px,-.2999,.781+pz)))
            xx+=.0195
        L.dig=add('dig',une(seg),mat('dig','#9fe8ff',.4,emis=3.2)); L.leds=add('leds',une([mueve(caja(.004,.001,.004,.001),(.196+i*.013,-.2999,.781)) for i in range(4)]),mat('led','#ffb35a',.4,emis=2.4))
        # ── puerta y fuelle
        L.aro=add('aro',torno(redondea([(.140,-.292),(.186,-.292),(.189,-.300),(.183,-.318),(.166,-.327),(.148,-.325),(.140,-.316)],.006),128,cerrado=True),cromo); vid=vidrio('vidrio') if real else mat('vidrioE','#bfe0ea',.06,spec=.8,coat=1)
        L.vid=add('vid',torno(redondea([(.0001,-.200),(.09,-.202),(.128,-.222),(.141,-.262),(.146,-.306),(.1475,-.306),(.1425,-.262),(.1305,-.219),(.092,-.198),(.0001,-.196)],.02),96),vid); L.bis=add('bis',une([mueve(caja(.02,.026,.05,.004),(-.193,-.300,d)) for d in (-.055,.055)]+[mueve(caja(.012,.018,.07,.005),(.176,-.330,0))]),cromo)
        for o in (L.aro,L.vid,L.bis): o.location=C0
        L.fue=add('fue',torno(redondea([(.1755,-.283),(.166,-.280),(.160,-.268),(.168,-.258),(.160,-.248),(.168,-.240),(.176,-.236),(.178,-.226)],.006),128),goma); L.fue.location=C0; solidifica(L.fue,.0035)
        # ── entrada de agua, cajón de detergente
        L.val=add('val',une([mueve(caja(.05,.045,.03,.004),(-.20,.255,.775)),mueve(torno(redondea([(.0001,0),(.016,0),(.016,.034),(.0001,.034)],.003),40,eje='Z'),(-.20,.250,.790)),mueve(torno([(.0085,0),(.0085,.03),(.011,.03),(.011,.036)],32),(-.20,.275,.775))]),plast); L.valT=add('valT',mueve(torno([(.0135,.0),(.0165,0),(.0165,.026),(.0135,.026)],40,eje='Z',cerrado=True),(-.20,.250,.794)),cobre)
        L.pm=curva([(-.20,.232,.775),(-.20,.19,.777),(-.215,.10,.800),(-.20,.00,.806),(-.192,-.05,.797),(-.192,-.09,.790)],14); L.man=add('man',tubo(L.pm,.0085,20,False),osc)
        L.dep=add('dep',une([mueve(placa(rect(.160,.200,.012),[rect(.150,.190,.010)],.046,.001),(-.192,-.183,.775)),mueve(placa(rect(.156,.196,.012),(),.003,.0006),(-.192,-.183,.7535)),mueve(caja(.003,.19,.036,.001),(-.192,-.183,.773))]),plast)
        r=np.random.RandomState(4); n=1500; q=r.normal(0,1,(n,2))*[.014,.036]; h=np.maximum(0,.030*np.exp(-(q[:,0]/.018)**2-(q[:,1]/.042)**2)*r.uniform(.2,1,n)); ic=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float); fc=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]); L.pdQ=np.c_[-.230+q[:,0].clip(-.032,.032),-.183+q[:,1].clip(-.085,.085),.7565+h]; L.pdS=r.uniform(.0020,.0036,n); L.ic=ic; L.pdR=r.uniform(0,1,n); L.pol_=obj('polvo',(L.pdQ[:,None]+ic*L.pdS[:,None,None]).reshape(-1,3),(fc[None]+np.arange(n)[:,None,None]*6).reshape(-1,3),mat('polvo','#eef6fa',.7),ang=0)
        L.pb=curva([(-.192,-.115,.752),(-.192,-.115,.735),(-.188,-.110,.710),(-.170,-.105,.682)],12); L.baj=add('baj',tubo(L.pb,np.r_[[.013]*len(L.pb)]*(1+.12*np.sin(np.arange(len(L.pb))*1.6)),22,False),goma)
        # ── bomba
        L.bomC=np.array([-.135,-.165,.075]); L.bom=add('bom',une([mueve(torno(redondea([(.0001,.030),(.036,.030),(.038,.026),(.038,.0)],.003),56),L.bomC),mueve(torno(redondea([(.022,.030),(.022,.085),(.018,.088),(.0001,.088)],.003),48),L.bomC),mueve(caja(.03,.02,.02,.003),L.bomC+(0,.06,.03))]),pint); L.bomT=add('bomT',mueve(torno(redondea([(.038,0),(.038,-.014),(.034,-.018),(.0001,-.018)],.003),56),L.bomC),plast)
        im=[(v@Ry(i*math.pi/3).T,f) for i in range(6) for v,f in [mueve(caja(.026,.018,.0035,.001),(.016,0,0))]]; L.imp=add('imp',une(im+[torno([(.0001,-.012),(.007,-.012),(.007,.012)],24)]),plast)
        L.ps=curva([(-.02,-.12,.200),(-.025,-.13,.165),(-.05,-.15,.12),(-.085,-.165,.082),(-.10,-.166,.076)],14); L.man2=add('man2',tubo(L.ps,.016*(1+.07*np.sin(np.arange(len(L.ps))*1.5)),24,False),goma)
        L.po=curva([(-.165,-.165,.095),(-.215,-.15,.10),(-.258,-.05,.075),(-.268,.12,.09),(-.262,.245,.20),(-.262,.258,.45),(-.262,.262,.66),(-.262,.30,.72),(-.262,.40,.66),(-.262,.43,.45)],16); L.man3=add('man3',tubo(L.po,.0105*(1+.05*np.sin(np.arange(len(L.po))*1.7)),20,False),goma)
        # ── ropa
        P_=prendas(); L.P=P_; col=np.array([srgb(c[3]) for c in P_.lst])[P_.id]; L.ropa=obj('ropa',P_.X,P_.F,mat('tela','#ffffff',.85,sheen=.35,bump=(420,.35,'tela'),uv=True,vcol=True),ang=0,uv=P_.uv,vc=col,padre=L.gir); suaviza(L.ropa,int(E('SUB','1')))
        Z=np.load('ropa.npz'); L.rX,L.rT=Z['X'],Z['T']
        # ── agua
        def agua(n,op,col='#4fd6e6'):
            M=bpy.data.materials.new(n); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*srgb(col),1); b.inputs['Roughness'].default_value=.05; b.inputs['Emission Color'].default_value=(*srgb(col),1); b.inputs['Emission Strength'].default_value=.05; b.inputs['Coat Weight'].default_value=1; from mec3d import _m; lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.25; tx=nt.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value=38; tx.inputs['Detail'].default_value=2; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.004; nt.links.new(tx.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*(srgb(col)*.35+.65),1); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(_m(nt,'MULTIPLY_ADD',lw.outputs[1],.55,c=op,cl=True),mx.inputs[0]); nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(b.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0]); return M
        L.mA=agua('agua',.13); L.mC=agua('chorro',.62,'#5fe2f0'); L.nx,L.ny=64,40; V,F=L._agua(-.15,0,0.); L.ag=obj('ag',V,F,L.mA,ang=50,padre=L.cub)
        L.f1=obj('f1',*tubo(L.pm,.0088,18),L.mC); L.f2=obj('f2',*tubo(L._cai(30.),.006,18),L.mC); L.f3=obj('f3',*tubo(L.ps,.0135,18),L.mC); L.f4=obj('f4',*tubo(L.po,.0088,18),L.mC)
        n=900; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); L.gV=np.array([v.co for v in bm.verts]); L.gF=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); L.gn=n; L.got=obj('got',np.zeros((n*len(L.gV),3)),(L.gF[None]+np.arange(n)[:,None,None]*len(L.gV)).reshape(-1,3),L.mC,ang=0); r=np.random.RandomState(9); L.gr=dict(a=r.uniform(0,6.283,n),y=r.uniform(-.16,.12,n),s=r.uniform(.0010,.0030,n),f=r.uniform(0,1,n),v=r.uniform(.85,1.1,n))
        # grupos
        L.CAS=[L.lat,L.fre,L.tapa,L.pan,L.zoc,L.caj,L.cajT,L.per,L.pant,L.aro,L.bis,L.vid,L.fue]; L.CUBA=[L.cubaS,L.cubaF,L.cubaB,L.nerv]; L.TAM=[L.tamS,L.tamF,L.tamB,L.arana,L.eje]+L.alet; L.RES=[a[0] for a in L.rs]; L.AMO=[x for a in L.am for x in a[:2]]; L.MOT=[L.motC,L.motE]; L.CON=[L.conc,L.concT,L.conF]; L.BOM=[L.bom,L.bomT,L.imp]; L.ENT=[L.val,L.valT,L.man,L.dep,L.baj]; L.MAN=[L.man2,L.man3]; L.FIN=[L.dig,L.leds,L.perM]; L.LUG=[a[3] for a in L.rs]+[a[4] for a in L.am]; L.ANC=[a[5] for a in L.am]
        L.TODO=L.CAS+L.CUBA+L.TAM+L.RES+L.AMO+L.MOT+L.CON+L.BOM+L.ENT+L.MAN+L.LUG+L.ANC+[L.chas,L.bul,L.fle,L.pol,L.marca,L.cor,L.motM,L.res,L.base,L.rod,L.ropa,L.pol_]
        P(L.TODO,acento=0,ac2=0,malla=0,fan=0,rim=0,brillo=0,barr=0,bar=9)
    def _agua(L,z,inc,t,amp=1.):
        """cuerpo de agua: superficie inclinada con olas, cortada por el cilindro de la cuba"""
        nx,ny=L.nx,L.ny; z=max(z,-Rc+.002); n=np.array([-math.sin(inc),math.cos(inc)]); d=z*math.cos(inc); h=math.sqrt(max(1e-6,Rc*Rc-d*d)); u=np.array([n[1],-n[0]]); a,b=n*d-u*h,n*d+u*h; s=np.linspace(0,1,nx); y=np.linspace(-.200,.158,ny); S,Y=np.meshgrid(s,y,indexing='ij'); e=(4*S*(1-S)).clip(0,1)**.6; X=a[0]+(b[0]-a[0])*S; k=min(1.,(z+Rc)/.05); W=amp*k*e*(.0045*np.sin(23*X+5*t+3*np.sin(9*Y+t))+.0032*np.sin(41*X-9*t+13*Y)+.0026*np.sin(37*Y+7*t-17*X)); Z=a[1]+(b[1]-a[1])*S+W; q0,q1=math.atan2(a[1],a[0]),math.atan2(b[1],b[0]); q0=q0-2*math.pi if q0>0 else q0; q1=q1 if q1<=0 else q1-2*math.pi if q1>math.pi/2 else q1; A=q0+(q1-q0)*S; V=np.r_[np.c_[X.ravel(),Y.ravel(),Z.ravel()],np.c_[Rc*np.cos(A).ravel(),Y.ravel(),Rc*np.sin(A).ravel()]]; N=nx*ny; I=np.arange(N).reshape(nx,ny); f=[]
        q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); f+=q.tolist(); f+=(q[:,::-1]+N).tolist()
        for j,o in ((0,1),(ny-1,-1)): m=np.stack([I[:-1,j],I[:-1,j]+N,I[1:,j]+N,I[1:,j]],-1); f+=(m[:,::o]).tolist()
        return V,f
    def _cai(L,t):                                       # chorro: cajón → manguera → cuba
        z=max(nivel(t),-.255)+.47; return curva([(-.192,-.115,.757),(-.192,-.115,.735),(-.188,-.110,.710),(-.172,-.105,.684),(-.150,-.100,.655),(-.128,-.098,.60),(-.116,-.097,.50),(-.112,-.096,max(z+.02,.30)),(-.111,-.096,z-.004)],8)
    def cloth(L,t):
        f=int(round(t*30)); i=max(0,int(np.searchsorted(L.rT,f,'right'))-1); return L.rX[i].astype(np.float32)/1e5
    def pon(L,t,ex=1.,expl=0.,agua=True):
        """estado físico completo en t. ex = exageración del vaivén; expl = despiece (0-1)"""
        d=desp(t,ex); a=th(t); L.d=d; mtx(L.susp,C0+d); mtx(L.cub,(0,.34*expl,0)); mtx(L.tam,(0,-.50*expl,0)); mtx(L.gir,(0,0,0),Ry(a)); mtx(L.motG,(0,0,0),Ry(a*RP/RM)); mtx(L.imp,L.bomC,Ry(-t*(26 if tb-.3<t<tb+4.6 else 0)))
        for (o,p,b,_) in L.rs: q=b+d; mtx(o,(0,0,0))
        for (c,v,p,q,_,_) in L.am: P2=p+d; u=P2-q; u=u/np.linalg.norm(u); Rr=hacia(u,'Y'); mtx(c,q,Rr); mtx(v,P2-u*.15,Rr)
        an=a+fid; n=np.array([math.cos(an),0,math.sin(an)]); mtx(L.fle,C0+d+n*(R+.004)-np.array([0,.275,0]),hacia(n,'Y'))
        if quieto(): return
        L.cor['fase']=(a*RP)%L.lg; L.cor.update_tag()
        for (o,p,b,_) in L.rs: pos(o,tubo(helice(p,b+d,.0145,11,26),.0026,10)[0])
        pos(L.ropa,L.cloth(t)); z=nivel(t); l=litros(t); ver(L.ag,agua and l>.05)
        if agua and l>.05: w=min(rpm(t),60)/45; pos(L.ag,L._agua(z,.10*w*(1 if tg<t else 0)+.02*math.sin(3*t),t,.45+.75*w)[0])
        k=lambda a0,a1: float(np.clip((t-a0)/(a1-a0),0,1)); L.chorros(t,k)
    def chorros(L,t,k):
        ta=V(9,'abre'); tj=V(10,'cajón'); te=tl+.4
        def fl(o,C,r,a,b,on,seed=0):
            ver(o,on)
            if on: n=len(C); s=np.linspace(a,b,n)*(n-1); C2=np.stack([np.interp(s,np.arange(n),C[:,i]) for i in range(3)],1); q=np.linspace(0,1,n); pos(o,tubo(C2,r*(1+.10*np.sin(q*40-t*30+seed)+.06*np.sin(q*73-t*47))*np.minimum(1,8*np.minimum(q,1-q)+.55),18)[0])
        fl(L.f1,L.pm,.0072,k(te,te+.5),k(ta,tj-.1),ta<t<te+.5); C=L._cai(t); fl(L.f2,C,.0055,k(te+.2,te+.7),k(tc-.75,tc+.35),tc-.75<t<te+.7,2)
        fl(L.f3,L.ps,.0125,k(tb+3.7,tb+4.2),k(tb,tb+.4),tb<t<tb+4.2,3); fl(L.f4,L.po,.0085,k(tb+3.9,tb+4.9),k(tb+.4,tb+1.5),tb+.4<t<tb+4.9,4)
        w=float(ss(V(10,'arrastra'),V(10,'detergente')+.9,t)); q=np.clip((w*1.5-L.pdR*.5),0,1); D=L.pdQ+np.c_[(-.192-L.pdQ[:,0])*q,(-.118-L.pdQ[:,1])*q,-.004*q]; s=L.pdS*(1-ss(.72,.98,q)); pos(L.pol_,(D[:,None]+L.ic*s[:,None,None]).reshape(-1,3)); ver(L.pol_,w<.995)
        g=L.gr; on=t>tpeg+.6 and t<tapo+1; ver(L.got,on)
        if on:                                            # gotas: salen por los agujeros en línea recta (tangente) hasta la cuba
            w0=rpm(t)*2*np.pi/60; T_=.0042*1.15; ph=(tau(t)/T_+g['f'])%1; ciclo=np.floor(tau(t)/T_+g['f']); a0=(g['a']+ciclo*2.399+0)%6.283; t0=ph*T_; al=a0+th(t)-w0*t0; P0=np.c_[R*np.cos(al),R*np.sin(al)]; v=w0*R*g['v']; vr=v*.16; U=np.c_[-np.sin(al)*v+np.cos(al)*vr,np.cos(al)*v+np.sin(al)*vr]; Q=P0+U*t0[:,None]; r=np.hypot(*Q.T); viv=(r<.267)&(t0*1.0>0); s=g['s']*viv*float(ss(tpeg+.6,tmil+1,t))*(1-.75*float(ss(tdes,tdes+2.5,t))); u=U/np.linalg.norm(U,axis=1)[:,None]; G=L.gV; al_=1.9; X=np.empty((L.gn,len(G),3)); X[:,:,0]=Q[:,0:1]+(G[None,:,0]*al_*u[:,0:1]-G[None,:,2]*u[:,1:2])*s[:,None]; X[:,:,2]=Q[:,1:2]+(G[None,:,0]*al_*u[:,1:2]+G[None,:,2]*u[:,0:1])*s[:,None]; X[:,:,1]=g['y'][:,None]+G[None,:,1]*s[:,None]; pos(L.got,(X+C0+L.d).reshape(-1,3))
