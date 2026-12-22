import math,cairo
from bio2 import *
from soma import _c
DARK=dict(c0='#02040b',c1='#0a1c34',c2='#33203f'); WARM=dict(c0='#080408',c1='#2c141c',c2='#6a3a28'); TEAL=dict(c0='#02080b',c1='#06282c',c2='#1c3a44'); PLUM=dict(c0='#060310',c1='#1a0f34',c2='#40204a'); GREEN=dict(c0='#020a07',c1='#0a2a1c',c2='#2c4420')
CY='#7fd8ff'; GO='#ffd27d'; PK='#ff3f9d'; IV='#fff6ec'; RD='#ff7a6b'; GR='#7ff0b8'
W=tw_
def bgd(st,P=DARK,light=(-.2,-.3,3.2),n=70,ox=0,oy=0): st.bg(P['c0'],P['c1'],P['c2'],light=light,ox=ox+st.camx*.0001,oy=oy+st.camy*.0001); dust(st,st.t,n=n) if n else None
def T(st,txt,x,y,size,t,a,b=1e9,**k): return text(st,txt,x,y,size,t,a,b,**k)
def S_(st,txt,x,y,size,t,a,b=1e9,col=IV,anchor='l',w=600,**k): return text(st,txt,x,y,size,t,a,b,f='s',w=w,col=col,anchor=anchor,**k)
def card(st,t,n,lines,a,b,x=150,y=430,size=170):
    """tarjeta de sección: el número se traza con una chispa y se llena; un destello cruza el cuadro y el título nace como gotas"""
    if t<a or t>b+1: return
    scrim(st,0,0,.55*ss(t,a,a+.6)*(1-ss(t,b,b+.6)),x0=1250,x1=200)
    text(st,str(n),x-14,y-20,300,t,a,b,w=680,col='#ff9a6e',anchor='l',fx='trace',out='evaporate',dur=1.0)
    e=t-a-.95; flare(st,x+150+eo(t,a+.95,a+2.3)*620,y+34,760,'#ff9a6e',.5*ss(e,0,.12)*math.exp(-2.6*max(0,e)),2.4)
    g=eo(t,a+.95,a+1.7)*(1-eio(t,b,b+.4)); cx=st.cx
    if g>.01: cx.save(); cx.scale(st.k,st.k); G=cairo.LinearGradient(x,0,x+520*g,0); G.add_color_stop_rgba(0,1,.60,.43,.95); G.add_color_stop_rgba(1,1,.60,.43,0); cx.set_source(G); cx.rectangle(x,y+31,520*g,5); cx.fill(); cx.restore()
    for i,l in enumerate(lines): text(st,l,x,y+size*(1.08+i*.98),size,t,a+.80+i*.25,b,w=650,anchor='l',fx='membrane')
def tagline(st,t,kind,lines,a,b,x=960,y=880,size=110,anchor='m',at=None,gap=1.0,hl=None,fx=None):
    """golpe de idea central / atención: destello, regla que corre, rótulo encendido y frase; la última línea se subraya con luz"""
    if t<a or t>b+1: return
    c=GO if kind=='key' else RD; tg='KEY IDEA' if kind=='key' else 'WATCH OUT'; n=len(lines); y0=y-(n-1)*size*gap
    w=max(twidth(l,size,'d',650) for l in lines); xl=x-w/2 if anchor=='m' else x; q=1-ss(t,b,b+.4)
    e=eio(t,a,a+.7,2)*q; yb=y0-size*1.10; cx=st.cx; r,g,b_=hexrgb(c); flare(st,xl+150*e,yb+3,420,c,.7*math.exp(-3.4*(t-a))*ss(t,a,a+.12),2.6)
    cx.save(); cx.scale(st.k,st.k); G=cairo.LinearGradient(xl,0,xl+w*e+1,0); G.add_color_stop_rgba(0,r,g,b_,1); G.add_color_stop_rgba(min(.99,150/max(w,151)),r,g,b_,.95); G.add_color_stop_rgba(1,r,g,b_,.0); cx.set_source(G); cx.rectangle(xl,yb,w*e,6); cx.fill(); cx.restore()
    S_(st,tg,xl,yb-22,40,t,a+.1,b,col=c,w=700,track=.10,fx='lumen')
    for i,l in enumerate(lines):
        ta=at[i] if at else a+.35+i*.4; text(st,l,xl,y0+i*size*gap,size,t,ta,b,w=650,anchor='l',hl=hl if i==n-1 else None,fx=fx or ('focus' if kind=='key' else 'slam'),out='evaporate' if kind=='key' else 'evaporate',acc=c)
