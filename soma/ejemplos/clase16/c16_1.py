from kit import *
# ===== BIENVENIDA + ÍNDICE + SECCIÓN 1 =====
B6={'A':59.6,'B':61.6,'C':63.9,'D':64.1,'E':65.0,'H':65.3,'X':65.7,'F':66.1,'G':66.2,'I':66.2,'J':66.3,'K':67.1,'L':67.2}
def a1(st,t):
    c=keys(t,[(59.5,370,-380,1.7),(63.5,60,-200,1.05),(67.6,-330,0,.99),(75,-330,0,.99),(80,-330,10,1.0),(82.8,-330,30,1.02),(86.6,-200,60,1.25)]); st.cam(*c); bgd(st,light=(.2,-.35,3))
    d=ramp(t,66.4,69.5); f=ss(t,83,84.4)*(1-0); fig1(st,t,0,0,1.,B6,line=eio(t,69.4,73.2,2),halos=ss(t,79.8,81),death=d if t<83 else lerp(1,ramp(t,83.4,86.8),1),dim=None if t<83.2 else set('BDX'))
def o1(st,t):
    if t>83: scrim(st,0,0,.88*ss(t,83,83.8),x0=1050,x1=250)
    if t<75: scrim(st,0,0,.5*ss(t,63,64.5)*(1-ss(t,73,74)),x0=900,x1=200)
    T(st,'Birth',150,390,190,t,64.2,72.9,anchor='l',w=650); T(st,'Lineage',150,590,190,t,65.2,72.9,anchor='l',w=650); T(st,'Death',150,790,190,t,66.3,72.9,anchor='l',w=650,col='#ffc4e2')
    tagline(st,t,'key',['Potential','narrows'],73.9,82.7,x=150,y=640,size=170,anchor='l',at=[80.1,80.8]); 
    if t<80.2: S_(st,'Every cell has a story.',150,470,74,t,76.2,79.6,w=600); S_(st,'It is born from a stem cell.',150,570,58,t,78.4,79.8,w=500)
    T(st,'Death is',150,470,180,t,83.2,86.2,anchor='l',w=650); T(st,'also a fate',150,660,180,t,84.6,86.2,anchor='l',w=650,col='#ffc4e2')
