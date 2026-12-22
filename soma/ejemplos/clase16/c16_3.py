from kit import *
from soma import _c
import c16_2
FIB=M(deep='#5a2406',base='#ff9a3c',rim='#ffdca0',ac=.72,ae=.95,rimk=.8,sss=.6,spec=.45,tex=.35,gran=.4,granf=1.1,halo=0)
ICM=STEM; TRO=M(deep='#0c2450',base='#6fa8ff',rim='#d4e6ff',ac=.72,ae=.96,rimk=.9,sss=.55,spec=.5,tex=.3,gran=.3,halo=.01)
FLU=M(deep='#06142c',base='#2a6aa8',rim='#a8dcff',ac=.30,ae=.62,rimk=.7,sss=.5,spec=.5,tex=.3,gran=.1,halo=.02,halor=30)
GLA=M(deep='#0a1420',base='#6f93b0',rim='#e8f6ff',ac=.10,ae=.55,rimk=.9,sss=.2,spec=.9,tex=.05,gran=0,bump=0,halo=0)
MED=M(deep='#5a1420',base='#e0607a',rim='#ffc0c8',ac=.55,ae=.8,rimk=.5,sss=.5,spec=.3,tex=.15,gran=0,bump=.02,halo=0)
def fibo(n): return [(math.sqrt(1-(1-2*(i+.5)/n)**2)*math.cos(i*2.39996),1-2*(i+.5)/n,math.sqrt(1-(1-2*(i+.5)/n)**2)*math.sin(i*2.39996)) for i in range(n)]
def rot3(p,yaw,pit): x,y,z=p; c,s=math.cos(yaw),math.sin(yaw); x,z=x*c+z*s,-x*s+z*c; c,s=math.cos(pit),math.sin(pit); return x,y*c-z*s,y*s+z*c
def _pack(n,seed=1):
    rs=np.random.RandomState(seed); P=rs.randn(n,3); 
    for _ in range(400):
        d=P[:,None]-P[None]; r=np.sqrt((d**2).sum(-1))+np.eye(n)*9; f=np.clip(1.62-r,0,None)/r; P=P+.25*(d*f[...,None]).sum(1)-.02*P
    return [tuple(p) for p in P-P.mean(0)]
PK={n:_pack(n,n) for n in (2,4,8,14,30,46)}
def cluster(st,x,y,R,n,t,mat=STEM,yaw=0,pit=.3,op=1,seed=0,scale=1.,mats=None,organ=False,hot=0,spread=1.):
    """racimo 3D de células; R = radio de cada célula"""
    L_=[]
    for i,p in enumerate(PK[n]): X,Y,Z=rot3(p,yaw,pit); L_.append((Z,X,Y,i))
    L_.sort(); zm=max(abs(l[0]) for l in L_)+1e-3
    for Z,X,Y,i in L_: sh=lerp(.45,1.,(Z/zm+1)/2); m=mats[i%len(mats)] if mats else mat; cell(st,x+X*R*1.0*spread,y+Y*R*spread,R*(1+.06*Z/zm),t,m,seed=i+seed,op=op,organ=organ,shade=sh,shadow=False,emis=hot)
def zona(st,x,y,r,t,op=1): st.body([('e',0,0,0,0,r,r,0)],WBCM,at=(x,y),op=op*.7,seed=3,ac=.08,ae=.8,rimk=.9,gran=.2,T=r*.28)
def blast(st,x,y,R,t,op=1.,ring_=1.,icm=1.,yaw=0.,hotI=0,hotT=0,fluid=1.,ang0=-2.2,explode=0.,icmoff=(0,0)):
    """blastocisto en corte: pared de trofoblasto, blastocele y masa celular interna"""
    if op*max(ring_,fluid)>0:
        for p in fibo(64):
            X,Y,Z=rot3(p,yaw,.2)
            if Z<.05: st.body([('e',0,0,0,0,R*.155,R*.155*max(.3,-Z),0)],TRO,at=(x+X*R*.90,y+Y*R*.90),ang=math.atan2(Y,X)+1.57,op=op*fluid*.75,shade=.42,blur=1.5,halo=0)
        st.body([('e',0,0,0,0,R*.93,R*.93,0)],FLU,at=(x,y),op=op*fluid,seed=2)
        for i in range(18): a=TAU*h1(i,2)+t*.1; q=R*.7*math.sqrt(h1(i,3)); st.dots([(x+q*math.cos(a),y+q*math.sin(a)+6*math.sin(t+i),2.4,.8,.7,1.4,2.,op*fluid*.5,0)])
    if icm>0: cluster(st,x+R*.47*math.cos(ang0)+icmoff[0],y+R*.47*math.sin(ang0)+icmoff[1],R*.155,14,t,ICM,yaw=yaw*.6+t*.06,op=op*icm,hot=hotI,seed=3)
    n=26
    for i in range(n):
        a=TAU*i/n+.02*math.sin(t+i); rr=R*(1+explode*(.5+h1(i,4))); X,Y=x+rr*math.cos(a),y+rr*math.sin(a)+explode*R*.3*h1(i,5)
        st.body([('b',0,0,0,0,R*.128,R*.066,0,R*.055)],TRO,at=(X,Y),ang=a+1.57+explode*(h1(i,6)-.5)*3,op=op*ring_*(1-explode),seed=i,wob=R*.008,emis=hotT); st.body([('e',0,0,0,0,R*.045,R*.034,0)],NUC,at=(X,Y),ang=a+1.57,op=op*ring_*(1-explode),scl=R*.09)
