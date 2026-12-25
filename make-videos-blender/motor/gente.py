"""peatones 3D procedurales: marcha con apoyo sin deslizamiento (balancin de talon, tobillo y antepie), cinematica inversa de rodilla, abrigo que sigue a las piernas"""
import numpy as np
D2=np.pi/180
def tab(p,xs,ys): return np.interp(np.mod(p,1.)*100,xs,ys)
def pitch(p): return tab(p,[0,7,36,46,54,60,64,72,82,90,96,100],[20,0,0,-9,-28,-46,-56,-48,-14,8,19,20])*D2   # angulo del pie (punta arriba +)
class Persona:
    def __init__(s,seed,alto=1.72,abrigo='largo',sexo=0,sombrero=None,bolso=None,mochila=False,nl=12):
        r=np.random.RandomState(seed); s.r=r; s.H=alto*(1+r.uniform(-.04,.05)); s.ab=abrigo; s.sexo=sexo; s.som=sombrero; s.bol=bolso; s.moc=mochila; s.nl=nl; s.anc=r.uniform(.94,1.1); s.brazo=r.uniform(.5,1.05); s.bolsillo=[r.rand()<.35,r.rand()<.35]
        if bolso: s.bolsillo[0]=False
        s.enc=r.uniform(-.02,.08); s.cab=r.uniform(-.12,.2); s.F=None; s.mat=None; s.cuello=r.rand()<.6; s.sway=r.uniform(.7,1.2); s.rz=r.uniform(0,6.28)
    # ---- piezas
    def tubo(s,C,Rx,Ry,ej=None,tap=(1,1)):
        "loft: centros C (n,3), radios; anillos perpendiculares a z local aproximado por la tangente"
        C=np.asarray(C,float); n=len(C); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; X=np.array([1.,0,0]) if ej is None else ej; Yv=np.cross(T,X); Yv/=np.linalg.norm(Yv,axis=1)[:,None]+1e-9; Xv=np.cross(Yv,T); a=np.arange(s.nl)/s.nl*2*np.pi; ca,sa=np.cos(a),np.sin(a)
        V=C[:,None]+Xv[:,None]*(ca[None,:,None]*np.asarray(Rx)[:,None,None])+Yv[:,None]*(sa[None,:,None]*np.asarray(Ry)[:,None,None]); s.pon(V.reshape(-1,3),n,s.nl,C[0],C[-1])
    def anillos(s,V):
        n,m=V.shape[:2]; s.pon(V.reshape(-1,3),n,m,V[0].mean(0),V[-1].mean(0))
    def pon(s,V,n,m,c0,c1):
        b=s.nv; s.V.append(V); s.V.append(np.array([c0,c1])); s.nv+=len(V)+2
        if s.F is None:
            i=np.arange(n-1)[:,None]; j=np.arange(m)[None]; q=np.stack([i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j],-1).reshape(-1,4)+b; j=np.arange(m); a=b+n*m; t0=np.stack([np.full(m,a),(j+1)%m+b,j+b,j+b],-1); t1=np.stack([np.full(m,a+1),(n-1)*m+j+b,(n-1)*m+(j+1)%m+b,(n-1)*m+(j+1)%m+b],-1); s.Q.append(q); s.T.append(np.concatenate([t0,t1])[:,:3]); s.M.append((len(q),2*m,s.mt))
    def elip(s,c,rx,ry,rz,n=8,giro=None):
        th=np.linspace(.12,np.pi-.12,n); a=np.arange(s.nl)/s.nl*2*np.pi; P=np.stack([np.sin(th)[:,None]*np.cos(a)[None]*rx,np.sin(th)[:,None]*np.sin(a)[None]*ry,np.cos(th)[:,None]*np.ones(s.nl)[None]*rz],-1)
        if giro is not None: P=P@giro.T
        s.anillos(P+np.asarray(c))
    def pose(s,dist,zanc):
        """dist: metros recorridos (define la fase); zanc: longitud de zancada (2 pasos). Devuelve verts en ejes locales: x derecha, y avance (0=cadera), z arriba"""
        s.V=[];s.nv=0
        if s.F is None: s.Q=[];s.T=[];s.M=[]
        H=s.H; p0=dist/zanc+s.rz; th,sh,ta=.245*H,.246*H,.043*H; tal,ante=.045*H,.105*H; hz=th+sh+ta-.013*H
        bob=.013*H*np.cos(2*np.pi*(2*p0-.6)); cz=hz+bob-.006*H; lat=.018*np.sin(2*np.pi*(p0+.05))*s.sway
        J={}
        for k,sg in ((0,-1),(1,1)):
            p=np.mod(p0+.5*k,1.); xf=sg*.052*H
            # tobillo en ejes del cuerpo; durante el apoyo el punto de contacto queda fijo en el mundo
            def apoyo(q):
                yc=(.30-q)*zanc-0.02*H   # tobillo con el pie plano respecto a la cadera
                a=pitch(q); 
                if q<.07: # gira sobre el talon
                    ph=np.array([yc-tal,0.]); v=np.array([tal,ta]); return ph+np.array([v[0]*np.cos(a)-v[1]*np.sin(a),v[0]*np.sin(a)+v[1]*np.cos(a)]),a
                ph=np.array([yc+ante,0.]); v=np.array([-ante,ta]); 
                if a>0:a=0.
                return ph+np.array([v[0]*np.cos(a)-v[1]*np.sin(a),v[0]*np.sin(a)+v[1]*np.cos(a)]),a
            TO=.62
            if p<=TO: (ya,za),a=apoyo(p)
            else:
                u=(p-TO)/(1-TO); A0,_=apoyo(TO); A1,_=apoyo(0.); e=1e-3; d0=(A0-apoyo(TO-e)[0])/e*(1-TO); d1=(apoyo(e)[0]-A1)/e*(1-TO); d1=np.array([d1[0]*.6,d1[1]*.5]); h=[2*u**3-3*u*u+1,u**3-2*u*u+u,-2*u**3+3*u*u,u**3-u*u]; q=h[0]*A0+h[1]*d0*.8+h[2]*A1+h[3]*d1; ya,za=q; a=pitch(p); za=max(za,ta+.012*H+max(0,-np.sin(a))*ante*.75)
            hip=np.array([sg*.05*H+lat,0.,cz]); an=np.array([xf*.8,ya,za]); d=an-hip; L=np.linalg.norm(d); Lm=(th+sh)*.9985
            if L>Lm: an=hip+d*Lm/L; d=an-hip; L=Lm
            c=(th*th+L*L-sh*sh)/(2*th*L); dn=d/L; fw=np.array([0,1.,0]); fw-=dn*fw.dot(dn); fw/=np.linalg.norm(fw); kn=hip+dn*th*c+fw*th*np.sqrt(max(0,1-c*c)); J[k]=(hip,kn,an,a,p)
        # piernas
        fal=s.ab=='falda'; pant=1.0 if not fal else .62
        for k in (0,1):
            hip,kn,an,a,p=J[k]; s.mt=1 if not fal else 3
            t=np.linspace(0,1,6); C=np.concatenate([hip+(kn-hip)*t[:,None]*.93,[kn],kn+(an-kn)*np.linspace(.12,.97,6)[:,None]]); C[5]=hip+(kn-hip)*.9; r=np.array([.052,.05,.046,.041,.036,.034,.0335,.034,.035,.035,.0345,.035,.036])*H*s.anc; r[5:]*=pant; s.tubo(C,r*.95,r)
            s.mt=2; f=np.array([-.9,-.6,-.1,.5,1.1,1.6,1.95]); w=np.array([.018,.026,.027,.026,.030,.026,.014])*H; hh=np.array([.014,.024,.030,.024,.017,.013,.008])*H; y=np.array([-tal,-tal*.75,0,.03*H,.075*H,.11*H,.13*H]); zc=-ta+hh+.002; ca,sa=np.cos(a),np.sin(a); al=np.arange(s.nl)/s.nl*2*np.pi; R=np.stack([np.cos(al)[None]*w[:,None],np.repeat(y[:,None],s.nl,1),zc[:,None]+np.sin(al)[None]*hh[:,None]],-1); toe=np.clip(-a,0,1.)*.55; Y,Z=R[...,1].copy(),R[...,2].copy(); 
            m=Y>.07*H; dy=Y-.07*H; Zb=Z.copy(); Yb=Y.copy(); Yb[m]=(.07*H+dy*np.cos(toe)-(Z+ta)*0)[m]; Zb[m]=(Z+dy*np.sin(toe))[m]; R[...,1]=an[1]+Yb*ca-Zb*sa; R[...,2]=an[2]+Yb*sa+Zb*ca; R[...,0]+=an[0]; s.anillos(R)
        # tronco + abrigo
        s.mt=0; tw=.10*np.sin(2*np.pi*(p0+.02)); lean=.035+s.enc*.6; shz=.818*H+bob; W=(.109 if s.sexo==0 else .097)*H*s.anc
        hem={'largo':.30,'medio':.42,'corto':.485,'falda':.27}[s.ab]*H
        zs=np.array([.872,.874,.862,.850,.838,.820,.797,.765,.735,.70,.665,.63,.595,.56,.53]); cu=1.28 if s.cuello else 1.; rx=np.array([.026,.036*cu,.039*cu,.050,.070,.90*W/H,.985*W/H,.99*W/H,.965*W/H,.925*W/H,.875*W/H,.86*W/H,.875*W/H,.895*W/H,.91*W/H]); ry=np.array([.028,.040*cu,.043*cu,.045,.050,.057,.065,.071,.072,.070,.066,.064,.066,.069,.073])*(1+.06*(s.anc-1)*10)
        if s.sexo: rx[10:12]*=.92; rx[13:]*=1.05
        zs=zs*H+bob; rx=rx*H; ry=ry*H; al=np.arange(s.nl*2)/(s.nl*2)*2*np.pi; nl2=s.nl*2; A=[]
        sq=lambda c,e: np.sign(c)*np.abs(c)**e
        for i in range(len(zs)):
            yy=lean*(zs[i]-cz)*1.0+(.012*H if 6<=i<=9 else 0); tt=tw*np.clip((zs[i]-cz)/(shz-cz),-.4,1); pl=1+(.020*np.sin(al*4+s.rz+zs[i]/H*34)+.016*np.sin(al*7-s.rz*2-zs[i]/H*52+1.5*np.sin(2*np.pi*p0)))*np.clip((.80-zs[i]/H)*9,0,1); x=sq(np.cos(al),.85)*rx[i]*pl; y=sq(np.sin(al),.9)*ry[i]*pl; A.append(np.stack([x*np.cos(tt)-y*np.sin(tt)+lat*(1-.6*np.clip((zs[i]-cz)/(shz-cz),0,1)),x*np.sin(tt)+y*np.cos(tt)+yy,np.full(nl2,zs[i]-.012*H*(np.abs(np.cos(al))**3)*(i in (4,5)))],-1))
        # faldon: envuelve los muslos y rodillas a cada altura
        nf=max(2,int(round((.53*H-hem)/(.032*H)))); zf=np.linspace(.53*H,hem,nf+1)[1:]
        for z in zf:
            q=(.53*H-z)/(.53*H-.27*H); pts=[]
            for k in (0,1):
                hip,kn,an,_,_=J[k]
                if z>kn[2]: w=(hip[2]-z)/max(hip[2]-kn[2],1e-3); c=hip+(kn-hip)*np.clip(w,0,1)
                else: w=(kn[2]-z)/max(kn[2]-an[2],1e-3); c=kn+(an-kn)*np.clip(w,0,1); 
                pts.append(c)
            ymx=max(pts[0][1],pts[1][1])+.058*H; ymn=min(pts[0][1],pts[1][1])-.055*H; ymn=max(ymn,-.17*H); ymx=min(ymx,.17*H); lim=(.074+.035*q)*H; ymx=max(ymx,lim*.85); ymn=min(ymn,-lim*.9); cy=(ymx+ymn)/2; Ry=(ymx-ymn)/2; Rx=(.90*W+(.022*q if s.ab!='falda' else .045*q)*H)
            rip=1+(.022+.045*q)*np.sin(al*6+s.rz*3+1.6*np.sin(2*np.pi*p0))+.018*np.sin(al*9-s.rz+z/H*20)+.02*q*np.sin(al*3-s.rz+4*np.pi*p0); x=sq(np.cos(al),.85)*Rx*rip+lat*.7+.02*H*q*np.sin(2*np.pi*(p0-.12)); y=sq(np.sin(al),.9)*Ry*rip+cy*(.55+.45*q); A.append(np.stack([x,y,np.full(nl2,z)+.006*H*np.sin(al*2+s.rz)*q],-1))
        s.anillos(np.array(A)[:,::-1])
        # brazos
        for k,sg in ((0,-1),(1,1)):
            ph=2*np.pi*(p0+.5*k); amp=s.brazo*(.42 if not s.bolsillo[k] else .08); sw=-amp*np.cos(ph-.15)-.04; fl=.28+.22*np.clip(np.sin(ph+1.8),0,1)*s.brazo
            if s.bolsillo[k]: fl=.75; sw+=-.18
            if s.bol and k==1: sw=sw*.35; fl=.12
            sh_=np.array([sg*W*.90*np.cos(tw),sg*W*.90*np.sin(tw)+lean*(shz-cz),shz-.026*H]); ab_=.045+.04*s.anc; up=np.array([sg*np.sin(ab_),np.sin(sw)*np.cos(ab_),-np.cos(sw)*np.cos(ab_)]); el=sh_+up*.172*H; s2=sw+fl; lo=np.array([sg*(np.sin(ab_)*.25 if not s.bolsillo[k] else -.32),np.sin(s2),-np.cos(s2)]); lo/=np.linalg.norm(lo); wr=el+lo*.15*H; s.mt=0
            t=np.linspace(0,1,5)[:,None]; C=np.concatenate([sh_+(el-sh_)*t*.95,el+(wr-el)*np.linspace(.08,1,5)[:,None]]); r=np.array([.024,.037,.0365,.034,.032,.031,.030,.029,.028,.0275])*H*s.anc; s.tubo(C,r,r*1.12); s.elip(sh_+up*.012*H+np.array([-sg*.006*H,0,-.003*H]),.034*H*s.anc,.040*H*s.anc,.034*H*s.anc,7)
            if not s.bolsillo[k]: s.mt=3; s.elip(wr+lo*.045*H,.017*H,.022*H,.045*H,6)
            else: s.mt=0; s.elip(wr,.02*H,.02*H,.02*H,6)
            if s.bol and k==1:
                s.mt=4; c=wr+np.array([0,0,-.19*H if s.bol=='maletin' else -.17*H]); w,d,h=((.028,.12,.085) if s.bol=='maletin' else (.045,.10,.075)); a2=np.arange(nl2)/nl2*2*np.pi; B=[]
                for z,f in ((-1,.86),(-.93,.98),(-.2,1.02),(.6,.97),(.95,.9),(1.,.8)): B.append(np.stack([sq(np.cos(a2),.5)*w*H*f,sq(np.sin(a2),.4)*d*H*f+.04*np.sin(ph),np.full(nl2,z*h*H)],-1)+c)
                s.anillos(np.array(B)); s.tubo([c+[0,.05*H,.07*H],wr+[0,.02*H,-.03*H],wr+[0,-.02*H,-.03*H],c+[0,-.05*H,.07*H]],[.004*H]*4,[.004*H]*4)
        # cuello y cabeza
        yh=lean*(shz-cz)+.012*H+s.enc*.12*H; hb=.872*H+bob; s.mt=3; s.tubo([[lat*.4,yh-.008*H,.835*H+bob],[lat*.4,yh,.865*H+bob],[lat*.4,yh+.006*H,.895*H+bob]],[.034*H,.031*H,.032*H],[.036*H,.033*H,.034*H])
        c=np.array([lat*.4,yh+.012*H,.935*H+bob]); gz=s.cab*.6+.04*np.sin(2*np.pi*p0); G=np.array([[np.cos(gz),-np.sin(gz),0],[np.sin(gz),np.cos(gz),0],[0,0,1]]); s.elip(c,.0445*H,.056*H,.066*H,9,G); s.elip(c+G@np.array([0,.018*H,-.03*H]),.034*H,.038*H,.036*H,6,G)
        s.mt=5; 
        if s.som=='ala': 
            s.elip(c+[0,0,.034*H],.050*H,.061*H,.05*H,7,G); a2=np.arange(nl2)/nl2*2*np.pi; B=[np.stack([np.cos(a2)*r_*H,np.sin(a2)*r_*1.12*H,np.full(nl2,z)-.012*H*np.abs(np.sin(a2))*(r_>.07)],-1)@G.T+c for r_,z in ((.05,.028*H),(.092,.022*H),(.094,.026*H),(.05,.034*H))]; s.anillos(np.array(B))
        elif s.som=='gorra': s.elip(c+[0,0,.018*H],.052*H,.066*H,.056*H,7,G); s.elip(c+G@np.array([0,.062*H,.018*H]),.034*H,.032*H,.006*H,5,G)
        elif s.som=='capucha': s.elip(c+[0,-.012*H,-.004*H],.062*H,.072*H,.08*H,8,G); s.elip(c+[0,-.03*H,-.06*H],.07*H,.055*H,.04*H,6,G)
        elif s.som=='largo': s.elip(c+[0,-.008*H,.008*H],.052*H,.064*H,.066*H,8,G); s.elip(c+[0,-.03*H,-.05*H],.05*H,.034*H,.075*H,7,G)
        else: s.elip(c+[0,-.01*H,.012*H],.0485*H,.060*H,.0615*H,8,G)
        if s.moc:
            s.mt=4; yb=lean*(.70*H-cz)-.10*H; a2=np.arange(nl2)/nl2*2*np.pi; B=[np.stack([sq(np.cos(a2),.6)*.085*H*f,sq(np.sin(a2),.6)*.052*H*f+yb,np.full(nl2,z*H+bob)],-1) for z,f in ((.575,.7),(.585,.95),(.65,1.05),(.72,1.02),(.79,.92),(.81,.6))]; s.anillos(np.array(B)); [s.tubo([[sg*.055*H,yb-.01*H,.80*H+bob],[sg*.062*H,yb+.045*H,.836*H+bob],[sg*.066*H,yb+.10*H,.822*H+bob],[sg*.07*H,yb+.15*H,.76*H+bob]],[.013*H]*4,[.006*H]*4) for sg in (-1,1)]; B=[np.stack([sq(np.cos(a2),.6)*.062*H*f,sq(np.sin(a2),.6)*.022*H*f+yb-.055*H,np.full(nl2,z*H+bob)],-1) for z,f in ((.60,.8),(.61,1.),(.67,1.),(.68,.8))]; s.anillos(np.array(B))
        V=np.concatenate(s.V).astype(np.float32)
        if s.F is None: s.F=(np.concatenate(s.Q),np.concatenate(s.T)); s.mat=np.concatenate([np.full(q,m) for q,_,m in s.M]+[np.full(t,m) for _,t,m in s.M]).astype(np.int32)
        return V