# --- índice
TM=[(92.6,'Self-renewal',['makes copies of itself,','indefinitely'],STEM),(100.0,'Asymmetric division',['two different','daughter cells'],REST),(105.1,'Potency',['how many cell types','it can form'],EPI),(109.8,'Progenitor cell',['more limited','than a stem cell'],PROG),(115.9,'Beta-catenin',['the switch: divide','or differentiate'],GOB),(122.7,'Terminal differentiation',['the end point,','almost always irreversible'],TERM),(128.4,'Apoptosis',['programmed','cell death'],PAN)]
def a2(st,t):
    st.cam(0,0,1); bgd(st,PLUM,light=(-.25,-.1,3)); n=sum(t>=x[0] for x in TM)
    for i,x in enumerate(TM):
        X,Y=(i-3)*236,415; e=back(t,87.6+i*.16,88.3+i*.16); on=ss(t,x[0],x[0]+.6); cur=(i==n-1); r=58*max(e,.01)*(1+.10*cur*ss(t,x[0],x[0]+.5))
        m=dict(x[3]); sh=lerp(.30,1 if cur else .75,on); cell(st,X,Y,r,t,m,seed=i+3,op=e if e<1 else 1,nuc=0,organ=False,shade=sh,shadow=False,front=False)
        if cur: ring(st,X,Y,r*1.28,m['rim'],op=on)
        if i<6: st.line([(X+80,Y),(X+156,Y)],'#8d7fb0',w=3,inten=.4*ss(t,88.5+i*.16,89+i*.16)*(1 if i<n-1 else .5))
    if n==0: 
        for k in range(7): pass
        return
    i=n-1; t0=TM[i][0]; t1=TM[i+1][0] if i<6 else 132.6; o=ss(t,t0,t0+.45)*(1-ss(t,t1-.4,t1)); u=t-t0; X,Y=-470,-90; st.alpha=o
    if i==0: p=ramp(t,t0+1.6,t0+5.4); dividing(st,X,Y,150,t,p,seed=2); curl(st,X,Y,150,eio(t,t0+.6,t0+1.9)*(1-ss(t,t0+2.2,t0+2.8)))
    elif i==1:
        p=ramp(t,t0+.7,t0+4.2); regs_=lambda W_,D,r1:regs(st,*W_(D*.95,0),150*lerp(1,.8,ss(p,.6,.9)),t,16,ss(p,.02,.35)*(1-ss(p,.8,1)*.7),0,s=.06); dividing(st,X,Y,150,t,p,mat2=PROG,seed=4,det=regs_)
    elif i==2: cell(st,X-50,Y-20,88,t,STEM,seed=5); rays(st,X-50,Y-20,88,t,8,232,'#ffc79a',g=ramp(t,t0+.4,t0+2.6),items=types(st,t,.56,o))
    elif i==3: X-=60; ring(st,X,Y,150*1.35,PROG['rim'],op=1); cell(st,X,Y,140,t,PROG,seed=6); [arrow(st,(X,Y),(X+225,Y+sg*120),eio(t,t0+2.2,t0+3.2),'#9ff0c8',ra=165,rb=0) for sg in (-1,1)]; [diamond(st,X+262,Y+sg*150,36,t,op=ss(t,t0+2.8,t0+3.3),mat=(TERM,ENT)[sg>0]) for sg in (-1,1)]
    elif i==4: on=eio(t,119.2,119.8)*(1-eio(t,121.5,122.1)); switch(st,X,Y+10,1.35,t,on)
    elif i==5: g=eio(t,t0+.8,t0+2.4); arrow(st,(X-330,Y),(X-150,Y),eio(t,t0+.3,t0+1.2),'#ffc3e6',w=7); diamond(st,X+40,Y,130,t,g=g,seed=3)
    else: apop(st,X,Y,150,t,ramp(t,t0+.5,132.8),TERM,seed=4,spread=.7)
    st.alpha=1
def o2(st,t):
    T(st,'7 key terms',960,520,210,t,89.4,92.1,w=660); S_(st,'your compass for this class',960,640,60,t,90.6,92.2,anchor='m',w=500)
    for i,(t0,n,sub,m) in enumerate(TM):
        t1=(TM[i+1][0] if i<6 else 132.3)-.55
        if t0<=t<=t1+1:
            X=860; r=n.split(' '); two=len(r)>1 and twidth(n,120,'d',650)>960; L_=[r[0],' '.join(r[1:])] if two else [n]
            S_(st,str(i+1),X,330,84,t,t0,t1,col=GO,w=650)
            for k,l in enumerate(L_): T(st,l,X,455+k*122,120 if two or len(n)>10 else 150,t,t0+.15+k*.25,t1,anchor='l',w=650)
            for k,l in enumerate(sub): S_(st,l,X,560+(len(L_)-1)*122+k*66,54,t,t0+1.2+k*.3,t1,w=500,col='#e6dcf2')
# --- 1. linaje
CL=[(0,0)]+[(q*62*math.cos(a),q*56*math.sin(a)) for q,n in ((1,6),(2,12),(3,18),(4,22)) for a in [TAU*i/n+q*.3 for i in range(n)]]
def sperm(st,x,y,s,t,ang,op=1.,seed=0):
    ca,sa=math.cos(ang),math.sin(ang); P=[(-u*150*s,14*s*u*math.sin(u*7-t*14+seed)*1.6) for u in [j/16 for j in range(17)]]
    st.body([('c',0,1,a[0],a[1],max(1.2,5*s*(1-i/17)),b[0],b[1],max(1,5*s*(1-(i+1)/17))) for i,(a,b) in enumerate(zip(P,P[1:]))],WBCM,at=(x,y),ang=ang,op=op,T=4*s,scl=60*s,gran=0); st.body([('e',0,0,14*s,0,26*s,16*s,0)],WBCM,at=(x,y),ang=ang,op=op,scl=40*s); st.body([('e',0,0,12*s,0,16*s,11*s,0)],NUC,at=(x,y),ang=ang,op=op,scl=24*s)
