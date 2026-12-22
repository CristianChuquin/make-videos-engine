from soma import *
from soma import _c
# ---------- paleta semántica (la de las figuras de la clase, llevada a luz)
STEM=M(deep='#4a1020',base='#ff7d4e',rim='#ffc490',ac=.50,ae=.93,rimk=1.05,sss=.62,spec=.75,tex=.42,gran=.30,granf=1.1,texf=.5,bump=.09,halo=.022,halor=34)
REST=M(deep='#4f2404',base='#ffa814',rim='#ffe07a',ac=.50,ae=.93,rimk=1.0,sss=.6,spec=.7,tex=.4,gran=.3,granf=1.1,bump=.09,halo=.02,halor=30)
PROG=M(deep='#032b26',base='#12c98a',rim='#8dffcb',ac=.50,ae=.93,rimk=.95,sss=.6,spec=.7,tex=.4,gran=.3,granf=1.1,bump=.09,halo=.02,halor=30)
TERM=M(deep='#36062f',base='#e02b8e',rim='#ffa3d8',ac=.52,ae=.93,rimk=.95,sss=.55,spec=.7,tex=.4,gran=.3,granf=1.1,bump=.1,halo=.02,halor=30)
NUC=M(deep='#0b1250',base='#3f63ff',rim='#a9c0ff',ac=.86,ae=.97,rimk=.75,sss=.6,spec=.45,tex=.35,texf=.55,gran=.45,granf=1.0,bump=.10,bumpf=.8,chrom=.75,halo=.05,halor=20)
NUCO=M(deep='#141049',base='#8f9bff',rim='#dfe3ff',ac=.8,ae=.9,rimk=.4,sss=.3,spec=.25,tex=.5,gran=0,halo=0)
MITO=M(deep='#5c1410',base='#ff6f4d',rim='#ffd0b0',ac=.85,ae=.96,rimk=.7,sss=.5,spec=.5,tex=.2,gran=0,bump=.05,halo=0,stripe=.55,stripef=30)
CHROM=M(deep='#1b1468',base='#8ea2ff',rim='#e6ecff',ac=.98,ae=1,rimk=.8,sss=.4,spec=.6,tex=.3,gran=0,bump=.12,halo=.08,halor=12)
RBC=M(deep='#4a0208',base='#f0202e',rim='#ff9a8a',ac=.93,ae=.98,rimk=.7,sss=.75,spec=.7,tex=.14,gran=0,bump=.04,halo=.02,halor=20)
def nucleus(st,x,y,r,t,seed=0,mat=NUC,op=1,blur=0,sq=1.,ang=0,nucl=True,**ov):
    st.body([('e',0,0,0,0,r*sq,r/sq,0)],mat,at=(x,y),ang=ang+.08*math.sin(t*.4+seed),op=op,blur=blur,seed=seed,wob=r*.05,**ov)
    if nucl and blur<14: st.body([('e',0,0,0,0,r*.27,r*.24,0)],NUCO,at=(x+r*.26*math.cos(seed*2+t*.1),y+r*.2*math.sin(seed*2+t*.1)),op=op*.85,blur=blur+1.5*st.z*st.k,seed=seed+3)
def mitos(st,x,y,r,t,seed,n=6,op=1,blur=0,rin=.62,rout=.84,keep=None,mat=MITO):
    for i in range(n):
        a=TAU*(i+h1(i,seed)*.7)/n+.10*math.sin(t*.35+i)+t*.03; q=r*lerp(rin,rout,h1(i,seed+1)); px,py=x+q*math.cos(a),y+q*math.sin(a)
        if keep and not keep(px,py): continue
        L_=r*lerp(.075,.13,h1(i,seed+2)); an=a+1.57+.9*(h1(i,seed+4)-.5)+.25*math.sin(t*.6+i); b=.25*L_
        st.body([('c',0,L_*.4,-L_,b,r*.045,0,-b*.6,r*.052),('c',0,L_*.4,0,-b*.6,r*.052,L_,b,r*.045)],mat,at=(px,py),ang=an,op=op*.9,blur=blur,scl=L_*2.2,seed=i+seed)