def fibro(st,x,y,s,ang,t,op=1,seed=0,flat=1.,mat=FIB,nuc=True,shade=1.):
    c=math.cos(ang); f=lambda u,v:(u*math.cos(ang)-v*math.sin(ang),(u*math.sin(ang)+v*math.cos(ang))*flat); A=f(-95*s,8*s*math.sin(seed)); B=f(95*s,-10*s*math.cos(seed)); C=f(-60*s,-34*s*(1 if seed%2 else -1)); D=f(70*s,30*s*(1 if seed%3 else -1)); q=20*s*lerp(.62,1,flat)
    st.body([('c',0,10*s,0,0,q,*A,3*s),('c',0,10*s,0,0,q,*B,3*s),('c',0,9*s,*f(-14*s,0),q*.7,*C,2.5*s),('c',0,9*s,*f(18*s,0),q*.7,*D,2.5*s)],mat,at=(x,y),op=op,scl=80*s,T=q,seed=seed,shade=shade)
    if nuc: st.body([('e',0,0,0,0,15*s,10*s*lerp(.6,1,flat),0)],NUC,at=(x,y),ang=ang*flat,op=op,scl=30*s,shade=shade)
def dish(st,x,y,s,t,op=1.,feed=1.,front=True,part='all'):
    """placa de Petri en perspectiva. part: back / front"""
    rx,ry,h=560*s,150*s,86*s
    el=lambda yy,a0=0,a1=TAU,k=1.:[(x+rx*k*math.cos(lerp(a0,a1,i/50)),yy+ry*k*math.sin(lerp(a0,a1,i/50))) for i in range(51)]
    if part in('all','back'):
        st.body([('e',0,0,0,0,rx*1.05,ry*1.3,0)],GLA,at=(x+20*s,y+h*.9),op=op,blur=40*s*st.z,mode=1,ac=.6)
        st.body([('e',0,0,0,0,rx,ry,0),('b',0,0,0,-h*.5,rx,h*.5,0,4),('e',0,0,0,-h,rx,ry,0)],GLA,at=(x,y),op=op,T=60*s,scl=rx,spec=.3)
        st.body([('e',0,0,0,0,rx*.965,ry*.95,0)],MED,at=(x,y-6*s),op=op,T=40*s,scl=rx)
        st.line(el(y-h,math.pi,TAU),'#dff2ff',w=4*s,inten=.35*op,halo=.05,halor=10)
        if feed>0:
            for i in range(30):
                a=TAU*h1(i,11); q=math.sqrt((i+.5)/30)*.86; X,Y=x+rx*q*math.cos(i*2.4),y-8*s+ry*q*math.sin(i*2.4); fibro(st,X,Y,.62*s,h1(i,12)*3.1,t,op=op*ss(feed,i/40,i/40+.25),seed=i,flat=.34)
    if part in('all','front'):
        st.line(el(y-h),'#eaf7ff',w=5*s,inten=.55*op,halo=.06,halor=10); st.line(el(y,0,math.pi),'#dff2ff',w=5*s,inten=.5*op,halo=.05,halor=10); [st.line([(x+sg*rx,y-h),(x+sg*rx,y)],'#dff2ff',w=4*s,inten=.4*op,halo=.04,halor=8) for sg in (-1,1)]