def egg(st,x,y,r,t,op=1.):
    st.body([('e',0,0,0,0,r*1.24,r*1.24,0)],WBCM,at=(x,y),op=op*.75,seed=3,ac=.10,ae=.75,rimk=.8,gran=.3); cell(st,x,y,r,t,PLT if 0 else M(deep='#5a2c0c',base='#ffc27a',rim='#fff0cc',ac=.6,ae=.95,rimk=1,sss=.7,spec=.7,tex=.5,gran=.8,granf=1.6,halo=.02),seed=8,op=op,nuc=.30,organ=False)
def a3(st,t):
    c=keys(t,[(132,-330,0,1.),(135.2,-330,0,1.),(137.6,-170,0,1.25),(140.6,60,0,1.),(145.8,120,0,1.)]); st.cam(*c); bgd(st)
    sep=eio(t,138.8,141.2)
    for i,(x,y) in enumerate(CL):
        d=math.hypot(x,y); ge=i in (3,9,14,22); g=ss(t,137.6,138.8) if ge else 0; sx=x-sep*330; m=EPI if not ge else dict(REST); r=33; X,Y=sx+5*wob(t,i),y+5*wob(t,i+40); o=back(t,132.2+d*.004,133+d*.004)
        if ge and sep>0: X,Y=lerp(X,430+[-1,1,-1,1][(3,9,14,22).index(i)]*60,sep),lerp(Y,[-130,-60,90,130][(3,9,14,22).index(i)],sep)
        if o>.02: cell(st,X,Y,r*o*(1+.18*g),t,m,seed=i,organ=False,op=(1-ss(t,141.2,141.8)) if ge else 1,emis=.35*g,shadow=False,shade=lerp(1,.55,ss(t,138.5,140)) if not ge else 1)
    e=ss(t,141.3,141.9)
    if e>0:
        egg(st,520,-10,150,t,e); u=eio(t,143.4,145.6,2)
        for i in range(5): a=math.pi+.27*(i-2)+.05; d=lerp(330,215 if i==2 else 275,u)+14*math.sin(t+i); sperm(st,520+d*math.cos(a)*1.0,-10+d*math.sin(a)*1.15,.85,t,a+math.pi,e*ss(t,142.3,143),i*2)
def o3(st,t):
    card(st,t,1,['Cell','lineage'],132.5,135.2); T(st,'Germ cells',1380,960,130,t,140.3,145.3,w=650); label(st,'Egg',600,-90,160,-190,t,141.9,145.3,size=54); label(st,'Sperm',330,-110,-70,-200,t,142.6,145.3,size=54)
def a4(st,t):
    st.cam(0,-30,1); bgd(st); 
    for i,(x,y) in enumerate(CL):
        e=eio(t,147.6+.01*i,149.4+.01*i); o=1-ss(t,148.6,149.6); g=(i%4-1.5)*430; 
        if o>0: cell(st,lerp(x*1.15,g+h1(i,2)*60-30,e)+5*wob(t,i),lerp(y*1.15-60,-60+h1(i,4)*60,e),36*(1-.3*e),t,EPI,seed=i,organ=False,op=o,shadow=False)
    q=lambda a:(back(t,a,a+.7),ss(t,a,a+.3)); 
    g,o=q(149.4); epith(st,-645,-60,1.55*max(g,.01),t,1,op=o); g,o=q(149.95); muscle(st,-215,-60,1.15*max(g,.01),t,1,ang=-.5,op=o); g,o=q(150.75); neuron(st,205,-70,1.1*max(g,.01),t,ramp(t,150.7,152.3),op=o,axon=False); g,o=q(151.5); [rbc(st,650+dx,-60+dy,72*max(g,.01),ti,an,t,o,seed=k) for k,(dx,dy,ti,an) in enumerate([(0,-45,.25,.2),(85,45,.75,-.5),(-70,60,.5,.6)])]
def o4(st,t):
    T(st,'Somatic cells',960,960,150,t,148.0,153.4,w=650)
    for i,(n,a) in enumerate([('Skin',149.5),('Muscle',150.0),('Neuron',150.8),('Red blood cell',151.6)]): S_(st,n,960+(i-1.5)*430,740,50,t,a+.3,153.4,anchor='m')
