from kit import *
from soma import _c
import c16_1
def b1(st,t):
    c=keys(t,[(251.5,-420,0,1.),(256.5,-420,0,1.),(258.8,0,0,1.6),(262,0,0,1.6)]); st.cam(*c); bgd(st); p=ramp(t,252.4,256.8) if t<257.2 else ramp(t,257.6,261.4)
    dividing(st,0,0,205,t,p,seed=2 if t<257.2 else 3,op=1-ss(t,256.9,257.2)+ss(t,257.2,257.5)) if not 257.19<t<257.21 else None
def o_1(st,t): card(st,t,2,['The birth','of cells'],251.8,256.4); T(st,'One cell becomes two',960,1010,140,t,259.4,261.3,w=650)
def pop(st,t,X,Y,t0,n,mat,sp=1.):
    """población que solo se copia: 1→2→4→8→16"""
    P=[(X,Y,0)]
    for g in range(n):
        tt=t0+g*1.05; e=eio(t,tt,tt+.9,2); Q=[]
        for i,(x,y,s) in enumerate(P): a=[0,1.57,.5,2.1][g%4]+h1(i,g)*1.; d=[78,80,64,58][g%4]*e; Q+=[(x-d*math.cos(a),y-d*math.sin(a),i*2),(x+d*math.cos(a),y+d*math.sin(a),i*2+1)]
        if e<=0: break
        P=Q
    r=[88,74,60,50,42][min(n,sum(t>=t0+g*1.05 for g in range(n)))]
    P=sorted(P,key=lambda p:p[1]); [cell(st,x,y,r,t,mat,seed=s,organ=len(P)<3) for x,y,s in P]
def b2(st,t):
    st.cam(0,0,1); bgd(st,PLUM); st.line([(0,-460+j*42,2.4,math.sin(j/20*math.pi)) for j in range(21)],'#ffd9c0',inten=.4*(1-ss(t,274,274.8)),halo=.1,halor=22); o=1-ss(t,273.7,274.4)
    st.alpha=o
    if o>0:
        pop(st,t,-480,-90,264.0,4,STEM); g=ss(t,269.9,270.6); st.alpha=o*g
        p=ramp(t,270.6,272.6)
        if g>0:
            if p<1: dividing(st,480,-90,105,t,p,mat=STEM,seed=5) if p<.7 else dividing(st,480,-90,105,t,p,mat=TERM,seed=5)
            for i,s_ in enumerate((-1,1)): 
                if p>=1: diamond(st,480+s_*105*1.36,-90,80,t,g=eio(t,272.6,273.3),seed=5+i)
    st.alpha=1-o; 
    if o<1:
        p=ramp(t,274.2,276.0); a,b,rr,_=dividing(st,0,-60,170,t,p,mat2=REST,seed=2); curl(st,a[0],a[1],rr,eio(t,275.8,276.6),side=1,sp=3.)
    st.alpha=1
def o_2(st,t):
    S_(st,'Only copies',480,130,60,t,263.4,273.6,anchor='m'); S_(st,'Only specialised cells',1440,130,60,t,270.4,273.6,anchor='m')
    T(st,'No specialised cells',480,985,86,t,267.0,273.6,w=650,col='#ff9d92'); T(st,'It runs out',1440,985,100,t,272.7,273.6,w=650,col='#ff9d92'); T(st,'Both at once',960,1000,150,t,274.7,276.4,w=650,col=GO)
def b3(st,t):
    c=keys(t,[(276.4,0,0,1.15),(280,0,-20,1.5),(283.5,0,40,1.25),(287.4,0,40,1.25)]); st.cam(*c); bgd(st); p=ramp(t,277.6,283.0); a,b,r,_=dividing(st,0,0,200,t,p,seed=2); q=ss(t,284.6,285.4)
    for x,y in (a,b): ring(st,x,y,r*1.12,CY,op=q*(.7+.3*math.sin(t*3)),w=4,halo=.15)