def dpos(x,y,s,q,a): return x+560*s*q*math.cos(a),y-8*s+150*s*q*math.sin(a)
COL=[(.52,3.6),(.55,5.3),(.30,1.3),(.72,.35),(.68,2.45)]
def colonies(st,x,y,s,t,g,op=1.,mat=STEM):
    """colonias que crecen; g 0..1"""
    L_=[]
    for k,(q,a) in enumerate(COL):
        X,Y=dpos(x,y,s,q,a); n=int(lerp(1,15,clamp(g*1.05)))
        for i in range(n): e=clamp(g*1.05*14+1-i); r=math.sqrt(i)*24*s; b=i*2.4+k; L_.append((Y+r*math.sin(b)*.42,X+r*math.cos(b),k*20+i,e,-(1-(r/(100*s))**2)*22*s))
    for Y,X,i,e,up in sorted(L_): cell(st,X,Y-14*s+up*ss(g,.2,1),25*s*lerp(.6,1,e),t,mat,seed=i,op=op,organ=False,shadow=False)
def c1(st,t):
    c=keys(t,[(423,-60,-40,1.0),(427,-60,-40,1.0),(431,230,30,1.35),(433.5,230,30,1.45)]); st.cam(*c); bgd(st,TEAL,light=(.15,-.45,4)); st.body([('c',0,0,330,-700,30,330,60,330)],PLT,at=(0,0),op=.05,blur=90,mode=2); g=ss(t,431.6,433.2); dish(st,330,130,.92,t,1,feed=ss(t,424.5,428),part='back'); 
    if g>0: colonies(st,330,130,.92,t,.9,op=g)
    dish(st,330,130,.92,t,1,part='front')
def o_1(st,t): card(st,t,3,['Embryonic','stem cells'],423.6,427.4,size=150); T(st,'In a dish?',960,190,150,t,428.6,432.6,w=650)
def c2(st,t):
    st.cam(0,0,1); bgd(st); x,y=lerp(0,-430,eio(t,438.4,440)),-40; cluster(st,x,y,54,30,t,STEM,yaw=t*.22,pit=.3,op=ss(t,433,434)); 
    e=1-ss(t,442.6,443.2); g=ramp(t,439.9,442.4); rays(st,x,y,205,t,8,395,'#ffc79a',g=g,items=types(st,t,.70,e),op=e)
    for a,Y in ((442.9,-250),(444.4,210)):
        q=eio(t,a,a+.9); arrow(st,(x,y),(150,Y),q,'#ffc79a',w=7,ra=235,head=26); o=ss(t,a+.4,a+1)
        if o>0 and Y<0: dish(st,470,Y+40,.48,t,o,part='back'); colonies(st,470,Y+40,.48,t,.8,o); dish(st,470,Y+40,.48,t,o,part='front')
        elif o>0: blast(st,470,Y,150,t,o,yaw=t*.2)
def o_2(st,t): T(st,'ES cells',960,985,150,t,434.8,442.4,w=660); S_(st,'from early mammalian embryos',960,1050,46,t,436.6,442.4,anchor='m',w=500) if 0 else None; S_(st,'in vitro',1430,455,60,t,443.3,445.9,anchor='m',col=GO); S_(st,'in a host embryo',1430,985,60,t,444.9,445.9,anchor='m',col=GO)
def c3(st,t):
    c=keys(t,[(446,0,0,.9),(450,0,0,1.25),(454,0,0,1.25),(457.5,0,0,1.12),(466.6,0,0,1.18)]); st.cam(*c); bgd(st,TEAL); k=ss(t,454.4,456.6); yaw=t*.3
    if k<1: zona(st,0,0,215,t,1-k); cluster(st,0,0,82*(1-.15*k),8,t,ICM,yaw=yaw,op=1-ss(k,.4,1),organ=False)
    if k>0: blast(st,0,0,lerp(190,285,eo(t,454.6,457.4)),t,ss(k,.2,1),yaw=yaw*.6,hotT=.5*ss(t,458.8,459.4)*(1-ss(t,460.2,461)),hotI=.45*ss(t,464.4,465.2),fluid=1)