def arrow(st,a,b,g=1.,col='#c9b8d8',w=5,ra=0,rb=0,inten=.75,head=20,bow=0.,dash=False,op=1.,halo=.05):
    if g<=.02 or op<=0: return
    dx,dy=b[0]-a[0],b[1]-a[1]; L_=math.hypot(dx,dy)+1e-6; ux,uy=dx/L_,dy/L_; a=(a[0]+ux*ra,a[1]+uy*ra); b=(b[0]-ux*rb,b[1]-uy*rb); dx,dy=b[0]-a[0],b[1]-a[1]; n=20
    f=lambda u:(a[0]+dx*u-dy*bow*4*u*(1-u),a[1]+dy*u+dx*bow*4*u*(1-u)); P=[f(u/n*g) for u in range(n+1)]; e=P[-1]; q=P[-3]; an=math.atan2(e[1]-q[1],e[0]-q[0])
    if dash:
        for i in range(0,n,2): st.line([P[i],P[i+1]],col,w=w,inten=inten*op,halo=halo,halor=9,alpha=.6)
    else: st.line(P,col,w=w,inten=inten*op,halo=halo,halor=9,alpha=.6)
    h=head*min(1,g*3); st.line([(e[0]-h*math.cos(an-.5),e[1]-h*math.sin(an-.5)),e,(e[0]-h*math.cos(an+.5),e[1]-h*math.sin(an+.5))],col,w=w,inten=inten*op,halo=halo,halor=9,alpha=.6)
def tbar(st,a,b,g=1.,col=RD,w=6,ra=0,rb=0,op=1.):
    if g<=.02: return
    dx,dy=b[0]-a[0],b[1]-a[1]; L_=math.hypot(dx,dy)+1e-6; ux,uy=dx/L_,dy/L_; a=(a[0]+ux*ra,a[1]+uy*ra); b=(b[0]-ux*rb,b[1]-uy*rb); e=(lerp(a[0],b[0],g),lerp(a[1],b[1],g)); st.line([a,e],col,w=w,inten=.9*op,halo=.06,halor=9,alpha=.7)
    if g>.9: st.line([(e[0]-uy*24,e[1]+ux*24),(e[0]+uy*24,e[1]-ux*24)],col,w=w+1,inten=.9*op,halo=.06,halor=9,alpha=.7)
def curl(st,x,y,r,g=1.,side=-1,col=CY,w=6,a0=-2.5,sp=3.7,op=1.,k=1.42):
    """flecha curva de autorrenovación alrededor de la célula"""
    if g<=.02: return
    P=[(x+r*k*math.cos(a0+sp*g*i/24)*(-side),y+r*k*math.sin(a0+sp*g*i/24)) for i in range(25)]; st.line(P,col,w=w,inten=.95*op,halo=.10,halor=12,alpha=.6)
    e,q=P[-1],P[-3]; an=math.atan2(e[1]-q[1],e[0]-q[0]); h=24*min(1,g*2); st.line([(e[0]-h*math.cos(an-.55),e[1]-h*math.sin(an-.55)),e,(e[0]-h*math.cos(an+.55),e[1]-h*math.sin(an+.55))],col,w=w,inten=.95*op,halo=.10,halor=12,alpha=.6)
def ring(st,x,y,r,col,op=1.,w=2.6,halo=.08):
    if op>.01: st.line([(x+r*math.cos(a/48*TAU),y+r*math.sin(a/48*TAU)) for a in range(49)],col,w=w,inten=.55*op,halo=halo*op,halor=12)
def cross(st,x,y,s,g=1.,col=RD,w=12,op=1.):
    if g<=0: return
    a=min(1,g*2); b=clamp(g*2-1); st.line([(x-s,y-s),(x-s+2*s*a,y-s+2*s*a)],col,w=w,inten=1.*op,halo=.12,halor=14,alpha=.8)
    if b>0: st.line([(x+s,y-s),(x+s-2*s*b,y-s+2*s*b)],col,w=w,inten=1.*op,halo=.12,halor=14,alpha=.8)
