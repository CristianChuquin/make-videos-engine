from kit import *
from soma import _c
import c16_3
HI='#fff6ec'
def d1(st,t):
    if t<537.2 or t>1e9:
        st.cam(-330,-420,.60); bgd(st,dict(c0='#02050c',c1='#0a2a3a',c2='#4a2a3a'),light=(.2,-.4,3)); gut(st,t,1.2,vs=(0,1),ox=0); return
    st.cam(0,0,1); bgd(st,WARM); q=lambda a:(max(.01,back(t,a,a+.7)),ss(t,a,a+.3))
    g,o=q(537.7); ring(st,-560,-60,230*g,STEM['rim'],op=o); 
    for r_,(y,h,m) in enumerate([(70,70,STEM),(0,54,EPI),(-56,40,EPI),(-100,28,EPI),(-132,18,EPI)]):
        for i in range(-2,3): st.body([('b',0,0,0,0,32*g,h*.5*g,0,12*g*min(1,h/40))],{**m,**({} if r_<3 else dict(base=_c('#e6bd9a')))},at=(-560+(i*62+(31 if r_%2 else 0)-15)*g,-60+y*g),op=o,scl=60,seed=i+r_*5,emis=.25*(r_==0)); st.body([('e',0,0,0,0,11*g,max(3,h*.17)*g,0)],NUC,at=(-560+(i*62+(31 if r_%2 else 0)-15)*g,-60+y*g),op=o*(r_<3)) if r_<3 else None
    g,o=q(538.5); ring(st,0,-60,230*g,STEM['rim'],op=o); minivillus(st,0,-20,1.55*g,t,op=o)
    g,o=q(539.3); ring(st,560,-60,230*g,STEM['rim'],op=o); bone(st,560,-60,.40*g,t,ang=.25,op=o)
def o1(st,t):
    card(st,t,4,['Tissues that','renew'],533.2,536.8); 
    for n,x,a in (('Skin',400,538.0),('Gut',960,538.8),('Blood',1520,539.6)): T(st,n,x,860,100,t,a,544.2,w=650)
    S_(st,'each tissue has its own stem cells',960,1000,58,t,539.4,544.2,anchor='m',col=GO)
def d2(st,t):
    c=keys(t,[(544.5,-100,20,.98),(550,-60,140,1.25),(554,0,60,1.12),(557.4,0,-60,1.0),(560.5,60,-150,1.45),(566.8,90,-170,1.45)]); st.cam(*c); bgd(st,WARM,light=(.05,-.5,3)); skin(st,t,rate=.5,stem=1+1.5*ss(t,550,551.5)*(1-ss(t,553,554)))
def o2(st,t):
    T(st,'Epidermis',150,190,160,t,548.4,556.7,anchor='l',w=660) if t<557.6 else None
    label(st,'Stem cell layer',-200,235,330,150,t,550.8,554.4,size=60,acc='#ffc79a',sub='make more of themselves',plate=.66) ; label(st,'Keratinocytes',200,40,190,-190,t,554.8,557.0,size=60,sub='the main skin cell',plate=.66)
    if t>559: scrim(st,0,0,.45*ss(t,561.5,562.5),x0=1100,x1=100); T(st,'The top layer',130,260,130,t,560.6,566.0,anchor='l',w=650); T(st,'is dead',130,400,160,t,563.0,566.0,anchor='l',w=660,col='#ffd9b8'); S_(st,'and it is shed all the time',135,490,54,t,564.6,566.0,w=500)
GB=dict(c0='#02050c',c1='#0a2a3a',c2='#4a2a3a'); g01=lambda t,a,b:ss(t,a,b)
def d3(st,t):
    c=keys(t,[(566.3,262,-480,.62),(569,262,-460,.66),(573.2,262,200,1.9),(585.2,262,205,2.05),(588.5,262,60,1.55),(592.5,262,-330,.95),(596.4,262,-560,.80),(599.2,262,215,2.0),(602.4,262,215,2.0)]); st.cam(*c); bgd(st,GB)
    hs=ss(t,580.4,581.4)*(1-ss(t,584,585)); pr=ss(t,587,588)*(1-ss(t,597,598)); pa=(ss(t,576.6,577.4)*(1-ss(t,579.4,580.2)))+ss(t,598.3,599.2)
    def mf(v,sg,f,m,h):
        if f<.082: return None
        if hs and f<.145: return m,h+.5*hs*(.6+.4*math.sin(t*4))
        if pr: 
            k=.55*pr*(1-ss(f,.36,.42)); return m,(h if f>=.145 else h*.6)+k*(.45+.35*math.sin(t*4-f*40))
        if pa: return m,h*(1-.8*pa)
    vs=range(math.floor((c[0]-960/c[2]-300)/524),math.ceil((c[0]+960/c[2]+300)/524)+1); gut(st,t,1.0,vs=vs,matf=mf if hs or pr or pa else None)
    if pa: ring(st,262,318,118,'#dcc4ff',op=pa*(.7+.3*math.sin(t*4)),w=4)