def o_3(st,t): T(st,'Symmetric division',960,1000,150,t,278.0,286.8,w=650); T(st,'=',960,560,220,t,284.7,286.8,w=650,col=CY)
def asymdiv(st,t,X,Y,r,p,seed=4,mat2=PROG,ratio=.80,n=26,ang=0):
    pol=ss(p,.02,.36); keep=1
    def det(W_,D,r1): regs(st,*W_(D*.98,0),lerp(r,r1*ratio*.92,ss(p,.6,.9)),t,n,pol*(1-ss(p,.84,1)),ang,s=.052,op=keep)
    return dividing(st,X,Y,r,t,p,mat2=mat2,seed=seed,det=det,ratio=lerp(1,ratio,ss(p,.6,.9)),ang=ang)
def b4(st,t):
    c=keys(t,[(287,0,0,1.25),(290,0,-10,1.55),(294,0,-10,1.55),(297.2,250,0,1.08),(302.3,250,0,1.08)]); st.cam(*c); bgd(st,TEAL); p=ramp(t,288.8,296.4); p=p**.92; asymdiv(st,t,0,0,200,p)
def o_4(st,t):
    if t<296.9: T(st,'Asymmetric division',960,1010,140,t,288.4,296.2,w=650)
    label(st,'Regulatory molecules',150,-60,100,-190,t,290.6,294.6,size=50,acc='#b8ffd8',sub='concentrated at one pole')
    T(st,'Different in',1210,300,84,t,296.7,301.7,anchor='l',w=600,col='#e6dcf2')
    for i,(n,a) in enumerate([('size',297.3),('shape',298.4),('composition',299.0),('gene activity',300.3)]): T(st,n,1210,430+i*138,130,t,a,301.7,anchor='l',w=650,col=[IV,IV,'#b8ffd8',GO][i])
def pack(st,x,y,r,t,op=1.,col=None):
    m=dict(REGM); 
    if col: m['base']=_c(col); m['deep']=_c(col)*.2; m['rim']=_c(col)*.3+.7
    st.body([('b',0,0,0,0,r*1.35,r*1.35,.0,r*.6)],m,at=(x,y),op=op*.45,scl=r*2,T=r*.8,ac=.3,ae=.95,halo=.08,halor=16)
    for i in range(6): a=TAU*i/6+t*.5; st.body([('e',0,0,0,0,r*.30,r*.30,0)],m,at=(x+r*.62*math.cos(a),y+r*.62*math.sin(a)),op=op,scl=r*.5)
def b5(st,t):
    st.cam(0,0,1); bgd(st,PLUM); p1=ramp(t,303.6,306.4); p2=ramp(t,307.6,310.2); 
    a,b,r,_=dividing(st,0,-265,112,t,p1,seed=2); q=ss(t,306.2,307); [pack(st,x,y+r*.0,r*.30,t,q,'#7fb4ff') for x,y in (a,b)]
    o=ss(t,307.2,307.8); st.alpha=o; a,b,r,r2=dividing(st,0,140,112,t,p2,seed=6,mat2=PROG if t>310.6 else STEM) if p2<1 or t<311.6 else ((-112*1.36,140),(112*1.36,140),112*.8,112*.8)
    k=ss(t,311.6,312.8)
    if p2>=1 and t>=311.6: cell(st,*a,r,t,STEM,seed=6); cell(st,*b,r,t,{**PROG,**{c:cmix(STEM[c] if t<312 else STEM[c],PROG[c],k) for c in ('deep','base','rim')}},seed=10)
    pack(st,b[0],b[1],r*.34,t,ss(t,309.6,310.4)*o*(1-.0)); st.alpha=1
    if t>312.8: g=eio(t,312.9,313.8); arrow(st,b,(440,140),g,'#9ff0c8',w=7,ra=115,head=26); ring(st,b[0],b[1],115,'#8dffcb',op=ss(t,312.4,313.2))
def o_5(st,t):
    T(st,'Same cargo',90,305,98,t,305.9,314,anchor='l',w=650); T(st,'Different cargo',70,712,98,t,309.3,314,anchor='l',w=650,col='#b8ffd8'); T(st,'its future',1850,712,98,t,313.2,314.0,anchor='r',w=650,col=GO)