def check(st,x,y,s,g=1.,col=GR,w=12):
    if g<=0: return
    a=min(1,g*2.5); b=clamp((g-.4)/.6); P=[(x-s,y),(x-s+s*.65*a,y+s*.7*a)]; 
    if b>0: P.append((x-s*.35+s*1.45*b,y+s*.7-s*1.6*b))
    st.line(P,col,w=w,inten=1,halo=.12,halor=14,alpha=.8)
def diamond(st,x,y,r,t,op=1,g=1.,seed=3,mat=TERM):
    """célula terminal en rombo (Fig. 22-2)"""
    rx,ry=r*lerp(1,1.75,g),r*lerp(1,.92,g); 
    if g<.05: cell(st,x,y,r,t,mat,seed=seed,op=op); return
    q=[]; 
    sh=[('e',0,0,0,0,r*.72,r*.62,0),('c',0,r*.5,0,0,r*.42,-rx,0,r*.05),('c',0,r*.5,0,0,r*.42,rx,0,r*.05),('c',0,r*.4,0,0,r*.36,0,-ry,r*.06),('c',0,r*.4,0,0,r*.36,0,ry,r*.06)]
    st.body(sh,mat,at=(x+r*.08,y+r*.16),op=op,blur=r*.25*st.z,mode=1,ac=.5,halo=0); st.body(sh,mat,at=(x,y),op=op,seed=seed,scl=r*2,T=r*.6,wob=r*.03,halo=.02,halor=22); nucleus(st,x,y,r*.34,t,seed,op=op); st.body(sh,mat,at=(x,y),op=op,seed=seed,scl=r*2,T=r*.6,wob=r*.03,ac=.05,ae=.3,halo=0,tex=.1,gran=0)
REGM=M(deep='#04382a',base='#28e08a',rim='#b8ffd8',ac=.95,ae=1,rimk=.7,sss=.5,spec=.7,tex=.1,gran=0,bump=.03,halo=.05,halor=10)
def regs(st,x,y,r,t,n=22,pole=0.,ang=0.,seed=0,op=1.,s=.055,split=None):
    """moléculas reguladoras: repartidas (pole=0) o concentradas en un polo (pole=1, dirección ang)"""
    for i in range(n):
        a=TAU*h1(i,seed); q=math.sqrt(h1(i,seed+1))*.80*r; X0,Y0=q*math.cos(a),q*math.sin(a); u=(.52+.30*h1(i,seed+2))*r; v=(h1(i,seed+3)-.5)*1.05*r; X1,Y1=u*math.cos(ang)-v*math.sin(ang),u*math.sin(ang)+v*math.cos(ang)
        X=x+lerp(X0,X1,pole)+r*.02*math.sin(t*2+i); Y=y+lerp(Y0,Y1,pole)+r*.02*math.cos(t*1.7+i*2); st.body([('e',0,0,0,0,r*s,r*s,0)],REGM,at=(X,Y),op=op,scl=r*s*2)
