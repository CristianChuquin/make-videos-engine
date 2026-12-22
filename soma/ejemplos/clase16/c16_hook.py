from bio2 import *
# ===== GANCHO 0:00-0:59.9 =====
GUTBG=dict(c0='#02050c',c1='#0a2a3a',c2='#4a2a3a',light=(.1,-.45,3))
def s_gut(st,t):
    c=keys(t,[(0,300,-1130,1.55),(3.4,250,-1085,1.62),(6.3,262,175,1.9),(7.9,262,190,2.05),(11.0,20,-470,.70),(14.6,-40,-760,.78)]); st.cam(*c); st.bg(**GUTBG,ox=c[0]*.00012,oy=c[1]*.00012)
    if c[2]<1.35: gut(st,t,.8,vs=range(-4,5),blur=11*c[2],par=.62,shade=.26,ox=130,oy=-60,lod=0,sd0=11,shed=False,op=1-ss(c[2],1.1,1.35))
    dust(st,t); vis=range(math.floor((c[0]-960/c[2]-300)/524)+0,math.ceil((c[0]+960/c[2]+300)/524)+1)
    gut(st,t+3,1.25,vs=vis,flash=.55*ss(t,5.6,6.4)*(1-ss(t,8,9)))
    scrim(st,620,1060,.80*ss(t,10.6,11.6))
def o_gut(st,t):
    text(st,'Every 3 days',960,300,210,t,.75,4.1,w=620); 
    label(st,'Crypt',322,232,250,190,t,6.35,8.2,size=54,sub='new cells are born')
    if t>9.4:
        label(st,'Villus',30,-1035,250,-120,t,11.0,14.0,size=56)
        text(st,'Right now, inside you',960,985,128,t,11.4,14.0,w=640)
def s_skin(st,t):
    c=keys(t,[(14,-420,-30,1.32),(20,120,-120,1.02)]); st.cam(*c); st.bg('#080408','#2c141c','#6a3a28',light=(.05,-.5,3),ox=c[0]*.0002); skin(st,t,rate=.62); dust(st,t,col='#ffe0c0',n=50)
def o_skin(st,t): text(st,'Skin',300,300,250,t,16.0,18.9,w=640)
def s_blood(st,t):
    st.cam(0,0,1.0+.05*(t-19),rot=.05*(t-19)); st.bg('#0a0205','#34060e','#7a1820',light=(0,0,7)); bloodstream(st,t,speed=.34)
def o_blood(st,t): text(st,'Blood',960,600,280,t,19.35,21.0,w=640)
def s_bone(st,t):
    c=keys(t,[(20.8,-330,40,2.6),(23.3,0,0,1.02),(25,10,0,.98)]); st.cam(*c); st.bg('#04050d','#1c1230','#5a2418',light=(-.25,0,4)); dust(st,t); ang=.20; bx,by=-430,10; bone(st,bx,by,1.12,t,ang=ang)
    L_=[]
    for i in range(46):
        a=(t*.30+h1(i,2))%1; b0=21.0+h1(i,2)*1.2
        if t<b0: continue
        y0=lerp(-230,240,h1(i,4))*1.12; x0=bx-y0*math.sin(ang); y0=by+y0*math.cos(ang); e=a**.85; tx=lerp(560,1250,h1(i,5)); ty=(h1(i,6)-.5)*1300; mx=lerp(x0,tx,e); my=lerp(y0,ty,e**1.5)+26*math.sin(t*1.2+i); L_.append((e,i,mx,my,a))
    for e,i,x,y,a in sorted(L_):
        s=lerp(.25,1.25,e); o=ss(a,0,.10)*(1-ss(a,.92,1)); bl=abs(e-.55)*9*(1 if e>.55 else .2); k=h1(i,8)
        if k>.80: wbc(st,x,y,56*s,t,i,o,bl)
        elif k>.62: platelet(st,x,y,24*s,t,i,o,bl)
        else: rbc(st,x,y,46*s,(.5+.5*math.sin(t*.9+i*2))**.8,t*(h1(i,7)-.5)*2+i,t,o,bl,seed=i)
def o_bone(st,t): label(st,'Bone marrow',-430,120,270,300,t,22.55,23.9,size=54,acc='#ffb59a')
DARK=dict(c0='#02040b',c1='#0a1c34',c2='#33203f')
def beam(st,a,b,g,col='#ffb98a',i=0,t=0,w=5):
    if g<=0: return
    q=[]; dx,dy=b[0]-a[0],b[1]-a[1]
    for j in range(25):
        u=j/24*g; bow=math.sin(u*math.pi)*.10; q.append((a[0]+dx*u-dy*bow,a[1]+dy*u+dx*bow,w*(1-.4*u),.25+.75*u))
    st.line(q,col,inten=.8,halo=.13,halor=13,alpha=.3)
    for k in range(3):
        u=((t*.55+k/3+i*.17)%1)
        if u<g: bow=math.sin(u*math.pi)*.10; st.dots([(a[0]+dx*u-dy*bow,a[1]+dy*u+dx*bow,5,4,2,1.3,.7,math.sin(u*math.pi),0)])