def b6(st,t):
    st.cam(0,0,1); bgd(st,DARK); s=eio(t,321.6,324.4); X=lerp(205,560,s); k=ss(t,324.6,326.4); e=ss(t,320.6,322.4)
    st.body([('e',0,0,0,0,300,280,0)],PLT,at=(-560,-60),op=.10*e,blur=260,mode=2); st.body([('e',0,0,0,0,300,280,0)],WBCM,at=(560,-60),op=.10*e,blur=260,mode=2)
    for sg,m in ((-1,PLT),(1,WBCM)):
        for i in range(26): a=TAU*h1(i,3)+t*.25; u=(h1(i,4)-t*.22)%1; R=lerp(120,400,u); st.body([('e',0,0,0,0,10,10,0)] if sg<0 else [('b',0,0,0,0,10,10,.78,3)],m,at=(sg*560+R*math.cos(a),-60+R*.9*math.sin(a)),op=e*math.sin(u*math.pi)*ss(s,.6,1),emis=.3,scl=20)
    if k<1: [cell(st,sg*X,-60,112,t,STEM,seed=5,op=1-k) for sg in (-1,1)]
    if k>0: epith(st,-560,-60,1.5*max(back(k),.01),t,1,op=k); neuron(st,560,-60,1.35*max(back(k),.01),t,ramp(t,324.8,327.2),op=k,axon=False)
    if t<321.5: T_=0
def o_6(st,t):
    tagline(st,t,'warn',['Identical twins,','different fates'],314.7,327.1,y=1000,size=112,at=[317.4,321.0]); T(st,'=',960,520,170,t,318.2,321.3,w=650,col=CY); S_(st,'signal A',400,120,54,t,323.0,327.1,anchor='m',col=GO); S_(st,'signal B',1520,120,54,t,323.6,327.1,anchor='m',col='#bfeaff')
def b7(st,t):
    c=keys(t,[(327.3,-300,0,1.),(344.9,-300,0,1.)]); st.cam(*c); bgd(st); p=ramp(t,338.2,342.2); x0=120
    if p<=0: coat(st,x0,-60,170,t,2,op=1-ss(t,337,338)); 
    a,b,r,_=asymdiv(st,t,x0,-60,170,p,mat2=REST,seed=2,ratio=.86); g=eio(t,333.9,335.6)*(1 if t<337.6 else 1-ss(t,337.6,338.2)); 
    if t<338.3: curl(st,x0,-60,170,g,side=-1)
    q=eio(t,342.0,343.0); curl(st,a[0],a[1],r,q,side=1,sp=3.0); 
    if q>0: arrow(st,b,(b[0]+70,b[1]+270),eio(t,342.6,343.8),'#ffe07a',w=7,ra=r*1.2,head=26)
def o_7(st,t):
    b=344.0; tagline(st,t,'key',['A stem cell'],327.8,b,x=140,y=380,size=150,anchor='l',at=[329.6]); 
    T(st,'1',140,600,120,t,333.6,b,anchor='l',w=680,col='#bfeaff'); T(st,'renews itself',240,600,104,t,333.9,b,anchor='l',w=640); T(st,'2',140,760,120,t,337.5,b,anchor='l',w=680,col='#ffe07a'); T(st,'divides',240,760,104,t,337.8,b,anchor='l',w=640); T(st,'asymmetrically',240,870,104,t,338.3,b,anchor='l',w=640)