# ---------- Fig. 22-1 completa
F1={'A':(0,-440,62),'B':(0,-265,70),'C':(-190,-95,58),'D':(190,-95,58),'E':(-330,85,66),'X':(410,60,56),'H':(95,85,52),'F':(-450,300,56),'G':(-235,300,56),'I':(-25,265,46),'J':(205,265,46),'K':(110,440,42),'L':(310,440,42)}
E1=[('A','B'),('B','C'),('B','D'),('C','E'),('D','H'),('D','X'),('E','F'),('E','G'),('H','I'),('H','J'),('J','K'),('J','L')]
PATH1=['B','D','H','J','K']; MT={'A':STEM,'B':STEM,'C':STEM,'D':STEM,'E':STEM,'H':REST,'F':EPI,'G':PROG,'I':PROG,'J':PROG,'K':TERM,'L':TERM,'X':TERM}
DP={'A':0,'B':0,'C':1,'D':1,'E':1,'H':2,'F':3,'G':3,'I':3,'J':3,'K':4,'L':4,'X':3}
def fig1(st,t,X=0,Y=0,s=1.,births=None,line=1.,halos=0.,death=1.,op=1.,dim=None,pulse=None):
    """births: {nodo: t0} (None = todo visible). line: 0..1 avance de la línea rosa. death: p de apoptosis. dim: set de nodos en foco"""
    g=lambda n:1. if births is None else eio(t,births.get(n,1e9),births.get(n,1e9)+.9,2); P=lambda n:(X+F1[n][0]*s,Y+F1[n][1]*s); pos={}
    par={b:a for a,b in E1}
    f=lambda n:op*(1 if dim is None or n in dim else .28)
    for n in F1:
        e=g(n); p=P(n); q=P(par[n]) if n in par else p; pos[n]=(lerp(q[0],p[0],e),lerp(q[1],p[1],e),e)
    for a,b in E1:
        e=pos[b][2]
        if e>.3: arrow(st,pos[a][:2],pos[b][:2],1,'#bfb0d4',w=4*s,ra=F1[a][2]*s*1.12,rb=F1[b][2]*s*1.18,inten=.55*min(f(a),f(b)),head=15*s,op=ss(e,.3,.8))
    if line>0:
        pts=[]; 
        for a,b in zip(PATH1,PATH1[1:]):
            pa,pb=P(a),P(b); sg=1 if pb[0]>pa[0] else -1
            for i in range(13): u=i/12; w=math.sin(u*math.pi)*.10*sg; pts.append((lerp(pa[0],pb[0],u)+(pb[1]-pa[1])*w*.9,lerp(pa[1],pb[1],u)-(pb[0]-pa[0])*w*.5))
        npk=max(2,int(len(pts)*line))
    for n in F1:
        x,y,e=pos[n]
        if e<=.01: continue
        r=F1[n][2]*s*lerp(.7,1,e); o=f(n)*ss(e,0,.15)
        if halos: ring(st,x,y,r*lerp(2.25,1.18,DP[n]/4),MT[n]['rim'],op=halos*o*(.8+.2*math.sin(t*2+DP[n])))
        if n=='X': apop(st,x,y,r*1.05,t,death,TERM,seed=4,op=o,spread=.55) if death>0 else cell(st,x,y,r,t,TERM,seed=9,op=o,organ=False)
        elif n=='B': cell(st,x,y,r,t,MT[n],seed=1,op=o,sq=1.16)
        elif n=='E': cell(st,x,y,r,t,MT[n],seed=2,op=o,sq=1.16,nx=-r*.25); regs(st,x,y,r,t,14,1,0,op=o,s=.07)
        elif n=='F': cell(st,x,y,r,t,MT[n],seed=3,op=o,sq=.80,organ=False)
        elif n=='G': cell(st,x,y,r,t,MT[n],seed=4,op=o,sq=1.12,organ=False)
        else: cell(st,x,y,r,t,MT[n],seed=len(n)+ord(n),op=o,organ=s*st.z>1.1)
    if line>0:
        st.line(pts[:npk],'#ff2f92',w=12*s,inten=1.25*op,halo=.30,halor=18*s,alpha=.85)
        if line<1 or pulse: u=(line if line<1 else (t*.22)%1); i=min(len(pts)-1,int(u*(len(pts)-1))); st.dots([(*pts[i],15*s,5,3,1.2,2.2,1.*op,0)])
    return P
def rays(st,x,y,r,t,n,ln,col,g=1.,op=1.,a0=0,items=None,s=.5):
    for i in range(n):
        a=a0+TAU*i/n; q=eo(g*(n+2)-i*.9,0,2.2)
        if q<=.02: continue
        p=(x+ln*q*math.cos(a),y+ln*q*math.sin(a)); arrow(st,(x+r*1.15*math.cos(a),y+r*1.15*math.sin(a)),(p[0]-math.cos(a)*50*s*1.3,p[1]-math.sin(a)*50*s*1.3),1,col,w=4,head=14,op=op*q)
        if items: items[i%len(items)](p[0],p[1],q)