def o_3(st,t):
    T(st,'Cleavage-stage embryo',960,1000,120,t,449.6,453.6,w=650); T(st,'Blastocyst',80,1010,130,t,456.3,466,w=660,anchor='l')
    label(st,'Trophoblast',275,-75,170,-190,t,458.9,466,size=60,acc='#bfd9ff',sub='outer wall'); label(st,'Blastocoel',120,110,330,140,t,461.6,466,size=60,acc='#a8dcff',sub='fluid-filled cavity'); label(st,'Inner cell mass',-120,-130,-300,-130,t,464.6,466,size=60,acc='#ffc79a')
def c4(st,t):
    c=keys(t,[(466,0,0,1.18),(469.5,0,-20,1.0),(475,0,60,1.1),(478,0,60,1.),(487,0,70,1.08),(489.3,0,70,1.08)]); st.cam(*c); bgd(st,TEAL)
    up=eio(t,467.2,469.2); ex=eio(t,467.0,469.4,2); d1=ss(t,469.4,470.6); sl=eio(t,477.4,479.0); X1=-1500*sl; X2=1500*(1-sl); Y=250
    if d1>0 and sl<1: dish(st,X1,Y+400*(1-d1),1.,t,d1,feed=eio(t,470.4,473.4,1),part='back')
    if ex<1: blast(st,0,-60*up,285,t,1-ss(t,468.6,469.4),icm=0,explode=ex,fluid=1-ss(t,467,468),yaw=t*.18)
    if t<476.4:
        fa=eio(t,470.6,472.6,2); x0,y0=lerp(-168*.8,0,ss(t,467.5,469)),lerp(-232*.8*1,-190,ss(t,467.5,469)); y0=lerp(y0,Y-60,fa); cluster(st,x0,y0,44,14,t,ICM,yaw=t*.12,hot=.15)
    if t>=476.4 and t<481:
        for i in range(5):
            q,a=COL[i]; e1=eio(t,476.4+i*.06,477.8+i*.06,2); a0=TAU*i/5+.4; xa,ya=230*math.cos(a0)*e1,Y-60-300*e1+90*math.sin(a0)*e1; tx,ty=dpos(0,Y,1,q,a); e2=eio(t,478.8+i*.15,480.0+i*.15,2); xx,yy=lerp(xa,tx,e2),lerp(ya,ty-14,e2)
            if e2<1: cell(st,xx,yy,lerp(44,25,e2),t,ICM,seed=i*20,organ=False)
        for i in range(9): a=TAU*h1(i,8); e=eio(t,476.4,478.2,2); cell(st,330*e*math.cos(a),Y-60-(240+160*h1(i,9))*e,40*(1-.4*e),t,ICM,seed=40+i,op=1-ss(t,477.4,478.6),organ=False,shadow=False)
    if sl>0:
        dish(st,X2,Y,1.,t,1,part='back'); 
        if t>480.1: colonies(st,X2,Y,1.,t,ramp(t,480.6,486.6)**1.2)
        dish(st,X2,Y,1.,t,1,part='front')
    if d1>0 and sl<1: dish(st,X1,Y+400*(1-d1),1.,t,d1,part='front')
    fz=ss(t,487.6,488.7)
    if fz>0:
        st.S[:,:,0]*=1-.45*fz; st.S[:,:,2]*=1+.35*fz
        for i in range(60): x,y=(h1(i,2)-.5)*1900,(h1(i,3)-.5)*1100; r=lerp(6,20,h1(i,4))*fz; [st.line([(x-r*math.cos(a),y-r*math.sin(a)),(x+r*math.cos(a),y+r*math.sin(a))],'#d8f2ff',w=2.4,inten=.8*fz,halo=.06,halor=8) for a in (0,1.047,2.094)]
def o_4(st,t):
    T(st,'Isolate the inner cell mass',960,170,104,t,467.0,470.6,w=650); label(st,'Fibroblast feeder cells',110,290,130,-400,t,472.6,476.2,size=52,sub='they nourish the ES cells')
    T(st,'Dissociate',960,170,120,t,476.2,478.4,w=650); T(st,'Replate',960,170,120,t,478.8,481.2,w=650); 
    if t>481.6: g=int(lerp(1,60,ramp(t,481.8,487)**1.5)); T(st,'Established ES cultures',960,150,104,t,481.7,489.0,w=650); S_(st,f'generation {g}',960,235,60,t,482.6,487.6,anchor='m',col=GO); S_(st,'they can even be frozen',960,235,60,t,487.9,489.0,anchor='m',col='#d8f2ff')