def a5(st,t):
    c=keys(t,[(153.5,0,0,1.15),(157,0,-20,1.35),(161,0,-20,1.35),(163.5,0,-10,.98),(166,0,-10,.96)]); st.cam(*c); bgd(st,PLUM); i_=ss(t,157,158.2); x_=ss(t,161.5,162.6); R=170*(1+.02*math.sin(t*3)*i_); NB=[(-640,-250,95),(640,-250,95),(-680,190,90),(680,200,90)]
    for i,(x,y,r) in enumerate(NB): cell(st,x+8*wob(t,i),y,r,t,(TIS_ if 0 else PROG,REST,GOB,ENT)[i],seed=30+i,op=x_,organ=False)
    for i,(x,y,r) in enumerate(NB):
        for k in range(7):
            u=((t*.42+k/7+i*.13)%1); L_=math.hypot(x,y); X,Y=fly((x*(1-r/L_),y*(1-r/L_)),(x*175/L_,y*175/L_),u,.10); st.body([('e',0,0,0,0,9,9,0)],(REGM,PLT,GOB,TERM)[i],at=(X,Y),op=x_*math.sin(u*math.pi)**.5,scl=18,emis=.3)
    sx=26*math.sin(t*1.9)*i_*(1-x_); coat(st,sx,0,R,t,3,op=.8); cell(st,sx,0,R,t,STEM,seed=3); regs(st,sx,0,R,t,24,.0,op=i_,s=.05,seed=5)
    if i_>0: ring(st,sx,0,R*.62+8*math.sin(t*4),'#8dffcb',op=i_*(1-x_))
def o5(st,t):
    T(st,'What decides its path?',960,985,110,t,153.9,156.0,w=650)
    T(st,'Intrinsic',150,890,140,t,156.7,165.3,anchor='l',w=650,col='#b8ffd8'); S_(st,'its history, its own regulators',150,968,46,t,158.0,165.3,w=500)
    T(st,'Extrinsic',1770,890,140,t,161.4,165.3,anchor='r',w=650,col=GO); S_(st,'signals from neighbours',1770,968,46,t,163.0,165.3,anchor='r',w=500)
def a6(st,t):
    c=keys(t,[(165.3,0,0,1.),(168.5,-270,-10,1.25),(174,-270,-10,1.25),(176.2,120,0,.98),(179.4,120,0,.98)]); st.cam(*c); bgd(st); x=lerp(0,-560,eio(t,166.5,168.6)*1) if 0 else -560; R=175; coat(st,x,0,R,t,2); cell(st,x,0,R,t,STEM,seed=2)
    g=eio(t,174.6,175.9); curl(st,x,0,R,g,side=1); e=eio(t,176.6,177.6); arrow(st,(x,0),(330,0),e,'#ffc79a',w=8,ra=R*1.6,rb=0,head=28); neuron(st,520,0,1.7*max(.01,back(t,177.2,178.2)),t,ramp(t,177.2,179),op=ss(t,177.2,177.6),axon=False)
def o6(st,t):
    b=174.0; S_(st,'Defined by',960,330,62,t,169.6,b,w=500,col='#e6dcf2')
    for i,(n,a) in enumerate([('its shape',170.9),('a marker',171.8)]):
        T(st,n,960,470+i*150,130,t,a,b,anchor='l',w=600,op=lerp(1,.45,ss(t,a+.5,a+.8))); g=eo(t,a+.45,a+.85)*(1-ss(t,b,b+.3))
        if g>0: w=twidth(n,130,'d',600); cx=st.cx; cx.save(); cx.scale(st.k,st.k); cx.set_source_rgba(1,.45,.40,g); cx.set_line_width(10); cx.move_to(950,430+i*150); cx.line_to(950+(w+20)*g,430+i*150); cx.stroke(); cx.restore()
    T(st,'what it does',960,790,150,t,173.0,b,anchor='l',w=660,col=GO)
    T(st,'Self-renew',400,960,120,t,174.8,179.0,w=650,col='#bfeaff'); T(st,'Differentiate',1360,960,120,t,177.3,179.0,w=650,col='#dccfff')