ERM=M(deep='#3a1560',base='#b98cff',rim='#e8d6ff',ac=.75,ae=.95,rimk=.7,sss=.5,spec=.3,tex=.2,gran=0,bump=.05,halo=0)
GOL=M(deep='#5a2408',base='#ffc04a',rim='#fff0b0',ac=.85,ae=.96,rimk=.8,sss=.6,spec=.45,tex=.1,gran=0,bump=.04,halo=0)
def organelles(st,x,y,r,t,seed=0,op=1,blur=0):
    """retículo rugoso, Golgi, centrosoma con microtúbulos y vesículas que viajan"""
    if op<=.01: return
    a0=seed*1.7+.12*math.sin(t*.25)
    cx,cy=x+r*.50*math.cos(a0+2.4),y+r*.50*math.sin(a0+2.4)
    for i in range(16):
        a=TAU*i/16+.2*h1(i,seed); q=[]; L_=r*lerp(.30,.95,.5+.5*math.cos(a-(a0+2.4)+math.pi))
        for j in range(9):
            u=j/8; b_=a+.35*math.sin(u*2.6+i+t*.3)*u; X,Y=cx+L_*u*math.cos(b_),cy+L_*u*math.sin(b_)
            if math.hypot(X-x,Y-y)>r*.93: break
            q.append((X,Y,r*.010,.9*(1-u*.6)))
        if len(q)>2: st.line(q,'#8fe0d8',inten=.16*op,halo=.02*op,halor=5,alpha=.15)
    for k in range(4):
        rr=r*(.51+.052*k); sp=lerp(1.35,.85,k/3); P=[]
        for j in range(17): u=j/16; a=a0+(u-.5)*2*sp+.10*k; q=rr+r*.014*math.sin(u*17+k*1.3+t*.8); P.append((q*math.cos(a),q*math.sin(a)))
        st.body([('c',0,1,*p,r*.0165,*q,r*.0165) for p,q in zip(P,P[1:])],ERM,at=(x,y),op=op*.85,blur=blur,T=r*.018,scl=r*.3,seed=k)
        st.dots([(x+(1+.036/ (rr/r) * (1 if j%2 else -1))*lerp(*[P[j//2][0],P[j//2+1][0]],.5*(j%2)),y+(1+.036/(rr/r)*(1 if j%2 else -1))*lerp(P[j//2][1],P[j//2+1][1],.5*(j%2)),r*.0085,.3+blur,1.,.75,.9,op*.9,1) for j in range(32)])
    ga=a0+3.5; gx,gy=x+r*.66*math.cos(ga),y+r*.66*math.sin(ga)
    for k in range(5):
        P=[]; w=r*lerp(.19,.12,abs(k-1.5)/3)
        for j in range(9): u=(j/8-.5)*2; P.append((u*w,(k-2)*r*.037+u*u*r*.055+r*.004*math.sin(t+j)))
        st.body([('c',0,1,*p,r*(.015+.009*abs(i-3.5)/3.5),*q,r*(.015+.009*abs(i-2.5)/3.5)) for i,(p,q) in enumerate(zip(P,P[1:]))],GOL,at=(gx,gy),ang=ga-math.pi/2,op=op*.95,blur=blur,T=r*.018,scl=r*.3,seed=k)
    for i in range(16):
        u=(h1(i,seed+5)+t*.05)%1; a=ga+(h1(i,seed+6)-.5)*(1.1+u*1.6); q=r*lerp(.62,.93,u) if i%3 else r*lerp(.75,.55,u); st.body([('e',0,0,0,0,r*.021,r*.021,0)],GOL if i%2 else ERM,at=(x+q*math.cos(a),y+q*math.sin(a)),op=op*math.sin(u*math.pi)**.5,blur=blur,scl=r*.04)
    for s_ in (0,1): a=a0+2.4+s_*1.57; st.body([('c',0,1,cx-r*.03*math.cos(a),cy-r*.03*math.sin(a),r*.014,cx+r*.03*math.cos(a),cy+r*.03*math.sin(a),r*.014)],MYE,at=(0,0),op=op,blur=blur,scl=r*.06,stripe=.4,stripef=40)
def coat(st,x,y,r,t,seed=0,op=1,n=54,sq=1.):
    """receptores y glucocálix: pelitos que asoman por la membrana"""
    for i in range(n):
        a=TAU*(i+.6*h1(i,seed))/n+.02*math.sin(t*.7+i); l=r*(.030+.028*h1(i,seed+1)); c,s_=math.cos(a),math.sin(a); r0=r*.93; w=a+.25*math.sin(t*1.8+i*1.3); X,Y=x+r0*c,y+r0*s_; e=(x+r*1.01*c+l*math.cos(w),y+r*1.01*s_+l*math.sin(w))
        st.line([(X,Y,r*.012,.8),(*e,r*.009,1)],'#ffd2a8',inten=.45*op,halo=0,alpha=.7); st.dots([(*e,r*.0125,.4,1.,.72,.42,op*.95,1)])
def cell(st,x,y,r,t,mat=STEM,seed=0,op=1,blur=0,nuc=.44,organ=True,sq=1.,ang=0,nmat=NUC,nx=0,ny=0,front=True,shadow=True,wobk=.045,**ov):
    if op<=.003: return
    px,py=st.P(x,y); R=r*st.z*st.k*1.5
    if px<-R or px>st.W+R or py<-R or py>st.H+R: return
    if shadow: st.body([('e',0,0,0,0,r*1.02,r*1.0,0)],mat,at=(x+r*.10,y+r*.16),op=op,blur=blur+r*st.z*.30,mode=1,ac=.55,halo=0)
    shp=[('e',0,0,0,0,r*sq,r/sq,0)]; w=r*wobk
    st.body(shp,mat,at=(x,y),ang=ang,op=op,blur=blur,seed=seed,wob=w,spec=0,rimk=mat['rimk']*.35,**ov)
    big=r*st.z*st.k if organ else 0
    if big>95*st.k and blur<4: organelles(st,x,y,r,t,seed,op=op*ss(big/st.k,95,150),blur=blur+.6)
    if organ and blur<10: mitos(st,x,y,r,t,seed,n=8 if big>150*st.k else 6,op=op,blur=blur+1)
    if nuc: nucleus(st,x+nx+r*.05*math.sin(seed*3.1),y+ny+r*.04*math.cos(seed*1.7),r*nuc,t,seed,mat=nmat,op=op,blur=blur)
    if front: st.body(shp,mat,at=(x,y),ang=ang,op=op,blur=blur,seed=seed,wob=w,**dict(dict(ac=.05,ae=.30,tex=.15,gran=0,refr=r*.10 if blur<6 else 0,halo=0,sss=.35),**ov))
def dividing(st,x,y,r,t,p,ang=0,mat=STEM,mat2=None,seed=0,op=1,chrom=True,det=None,ratio=1.):
    """mitosis completa. p: 0 interfase → .22 condensación → .42 metafase → .62 anafase → .85 citocinesis → 1 dos hijas separadas."""
    mat2=mat2 or mat; ca,sa=math.cos(ang),math.sin(ang); W=lambda u,v:(x+u*ca-v*sa,y+u*sa+v*ca)
    el=ss(p,.40,.72); cyt=ss(p,.60,.88); sep=ss(p,.80,1.0); r1=r*lerp(1,.80,ss(p,.55,.9)); r2=r1*ratio; D=r*(.42*el+.52*cyt+.42*sep)
    k=lerp(r*.95,r*.10,cyt)*(1-sep*.96); inf=k*.25*max(0,1-2*D/k)**2; r1-=inf; r2-=inf
    if p<.40: shp=[('e',0,0,0,0,r*(1+.03*ss(p,.2,.4)),r*(1-.02*ss(p,.2,.4)),0)]
    else: shp=[('e',0,k,-D,0,r1,r1*lerp(1,1.03,cyt),0),('e',0,k,D,0,r2,r2*lerp(1,1.03,cyt),0)]
    split=mat2 is not mat; cf=ss(p,.72,1.) if split else 0
    def layer(front):
        o=dict(ac=.05,ae=.30,tex=.15,gran=0,refr=r*.08,halo=0,sss=.35) if front else dict(spec=0,rimk=mat['rimk']*.35)
        if not split or p<.72: st.body(shp,mat,at=(x,y),ang=ang,op=op,seed=seed,wob=r*.04,scl=r*2,**o)
        else:
            m2=dict(mat2); 
            for c in ('deep','base','rim'): m2[c]=cmix(mat[c],mat2[c],cf)
            a,b=W(-D,0),W(D,0); 
            for (cx,cy),mm,rr,sg in ((a,mat,r1,1),(b,m2,r2,-1)): st.body([('e',0,0,0,0,rr,rr*1.03,0),('e',0,k*.6,sg*D*.52*(1-sep),0,rr*.45*(1-sep)+.1,rr*.40*(1-sep)+.1,0)],mm,at=(cx,cy),ang=ang,op=op,seed=seed+(sg<0),wob=rr*.04,scl=rr*2,**o)
    st.body([('e',0,0,0,0,r*(1.02+.5*el),r,0)],mat,at=(x+r*.1,y+r*.17),ang=ang,op=op,blur=r*st.z*.3,mode=1,ac=.55,halo=0)
    layer(0)
    if p<.24: organelles(st,x,y,r,t,seed,op=op*(1-ss(p,.12,.24)),blur=.6)
    nm=8 if r1*st.z>150 else 6
    if p>.86 and r1*st.z>95: [organelles(st,*W(s_*D,0),r1,t,seed+q_,op=op*ss(p,.88,1)*ss(r1*st.z,95,150),blur=.6) for s_,q_ in ((-1,0),(1,4))]
    mitos(st,*W(-D,0),r1,t,seed,n=nm,op=op,blur=1); mitos(st,*W(D,0),r2,t,seed+4,n=nm,op=op*ss(p,.45,.6),blur=1) if p>.45 else None
    if det: det(W,D,r1)
    env=1-ss(p,.16,.26); ref=ss(p,.76,.88)
    if env>0: nucleus(st,*W(0,0),r*.44,t,seed,op=op*env)
    if chrom and p>.10 and ref<1:
        ca_=ss(p,.10,.24)*(1-ref); met=ss(p,.24,.40); ana=ss(p,.44,.66); N=8
        if met>0 and cyt<1:
            sp=op*met*(1-cyt)*.5; pol=r*(.70+.55*el)
            for s in (-1,1):
                for i in range(9):
                    v=(i-4)/4; q=[]; 
                    for j in range(9):
                        f=j/8; u=lerp(s*pol,s*r*.02,f); vv=v*r*.62*math.sin(f*1.45)*lerp(1,.62,ana); q.append((*W(u,vv),r*.012,1))
                    st.line(q,'#9fe8ff',inten=sp*.8,halo=sp*.25,halor=5)
                st.dots([(*W(s*pol,0),r*.045,2,1.4,1.2,.7,sp*2,0)])
        for i in range(N):
            ra=TAU*h1(i,seed+9); rr=r*.30*math.sqrt(h1(i,seed+8)); u0,v0=rr*math.cos(ra),rr*math.sin(ra); v1=(i-(N-1)/2)*r*.125; an0=TAU*h1(i,seed+7)
            for s in (-1,1):
                u=lerp(u0,0,met)+s*r*.030+s*ana*(r*.50+D*.42)+(.012*r*math.sin(t*3+i) if met<1 or ana<.02 else 0); v=lerp(v0,v1,met)*lerp(1,.62,ana)
                an=lerp(an0,math.pi/2+.5*(h1(i,seed+5)-.5),met); l=r*lerp(.10,.115,met)*(.75+.5*h1(i,seed+3)); w=r*.027
                c1,s1=math.cos(an),math.sin(an); ex=s*r*.075*met*(1-ana); a0=(u-l*c1+ex*(h1(i,seed+6)-.1),v-l*s1); a1=(u+l*c1+ex*(h1(i,seed+4)-.1),v+l*s1); mid=(u,v)
                if ana>0: q=l*1.25; a0=(lerp(a0[0],u-s*q,ana),lerp(a0[1],v-q*.62,ana)); a1=(lerp(a1[0],u-s*q*.9,ana),lerp(a1[1],v+q*.62,ana))
                hue=cmix('#6f86ff','#ff7bd0',h1(i,seed+12)*.75); st.body([('c',0,w,a0[0],a0[1],w,mid[0],mid[1],w*.92),('c',0,w,mid[0],mid[1],w*.92,a1[0],a1[1],w)],CHROM,at=(x,y),ang=ang,op=op*ca_*(1-ss(p,.74,.84)),base=hue,scl=r*.4,seed=i)
    if ref>0: nucleus(st,*W(-D,0),r1*.44*(.7+.3*ref),t,seed,op=op*ref); nucleus(st,*W(D,0),r2*.44*(.7+.3*ref),t,seed+4,op=op*ref)
    layer(1); return W(-D,0),W(D,0),r1,r2
def dust(st,t,n=70,seed=0,col='#ffcf9a',a=.5,par=.6,spread=1.3):
    c=lin(col); A=[]
    for i in range(n):
        d=.35+1.1*h1(i,seed); x=((h1(i,seed+1)*2400+t*(6+10*h1(i,seed+2))*d+14*math.sin(t*.4+i))%2400-1200)*spread; y=((h1(i,seed+3)*1400-t*(5+9*h1(i,seed+4))*d)%1400-700)*spread; big=h1(i,seed+5)>.86; r=lerp(1.0,2.8,h1(i,seed+6)) if not big else lerp(9,26,h1(i,seed+7)); tw=.6+.4*math.sin(t*1.3+i*3)
        A.append((x+960,y+540,r,1.2 if not big else r*.5,*c,(a*tw if not big else a*.07),0))
    st.dots(A,world=False)
BG0=dict(ink=('#04070f','#10203a','#2b2346'))

# ---------- intestino: vellosidad y cripta como cinta viva
ENT=M(deep='#4a1230',base='#ff8f86',rim='#ffd0c0',ac=.70,ae=.97,rimk=.8,sss=.6,spec=.45,tex=.35,gran=.35,granf=.9,texf=.5,bump=.08,halo=0)
GOB=M(deep='#123a4a',base='#8fe6e0',rim='#e0fffb',ac=.55,ae=.9,rimk=.8,sss=.6,spec=.6,tex=.5,gran=.8,granf=1.4,texf=.6,halo=0)
PAN=M(deep='#2a1055',base='#a46bff',rim='#dcc4ff',ac=.72,ae=.97,rimk=.8,sss=.5,spec=.45,tex=.35,gran=1.2,granf=1.4,halo=0)
class Gut:
    Rv,Rc,Xc,H,D,cw,ch=150.,60.,262.,900.,360.,37.,78.
    def __init__(s):
        P=[]; Xc,Rc,Rv,H,D=s.Xc,s.Rc,s.Rv,s.H,s.D
        for i in range(14): a=math.pi/2+math.pi/2*i/13; P.append((Xc+Rc*math.cos(a),D-Rc+Rc*math.sin(a)))
        P.append((Xc-Rc,70))
        for i in range(1,24): f=i/24; e=f*f*(3-2*f); P.append((lerp(Xc-Rc,Rv,e),lerp(60,-110,f)))
        P.append((Rv,-H))
        for i in range(1,30): a=math.pi/2*i/29; P.append((Rv*math.cos(a),-H-Rv*math.sin(a)))
        P=np.array(P); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s.L=d[-1]; q=np.linspace(0,s.L,1600); X=np.interp(q,d,P[:,0]); Y=np.interp(q,d,P[:,1]); k=np.ones(41)/41
        X2=np.convolve(np.pad(X,20,'edge'),k,'valid'); Y2=np.convolve(np.pad(Y,20,'edge'),k,'valid'); X2[-30:]=X[-30:]; Y2[-30:]=Y[-30:]; X2[:25]=X[:25]; Y2[:25]=Y[:25]
        s.X,s.Y=X2,Y2; tx,ty=np.gradient(X2),np.gradient(Y2); l=np.hypot(tx,ty); s.nx,s.ny=-ty/l,tx/l; s.n=int(s.L//s.cw)
    def at(s,q): i=clamp(q/s.L)*1599; j=int(min(i,1598)); f=i-j; g=lambda A:A[j]*(1-f)+A[j+1]*f; return g(s.X),g(s.Y),g(s.nx),g(s.ny)
G=Gut()
def colcell(st,x,y,nx,ny,w,h,t,mat,seed,op=1,blur=0,lod=2,brush=1.,npos=-.20,hot=0,nmat=NUC,shade=1.):
    ang=math.atan2(ny,nx); br=1+.03*math.sin(t*1.1+seed*2.3); h2=h*br/2; w2=w*.54
    sh=[('b',0,0,0,0,h2,w2,0,w*.36)]
    st.body(sh,mat,at=(x,y),ang=ang,op=op,blur=blur,seed=seed,scl=h*.7,T=w*.52,wob=1.6,emis=hot,shade=shade)
    if lod>0: st.body([('e',0,0,h*npos,0,h*.17,w*.30,0)],nmat,at=(x,y),ang=ang,op=op,blur=blur+.3,seed=seed,scl=h*.36,wob=1.,shade=shade)
    if brush>0 and lod>0:
        c=_c(mat['rim'])*.75*op*brush*shade; tx,ty=-ny,nx; n=7 if lod>1 else 4; hx,hy=x+nx*h2,y+ny*h2
        for i in range(n): u=(i+.5)/n-.5; q=u*w*.92; b=1.3*math.sin(t*2+i+seed); st.line([(hx+tx*q-nx*3,hy+ty*q-ny*3),(hx+tx*(q+b)+nx*9,hy+ty*(q+b)+ny*9)],c,w=2.6 if lod>1 else 4,inten=.8,halo=0,alpha=.9*op)
CORE=M(deep='#12040f',base='#5c1a30',rim='#8a3a50',ac=.97,ae=.95,rimk=.25,sss=.25,spec=0,tex=.75,texf=.9,gran=.5,granf=1.3,bump=.22,halo=0,T=95)
def gut(st,t,speed=1.,vs=(-1,0,1),blur=0,op=1,par=1,lod=2,ox=0,oy=0,shade=1,flash=0,shed=True,sway=1.,paneth=1,sd0=0,hvar=1.,grow=1.,labf=None,matf=None):
    """speed: células por segundo que pasan por un punto. Todas suben de la cripta a la punta."""
    z=st.z**par; Xm=960/z+150; Ym=540/z+120; CX,CY=st.camx*par,st.camy*par; vis=lambda x,y,m=0: abs(x-CX)<Xm+m and abs(y-CY)<Ym+m
    B=lambda *a,**k: st.body(*a,par=par,**k)
    info={}
    for v in vs:
        hs=(1. if v==0 and sd0==0 else 1-hvar*(.20*h1(v,3+sd0)))*grow; a1=sway*(20+14*h1(v,4+sd0)); p1=v*2.1+sd0
        def warp(x,y,v=v,hs=hs,a1=a1,p1=p1):
            y2=y*hs if y<0 else y; q=ss(-y2,-60,520); w=q*(a1*math.sin(y2*.0036+p1+t*.33)+sway*.018*(-y2)*math.sin(t*.27+p1)); d=q*a1*.0036*math.cos(y2*.0036+p1+t*.33); return ox+v*2*G.Xc+x+w,oy+y2,math.atan(d)
        info[v]=warp
    sh=[]
    for v in vs:
        wp=info[v]; pts=[wp(0,y) for y in range(-int(G.H),101,125)]
        if not any(vis(p[0],p[1],260) for p in pts): continue
        sh+=[('c',0,30,a[0],a[1],G.Rv-36,b_[0],b_[1],G.Rv-36) for a,b_ in zip(pts,pts[1:])]; q=wp(0,0); sh.append(('c',0,50,q[0],oy+70,G.Xc-G.Rc-46,q[0],oy+420,G.Xc-G.Rc-44))
    if sh: sh.append(('b',0,90,CX,oy+720,Xm+300,330,0,40)); B(sh,CORE,at=(0,0),op=op,blur=blur+3,scl=300,seed=sd0,shade=shade)
    for v in vs:
        wp=info[v]
        if lod>1:  # red capilar con glóbulos
            for sg in (-1,1):
                f=lambda u:wp(sg*(66+13*math.sin(u*9+v*2+sg))*(math.cos(max(0,(u-.93)/.07)*math.pi/2)),lerp(430,-G.H-46,u) if u<.93 else lerp(430,-G.H-46,.93)-66*math.sin((u-.93)/.07*math.pi/2))
                pts=[f(j/30*.93) for j in range(31)]+[f(.93+.07*j/8) for j in range(1,9)]; seg=[(a,c) for a,c in zip(pts,pts[1:]) if vis(a[0],a[1],60)]
                if seg: B([('c',0,8,a[0],a[1],12.5,c[0],c[1],12.5) for a,c in seg],RBC,at=(0,0),op=op*.92,blur=blur+1.5,scl=60,T=12.5,shade=shade*.55)
                if sg>0:
                    for j in range(7):
                        u=.16+j*.115+.05*(h1(j,v+9)-.5); du=.10*(h1(j,v+4)-.5); g=lambda q:wp(lerp(-66,66,q)+6*math.sin(u*9),lerp(430,-G.H-46,u+du*(q-.5)+.018*math.sin(q*math.pi)*(1 if h1(j,v)>.5 else -1)+.006*math.sin(q*9+j))); pq=[g(m/7) for m in range(8)]
                        if vis(pq[0][0],pq[0][1],80): B([('c',0,4,a[0],a[1],6.2+1.5*math.sin(m*2+j),c[0],c[1],6.2+1.5*math.sin(m*2+2+j)) for m,(a,c) in enumerate(zip(pq,pq[1:]))],RBC,at=(0,0),op=op*.8,blur=blur+2.2,scl=60,T=7,shade=shade*.42)
                for j in range(50):
                    u=(j/50+h1(j,v)*.012+t*.03*sg)%1; p,q=f(u),f(min(1,u+.01))
                    if vis(p[0],p[1],-60): B([('e',0,0,0,0,10,6.2,0)],RBC,at=(p[0],p[1]),ang=math.atan2(q[1]-p[1],q[0]-p[0])+.4*math.sin(j+t),op=op,blur=blur+.4,emis=.22,shade=shade)
        for sg in (1,-1):
            off=h1(v*2+sg,21+sd0)*7; ph=t*speed+off; k0=math.floor(ph); fr=ph-k0
            for i in range(-1,G.n+1):
                q=(i+fr)*G.cw+G.cw*.5; idn=(i-k0)%997
                if q<0 or q>G.L: continue
                x,y,nx,ny=G.at(q); wx,wy,da=wp(sg*x,y)
                if not vis(wx,wy): continue
                f=q/G.L; sd=idn%97+v*13+(50 if sg<0 else 0); nx*=sg; c,s_=math.cos(-da),math.sin(-da); nx,ny=nx*c-ny*s_,nx*s_+ny*c; hot=0
                if f<.082 and paneth:
                    a=math.atan2(ny,nx); B([('c',0,0,-20,0,19,17,0,9)],PAN,at=(wx,wy),ang=a,op=op,blur=blur,seed=sd,scl=60,T=18,shade=shade,wob=1.4)
                    if lod: B([('e',0,0,-20,0,10,9,0)],NUC,at=(wx,wy),ang=a,op=op,blur=blur+.3,seed=sd,scl=24,shade=shade)
                    continue
                if f<.145: mat=STEM; hot=.40+.22*math.sin(t*2+idn)
                else:
                    e=ss(f,.14,.40); mat=dict(ENT)
                    for c_ in ('deep','base','rim'): mat[c_]=cmix(STEM[c_],ENT[c_],e)
                if f>.30 and h1(idn,v*3+sg+7+sd0)>.87: mat=GOB
                if flash and .08<f<.42: hot+=flash*(.5+.5*math.sin(t*5-f*40))
                sc=lerp(1,hs,ss(-y,0,200)); cw=G.cw*1.02; nm=NUC
                if matf:
                    r_=matf(v,sg,f,mat,hot)
                    if r_: mat,hot=r_
                if labf:
                    q_=labf(v,sg,f,idn)
                    if q_>.02: nm=dict(NUC); nm['deep']=cmix(NUC['deep'],'#4a6a00',q_); nm['base']=cmix(NUC['base'],'#e6ff4a',q_); nm['rim']=cmix(NUC['rim'],'#fdffd0',q_); nm['emis']=.9*q_; nm['halo']=.16*q_; nm['halor']=16; nm['chrom']=.75*(1-q_)
                if par==1: colcell(st,wx,wy,nx,ny,cw,G.ch*(1+.16*(h1(sd,2)-.4)),t,mat,sd,op=op,blur=blur,lod=lod,brush=ss(f,.28,.5),hot=hot,shade=shade,npos=-.22+.10*(h1(sd,5)-.5),nmat=nm)
                else: B([('b',0,0,0,0,G.ch*.5,cw*.54,0,cw*.36)],mat,at=(wx,wy),ang=math.atan2(ny,nx),op=op,blur=blur,seed=sd,scl=G.ch*.7,T=cw*.52,shade=shade); B([('e',0,0,-16,0,13,11,0)],NUC,at=(wx,wy),ang=math.atan2(ny,nx),op=op*.8,blur=blur,scl=26,shade=shade)
            if shed:
                for j in range(9):
                    a=(j+fr)/speed; idn=(G.n+1+j-k0)%997
                    if h1(idn,5)<.25: continue
                    s1=h1(idn,3)-.5; tx,ty,_=wp(sg*18,-G.H-G.Rv); x=tx+sg*(20*a)+(60*a+10*a*a)*s1+18*math.sin(a*1.2+idn); y=ty-34-44*a-8*a*a*(.6+h1(idn,8)); o=op*(1-ss(a,3.4,6.))
                    if o<=0 or not vis(x,y): continue
                    m=dict(ENT); g=ss(a,0,3.5)
                    for c in ('deep','base','rim'): m[c]=cmix(ENT[c],{'deep':'#160c28','base':'#8a6c9c','rim':'#cdb6dc'}[c],g*.85)
                    w=lerp(1.5,1.06,ss(a,0,1.4))
                    if par==1: cell(st,x,y,26*(1-.28*g),t,m,seed=idn%31,op=o,blur=blur,organ=False,sq=w**.5,ang=1.57+a*s1*2.4,shadow=False)
                    else: B([('e',0,0,0,0,26,26,0)],m,at=(x,y),op=o,blur=blur,shade=shade)
    return info

# ---------- piel
DER=M(deep='#160709',base='#5e2830',rim='#8a4a4a',ac=.98,ae=.96,rimk=.2,sss=.2,spec=0,tex=.6,texf=1.2,gran=.2,bump=.3,halo=0,T=120)
_th=np.array([lerp(74,15,ss(u,.6,7.5)) for u in np.arange(0,20,.05)]); _Hc=np.r_[0,np.cumsum(_th)*.05]
def skin(st,t,rate=.55,blur=0,op=1,shade=1,X0=0,Y0=250,stem=1.):
    z=st.z; Xm=960/z+130; base=lambda x:Y0+46*math.sin(x*.0062+.4)+16*math.sin(x*.017+1.7)
    N=int(Xm*2/30)+2; pts=[(st.camx-Xm+i*30,base(st.camx-Xm+i*30)) for i in range(N)]
    st.body([('c',0,60,a[0],a[1]+400,352,c[0],c[1]+400,352) for a,c in zip(pts[::4],pts[4::4])],DER,at=(0,0),op=op,blur=blur+2,scl=340,shade=shade)
    for i in range(26): # colágeno
        x=((i*173.3)%(2*Xm))-Xm+st.camx; y=base(x)+110+230*h1(i,4); q=[(x+j*26,y+9*math.sin(j*.9+i)+j*(h1(i,6)-.5)*10,5) for j in range(9)]; st.line(q,'#d98a94',inten=.16,halo=.02,halor=8,alpha=.10)
    st.line([(x,y+42) for x,y in pts],'#ffd9a0',w=7,inten=.55,halo=.10,halor=16,alpha=.5)
    ph=t*rate; k0=math.floor(ph); fr=ph-k0; cw=88
    for j in range(15,-1,-1):
        u=j+fr-.0; idr=j-k0
        h=float(np.interp(u,np.arange(len(_Hc))*.05,_Hc)); th=float(np.interp(u,np.arange(0,20,.05),_th)); e=ss(u,1,7); co=ss(u,6.6,8.4); lift=max(0,u-11.4)
        m=dict(ENT)
        for c in ('deep','base','rim'): m[c]=cmix(cmix(STEM[c],{'deep':'#5a1a1e','base':'#f2866c','rim':'#ffd2b8'}[c],ss(u,0.6,3)),{'deep':'#5a3d3a','base':'#e6bd9a','rim':'#fff0dc'}[c],co)
        m['ac']=lerp(lerp(.80,.62,co),.30,ss(lift,.1,.8)); m['ae']=lerp(.95,.72,ss(lift,.1,.8)); m['gran']=.4+1.1*math.exp(-((u-6.3)/1.1)**2); m['tex']=lerp(lerp(.35,.6,co),.22,ss(lift,.1,.8)); m['sss']=lerp(.6,1.1,ss(lift,.1,.8)); m['bump']=.08
        n0=int((st.camx-Xm)//cw)-1
        for i in range(n0,n0+int(2*Xm/cw)+4):
            r=h1(i,idr%211); x=(i+.5*(idr%2)+.24*(r-.5))*cw; dmp=1-ss(u,1,9)*.86; wy=Y0+(base(x)-Y0)*dmp; y=wy-h-th*.3; rot=0; o=op
            if lift>0:
                a=lift*(.5+r); x+=(h1(i,idr%97+3)-.4)*70*a*a+10*math.sin(t+i); y-=34*a+26*a*a; rot=(r-.5)*2.2*a; o*=1-ss(lift,1.5,3.1)
            if o<=0 or abs(y-st.camy)>540/z+90: continue
            sl=math.atan((base(x+5)-base(x-5))/10)*dmp
            st.body([('b',0,0,0,0,cw*lerp(.52,.60,co),max(th*.54,6.5)+(cw*.34*abs(math.sin(t*(.6+r)+i*2.1)) if lift>.15 else 0)*ss(lift,.15,.8),0,max(th*lerp(.40,.5,co),6)+(26*ss(lift,.15,.8)*abs(math.sin(t*(.6+r)+i*2.1))))],m,at=(x,y),ang=sl+rot,op=o,blur=blur,seed=(i*3+idr)%61,scl=cw*.6,T=max(th*.5,6),wob=lerp(2.2,2.5,co),wobf=1.1,shade=shade)
            if co<.95: st.body([('e',0,0,(r-.5)*14,0,17*(1+.35*e),max(16*(1-.62*e),5),0)],NUC,at=(x,y),ang=sl,op=o*(1-co),blur=blur+.3,scl=36,seed=i%17,shade=shade)
    n0=int((st.camx-Xm)//52)-1
    for i in range(n0,n0+int(2*Xm/52)+4):
        x=(i+.5)*52; y=base(x)-6; sl=math.atan((base(x+5)-base(x-5))/10); pul=.35+.35*max(0,math.sin(t*1.6+i*1.9))**3
        colcell(st,x,y,math.sin(sl),-math.cos(sl),52,92,t,STEM,i%53,op=op,blur=blur,brush=0,hot=pul*stem,shade=shade,npos=-.08)
# ---------- sangre
def rbc(st,x,y,r,tilt,ang,t,op=1,blur=0,shade=1,emis=.10,seed=0):
    """disco bicóncavo; tilt 0 = de frente, 1 = de canto."""
    k=lerp(1,.34,tilt); st.body([('e',0,0,0,0,r,r*k,0)],RBC,at=(x,y),ang=ang,op=op,blur=blur,T=r*lerp(.52,.36,tilt),shade=shade,emis=emis,seed=seed,scl=r*2,wob=r*.03)
    if tilt<.8: st.body([('e',0,0,0,-r*.10*tilt,r*.50,r*.50*k*(1-.35*tilt),0)],RBC,at=(x,y),ang=ang,op=op*.85*(1-tilt*.8),blur=blur+r*.16*st.z,mode=1,ac=.78,halo=0)
WBCM=M(deep='#1c2c52',base='#9fc4ff',rim='#eaf4ff',ac=.55,ae=.93,rimk=1,sss=.6,spec=.6,tex=.4,gran=1.0,granf=1.3,bump=.22,bumpf=1.6,halo=.015)
def wbc(st,x,y,r,t,seed=0,op=1,blur=0,shade=1,lobes=3):
    n=15; sh=[('e',0,0,0,0,r*.92,r*.92,0)]+[('e',0,r*.16,r*.93*math.cos(TAU*i/n+.2*h1(i,seed)),r*.93*math.sin(TAU*i/n+.2*h1(i,seed)),r*(.12+.07*math.sin(t*2+i*2.2)),r*.13,0) for i in range(n)]
    st.body(sh,WBCM,at=(x,y),ang=t*.15+seed,op=op,blur=blur,seed=seed,scl=r*2,T=r,shade=shade)
    lb=[('e',0,r*.14,r*.30*math.cos(TAU*i/lobes+seed+t*.1),r*.30*math.sin(TAU*i/lobes+seed+t*.1),r*.27,r*.23,i) for i in range(lobes)]; st.body(lb,NUC,at=(x,y),op=op,blur=blur+.5,seed=seed,scl=r,T=r*.3,shade=shade)
    st.body(sh[:1],WBCM,at=(x,y),op=op,blur=blur,seed=seed,ac=.04,ae=.25,refr=r*.08,halo=0,shade=shade,scl=r*2)
PLT=M(deep='#5a3a08',base='#ffd35a',rim='#fff0b8',ac=.85,ae=.97,rimk=.8,sss=.6,spec=.6,tex=.4,gran=.9,granf=1.,halo=.02)
def platelet(st,x,y,r,t,seed=0,op=1,blur=0,shade=1): st.body([('e',0,0,0,0,r,r*.62,0),('e',0,r*.4,r*.6*math.sin(seed),r*.3,r*.45,r*.38,0)],PLT,at=(x,y),ang=t*.5+seed,op=op,blur=blur,seed=seed,shade=shade,scl=r*2)
def bloodstream(st,t,op=1,n=120,speed=.30,focus=.42):
    L_=[]
    for i in range(n):
        d=(h1(i,1)+t*speed*(.8+.4*h1(i,2)))%1; z=lerp(4.2,.26,d); a=TAU*h1(i,3)+.25*math.sin(t*.2+i); R=lerp(.10,1.25,h1(i,4)**.7); L_.append((z,i,a,R,d))
    L_.sort(reverse=True)
    for z,i,a,R,d in L_:
        x=R*760*math.cos(a)/z*.62; y=R*520*math.sin(a)/z*.62; r=104/z*.62; o=op*ss(d,0,.12)*(1-ss(d,.93,1)); bl=min(46,abs(1/z-1/1.0)*13) if z<1 else (z-1)*2.6; sh=lerp(1,.30,ss(z,.9,3.8))
        ti=.5+.5*math.sin(t*(.7+.8*h1(i,5))+i*2.4); an=t*(h1(i,6)-.5)*1.6+i
        k=h1(i,8)
        if k>.93: wbc(st,x,y,r*1.35,t,i,o,bl,sh)
        elif k>.84: platelet(st,x,y,r*.42,t,i,o,bl,sh)
        else: rbc(st,x,y,r,ti**.8,an,t,o,bl,sh,seed=i)
# ---------- hueso largo en corte, con médula
BONE=M(deep='#6b5038',base='#ffe9c8',rim='#fff6e2',ac=1,ae=1,rimk=.35,sss=.45,spec=.35,tex=.22,texf=1.1,gran=.12,bump=.14,bumpf=1.2,halo=.01,T=34)
MAR=M(deep='#2c0309',base='#c42032',rim='#ff8a70',ac=1,ae=1,rimk=.3,sss=.4,spec=.25,tex=.8,texf=1.2,gran=.6,granf=1.,bump=.35,bumpf=1.6,halo=0,T=60)
def bone(st,x,y,s,t,ang=0,op=1,blur=0,cells=True):
    S=lambda *p:tuple(v*s if not isinstance(v,str) else v for v in p)
    out=[('c',0,40*s,0,-300*s,86*s,0,300*s,78*s),('e',0,70*s,-66*s,-385*s,104*s,100*s,0),('e',0,70*s,70*s,-370*s,98*s,92*s,0),('e',0,60*s,132*s,-428*s,66*s,64*s,0),('e',0,80*s,-70*s,385*s,104*s,88*s,0),('e',0,80*s,70*s,385*s,104*s,88*s,0)]
    st.body(out,BONE,at=(x+16*s,y+30*s),ang=ang,op=op,blur=60*s*st.z,mode=1,ac=.7,halo=0)
    st.body(out,BONE,at=(x,y),ang=ang,op=op,blur=blur,scl=300*s,T=40*s)
    inn=[('c',0,30*s,0,-250*s,50*s,0,262*s,46*s)]; st.body([(a,b_,c,*r) for a,b_,c,*r in inn],BONE,at=(x,y),ang=ang,op=op,blur=blur+7*s*st.z,mode=1,ac=.75,halo=0)
    st.body([('c',0,30*s,0,-246*s,45*s,0,258*s,41*s)],MAR,at=(x,y),ang=ang,op=op,blur=blur+1,scl=200*s,T=44*s,emis=.12+.05*math.sin(t*2))
    # hueso esponjoso
    ca,sa=math.cos(ang),math.sin(ang)
    for i in range(54):
        a=TAU*h1(i,1); q=math.sqrt(h1(i,2)); top=i%2; cx=(8+118*q*math.cos(a)); cy=(-388 if top else 392)+66*q*math.sin(a); r=lerp(8,17,h1(i,3)); X,Y=cx*s,cy*s
        st.body([('e',0,0,0,0,r*s,r*s*.8,a)],MAR,at=(x+X*ca-Y*sa,y+X*sa+Y*ca),ang=ang,op=op*.9,blur=blur+1.2,scl=30*s,T=12*s,shade=.62)
    if cells:
        for i in range(64):
            u=(h1(i,5)+t*.016*(1 if i%2 else -1))%1; X=(30*(h1(i,6)*2-1)+4*math.sin(t+i))*s; Y=lerp(-262,270,u)*s; q=(x+X*ca-Y*sa,y+X*sa+Y*ca); k=h1(i,7)
            if k>.80: st.body([('e',0,0,0,0,12*s,12*s,0)],STEM,at=q,op=op,blur=blur,emis=.5+.3*math.sin(t*3+i),scl=24*s,halo=.12,halor=16*s); st.body([('e',0,0,0,0,5.4*s,5.4*s,0)],NUC,at=q,op=op,blur=blur,scl=11*s)
            elif k>.62: st.body([('e',0,0,0,0,9.5*s,9.5*s,0)],WBCM,at=q,op=op,blur=blur,scl=20*s); st.body([('e',0,0,0,0,5*s,4.4*s,0)],NUC,at=q,op=op,scl=11*s)
            else: rbc(st,*q,8.6*s,h1(i,9)*.8,i+t*.3,t,op,blur,emis=.35)
# ---------- células especializadas
NEU=M(deep='#2a0f55',base='#8f6bff',rim='#dccfff',ac=.80,ae=.97,rimk=1,sss=.6,spec=.6,tex=.35,gran=.35,granf=1.2,halo=.03,halor=22)
MYE=M(deep='#5a4410',base='#ffe08a',rim='#fff6d0',ac=.92,ae=.98,rimk=.7,sss=.5,spec=.5,tex=.25,gran=.1,halo=0)
def neuron(st,x,y,s,t,g=1.,seed=0,op=1,blur=0,ang=0,axon=True,mat=NEU,shade=1.):
    if g<=.01: return
    sh=[('e',0,0,0,0,46*s,42*s,0)]
    def br(px,py,a,l,w,d,i):
        q=clamp(g*3.2-d*.8); 
        if q<=0: return
        l2=l*q; a2=a+.10*math.sin(t*.8+i*1.7+d); nx,ny=px+l2*math.cos(a2),py+l2*math.sin(a2); mx,my=(px+nx)/2+l*.08*math.sin(i+d),(py+ny)/2+l*.08*math.cos(i*2); w2=w*.58
        sh.append(('c',0,7*s,px,py,w,mx,my,(w+w2)/2)); sh.append(('c',0,5*s,mx,my,(w+w2)/2,nx,ny,w2))
        if d<3: br(nx,ny,a+.42+.25*h1(i,d+seed),l*.74,w2,d+1,i*2+1); br(nx,ny,a-.40-.25*h1(i,d+3+seed),l*.70,w2,d+1,i*2+2)
    for i in range(6): 
        a=math.pi*.62+i*math.pi*1.25/5+.2*(h1(i,seed)-.5); br(34*s*math.cos(a),34*s*math.sin(a),a,66*s,12*s,0,i+1)
    st.body(sh,mat,at=(x,y),ang=ang,op=op,blur=blur,scl=100*s,T=26*s,seed=seed,shade=shade)
    if axon:
        q=clamp(g*2-.7); P=[(40*s+u*330*s,math.sin(u*4.2+.3)*34*s*u+4*s*math.sin(t+u*5)) for u in [j/24 for j in range(25)]]; n=max(2,int(1+24*q)); P=P[:n]
        ca,sa=math.cos(ang),math.sin(ang); st.body([('c',0,2,a[0],a[1],6*s,b_[0],b_[1],6*s) for a,b_ in zip(P,P[1:])],mat,at=(x,y),ang=ang,op=op,blur=blur,T=7*s,scl=60*s,shade=shade)
        for j in range(5):
            i0,i1=3+j*4,6+j*4
            if i1<n: st.body([('c',0,2,P[k][0],P[k][1],13*s,P[k+1][0],P[k+1][1],13*s) for k in range(i0,i1)],MYE,at=(x,y),ang=ang,op=op,blur=blur,T=13*s,scl=50*s,shade=shade)
        if n>=25:
            e=P[-1]; T_=[]; 
            for i in range(5): a=(i-2)*.42; f=(e[0]+44*s*math.cos(a),e[1]+44*s*math.sin(a)); T_+=[('c',0,3,e[0],e[1],5*s,f[0],f[1],3.4*s),('e',0,3*s,f[0],f[1],8*s,8*s,0)]
            st.body(T_,mat,at=(x,y),ang=ang,op=op*clamp(g*5-4),blur=blur,T=8*s,scl=50*s,shade=shade)
    nucleus(st,x,y,21*s,t,seed,op=op,blur=blur,shade=shade)
MUS=M(deep='#5a0818',base='#ff5a62',rim='#ffc0b0',ac=.85,ae=.97,rimk=.9,sss=.6,spec=.6,tex=.25,gran=.1,stripe=.42,stripef=62,halo=.03,halor=22)
def muscle(st,x,y,s,t,g=1.,ang=0,op=1,blur=0,shade=1.):
    c=1+.05*math.sin(t*2.4); L_=130*s*g*c; w=34*s*lerp(1.3,1,g)/c
    for i in (-1,1,0): st.body([('c',0,8*s,-L_,i*19*s*g,7*s,-L_*.2,i*25*s*g,w*.62),('c',0,8*s,-L_*.2,i*25*s*g,w*.62,L_*.25,i*25*s*g,w*.62),('c',0,8*s,L_*.25,i*25*s*g,w*.62,L_,i*17*s*g,7*s)],MUS,at=(x,y),ang=ang,op=op,blur=blur,scl=120*s,T=w*.62,seed=i+2,shade=shade); st.body([('e',0,0,(i*46)*s,i*25*s*g,17*s,8*s,0)],NUC,at=(x,y),ang=ang,op=op,blur=blur,scl=30*s,shade=shade)
EPI=M(deep='#5a2a10',base='#ffb07a',rim='#ffe6c4',ac=.72,ae=.96,rimk=.9,sss=.6,spec=.55,halo=.02,halor=22)
def epith(st,x,y,s,t,g=1.,op=1,blur=0,shade=1.):
    for i in (-1,0,1): colcell(st,x+i*50*s*g,y+3*s*math.sin(t+i),0,-1,48*s,120*s*lerp(.7,1,g),t,EPI,i+4,op=op,blur=blur,shade=shade)
PIG=M(deep='#1c0d08',base='#a8623a',rim='#ffcf9a',ac=.80,ae=.97,rimk=.9,sss=.45,spec=.5,tex=.4,gran=0,halo=.02,halor=22)
def pigment(st,x,y,s,t,g=1.,op=1,blur=0,shade=1.):
    A=[(TAU*i/7+.3*h1(i,3),lerp(60,104,h1(i,4))*g) for i in range(7)]; st.body([('e',0,0,0,0,44*s,40*s,0)]+[('c',0,18*s,0,0,20*s,l*s*math.cos(a+.05*math.sin(t+i)),l*s*math.sin(a+.05*math.sin(t+i)),6*s) for i,(a,l) in enumerate(A)],PIG,at=(x,y),op=op,blur=blur,scl=90*s,T=28*s,shade=shade)
    D=[]
    for i in range(80):
        a,l=A[i%7]; u=h1(i,5)*g; q=(18+l*.86*u)*s; o=(h1(i,6)-.5)*26*s*(1-u*.7); D.append((x+q*math.cos(a)-o*math.sin(a),y+q*math.sin(a)+o*math.cos(a),3.6*s,.4+blur,.05,.018,.01,op*.95,1))
    st.dots(D); nucleus(st,x,y,18*s,t,5,op=op,blur=blur,shade=shade)
# ---------- apoptosis
def apop(st,x,y,r,t,p,mat=TERM,seed=0,op=1,blur=0,spread=1.,fade=None,front=True,ang=0):
    """p: 0 normal · .22 encogida, cromatina en medialunas · .45 burbujas, núcleo roto · 1 cuerpos apoptóticos"""
    sh=1-.24*ss(p,.02,.30); R=r*sh; bl=ss(p,.22,.55); fr=ss(p,.52,.98); N=9; dk=1-.18*ss(p,.05,.5); C_=[]
    for i in range(N):
        a=TAU*i/N+1.05*(h1(i,seed)-.5)+ang; rr=r*lerp(.13,.37,h1(i,seed+1)**1.2); d0=.16*h1(i,seed+8); bl=ss(p,.20+d0,.42+d0); boil=.12*math.sin(t*(4+2*h1(i,seed+9))+i*2.3)*bl*(1-fr*.8); d=R*lerp(.55,.90,bl)-rr*.4*(1-bl)+rr*(.5*bl+boil)+fr*r*lerp(.20,1.05,h1(i,seed+2))*spread; C_.append((d*math.cos(a),d*math.sin(a),rr*lerp(.7,1,bl)*(1+boil*.6)))
    core=R*lerp(1,.30,fr); k=lerp(r*.30,1.5,ss(p,.50,.80)); al=[1]*(N+1) if fade is None else fade
    m=dict(mat); w=r*.035
    if p<.02: cell(st,x,y,r,t,mat,seed=seed,op=op,blur=blur,front=front); return C_
    def shp(): return [('e',0,0,0,0,core,core*.97,0)]+[('e',0,k,a,b_,q,q*.96,0) for a,b_,q in C_]
    bodies=[(shp(),(x,y),op,0)] if p<.80 or fade is None else [([('e',0,0,0,0,core,core,0)],(x,y),op*al[0],0)]+[([('e',0,0,0,0,q,q*.96,0)],(x+a,y+b_),op*al[i+1],i+1) for i,(a,b_,q) in enumerate(C_)]
    for s_,at,o,i in bodies: st.body(s_,m,at=at,op=o,blur=blur+r*.25*st.z,mode=1,ac=.5,halo=0); st.body(s_,m,at=at,op=o,blur=blur,seed=seed+i,wob=w,spec=0,rimk=mat['rimk']*.35,scl=r*2 if i==0 else r*.6,shade=dk)
    if r*st.z>95 and p<.16: organelles(st,x,y,R,t,seed,op=op*(1-ss(p,.02,.16))*ss(r*st.z,95,150),blur=blur+.6)
    mitos(st,x,y,R*lerp(1,.8,fr),t,seed,n=8 if r*st.z>150 else 6,op=op*(1-fr),blur=blur+1)
    # núcleo: medialunas densas contra la envoltura y luego fragmentos
    cz=ss(p,.05,.24); brk=ss(p,.34,.52); nr=R*.46
    if brk<1:
        nucleus(st,x,y,nr,t,seed,op=op*(1-brk),blur=blur,nucl=p<.1,chrom=.75*(1-cz),shade=lerp(1,.55,cz))
        for i in range(4):
            a=TAU*i/4+seed+t*.15; X,Y=x+nr*.10*math.cos(a),y+nr*.10*math.sin(a); st.body([('e',0,0,0,0,nr*.97,nr*.97,0),('e',1,nr*.12,-nr*.50*math.cos(a),-nr*.50*math.sin(a),nr*1.12,nr*1.12,0)],CHROM,at=(x,y),op=op*cz*(1-brk),blur=blur+.4,scl=nr,T=nr*.22,base='#7f8dff',emis=.12)
    if brk>0:
        for i in range(7):
            j=i%N; a=TAU*i/7+seed+.8*h1(i,seed); d0=nr*(.35+.4*h1(i,seed+3)); tx,ty,q=C_[(i*2)%N]; u=ss(p,.46,.90); X=lerp(d0*math.cos(a),tx,u); Y=lerp(d0*math.sin(a),ty,u); rr=nr*lerp(.30,.40,h1(i,seed+6)); rr=lerp(rr,min(rr*.8,q*.58),u); st.body([('e',0,0,0,0,rr,rr*.92,0)],CHROM,at=(x+X,y+Y),op=op*brk*al[(i*2)%N+1],blur=blur+.3,scl=rr*2,seed=i,base='#6d7cff',deep='#0d0a4a',emis=.10)
    if front:
        for s_,at,o,i in bodies: st.body(s_,m,at=at,op=o,blur=blur,seed=seed+i,wob=w,ac=.05,ae=.30,tex=.15,gran=0,refr=r*.05,halo=0,sss=.35,scl=r*2 if i==0 else r*.6)
    return C_
# ---------- tejido Voronoi ponderado
def clip_poly(P,a,b,c):
    o=[]
    for i in range(len(P)):
        p,q=P[i-1],P[i]; dp,dq=a*p[0]+b*p[1]-c,a*q[0]+b*q[1]-c
        if dp<=0: o.append(p) if not o or o[-1]!=p else None
        if (dp<0)!=(dq<0) and dp!=dq: u=dp/(dp-dq); o.append((p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u))
        if dq<=0: o.append(q)
    r=[]
    for p in o:
        if not r or abs(p[0]-r[-1][0])+abs(p[1]-r[-1][1])>.5: r.append(p)
    if len(r)>1 and abs(r[0][0]-r[-1][0])+abs(r[0][1]-r[-1][1])<.5: r.pop()
    return r
def voronoi(P,Wt,gap=6,box=420):
    out=[]
    for i,(x,y) in enumerate(P):
        q=[(x-box,y-box),(x+box,y-box),(x+box,y+box),(x-box,y+box)]
        for j,(u,v) in enumerate(P):
            if i==j or Wt[j]<-1e8: continue
            dx,dy=u-x,v-y; d=math.hypot(dx,dy)
            if d>box*1.7: continue
            m=(d*d+Wt[i]-Wt[j])/(2*d)-gap*.5; nx,ny=dx/d,dy/d; q=clip_poly(q,nx,ny,nx*x+ny*y+m)
            if len(q)<3: break
        out.append(q if len(q)>=3 else None)
    return out
def polycell(st,q,mat,t,seed=0,op=1,blur=0,nuc=.40,rnd=26,shade=1,front=True,hot=0,nmat=NUC):
    if not q: return None
    A=0;cx=cy=0
    for i in range(len(q)):
        (x0,y0),(x1,y1)=q[i-1],q[i]; w=x0*y1-x1*y0; A+=w; cx+=(x0+x1)*w; cy+=(y0+y1)*w
    if abs(A)<50: return None
    cx/=3*A; cy/=3*A; r=math.sqrt(abs(A)/2/math.pi); loc=[(x-cx,y-cy) for x,y in q]; X,Y=st.P(cx,cy)
    if X<-400*st.k or X>st.W+400*st.k or Y<-400*st.k or Y>st.H+400*st.k: return cx,cy,r
    sh=[('p',0,0,0,0,loc,rnd)]; st.body(sh,mat,at=(cx,cy),op=op,blur=blur,seed=seed,scl=r*2,T=r*.62,wob=3,spec=0,rimk=mat['rimk']*.5,halo=0,shade=shade,emis=hot)
    if r>30 and blur<8: 
        E=[]
        for i in range(len(loc)):
            (x0,y0),(x1,y1)=loc[i-1],loc[i]; l=math.hypot(x1-x0,y1-y0)+1e-6; nx,ny=(y1-y0)/l,-(x1-x0)/l; c=nx*x0+ny*y0; E.append((nx,ny,c) if c>0 else (-nx,-ny,-c))
        mitos(st,cx,cy,r*.95,t,seed,n=6,op=op*.9,blur=blur+1,keep=lambda X,Y:all(a*(X-cx)+b_*(Y-cy)<c-r*.17 for a,b_,c in E))
    if nuc: nucleus(st,cx+r*.12*math.sin(seed*2.2),cy+r*.1*math.cos(seed*3.1),r*nuc,t,seed,op=op,blur=blur,shade=shade,mat=nmat)
    if front: st.body(sh,mat,at=(cx,cy),op=op,blur=blur,seed=seed,scl=r*2,T=r*.45,wob=3,ac=.04,ae=.24,tex=.1,gran=0,halo=0,sss=.3,refr=r*.05,shade=shade,spec=.05)
    return cx,cy,r