def types(st,t,s=.5,op=1.):
    """seis destinos en miniatura"""
    return [lambda x,y,q:neuron(st,x,y,s*q,t,1,axon=False,op=op),lambda x,y,q:muscle(st,x,y,s*.8*q,t,1,ang=.4,op=op),lambda x,y,q:rbc(st,x,y,46*s*q,.35,.3,t,op),lambda x,y,q:colcell(st,x,y,0,-1,54*s*q,110*s*q,t,EPI,3,op=op),lambda x,y,q:pigment(st,x,y,s*.8*q,t,1,op=op),lambda x,y,q:wbc(st,x,y,48*s*q,t,2,op),lambda x,y,q:cell(st,x,y,42*s*q,t,GOB,seed=4,op=op,organ=False),lambda x,y,q:platelet(st,x,y,30*s*q,t,1,op)]
def switch(st,x,y,s,t,on,op=1.):
    """interruptor: riel + perilla de beta-catenina. on 0..1"""
    c=dict(PROG if on>.5 else TERM); a=lerp(-1,1,on); tr=M(deep='#0a0f22',base='#33406a',rim='#9fb4e8',ac=.92,ae=.98,rimk=.7,sss=.2,spec=.4,tex=.1,gran=0,halo=.02)
    for k in ('deep','base','rim'): c[k]=cmix({'deep':'#241030','base':'#7a5a94','rim':'#c9a6e8'}[k],PROG[k],on)
    st.body([('b',0,0,0,0,190*s,84*s,0,83*s)],tr,at=(x,y),op=op,scl=300*s,T=40*s); st.body([('b',0,0,0,0,176*s,70*s,0,69*s)],tr,at=(x,y),op=op*.8,scl=300*s,mode=1,ac=.45*(1-on*.6))
    if on>0: st.body([('b',0,0,0,0,170*s,64*s,0,63*s)],PROG,at=(x,y),op=op*on*.45,scl=300*s,T=40*s)
    catenin(st,x+a*106*s,y,62*s,t,op=op,on=on)
BCAT=M(deep='#5a3204',base='#ffb52a',rim='#fff0b0',ac=.95,ae=1,rimk=.9,sss=.6,spec=.8,tex=.2,gran=.2,bump=.12,halo=.03,halor=18)
def catenin(st,x,y,r,t,op=1.,on=1.,seed=0,ang=0.):
    """beta-catenina: superhélice de repeticiones armadillo, esquematizada"""
    n=9; P=[(r*1.05*(i/(n-1)-.5)*2*.82,r*.34*math.sin(i*.95+seed)+r*.03*math.sin(t*1.5+i)) for i in range(n)]
    st.body([('e',0,r*.16,px,py,r*.27,r*.34,.5) for px,py in P],BCAT,at=(x,y),ang=ang+.08*math.sin(t*.8+seed),op=op,scl=r*2,T=r*.28,seed=seed,emis=.18*on,shade=lerp(.55,1,on))
def mol(st,x,y,r,col,t=0,op=1.,seed=0,n=5):
    """proteína globular genérica"""
    m=dict(REGM); b=_c(col); m['base']=b; m['deep']=b*.18; m['rim']=b*.4+.6
    st.body([('e',0,0,0,0,r*.72,r*.66,0)]+[('e',0,r*.35,r*.55*math.cos(TAU*i/n+seed),r*.55*math.sin(TAU*i/n+seed),r*(.34+.12*h1(i,seed)),r*(.32+.1*h1(i,seed+1)),0) for i in range(n)],m,at=(x,y),op=op,scl=r*2,T=r*.55,seed=seed,bump=.12,tex=.2)