def a7(st,t):
    c=keys(t,[(179,-330,10,1.),(185.4,-330,10,1.),(187.2,-90,-370,1.75),(189.4,0,-170,1.45),(191.4,0,190,1.1),(193.9,-10,110,.95)]); st.cam(*c); bgd(st); fig1(st,t,0,0,1,None,line=eio(t,182.4,186.0,2),halos=ss(t,183.6,185),death=.98,pulse=1)
def o7(st,t):
    tagline(st,t,'key',['Divisions with','a narrowing','fate'],179.6,185.2,x=140,y=720,size=128,anchor='l',at=[181.4,183.6,184.2]); label(st,'Cell growth',0,-352,240,-70,t,186.4,188.5,size=62); label(st,'Cell birth',0,-200,330,10,t,188.0,190.3,size=62); T(st,'Different paths',960,1010,130,t,191.2,193.4,w=650)
def a8(st,t):
    c=keys(t,[(193.5,110,420,2.2),(196.6,110,420,2.2),(198.6,0,0,1.0),(206.6,0,0,1.0)]); 
    if t<197.6: st.cam(*c); bgd(st); fig1(st,t,0,0,1,None,line=1,death=.98,pulse=1)
    else:
        st.cam(0,0,1); bgd(st); 
        for i,(a,f) in enumerate([(199.2,lambda g,o:epith(st,-600,-40,1.7*g,t,1,op=o)),(200.1,lambda g,o:neuron(st,-110,-70,1.12*g,t,ramp(t,200.1,201.8),op=o)),(201.3,lambda g,o:muscle(st,620,-40,1.42*g,t,1,ang=-.4,op=o))]): f(max(back(t,a,a+.7),.01),ss(t,a,a+.3))
        g=ss(t,204.4,205.1); arrow(st,(560,250),(-560,250),eio(t,203.4,204.6),'#ff8f86',w=9,head=34,op=1-.55*g); cross(st,0,250,46,eo(t,204.7,205.2),w=15)
def o8(st,t):
    T(st,'How far does it go?',960,980,120,t,193.9,196.6,w=650); T(st,'Terminally differentiated',960,190,138,t,197.5,206.0,w=650)
    for x,n,a in ((400,'Skin cells',199.3),(1000,'Neurons',200.4),(1570,'Muscle cells',201.6)): S_(st,n,x,680,52,t,a,206,anchor='m')
    T(st,'Irreversible',960,985,150,t,204.6,206.0,w=660,col='#ff9d92')
def a9(st,t):
    st.cam(0,0,1); bgd(st); I=[(-660,STEM,120,1.9,206.5),(-190,REST,102,1.78,210.0),(230,PROG,88,1.48,211.4),(650,TERM,84,1.10,208.4)]
    for k in range(3): arrow(st,(I[k][0],-40),(I[k+1][0],-40),eio(t,[210.3,211.2,211.9][k],[211.2,211.9,212.7][k]),'#bfb0d4',w=6,ra=I[k][2]*1.25,rb=I[k+1][2]*(1.25 if k<2 else 2.0),head=22)
    for k,(x,m,r,h,a) in enumerate(I):
        g=max(back(t,a,a+.7),.01); o=ss(t,a,a+.3); 
        if k<3: cell(st,x,-40,r*g,t,m,seed=k*3+2,op=o)
        else: diamond(st,x,-40,r*g,t,op=o)
        ring(st,x,-40,r*lerp(1.15,h,eo(t,213.6+k*.35,214.6+k*.35)),m['rim'],op=ss(t,213.4+k*.35,214+k*.35),w=4,halo=.14)
def o9(st,t):
    for x,n,a in ((300,'Stem cell',206.8),(770,'Precursor',210.2),(1190,'Progenitor',211.7),(1610,'Terminal cell',208.9)): S_(st,n,x,815,54,t,a,218.3,anchor='m')
    T(st,'Potential shrinks',960,1000,130,t,213.5,218.3,w=650,col=GO)