def c5(st,t):
    if t<495.6:
        st.cam(0,0,1); bgd(st,PLUM); x=-430; g=ss(t,493.9,494.9); blast(st,x,-10,270,t,1,ring_=1-.72*g,yaw=t*.15,hotI=.45*ss(t,490.4,491.4),hotT=.3*(1-g)*ss(t,492.6,493.2),fluid=1-.6*g); cross(st,x+270*.78,-10+270*.62,60,eo(t,494.2,494.9),w=16)
    elif t<501.8:
        c=keys(t,[(495,0,0,.95),(502,0,-20,1.2)]); st.cam(*c); bgd(st,dict(c0='#020813',c1='#0a2c50',c2='#1c5070'),light=(0,-.5,3)); e=eio(t,496.6,499.6,2)
        for i in range(24): x,y=(h1(i,2)-.5)*2100,((h1(i,3)*1300-t*40*(.5+h1(i,4)))%1300)-650; st.body([('e',0,0,0,0,5+9*h1(i,5),5+9*h1(i,5),0)],GLA,at=(x,y),op=.8)
        for k,(x,y,n,R) in enumerate([(-420,-60,46,50),(230,90,46,58),(640,-210,30,42)]):
            cluster(st,x+18*math.sin(t*.5+k),y+16*math.sin(t*.7+k*2),R,n,t,STEM,yaw=t*.25+k,pit=.3+k*.4,spread=lerp(2.6,1.,e),op=ss(t,495.3,496.3),seed=k*7,mats=[STEM,REST,STEM,EPI,STEM])
    else: sheet(st,t)