def o3(st,t):
    T(st,'Crypts',960,190,150,t,573.2,575.4,w=660)
    label(st,'Paneth cells',345,318,130,40,t,577.2,584.6,size=60,acc='#dcc4ff',sub='support',plate=.66); label(st,'4–6 stem cells',330,215,180,-130,t,580.9,584.6,size=60,acc='#ffc79a',sub='about 1 division per day',plate=.66)
    if 586<t<598.6:
        z=st.z; label(st,'Proliferative region',330,20,130,40,t,587.8,591.6,size=56,acc='#ffc79a',sub='precursors keep dividing',plate=.66); label(st,'Villus',412-14,-520,150,-60,t,592.6,597.2,size=60,sub='absorbs nutrients',plate=.66) ; label(st,'Differentiated region',398,-330,180,60,t,594.4,597.2,size=56,acc='#ffd0c0',sub='no more divisions',plate=.66)
    if t>597.5: scrim(st,0,0,.8*ss(t,598,599),x0=1000,x1=120)
    tagline(st,t,'warn',['Paneth cells are','not stem cells'],598.4,601.7,x=130,y=330,size=104,anchor='l')
# pulso y seguimiento
def lab_c(c,w=.075): return lambda v,sg,f,i:math.exp(-((f-c)/w)**2)*(1. if h1(i,17)>.28 else 0)
def d4(st,t):
    c=keys(t,[(602,262,60,1.2),(607,262,170,1.75),(615.4,262,170,1.8),(620,262,40,1.35),(626.4,262,-60,1.15)]); st.cam(*c); bgd(st,GB); q=ss(t,611.2,613.6); w=ss(t,616.8,619.4)
    gut(st,t if t<610 else 610+(t-610)*.5,.6,vs=(0,1),labf=(lambda v,sg,f,i:q*math.exp(-((f-.20)/.085)**2)*(1. if h1(i,17)>.28 else 0)) if q>0 else None)
    p=ss(t,608.4,609.2)
    if p>0:
        A=[]
        for i in range(90):
            hot=i%1==0; u=((t-608.4)*.30+h1(i,2))%1; x=262+(h1(i,3)-.5)*170+12*math.sin(t+i); y=lerp(-330,250,u); wash=eio(t,616.6+h1(i,5)*.8,618.2+h1(i,5)*.8,2); y-=wash*900; col=(1.5,2.0,.25) if (t<618.6) else (.55,.6,.75); A.append((x,y,5.2,.5,*col,p*math.sin(u*math.pi)**.5*(1-wash if t<618.4 else 1),1))
        if t>618.8: A=[(262+(h1(i,3)-.5)*170+12*math.sin(t+i),lerp(-330,250,((t-618.8)*.25+h1(i,2))%1),5.2,.5,.5,.55,.7,ss(t,618.8,619.8)*.8,1) for i in range(60)]
        st.dots(A)
def o4(st,t):
    T(st,'How long is the trip?',960,180,120,t,602.4,605.4,w=650); T(st,'Pulse–chase',960,180,130,t,605.7,608.2,w=660)
    if t>608: scrim(st,0,0,.82*ss(t,608,609),x0=880,x1=120)
    T(st,'Pulse',110,300,170,t,608.4,615.0,anchor='l',w=660,col='#eaff7a'); S_(st,'radioactive thymidine',116,385,52,t,609.2,615.0,w=500); S_(st,'enters the new DNA',116,455,52,t,611.4,615.0,w=500); S_(st,'of dividing cells',116,525,52,t,612.0,615.0,w=500)
    T(st,'Chase',110,300,170,t,616.0,622.8,anchor='l',w=660,col='#bfd4ff'); S_(st,'the label is washed away',116,385,52,t,617.2,622.8,w=500); S_(st,'we follow one generation',116,455,52,t,620.4,622.8,w=500); T(st,'3 days later,',110,330,130,t,623.6,626.2,anchor='l',w=650); T(st,'where is it?',110,480,130,t,624.8,626.2,anchor='l',w=650,col='#eaff7a')