# ---- Fig. 22-2
F2=[(-250,-360,STEM),(-250,-105,REST),(-250,150,PROG),(-250,400,TERM)]
def fig2(st,t,T0=None,X=0,Y=0,s=1.,op=1.,loop=True):
    """T0: [tdivA,tB,tdivB,tC,tdivC,tT]; None = todo puesto"""
    T0=T0 or [-99]*6; P=lambda i:(X+F2[i][0]*s,Y+F2[i][1]*s); R=[78*s,72*s,66*s,62*s]
    seen=[1.,ss(t,T0[1],T0[1]+.4),ss(t,T0[3],T0[3]+.4)]
    for i in range(3):
        if seen[i]<=0: continue
        x,y=P(i); m=F2[i][2]; e=eio(t,T0[i*2],T0[i*2]+1.4,2); cx_,cy_=x+330*s,y+62*s; f=lambda u:(lerp(x,cx_,u),lerp(y,cy_,u))
        if e>.02: arrow(st,(x,y),(cx_,cy_),1,'#c9b8d8',w=5*s,ra=R[i]*1.2,rb=R[i]*1.2,op=ss(e,.5,1)*op,head=18*s)
        if e>0: q=f(e); cell(st,q[0],q[1],R[i],t,m,seed=i*4+2,op=op*ss(e,0,.2))
        g=eio(t,T0[i*2]+1.3,T0[i*2]+2.3)
        if g>0:
            n=20; pt=[(lerp(cx_,x+R[i]*1.15,u)-0*u,lerp(cy_-R[i]*1.2,y-R[i]*.35,u)-math.sin(u*math.pi)*70*s) for u in [j/n*g for j in range(n+1)]]; st.line(pt,CY,w=6*s,inten=.95*op,halo=.12,halor=12,alpha=.6); a,b=pt[-3],pt[-1]; an=math.atan2(b[1]-a[1],b[0]-a[0]); h=20*s; st.line([(b[0]-h*math.cos(an-.55),b[1]-h*math.sin(an-.55)),b,(b[0]-h*math.cos(an+.55),b[1]-h*math.sin(an+.55))],CY,w=6*s,inten=.95*op,halo=.1,halor=10,alpha=.6)
        nx=T0[i*2+1]; d=eio(t,nx,nx+1.3,2)
        if d>0:
            x2,y2=P(i+1); arrow(st,(x,y),(x2,y2),1,'#c9b8d8',w=5*s,ra=R[i]*1.15,rb=R[i+1]*1.15,op=ss(d,.6,1)*op,head=18*s); yy=lerp(y,y2,d)
            m2=F2[i+1][2]; mm=dict(m2); 
            for c in ('deep','base','rim'): mm[c]=cmix(m[c],m2[c],ss(d,.4,1))
            if i<2: cell(st,x2,yy,lerp(R[i],R[i+1],d),t,mm,seed=(i+1)*4+1,op=op*ss(d,0,.15)) if d<1 else None
            else: diamond(st,x2,yy,R[3],t,op=op*ss(d,0,.15),g=eio(d,.5,1),mat=mm)
        cell(st,x,y,R[i],t,m,seed=i*4+1,op=op) if i==0 or T0[i*2-1]+1.3<=t else None
    if T0[5]+1.3<=t: pass
TT2=[352.0,357.9,362.9,369.0,373.9,378.9]
def b8(st,t):
    c=keys(t,[(344.4,50,-300,1.35),(352,50,-300,1.35),(357.6,50,-300,1.35),(360,130,-70,1.35),(367.6,130,-70,1.35),(370.2,130,190,1.35),(378,130,190,1.35),(380,130,260,1.3),(382.3,130,40,.95)]); st.cam(*c); bgd(st); fig2(st,t,TT2)
def o_8(st,t):
    b=381.5; k=dict(size=54); T(st,'How a stem cell divides',1230,250,90,t,346.2,351.6,w=650) if t<352.5 else None
    label(st,'Stem cell',-330,-360,-90,-30,t,349,358.6,size=58); label(st,'Stem cell',165,-298,120,30,t,353.6,358.6,size=58,sub='the population is maintained')
    label(st,'Restricted-potential',-325,-105,-20,130,t,361.2,369,size=0.01) if 0 else None
    if t>359.5: label(st,'Restricted potential',160,-40,130,-10,t,361.4,368.6,size=58,acc='#ffe07a',sub='also renews itself')
    if t>369.5: label(st,'Progenitor cell',-180,165,330,110,t,370.0,374.6,size=58,acc='#b9ffdf'); label(st,'Progenitor cell',150,215,130,-20,t,375.6,381.2,size=58,acc='#b9ffdf',sub='committed to one cell type')
    if t>378: label(st,'Terminally differentiated',-150,400,260,40,t,379.4,381.2,size=58,acc='#ffa3d8',sub='no longer divides')