def s_stem(st,t):
    c=keys(t,[(23.8,0,30,.60),(26.6,0,0,1.80),(28.4,0,0,1.72),(30.9,0,0,1.06),(32.6,60,10,.98),(34.2,60,10,.98),(36.0,-215,20,1.5),(36.8,-215,20,1.54)]); st.cam(*c); st.bg(**DARK,ox=c[0]*.0001,light=(-.12,-.3,3.4)); dust(st,t,n=90)
    far=1-ss(t,31,33); 
    for i,(x,y,r) in enumerate([(-900,-330,120),(880,360,140),(-760,420,90),(760,-420,80)]): cell(st,x+14*wob(t,i,.5),y+14*wob(t,i+4,.5),r,t,STEM,seed=20+i,blur=16,op=.55*far*ss(t,24,25.5),organ=False,shadow=False)
    grow=eo(t,24,25.6); p=ramp(t,26.9,31.1); mv=eio(t,31.0,32.5)
    fade=1-ss(t,34.4,35.4); S_=(-520,20)
    if t<27.6: coat(st,0,0,215*lerp(.3,1,grow),t,2,op=ss(t,24.4,25.4)*(1-ss(t,26.8,27.5)))
    if t<31.1: A_,B_,r1,r2=dividing(st,0,0,215*lerp(.3,1,grow),t,p,seed=2,op=ss(t,24,24.7))
    else:
        A0,B0,r1,r2=(-215*1.36,0),(215*1.36,0),215*.8,215*.8; a=(lerp(A0[0],S_[0],mv),lerp(A0[1],S_[1],mv)); T_=[(500,-330),(860,-150),(330,60),(780,170),(430,360)]
        for i,(x,y) in enumerate(T_): beam(st,(a[0]+r1*1.08*math.cos(math.atan2(y-a[1],x-a[0])),a[1]+r1*1.08*math.sin(math.atan2(y-a[1],x-a[0]))),(x-90,y),eio(t,31.55+i*.22,32.3+i*.22)*fade,i=i,t=t)
        # la hija se desplaza y se reparte en cinco destinos
        q=ss(t,31.2,32.2); m2=(lerp(B0[0],330,mv),lerp(0,60,mv))
        if q<1: cell(st,m2[0],m2[1],r2*(1-.55*q),t,STEM,seed=6,op=1-ss(t,31.9,32.25))
        g=lambda i:back(t,32.15+i*.22,32.9+i*.22,1.4); o=lambda i:ss(t,32.1+i*.22,32.35+i*.22)*fade
        neuron(st,500,-330,1.02*max(g(0),.01),t,ramp(t,32.0,33.9),op=o(0)); 
        for k,(dx,dy,ti) in enumerate([(0,-20,.25),(74,30,.7),(-54,54,.5)]): rbc(st,860+dx,-150+dy,56*max(g(1),.01),ti+.15*math.sin(t+k),.4*k+t*.2,t,o(1),seed=k)
        epith(st,330,70,1.0*max(g(2),.01),t,1,op=o(2)); muscle(st,790,175,1.18*max(g(3),.01),t,1,ang=-.42,op=o(3)); pigment(st,430,372,1.18*max(g(4),.01),t,1,op=o(4))
        R_=r1*lerp(1,1.12,ss(t,34.4,35.6)); coat(st,a[0],a[1],R_,t,2,op=ss(t,34,35)); cell(st,a[0],a[1],R_,t,STEM,seed=2)
def o_stem(st,t):
    text(st,'Stem',1130,520,270,t,34.5,36.1,w=660,anchor='l'); text(st,'cells',1130,770,270,t,34.95,36.1,w=660,anchor='l')