CC=[.20,.40,.62,.93]; CT=[626.4,630.5,632.5,634.9]
def d5(st,t):
    st.cam(-262,-300,.64); bgd(st,GB)
    def lf(v,sg,f,i):
        k=v+2
        if not 0<=k<4 or t<CT[k]-.3: return 0
        c=CC[k] if k==0 else lerp(CC[k-1],CC[k],eio(t,CT[k],CT[k]+1.3,2)); return ss(t,CT[k]-.3,CT[k]+.2)*math.exp(-((f-c)/(.075+.012*k))**2)*(1. if h1(i,17)>.2 else .15)
    gut(st,626+(t-626)*.25,.3,vs=(-2,-1,0,1),labf=lf,hvar=.25,sway=.5); st.S[:,int(st.W*.0):]*=1
    for k in range(1,4): st.line([(-262+(k-2)*524,-1100+j*80,2.6,1) for j in range(20)],'#ffffff',inten=.16,halo=.02,halor=8)
def o5(st,t):
    scrim(st,840,1010,.88)
    for k,n in enumerate(('40 min','1 day','2 days','3 days')): T(st,n,960+(k-1.5)*524*.64,1010,100,t,CT[k]+.1,638.4,w=650,col='#eaff7a' if k==3 else HI)
def d6(st,t):
    c=keys(t,[(638.7,0,-440,.70),(651.8,30,-470,.76)]); st.cam(*c); bgd(st,GB); u=((t-640.4)/5.2)%1; gut(st,t,.7,vs=(-2,-1,0,1,2),blur=0,labf=lambda v,sg,f,i:math.exp(-((f-lerp(.08,1.03,u))/.06)**2)); scrim(st,560,1060,.86)
def o6(st,t): tagline(st,t,'key',['From birth to loss: 2–3 days'],639.3,651.0,y=1000,size=116,at=[641.0]); 
def d7(st,t):
    c=keys(t,[(651.4,0,0,1.),(656.6,0,0,1.05),(661,0,0,1.75),(663.2,0,0,1.85)]); st.cam(*c); bgd(st,TEAL); 
    for i in range(6):
        a=TAU*i/6+.3; g=ramp(t,653.6+i*.1,655)*(1-ramp(t,656.4,657.4)); x,y=430*math.cos(a),330*math.sin(a); arrow(st,(0,0),(x,y),g,'#ffa3d8',w=5,ra=215,rb=55); diamond(st,x*1.06,y*1.06,42*max(.01,g),t,op=g)
    coat(st,0,0,190,t,2); cell(st,0,0,190,t,STEM,seed=2)
    for i in range(7): o=ss(t,658.9+i*.12,659.6+i*.12); a=TAU*i/7+t*.12; r=128+10*math.sin(t+i); catenin(st,r*math.cos(a),r*math.sin(a),20,t,op=o,seed=i,ang=a+1.57)