def fly(a,b,u,bow=.15): return (lerp(a[0],b[0],u)-(b[1]-a[1])*bow*math.sin(u*math.pi),lerp(a[1],b[1],u)+(b[0]-a[0])*bow*math.sin(u*math.pi))
def bilayer(st,P,t,op=1.,s=1.,col='#9db8ff',tail='#c9b48a',shade=1.,sp=17.,gap=None):
    """bicapa lipídica a lo largo de una polilínea; gap: lista de (x,y,r) sin lípidos"""
    Q=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; n=int(d[-1]/(sp*s)); q=np.linspace(0,d[-1],n); X=np.interp(q,d,Q[:,0]); Y=np.interp(q,d,Q[:,1]); tx,ty=np.gradient(X),np.gradient(Y); l=np.hypot(tx,ty)+1e-9; nx,ny=-ty/l,tx/l
    w=2.2*np.sin(q*.012/s+t*1.1)*s; X=X+nx*w; Y=Y+ny*w; keep=np.ones(n,bool)
    for g in gap or []: keep&=np.hypot(X-g[0],Y-g[1])>g[2]
    c=_c(col)*shade; A=[]; px,py=st.P(0,0); st.line([(x,y) for x,y in zip(X[::3],Y[::3])],_c(tail)*.55*shade,w=36*s,inten=.8*op,halo=.02,halor=10,alpha=.9*op) if not gap else None
    for i in range(n):
        if not keep[i]: continue
        for sg in (-1,1):
            hx,hy=X[i]+nx[i]*27*s*sg,Y[i]+ny[i]*27*s*sg
            for u in (-.3,.3): st.line([(hx+tx[i]/l[i]*u*9*s,hy+ty[i]/l[i]*u*9*s),(X[i]+nx[i]*3*s*sg+tx[i]/l[i]*(u*11+1.5*math.sin(t*3+i))*s,Y[i]+ny[i]*3*s*sg+ty[i]/l[i]*u*11*s)],_c(tail)*shade,w=2.6*s,inten=.75*op,halo=0,alpha=.8*op) if gap else None
            A.append((hx,hy,8.6*s,.3,*c,op,1))
    st.dots(A)
def actin(st,a,b,t,op=1.,s=1.,g=1.,col='#ff6f6f'):
    L_=math.hypot(b[0]-a[0],b[1]-a[1]); n=int(L_/(13*s)*g); c=_c(col); dx,dy=(b[0]-a[0])/L_,(b[1]-a[1])/L_; A=[]
    for i in range(n):
        for k in (0,1): ph=i*.55+k*math.pi; o=7.5*s*math.sin(ph); z=.55+.45*math.cos(ph); A.append((z,(a[0]+dx*i*13*s-dy*o,a[1]+dy*i*13*s+dx*o,8.5*s,.3,*(c*z),op,1)))
    A.sort(key=lambda q:q[0]); st.dots([q[1] for q in A])
def minivillus(st,x,y,s,t,op=1.,lab=None,n=30):
    """vellosidad en miniatura; lab(u) intensidad de marca, u 0 base → 1 punta"""
    H=150*s; R=44*s; st.body([('c',0,0,0,H*.5-R*.62,R*.74,0,-H*.5,R*.74)],CORE,at=(x,y),op=op,T=30*s,scl=100*s); Lh=H*.95; La=R*math.pi/2; Lt=Lh+La
    for sg in (-1,1):
        for i in range(n//2):
            q=(i+.5+(t*.5)%1)/(n/2)*Lt
            if q>Lt: continue
            if q<Lh: px,py,a=sg*R*1.25,H*.5-q,0 if sg>0 else math.pi
            else: b=(q-Lh)/R; px,py,a=sg*R*1.25*math.cos(b),-H*.5+H*.05-R*1.25*math.sin(b),(-b if sg>0 else math.pi+b)
            u=q/Lt; mt={**ENT,**{c:cmix(STEM[c],ENT[c],ss(u,0,.35)) for c in ('deep','base','rim')}}
            st.body([('b',0,0,0,0,17*s,9.3*s,0,6*s)],mt,at=(x+px,y+py),ang=a,op=op,scl=34*s,T=9*s); st.body([('e',0,0,-4*s,0,5*s,4.4*s,0)],NUC,at=(x+px,y+py),ang=a,op=op,scl=10*s)
def play(SC,XF=.6):
    def render(st,t):
        st.begin(t); i=max([k for k in range(len(SC)) if t>=SC[k][0]-XF/2],default=0); s=SC[i]; k=ss(t,s[0]-XF/2,s[0]+XF/2); cams={}
        def run(j): SC[j][1](st,t); cams[j]=(st.camx,st.camy,st.z,st.rot)
        if i and k<1: xfade(st,lambda:run(i-1),lambda:run(i),k)
        else: run(i)
        for j in (i-1,i):
            if j>=0 and SC[j][2] and (j==i or t<s[0]+1.2): st.cam(*cams.get(j) or next(iter(cams.values()))); SC[j][2](st,t)
        st.fade=1.
    return render