# ---------- tejido donde una célula muere
NC,NR=15,9; NN=NC*NR
_P=[(-1650+(i%NC)*235+118*((i//NC)%2)+70*(h1(i,1)-.5),-820+(i//NC)*205+64*(h1(i,2)-.5)) for i in range(NN)]
TGT=min(range(NN),key=lambda i:(_P[i][0]-250)**2+(_P[i][1])**2); _O=_P[TGT]; _P=[(x-_O[0],y-_O[1]) for x,y in _P]
TIS=M(deep='#1d0c34',base='#7a4a9c',rim='#c9a6e8',ac=.80,ae=.96,rimk=.75,sss=.5,spec=.35,tex=.4,gran=.4,granf=1.1,halo=0)
def s_death(st,t,shift=-300,seed=4):
    c=keys(t,[(36.2,-120,0,.80),(41.5,shift,0,1.22),(45.0,shift,0,1.55),(48.3,shift*.9,0,1.42)]); st.cam(*c); st.bg('#050310','#140c28','#2a1838',light=(0,0,4))
    P=[(x+7*wob(t,i,.6),y+7*wob(t,i+30,.6)) for i,(x,y) in enumerate(_P)]; P[TGT]=(4*wob(t,1,.6),4*wob(t,2,.6)); clo=eio(t,45.7,48.0,2); P=[(x*(1-.20*clo*math.exp(-(x*x+y*y)/90000)),y*(1-.20*clo*math.exp(-(x*x+y*y)/90000))) if i!=TGT else (x,y) for i,(x,y) in enumerate(P)]; Wt=[0]*NN; Wt[TGT]=-clo*78000-6000*ss(t,43.4,44.6)
    if clo>=.999: Wt[TGT]=-1e9
    V=voronoi(P,Wt,gap=9); p=ramp(t,42.7,46.2)**.95; calm=ss(t,41.2,42.6); C0=P[TGT]; cen={}
    for i,q in enumerate(V):
        if i==TGT or not q: continue
        d=math.hypot(P[i][0],P[i][1]); sh=lerp(1,lerp(.95,.42,ss(d,150,620)),ss(t,37.5,42)); r_=polycell(st,q,TIS,t,seed=i,shade=sh,blur=0 if d<520 else 2.5*ss(t,40,43)); 
        if r_: cen[i]=(d,r_)
    if p<=.03 and V[TGT]: polycell(st,V[TGT],TERM,t,seed=seed,op=1-ss(p,0,.03),hot=.20*ss(t,38,39)*(.6+.4*math.sin(t*2.4)))
    near=sorted(cen.values())[:6]
    if p>0:
        E=[eio(t,45.0+i*.20,46.1+i*.20,2) for i in range(9)]; core=1-ss(t,45.6,46.7)
        R0=104; al=[core]+[1-ss(e,.02,.25) for e in E]
        C_=apop(st,C0[0],C0[1],R0,t,p,TERM,seed=seed,op=ss(p,0,.03),fade=al,spread=.62,front=True)
        for i,(a,b,q) in enumerate(C_):
            e=E[i]; 
            if e<=0 or e>=1: continue
            x,y=C0[0]+a,C0[1]+b; tg=min(near,key=lambda n:(n[1][0]-x)**2+(n[1][1]-y)**2)[1]; X,Y=lerp(x,lerp(x,tg[0],.72),e),lerp(y,lerp(y,tg[1],.72)+10,e); o=ss(e,0,.2)*(1-ss(e,.62,1)); r=q*(1-.45*e)
            st.body([('e',0,0,0,0,r*1.35,r*1.35,0)],TIS,at=(X,Y),op=o*.9,seed=i,ac=.25,ae=.95,rimk=1.4,halo=.05,halor=14); st.body([('e',0,0,0,0,r,r,0)],TERM,at=(X,Y),op=o,seed=i,scl=r*2); st.body([('e',0,0,0,0,r*.4,r*.4,0)],CHROM,at=(X,Y),op=o)
    scrim(st,0,0,.86*ss(t,42.6,43.8),x0=1130,x1=90)
def o_death(st,t): text(st,'Cell',150,520,250,t,43.35,47.6,w=660,anchor='l'); text(st,'death',150,760,250,t,43.7,47.6,w=660,anchor='l')
# ---------- la doble pregunta
def tree(st,t,X=-480,Y=-400,t0=50.6,op=1.,scale=1.):
    M_=[STEM,REST,PROG,TERM]; Rr=[74,56,42,32]; N={(0,0):(X,Y,t0)}; ys=[0,205,375,520]; dxs=[0,205,104,56]
    for g in range(1,4):
        for i in range(2**g): px,py,pt=N[g-1,i//2]; N[g,i]=(px+(1 if i%2 else -1)*dxs[g],Y+ys[g],t0+[0,.9,2.0,3.0][g]+.10*(i%5)*h1(i,g))
    path=[(0,0),(1,1),(2,2),(3,5)]
    for (g,i),(x,y,tb) in N.items():
        if g: px,py,_=N[g-1,i//2]; e=eio(t,tb,tb+.9); k=((g,i) in path); st.line([(lerp(px,x,u*e),lerp(py,y,u*e)) for u in (0,.5,1)],'#ff3f9d' if k and 0 else '#c9b8d8',w=4,inten=.5*op,halo=.04,halor=8,alpha=.4)
    pk=[]; 
    for a,b in zip(path,path[1:]): e=eio(t,N[b][2],N[b][2]+.9); pk+= [(lerp(N[a][0],N[b][0],e*u/12),lerp(N[a][1],N[b][1],e*u/12)) for u in range(13)] if e>0 else []
    if len(pk)>2: st.line(pk,'#ff2f92',w=11,inten=1.2*op,halo=.35,halor=20,alpha=.8)
    for (g,i),(x,y,tb) in sorted(N.items(),reverse=True):
        e=eio(t,tb,tb+.9) if g else back(t,tb-.6,tb+.2)
        if e<=0.01: continue
        px,py=(N[g-1,i//2][0],N[g-1,i//2][1]) if g else (x,y); cx,cy=lerp(px,x,e),lerp(py,y,e); r=Rr[g]*lerp(.75,1,e); b=.5+.5*math.sin(t*1.5+i); st.line([(cx+r*1.42*math.cos(a/40*TAU),cy+r*1.42*math.sin(a/40*TAU)) for a in range(41)],M_[g]['rim'],w=2.2,inten=.30*op*ss(e,.8,1)*(1-g*.2),halo=.05,halor=9)
        cell(st,cx,cy,r,t,M_[g],seed=g*7+i,op=op*ss(e,0,.15),organ=g<2)
def tissue_sheet(st,t,X,Y,t0,op):
    for j in range(3):
        for i in range(19):
            x=X+(i-9+.5*(j%2))*37; y=Y+j*34; e=back(t,t0+abs(i-9)*.055+j*.16,t0+.45+abs(i-9)*.055+j*.16); 
            if e>.02: m=(TERM,ENT,GOB)[int(h1(i,j)*2.4)%3]; st.body([('b',0,0,0,0,19*e,17.5*e,0,11*e)],m,at=(x,y),op=op,seed=i+j,scl=20,wob=1.5,halo=0); st.body([('e',0,0,0,0,7.5*e,7*e,0)],NUC,at=(x,y),op=op,scl=15,seed=i)
def s_ask(st,t):
    c=keys(t,[(48,0,30,.94),(60,0,30,1.0)]); st.cam(*c); st.bg(**DARK,light=(-.25,-.25,3)); dust(st,t,n=80); a=ss(t,48.6,49.6); st.line([(0,-560+j*56,2,math.sin(j/20*math.pi)) for j in range(21)],'#ffd9c0',inten=.45*a,halo=.12,halor=26)
    if t<50.9: cell(st,-480*ss(t,48.2,49.6),lerp(-60,-400,eio(t,49.0,50.3)),lerp(120,74,eio(t,49,50.3)),t,STEM,seed=0,op=1-ss(t,50.6,50.9))
    tree(st,t,t0=50.9,op=ss(t,50.5,50.9)*(1-.35*ss(t,55.6,56.4)))
    tissue_sheet(st,t,-480,262,53.35,1-.35*ss(t,55.6,56.4))
    q=ss(t,49.2,50.4); p=ramp(t,55.7,59.6); apop(st,480,-70,190,t,p,TERM,seed=4,op=q*lerp(.55,1,ss(t,55.2,56)),spread=.95)
def o_ask(st,t):
    text(st,'Birth?',490,1010,170,t,50.7,59.4,w=640); text(st,'Death?',1430,1010,170,t,55.8,59.4,w=640,col='#ffc4e2')
SC=[(0,s_gut,o_gut),(14.35,s_skin,o_skin),(19.2,s_blood,o_blood),(21.55,s_bone,o_bone),(23.95,s_stem,o_stem),(36.35,s_death,o_death),(48.05,s_ask,o_ask)]
XF=.55
def render(st,t):
    st.begin(t); i=max(k for k in range(len(SC)) if t>=SC[k][0]-XF/2)
    s=SC[i]; k=ss(t,s[0]-XF/2,s[0]+XF/2)
    cams={}
    def run(j): SC[j][1](st,t); cams[j]=(st.camx,st.camy,st.z,st.rot)
    if i and k<1: xfade(st,lambda:run(i-1),lambda:run(i),k)
    else: run(i)
    for j in (i-1,i):
        if j>=0: st.cam(*cams.get(j) or next(iter(cams.values()))); SC[j][2](st,t)
    st.fade=ss(t,0,.35)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='s':
        fs=[]
        for a in sys.argv[2].split(','): still(render,float(a),f'/tmp/h_{a}.jpg'); fs.append(f'/tmp/h_{a}.jpg')
        n=int(sys.argv[4]) if len(sys.argv)>4 else 3
        os.system(f"montage {' '.join(fs)} -tile {n}x -geometry {1920//n}x+4+4 {sys.argv[3]}")
    else: film(render,float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],prev=float(sys.argv[5]) if len(sys.argv)>5 else 1.,crf=int(sys.argv[6]) if len(sys.argv)>6 else 16)