def o7(st,t): T(st,'What stops them from running out?',960,1000,100,t,652.2,657.8,w=650) ; T(st,'Beta-catenin',960,1000,150,t,661.0,662.5,w=660,col=GO)
CADH=M(deep='#0c3a4a',base='#4fd0e8',rim='#d8fbff',ac=.95,ae=1,rimk=.8,sss=.5,spec=.6,tex=.15,gran=0,halo=.02,halor=12)
def d8(st,t):
    st.cam(0,0,1); bgd(st,TEAL); st.line([(0,-480+j*48,2.4,math.sin(j/20*math.pi)) for j in range(21)],'#ffd9c0',inten=.4,halo=.1,halor=22); L=lambda x:[(x,-520+j*52) for j in range(21)]
    a=ss(t,664.8,665.8); st.alpha=a; x0=-480
    for sg in (-1,1): st.body([('b',0,0,0,0,300 if sg<0 else 190,700,0,8)],STEM if sg<0 else REST,at=(x0+(-365 if sg<0 else 255),0),op=.40,scl=400,ac=.5,rimk=.1,spec=0,halo=0); bilayer(st,L(x0+sg*66),t,op=a)
    for k,y in enumerate((-230,-40,150)):
        e=eio(t,665.8+k*.15,666.8+k*.15)
        for sg in (-1,1):
            st.body([('e',0,5,x0+sg*(8+i*19)*1.0,y+4*math.sin(t+i),12,10,0) for i in range(3)]+[('c',0,3,x0+sg*50,y,7,x0+sg*112,y,7)],CADH,at=(0,0),op=a*e,scl=60,T=10)
            c=eio(t,667.0+k*.12,668.0+k*.12); 
            if c>0: actin(st,(x0+sg*178,y+8),(x0+sg*(470 if sg<0 else 425),y+34*(k-1)),t,op=a*c,g=c)
            catenin(st,x0+sg*lerp(230,140,e),y,34,t,op=a*e,seed=k+sg,ang=.2)
    b=ss(t,669.0,670.0); st.alpha=b; x1=480; bilayer(st,[(30+j*46,-270+10*math.sin(j*.3)) for j in range(21)],t,op=b,gap=None)
    lg=eio(t,670.8,671.8); mol(st,lerp(780,x1,lg),lerp(-470,-352,lg),40,'#ff7ab8',t,seed=2); st.body([('b',0,4,x1+(i-3)*17,-268,8,46,0,8) for i in range(7)]+[('e',0,16,x1,-322,58,22,0)],CADH,at=(0,0),scl=140,T=12)
    nucleus(st,x1,330,190,t,3,shade=.9); on=ss(t,671.6,672.4)
    for i in range(6): u=eio(t,671.6+i*.12,673.0+i*.12,2); X=x1+(i-2.5)*92; Y=lerp(-60+20*math.sin(t+i),290+24*math.sin(i*2),u); catenin(st,lerp(X,x1+(i-2.5)*46,u),Y,32,t,op=1 if i<2 else on,seed=i,on=on)
    if on>0: arrow(st,(x1-300,-170),(x1-300,200),on,'#ffe07a',w=7,head=26)
    st.alpha=1
def o8(st,t):
    T(st,'Holds cells together',480,1030,84,t,666.0,673.2,w=650); T(st,'Carries the Wnt signal',1440,1030,84,t,670.8,673.2,w=650); label(st,'Actin',-790,-25,-10,-300,t,668.4,673.2,size=46,acc='#ff9d92') if 0 else None; S_(st,'actin',170,90,48,t,668.3,673.2,anchor='m',col='#ff9d92'); S_(st,'Wnt',1590,130,48,t,671.4,673.2,col='#ffa3d8'); S_(st,'nucleus',1440,900,44,t,671.9,673.2,anchor='m',col='#c9d6ff') if 0 else None
# interruptor piel / pelo
HAIR=M(deep='#1a0c06',base='#7a4a2a',rim='#ffc890',ac=1,ae=1,rimk=.8,sss=.4,spec=.8,tex=.2,gran=0,halo=0,stripe=.25,stripef=30)
def follicle(st,x,y,s,t,g,ang=.18,op=1.):
    """folículo: vaina, bulbo y tallo que crece con g"""
    if g<=.01: return
    d=330*s*eo(g,0,.6); ux,uy=math.sin(ang),-math.cos(ang); B=(x-ux*d,y-uy*d); m=dict(EPI); st.body([('c',0,20*s,x,y+16*s,30*s,B[0],B[1],34*s),('e',0,26*s,B[0]-ux*10*s,B[1]-uy*10*s,58*s,56*s,0)],STEM,at=(0,0),op=op*.95,scl=140*s,T=30*s,seed=3,emis=.10,halo=0)
    st.body([('e',0,0,0,0,24*s,26*s,0)],DER,at=(B[0]-ux*26*s,B[1]-uy*26*s),op=op,T=14*s,scl=50*s,shade=1.6)
    n=14; h=lerp(-250*s,430*s,ss(g,.35,1)); P=[]
    for i in range(n+1): u=i/n; q=lerp(-d*.86,h,u); bend=max(0,q)**2/(1500*s)*1.; P.append((x+ux*q+bend+max(0,q)*.05*math.sin(t*.9+x),y+uy*q+bend*.4,13*s*(1-.45*u)))
    st.body([('c',0,1,*a,*b) for a,b in zip(P,P[1:])],HAIR,at=(0,0),op=op*ss(g,.3,.45),scl=80*s,T=11*s)
