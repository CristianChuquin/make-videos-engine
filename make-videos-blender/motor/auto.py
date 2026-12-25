"""sedan y cupe de los 70, parametricos. x derecha, y hacia delante (0=centro), z arriba. materiales: 0 pintura 1 vidrio 2 cromo 3 llanta 4 calavera 5 faro 6 placa 7 negro 8 intermitente"""
import numpy as np
class Auto:
    def __init__(s,tipo='sedan',L=4.55,W=1.74):
        s.V=[];s.F=[];s.M=[];s.S=[];s.n=0;s.L=L;s.W=W;s.tipo=tipo; s.arma()
    def add(s,V,F,m,sm=True):
        V=np.asarray(V,float).reshape(-1,3); s.V.append(V)
        for i,f in enumerate(F): s.F.append([x+s.n for x in f]); s.M.append(m[i] if isinstance(m,(list,np.ndarray)) else m); s.S.append(sm)
        s.n+=len(V)
    def loft(s,R,m,cerr=True,sm=True):
        R=np.asarray(R); n,k=R.shape[:2]; F=[];mm=[]
        for i in range(n-1):
            for j in range(k): F.append([i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j]); mm.append(m(i,j) if callable(m) else m)
        if cerr: F+= [list(range(k))[::-1],[(n-1)*k+j for j in range(k)]]; mm+=[mm[0] if not callable(m) else 0]*2
        s.add(R,F,mm,sm)
    def caja(s,c,d,m,bis=.15):
        c=np.array(c,float);d=np.array(d,float)/2; b=min(d)*bis; R=[]
        for y,f in ((-1,0),(-1,1),(1,1),(1,0)):
            yy=c[1]+y*d[1]-(y*b if f==0 else 0)*0+(0 if f==0 else -y*b); e=b if f==0 else 0; x,z=d[0]-e,d[2]-e; q=b; R.append([[c[0]+u,yy,c[2]+v] for u,v in ((-x+q,-z),(x-q,-z),(x,-z+q),(x,z-q),(x-q,z),(-x+q,z),(-x,z-q),(-x,-z+q))])
        s.loft(R,m,sm=False)
    def arma(s):
        L,W=s.L,s.W; sed=s.tipo=='sedan'; h=L/2; 
        # perfil: y, semiancho, z bajo, z linea de cintura, z tapa (cofre/cajuela)
        P=np.array([(-h,.80,.46,.70,.74),(-h+.03,.845,.40,.76,.80),(-h+.12,.86,.34,.80,.86),(-h+.5,.87,.30,.83,.905),(-h+1.0,.87,.27,.85,.93),(-.6,.87,.25,.86,.95),(.3,.87,.25,.86,.95),(h-1.45,.87,.26,.86,.94),(h-1.0,.865,.28,.85,.925),(h-.4,.855,.32,.82,.89),(h-.1,.84,.38,.78,.85),(h-.02,.82,.42,.74,.80),(h,.79,.48,.70,.76)])
        ys=np.unique(np.concatenate([np.linspace(-h,h,64),P[:,0]])); I=lambda c: np.interp(ys,P[:,0],P[:,c]); w,zb,zc,zt=I(1)*W/1.74,I(2),I(3),I(4); wr=.33; ye=[-h+1.02,h-.86]
        R=[]
        for i,y in enumerate(ys):
            b=zb[i]
            for yy in ye:
                if abs(y-yy)<wr+.06: b=max(b,.30+np.sqrt((wr+.06)**2-(y-yy)**2))
            b=min(b,zc[i]-.06); q=[(-.86,b),(-.985,b+.04),(-1.0,(b+zc[i])/2+.03),(-.99,zc[i]-.045),(-.955,zc[i]),(-.80,zt[i]-.018),(-.4,zt[i]),(0,zt[i]+.012),(.4,zt[i]),(.80,zt[i]-.018),(.955,zc[i]),(.99,zc[i]-.045),(1.0,(b+zc[i])/2+.03),(.985,b+.04),(.86,b),(0,b)]; R.append([[u*w[i],y,z] for u,z in q])
        s.loft(R,0)
        # cabina
        if sed: C=[(-1.42,.92),(-1.38,.945),(-.86,1.36),(-.74,1.395),(-.2,1.42),(.18,1.41),(.32,1.385),(.95,.95),(.99,.92)]
        else: C=[(-1.72,.90),(-1.66,.925),(-.78,1.27),(-.62,1.305),(-.2,1.325),(.12,1.315),(.26,1.29),(.98,.945),(1.02,.92)]
        C=np.array(C); yc=np.unique(np.concatenate([np.linspace(C[0,0],C[-1,0],46),C[:,0]])); zt=np.interp(yc,C[:,0],C[:,1]); top=C[:,1].max(); R=[]
        for y,z in zip(yc,zt):
            z0=.88; f=(z-z0)/(top-z0); wt=.80-.20*f; w0=.80; q=[(-w0,z0),(-(w0-.02),z0+(z-z0)*.12),(-(w0+(wt-w0)*.5),z0+(z-z0)*.5),(-(wt+.03),z-.10*f-.004),(-wt+.02,z-.045*f),(-wt*.72,z-.008*f),(0,z+.012*f),(wt*.72,z-.008*f),(wt-.02,z-.045*f),(wt+.03,z-.10*f-.004),(w0+(wt-w0)*.5,z0+(z-z0)*.5),(w0-.02,z0+(z-z0)*.12),(w0,z0)]; R.append([[u*W/1.74,y,v] for u,v in q])
        yb,yf=C[2,0],C[6,0]; pil=[(-.98,-.80) if sed else (-1.2,-.72),(-.14,-.06) if sed else (-.02,.02)]
        def mc(i,j):
            y=(yc[i]+yc[min(i+1,len(yc)-1)])/2
            if j in (1,2,9,10): # costados
                if y<C[1,0]+.18 or y>C[7,0]-.10: return 0
                for a,b in pil:
                    if a<y<b: return 0
                zt_=np.interp(y,C[:,0],C[:,1]); return 1 if zt_>1.12 or j in (1,10) else 0
            if j in (4,5,6,7): return 1 if (C[1,0]+.02<y<yb-.03) or (yf+.03<y<C[7,0]-.02) else 0
            return 0
        s.loft(R,mc)
        # defensas, luces, placa, parrilla
        for sg,yy in ((-1,-h-.045),(1,h+.045)): s.caja((0,yy,.50),(1.70,.10,.105),2,.5); [s.caja((x,yy-sg*.09,.50),(.07,.18,.08),2,.3) for x in (-.86,.86)]; s.caja((0,sg*(h-.03),.40),(1.45,.08,.16),7)
        for x in (-1,1): s.caja((x*.63,-h-.012,.672),(.32,.05,.105),4,.3); s.caja((x*.63,-h-.004,.672),(.355,.045,.14),2,.2); s.caja((x*.405,-h-.012,.672),(.09,.05,.10),8,.3)
        s.caja((0,-h-.10,.505),(.42,.015,.09),6)
        s.caja((0,h-.0,.66),(1.52,.05,.17),7); 
        for x in (-.60,.60):
            a=np.arange(16)/16*2*np.pi; R=[[[x+np.cos(t)*r,h+y,.66+np.sin(t)*r] for t in a] for r,y in ((.085,.01),(.085,.035),(.07,.042),(.02,.046))]; s.loft(R,5)
        for z in (.62,.66,.70): s.caja((0,h+.028,z),(.95,.012,.012),2)
        for x in (-1,1): s.caja((x*.872*W/1.74,0,.60),(.012,L*.80,.018),2); s.caja((x*.96,.42,.93),(.13,.05,.09),2,.4)
        # ruedas
        a=np.arange(24)/24*2*np.pi
        for x in (-1,1):
            for yy in ye:
                R=[[[x*(.72+d),yy+np.cos(t)*r,.315+np.sin(t)*r] for t in (a if x>0 else a[::-1])] for d,r in ((-.09,.24),(-.09,.30),(-.06,.315),(.07,.315),(.095,.30),(.10,.21))]; s.loft(R,3); R=[[[x*(.72+d),yy+np.cos(t)*r,.315+np.sin(t)*r] for t in (a if x>0 else a[::-1])] for d,r in ((.095,.205),(.085,.17),(.10,.08),(.10,.02))]; s.loft(R,2)
        s.V=np.concatenate(s.V).astype(np.float32)
    def malla(s,bpy,nom,mats):
        me=bpy.data.meshes.new(nom); me.from_pydata(s.V.tolist(),[],s.F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',np.array(s.M,np.int32)); me.polygons.foreach_set('use_smooth',np.array(s.S,bool)); me.update(); 
        import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.set_sharp_from_angle(angle=.7); return me