def b9(st,t):
    st.cam(0,0,1); bgd(st,PLUM); x,y=-560,-20; cell(st,x,y,150,t,STEM,seed=2); ring(st,x,y,150*1.4,STEM['rim'],op=ss(t,383,384),w=4); 
    I=[(393.2,60,-350,lambda g,o:cell(st,60,-350,72*g,t,STEM,seed=2,op=o)),(395.0,330,-160,lambda g,o:[rbc(st,330+dx,-160+dy,56*g,ti,.3,t,o) for dx,dy,ti in ((-35,-16,.3),(48,26,.7))]),(395.5,400,40,lambda g,o:wbc(st,400,40,68*g,t,2,o)),(396.0,290,220,lambda g,o:[platelet(st,290+dx,220+dy,30*g,t,k,o) for k,(dx,dy) in enumerate(((-40,0),(28,-26),(34,36)))])]
    for a,X,Y,f in I: arrow(st,(x,y),(X,Y),eio(t,a-.5,a+.3),'#ffc79a',w=6,ra=220,rb=105); f(max(back(t,a,a+.6),.01),ss(t,a,a+.3))
    # barrera hacia la piel
    s_=ss(t,396.7,397.4)
    if s_>0:
        epith(st,20,400,1.0,t,1,op=s_*.9); u=ramp(t,397.2,398.0); g=eio(t,396.9,397.6)*.86; arrow(st,(x,y),(-60,370),g,'#ff8f86',w=6,ra=220,rb=60); st.line([(-190+j*14+10*math.sin(j*.9),360-j*17+8*math.cos(j)) for j in range(11)],'#ff6a5e',w=12,inten=(.9+.8*math.exp(-6*max(0,t-397.6))*(t>397.6))*s_,halo=.25,halor=22,alpha=.8); cross(st,-125,280,34,eo(t,397.6,398.1),w=13)
    if t<392.5: rays(st,x,y,160,t,8,282,'#ffc79a',g=ramp(t,388.0,390.2),items=types(st,t,.6,1-ss(t,391.4,392.2)),op=1-ss(t,391.4,392.2))
def o_9(st,t):
    T(st,'Potency',1330,460,220,t,383.4,391.0,w=660); S_(st,'several cell types, but not all',1330,580,54,t,388.2,391.0,anchor='m',w=500); S_(st,'Blood stem cell',400,830,58,t,391.8,398.7,anchor='m'); S_(st,'more of itself',1130,205,48,t,393.6,398.7); S_(st,'red cells',1420,390,48,t,395.3,398.7); S_(st,'white cells',1470,595,48,t,395.8,398.7); S_(st,'platelets',1350,775,48,t,396.3,398.7); S_(st,'never skin',1110,985,62,t,397.6,398.7,col='#ff9d92')
def b10(st,t):
    st.cam(0,0,1); bgd(st,TEAL); x,y=-520,-60; p=ramp(t,402.8,405.6); a,b,r,_=dividing(st,x,y,150,t,p,mat2=PROG,seed=4); q=eio(t,404.6,405.6); curl(st,a[0],a[1],r,q,side=1,sp=3.); g=eio(t,406.2,407.2); arrow(st,b,(420,y),g,'#9ff0c8',w=8,ra=r*1.25,head=30); [muscle(st,640,y+k*0,1.7*max(.01,back(t,407,407.8)),t,1,ang=-.25,op=ss(t,407,407.3)) for k in (0,)]
def o_10(st,t): T(st,'Unipotent',960,210,170,t,401.6,408.8,w=660); S_(st,'a copy of itself',260,860,54,t,405.0,408.8,anchor='m',col='#bfeaff'); S_(st,'one single cell type',1600,860,54,t,407.5,408.8,anchor='m',col='#b9ffdf')
def b11(st,t): c=keys(t,[(409,-330,20,.96),(423.7,-330,20,1.02)]); st.cam(*c); bgd(st); fig2(st,t,None,X=60)
def o_11(st,t):
    b=422.9
    for i,(n,s_,a,c) in enumerate([('Symmetric','two identical daughters',410.3,IV),('Asymmetric','two different daughters',412.4,'#b8ffd8'),('Potency','ever more committed',418.2,GO)]): T(st,n,140,310+i*235,140,t,a,b,anchor='l',w=650,col=c); S_(st,s_,146,385+i*235,50,t,a+.7,b,w=500,col='#e6dcf2')
SC=[(239.4,c16_1.a12,c16_1.o12),(251.7,b1,o_1),(261.7,b2,o_2),(276.8,b3,o_3),(287.2,b4,o_4),(302.1,b5,o_5),(314.5,b6,o_6),(327.5,b7,o_7),(344.7,b8,o_8),(381.9,b9,o_9),(399.0,b10,o_10),(409.2,b11,o_11)]
render=play(SC)