def d9(st,t):
    st.cam(0,40,.84); bgd(st,WARM,light=(.05,-.5,3)); on=1-eio(t,678.2,678.8)+eio(t,691.4,692.0) if t>678 else 1.
    g=(1-eio(t,680.6,684.6,2))+eio(t,692.4,696.4,2) if t>680 else 1.; skin(st,t,rate=.35)
    base=lambda x:250+46*math.sin(x*.0062+.4)+16*math.sin(x*.017+1.7)
    for i,x in enumerate((-820,-430,-40,350,740)): follicle(st,x,base(x)-150,.92,t,clamp(g*1.25-.06*i),op=1)
    scrim(st,520,60,.70); switch(st,700,-425,1.02,t,on)
def o9(st,t):
    S_(st,'Beta-catenin',1548,250 if 0 else 60,50,t,674.4,700.0,anchor='m',col=GO); T(st,'Remove it from the skin…',90,180,104,t,676.7,681.6,anchor='l',w=650); T(st,'No hair',90,200,170,t,682.6,689.2,anchor='l',w=660,col='#ff9d92'); S_(st,'skin stem cells form only epidermis',96,285,52,t,685.4,689.2,w=500)
    T(st,'Hair again',90,200,170,t,693.0,695.9,anchor='l',w=660,col=GR); T(st,'A switch between fates',90,190,112,t,696.6,699.9,anchor='l',w=650)
def d10(st,t):
    c=keys(t,[(700.2,262,-60,1.15),(713.6,262,-150,.86)]); st.cam(*c); bgd(st,dict(c0='#0a0306',c1='#34101c',c2='#5a2020')); k=ss(t,703.6,706.0); gut(st,t,1.4,vs=(-1,0,1,2),matf=lambda v,sg,f,m,h:(({**ENT,**{c:cmix(m[c],STEM[c],k*(1-ss(f,.55,.75))) for c in ('deep','base','rim')}},h+.25*k*(1-ss(f,.5,.7))) if f>=.145 and m is not GOB else (m,h)))
    N=int(lerp(0,120,ramp(t,704.4,712.6)**1.4))
    for v in (0,1,-1):
        X=262+v*524; L_=[]
        for i in range(N if v==0 else int(N*.6)): r=26*math.sqrt(i); a=i*2.4+v; Yq=(-40 if v==0 else 60)+r*.95*math.sin(a)-i*1.1; L_.append((h1(i,v+3),X+r*.72*math.cos(a)*(1+.0*i),Yq,i))
        for _,x,y,i in sorted(L_): cell(st,x+4*wob(t,i),y+4*wob(t,i+9),30*back(t,704.4+8.2*((i+1)/(120 if v==0 else 72))**.714-.0,705.0+8.2*((i+1)/(120 if v==0 else 72))**.714),t,STEM,seed=i,organ=False,shadow=i%3==0)
def o10(st,t):
    scrim(st,640,900,.86*ss(t,701,702)); scrim(st,330,60,.6*ss(t,703,704)*(1-ss(t,707,708))); T(st,'Too much beta-catenin',960,190,120,t,703.6,707.0,w=650,col=GO); tagline(st,t,'warn',['Excess proliferation'],701.0,713.0,y=1010,size=136,at=[707.3])
def d11(st,t):
    st.cam(0,0,1); bgd(st,DARK); q=lambda a:(max(.01,back(t,a,a+.7)),ss(t,a,a+.3)); g,o=q(714.4); epith(st,-600,-60,1.75*g,t,1,op=o); g,o=q(715.0); minivillus(st,0,-40,1.9*g,t,op=o); g,o=q(721.2); switch(st,600,-60,1.1*g,t,.5+.5*math.sin(t*1.7)*1.0 if 0 else (1 if (t%3.2)<1.6 else 0)*1.0 if 0 else ss(math.sin(t*2),-.35,.35),op=o)
def o11(st,t):
    for x,n,s_,a in ((360,'Skin','renewed by stem cells',714.7),(960,'Gut','in 2–3 days',715.6),(1560,'Beta-catenin','divide or differentiate',721.5)): T(st,n,x,850,96,t,a,726.6,w=650); S_(st,s_,x,930,48,t,a+.8 if n!='Gut' else 719.9,726.6,anchor='m',w=500,col=GO)
SC=[(519.7,c16_3.c7,c16_3.o_7),(533.0,d1,o1),(544.7,d2,o2),(566.5,d3,o3),(602.1,d4,o4),(626.3,d5,o5),(639.0,d6,o6),(651.6,d7,o7),(662.9,d8,o8),(673.8,d9,o9),(700.4,d10,o10),(713.4,d11,o11)]
render=play(SC)