_S=[(-1080+(i%13)*180+90*((i//13)%2)+44*(h1(i,1)-.5),-560+(i//13)*160+40*(h1(i,2)-.5)) for i in range(104)]
def sheet(st,t):
    c=keys(t,[(501,0,0,1.0),(509.5,60,0,1.08)]); st.cam(*c); bgd(st,TEAL,n=0); V=voronoi(_S,[0]*len(_S),gap=7); PG=dict(PIG); PG['tex']=.8; PG['gran']=1.6
    for i,q in enumerate(V):
        x,y=_S[i]; o=ss(t,501.6+abs(x)*.0006,502.4+abs(x)*.0006)
        if x<-330: polycell(st,q,TIS2,t,i,op=o*.9,shade=.30,nuc=0)
        else:
            pig=x<330+60*math.sin(y*.01); k=ss(t,505.6,506.6) if pig else ss(t,507.0,507.8); m=dict(EPI); src=PG if pig else ENT
            for c_ in ('deep','base','rim'): m[c_]=cmix(EPI[c_],src[c_],k)
            r=polycell(st,q,m,t,i,op=o,shade=.9)
            if pig and r and k>0: st.dots([(r[0]+r[2]*.75*math.sqrt(h1(j,i))*math.cos(j*2.4+i),r[1]+r[2]*.75*math.sqrt(h1(j,i))*math.sin(j*2.4+i),5,.5,.04,.015,.01,k*o,1) for j in range(34)])
    for k,(x,y,s,a) in enumerate([(-800,-240,1.15,.3),(-560,120,1.3,-.5),(-880,300,1.0,.2),(-420,-330,.8,.8)]): neuron(st,x,y,s,t,ramp(t,503.0+k*.3,505.6+k*.3),seed=k,ang=a,op=ss(t,503+k*.3,503.5+k*.3))
TIS2=M(deep='#0a1a3c',base='#3a5a9c',rim='#8fb4e8',ac=.8,ae=.96,rimk=.6,sss=.4,spec=.2,tex=.4,gran=.3,halo=0)
def o_5(st,t):
    if t<496.4: T(st,'Inner cell mass',900,420,112,t,490.1,495.0,anchor='l',w=650,col='#ffc79a'); T(st,'≠ whole blastocyst',900,550,112,t,491.4,495.0,anchor='l',w=650); S_(st,'the trophoblast is discarded',905,650,54,t,493.6,495.0,w=500,col='#ff9d92')
    T(st,'Embryoid bodies',960,1000,140,t,499.3,501.4,w=650); S_(st,'in suspension',960,130,58,t,496.2,499,anchor='m')
    if t>503:
        scrim(st,760,1060,.75*ss(t,503.6,504.4))
        for n,x,a in (('Neurons',330,504.4),('Pigmented',980,506.3),('Non-pigmented',1590,507.4)): T(st,n,x,1010,92,t,a,508.4,w=650)
FUR=M(deep='#3a3440',base='#d8cfc8',rim='#fff6ee',ac=.98,ae=1,rimk=.6,sss=.4,spec=.05,tex=.35,texf=2.2,gran=.1,bump=.5,bumpf=3.2,halo=.01)
def mouse(st,x,y,s,t,mat=FUR,op=1.,flip=1,glow=0.):
    f=flip; b=1+.012*math.sin(t*5); tl=[(-150*f-26*i*f,28-14*math.sin(i*.5+t*1.1)-i*2.2,max(2.2,7-.55*i)) for i in range(11)]
    P=lambda *a:tuple(v*s if isinstance(v,(int,float)) and k>2 else v for k,v in enumerate(a))
    k=dict(op=op,emis=glow,seed=5,scl=170*s)
    SK=M(deep='#5a2430',base='#ffb0a8',rim='#ffe0d8',ac=1,ae=1,rimk=.5,sss=.7,spec=.2,tex=.15,gran=0,halo=0)
    st.body([('e',0,0,0,0,200*s,24*s,0)],mat,at=(x,y+92*s),op=op,blur=24*s*st.z,mode=1,ac=.6)
    st.body([('c',0,3,a[0]*s,a[1]*s,a[2]*s,c[0]*s,c[1]*s,c[2]*s) for a,c in zip(tl,tl[1:])],SK,at=(x,y),op=op,scl=60*s,T=6*s)
    for dx,dy in ((-92,78),(70,84),(100,82)): st.body([('c',0,3,dx*s*f,dy*s,10*s,(dx+26)*s*f,(dy+8)*s,7*s)],SK,at=(x,y),op=op,scl=40*s,T=9*s)
    st.body([('e',0,0,96*s*f,-86*s,40*s,44*s,0)],mat,at=(x,y),shade=.75,**k); st.body([('e',0,0,97*s*f,-84*s,27*s,31*s,0)],SK,at=(x,y),op=op,shade=.6,scl=50*s)
    st.body([('e',0,0,-60*s*f,0,116*s*b,84*s*b,0),('e',0,60*s,40*s*f,14*s,90*s,66*s,0),('e',0,46*s,128*s*f,-14*s,62*s,50*s,.3*f),('c',0,30*s,150*s*f,-4*s,34*s,206*s*f,14*s,11*s)],mat,at=(x,y),**k)
    st.body([('e',0,0,138*s*f,-76*s,44*s,48*s,0)],mat,at=(x,y),**k); st.body([('e',0,0,141*s*f,-74*s,30*s,34*s,0)],SK,at=(x,y),op=op,scl=50*s)
    st.dots([(x+160*s*f,y-22*s,10*s,.4,.02,.015,.02,op,1),(x+157*s*f,y-26*s,3*s,.4,1.6,1.6,1.6,op,0),(x+215*s*f,y+13*s,7*s,.4,.9,.32,.34,op,1)])
    for i in range(5): st.line([(x+202*s*f,y+(14+i*2)*s),(x+(262+4*i)*s*f,y+(-14+i*13)*s)],'#fff2e8',w=2.2*s,inten=.5*op,halo=0,alpha=.5)
def vial(st,x,y,s,t,op=1.):
    st.body([('b',0,0,0,30*s,92*s,130*s,0,22*s),('b',0,14*s,0,-126*s,48*s,40*s,0,10*s)],GLA,at=(x,y),op=op,scl=180*s,T=30*s,ac=.16); st.body([('b',0,0,0,76*s,82*s,76*s,0,18*s)],MED,at=(x,y),op=op*.75,scl=150*s,T=20*s)
    for i in range(13): cell(st,x+(h1(i,2)-.5)*124*s,y+(30+92*h1(i,3)+5*math.sin(t+i))*s,17*s,t,STEM,seed=i,op=op,organ=False,shadow=False,emis=.2)
    st.body([('b',0,0,0,-172*s,60*s,24*s,0,8*s)],TRO,at=(x,y),op=op,scl=100*s); st.body([('b',0,0,0,0,92*s,130*s,0,22*s)],GLA,at=(x,y+30*s),op=op,ac=.02,ae=.4,scl=180*s,T=30*s)
    st.body([('b',0,0,0,0,30*s,9*s,0,3*s),('b',0,0,0,0,9*s,30*s,0,3*s)],GR_,at=(x,y-10*s),op=op,T=6*s)
GR_=M(deep='#0a4a30',base='#4dffb0',rim='#e0fff0',ac=1,ae=1,gran=0,tex=0,halo=.1,halor=16)
GFP=dict(FUR); GFP.update(deep=_c('#0a3a10'),base=_c('#7dff6a'),rim=_c('#e8ffd0'),halo=.03)
def c6(st,t):
    st.cam(0,0,1); bgd(st,DARK); g=back(t,511.6,512.4); o=1-ss(t,516.2,517.0)
    if g>0.01 and o>0: mouse(st,-590,40,.98*g,t,FUR,op=ss(t,511.6,512)*o); q=ss(t,513.0,514.2); mouse(st,60,40,.98*max(.01,back(t,512.4,513.2)),t,GFP if q>.5 else FUR,op=ss(t,512.4,512.8)*o,glow=.25*q); 
    if o>0: vial(st,660,0,1.3*max(.01,back(t,514.9,515.7)),t,ss(t,514.9,515.3)*o)
    if t>516.2:
        k=ss(t,516.4,517.2); it=types(st,t,.8,k); cluster(st,0,-60,46,30,t,STEM,yaw=t*.2,op=k,mats=[STEM]); 
        for i in range(8): a=TAU*i/8+t*.5*(1 if i%2 else -1)+math.sin(t*1.7+i); r=lerp(150,330+80*math.sin(t*1.3+i*2),eio(t,517.6,519.4)); it[i](r*1.25*math.cos(a),-60+r*.8*math.sin(a),clamp(eo(t,517.4+i*.05,518.4)))
def o_6(st,t): 
    T(st,'Why does it matter?',960,560,140,t,509.1,511.2,w=650); T(st,'Genetically altered mice',720,960,88,t,512.9,516.0,w=650,anchor='m'); T(st,'Therapy',1620,960,110,t,515.4,516.0,w=650,col=GR); T(st,'Easy to say,',960,930,100,t,516.7,519.3,w=650) if t<517.9 or 1 else None; T(st,'hard to control',960,1035,100,t,517.9,519.3,w=650,col='#ff9d92')
def c7(st,t):
    st.cam(0,-20,1); bgd(st,TEAL); a=(523.6,525.2,527.6,529.6); L_=[(-690),(-250),(210),(690)]
    for i in range(3): arrow(st,(L_[i]+[190,120,215][i],-60),(L_[i+1]-[120,215,165][i],-60),eio(t,a[i+1]-.5,a[i+1]+.2),'#ffc79a',w=7,head=24)
    g=lambda i:(max(.01,back(t,a[i],a[i]+.7)),ss(t,a[i],a[i]+.3))
    u7=eio(t,523.2,524.6,3); q=max(.01,back(t,520.0,520.9)); o=ss(t,520.0,520.3); blast(st,lerp(0,L_[0],u7),lerp(-90,-60,u7),lerp(290,150,u7)*q,t,o,yaw=t*.15); q,o=g(1); cluster(st,L_[1],-60,38*q,14,t,ICM,yaw=t*.2,op=o); q,o=g(2)
    if o>0: dish(st,L_[2],-20,.36*q,t,o,part='back'); colonies(st,L_[2],-20,.36*q,t,.9,o); dish(st,L_[2],-20,.36*q,t,o,part='front')
    it=types(st,t,.66)
    for i in range(6): an=TAU*i/6; b=back(t,530.0+i*.16,530.6+i*.16); it[i](L_[3]+105*math.cos(an)*1.05,-60+150*math.sin(an),b) if b>.02 else None
def o_7(st,t):
    b=532.6; tagline(st,t,'key',['From one blastocyst, many cell types'],520.0,b,y=1000,size=90,at=[521.6])
    for x,n,a in ((270,'Blastocyst',523.9),(710,'Inner cell mass',525.5),(1170,'ES cells',527.9),(1650,'Many cell types',530.3)): S_(st,n,x,745,52,t,a,b,anchor='m')
SC=[(409.2,c16_2.b11,c16_2.o_11),(423.4,c1,o_1),(433.1,c2,o_2),(446.3,c3,o_3),(466.4,c4,o_4),(489.1,c5,o_5),(508.9,c6,o_6),(519.7,c7,o_7)]
render=play(SC)