def a10(st,t):
    st.cam(0,0,1); bgd(st,PLUM); st.line([(0,-420+j*42,2.4,math.sin(j/20*math.pi)) for j in range(21)],'#ffd9c0',inten=.4,halo=.1,halor=22); g=ramp(t,219.6,222.8); cell(st,-480,-90,112,t,STEM,seed=2); ring(st,-480,-90,112*1.4,STEM['rim'],op=1,w=4); rays(st,-480,-90,120,t,8,272,'#ffc79a',g=g,items=types(st,t,.62))
    p=ramp(t,223.6,226.2); a,b,_,_=dividing(st,480,-90,112,t,p,mat=PROG,ang=1.57,seed=6) if p>0 else ((480,-90),(480,-90),0,0) if cell(st,480,-90,112,t,PROG,seed=6) is None else 0
    q=ss(t,226.6,227.6); it=types(st,t,.72,q)
    for i,k in enumerate((5,2,7)): an=-.75+i*.75; x,y=480+330*math.cos(an),-90+300*math.sin(an); arrow(st,(480+130*math.cos(an)*1.05,-90+175*math.sin(an)),(x,y),eio(t,226.4+i*.3,227.2+i*.3),'#9ff0c8',w=5,rb=52); it[k](x,y,max(.01,back(t,227+i*.3,227.7+i*.3)))
def o10(st,t):
    tagline(st,t,'warn',['Progenitor ≠ stem cell'],218.9,228.7,y=990,size=120,at=[220.4]); S_(st,'Stem cell',480,100,58,t,219.6,228.7,anchor='m'); S_(st,'Progenitor',1440,100,58,t,223.0,228.7,anchor='m',col='#b9ffdf')
def a11(st,t):
    c=keys(t,[(228.9,-330,0,1.0),(233,-330,0,1.0),(236.2,-20,60,1.6),(239.6,-20,60,1.7)]); st.cam(*c); bgd(st,light=(.25,0,3)); q=ss(t,234.4,235.6); fig1(st,t,0,0,1,None,line=1-.0*q,death=ramp(t,236.2,240.2),dim=None if t<234.4 else set('X'),pulse=1)
def o11(st,t):
    scrim(st,0,0,.88*ss(t,234.6,235.6),x0=1150,x1=350)
    S_(st,'Fate = cell type?',140,480,84,t,231.4,234.2,w=600); T(st,'Programmed',130,430,150,t,235.0,239.3,anchor='l',w=660); T(st,'cell death',130,585,150,t,236.4,239.3,anchor='l',w=660,col='#ffc4e2'); S_(st,'just as crucial for tissues',135,690,52,t,236.0,239.3,w=500,col='#e6dcf2')
def a12(st,t): c=keys(t,[(239.3,0,20,.80),(252,0,10,.93)]); st.cam(*c); bgd(st); fig1(st,t,0,0,1,None,line=1,death=.98,halos=.5,pulse=1)
def o12(st,t):
    b=251.2; label(st,'Stem cell',-60,-440,-240,-20,t,244.6,b,size=46); label(st,'Symmetric',-120,-190,-330,-60,t,242.2,b,size=46,sub='division'); label(st,'Asymmetric',-400,85,-130,-60,t,243.0,b,size=46,sub='division'); label(st,'Cell death',470,60,200,-60,t,247.4,b,size=46,acc='#ffa3d8'); label(st,'Terminal cell',350,440,190,-10,t,246.4,b,size=46); label(st,'Cell lineage',150,440,-330,30,t,249.8,b,size=46,acc=PK); T(st,'The family map',1500,170,96,t,249.4,b,w=650)
import c16_hook
SC=[(48.05,c16_hook.s_ask,c16_hook.o_ask),(59.9,a1,o1),(86.4,a2,o2),(132.4,a3,o3),(145.7,a4,o4),(153.6,a5,o5),(165.5,a6,o6),(179.1,a7,o7),(193.7,a8,o8),(206.4,a9,o9),(218.7,a10,o10),(229.0,a11,o11),(239.4,a12,o12)]
RANGE=(59.9,251.7); render=play(SC)
