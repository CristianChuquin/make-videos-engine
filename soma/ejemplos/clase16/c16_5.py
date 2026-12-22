from kit import *
from soma import _c
import c16_4
MYL=M(deep='#0a3a22',base='#8fe08a',rim='#dcffd0',ac=.52,ae=.93,rimk=1,sss=.6,spec=.7,tex=.4,gran=.3,granf=1.1,bump=.09,halo=.02)
LYM=M(deep='#10305a',base='#7ab8ff',rim='#d8ecff',ac=.52,ae=.93,rimk=1,sss=.6,spec=.7,tex=.4,gran=.3,granf=1.1,bump=.09,halo=.02)
def dots_in(st,x,y,r,t,n,col,s,op,seed): st.dots([(x+r*.80*math.sqrt(h1(i,seed))*math.cos(i*2.4+t*.1),y+r*.80*math.sqrt(h1(i,seed))*math.sin(i*2.4+t*.1),r*s,.4,*_c(col),op,1) for i in range(n)])
def blood(st,k,x,y,r,t,op=1.):
    if op<=0 or r<1: return
    if k=='gran': wbc(st,x,y,r,t,2,op,lobes=3); dots_in(st,x,y,r,t,24,'#ffb0c8',.05,op,3)
    elif k=='mono':
        sh=[('e',0,0,0,0,r,r*.96,0)]; st.body(sh,WBCM,at=(x,y),op=op,seed=5,wob=r*.08); st.body([('e',0,0,0,0,r*.60,r*.52,0),('e',1,r*.15,r*.34,-r*.30,r*.34,r*.30,0)],NUC,at=(x-r*.05,y),ang=.3+.1*math.sin(t),op=op,scl=r); st.body(sh,WBCM,at=(x,y),op=op,seed=5,wob=r*.08,ac=.04,ae=.25,halo=0)
    elif k=='eos': wbc(st,x,y,r,t,7,op,lobes=2); dots_in(st,x,y,r,t,40,'#ff5a3a',.075,op,9)
    elif k=='ery': rbc(st,x-r*.45,y-r*.1,r*.80,.30,.2,t,op); rbc(st,x+r*.65,y+r*.2,r*.80,.72,-.4,t,op,seed=2)
    elif k=='mega':
        sh=[('e',0,0,0,0,r*1.15,r*1.05,0)]; st.body(sh,PLT,at=(x,y),op=op,seed=5,wob=r*.12,ac=.6); st.body([('e',0,r*.2,r*.32*math.cos(i*1.26),r*.26*math.sin(i*1.26),r*.27,r*.24,0) for i in range(5)],NUC,at=(x,y),op=op,scl=r); [platelet(st,x+r*(1.7+.55*(i%2)),y+r*(-.6+.45*i),r*.24,t,i,op) for i in range(4)]
    elif k in 'TB':
        m=dict(WBCM); c=('#b9a6ff','#7a86e8')[k=='B']; m['base']=_c(c); m['deep']=_c(c)*.15; cell(st,x,y,r*.86,t,m,seed=ord(k),op=op,nuc=.70,organ=False)
TR={'HSC':(-760,0,96),'MY':(-420,-150,74),'LY':(-420,300,74),'P1':(-90,-360,56),'P2':(-90,-150,56),'P3':(-90,-10,56),'P4':(-90,130,56),'P5':(-90,360,56)}
FN=[('gran',-430,'Granulocytes','P1','G-CSF',761.0),('mono',-290,'Monocytes','P1','M-CSF',762.0),('eos',-150,'Eosinophils','P2','IL-3 · GM-CSF',762.8),('ery',-10,'Erythrocytes','P3','Epo · SCF',763.9),('mega',130,'Megakaryocytes','P4','Tpo · IL-3',765.0),('T',290,'T lymphocytes','P5','IL-2 · IL-7',770.0),('B',430,'B lymphocytes','P5','',770.7)]
PT={'P1':760.0,'P2':760.6,'P3':761.2,'P4':761.8,'P5':768.8}
def htree(st,t,full=False,op=1.,cyt=0.,X=0,Y=0,s=1.,hl=None):
    T0=lambda a:-99 if full else a; P=lambda n:(X+TR[n][0]*s,Y+TR[n][1]*s); g=lambda a:eio(t,T0(a),T0(a)+.9,2)
    def child(par,n,a,mat,seed):
        e=g(a); 
        if e<=0: return
        p,q=P(par),P(n); x,y=lerp(p[0],q[0],e),lerp(p[1],q[1],e); arrow(st,p,q,1,'#bfb0d4',w=4.5*s,ra=TR[par][2]*s*1.15,rb=TR[n][2]*s*1.2,inten=.55,head=15*s,op=ss(e,.6,1)*op); cell(st,x,y,TR[n][2]*s*lerp(.7,1,e),t,mat,seed=seed,op=op*ss(e,0,.15),organ=False)
    for k,y,nm,par,cy,a in FN:
        e=g(a-.5); p=P(par); q=(X+390*s,Y+y*s)
        if e>0: arrow(st,p,q,e,PK if cyt else '#bfb0d4',w=lerp(4.5,7,cyt)*s,ra=TR[par][2]*s*1.2,rb=78*s,inten=lerp(.55,.8,cyt),head=15*s,op=op); b=max(.01,back(t,T0(a),T0(a)+.6)); blood(st,k,q[0]+8*s,q[1],58*s*b,t,op*ss(t,T0(a),T0(a)+.3))
    child('LY','P5',PT['P5'],PROG,9); [child('MY',n,PT[n],PROG,i+4) for i,n in enumerate(('P1','P2','P3','P4'))]; child('HSC','LY',756.0,LYM,3); child('HSC','MY',754.6,MYL,2)
    x,y=P('HSC'); cell(st,x,y,TR['HSC'][2]*s,t,STEM,seed=2,op=op); curl(st,x,y,TR['HSC'][2]*s,1 if full else eio(t,750.6,752),side=1,op=op); 
    for n,a in (('MY',755.6),('LY',756.8)): x,y=P(n); curl(st,x,y,TR[n][2]*s,g(a),side=1 if n=='LY' else -1,op=op,w=4.5*s,a0=.6 if n=='LY' else -2.5,sp=2.6)
def e1(st,t):
    c=keys(t,[(727,-330,0,.95),(732.6,-330,0,.95),(736.4,-150,0,1.0),(740.5,60,40,2.7),(744.9,60,40,2.9)]); st.cam(*c); bgd(st,dict(c0='#04050d',c1='#1c1230',c2='#5a2418')); f=ss(t,738.6,740.4)
    bone(st,60,0,1.12,t,ang=.20,op=1); 
    if f>0: st.body([('e',0,0,0,0,900,900,0)],STEM,at=(60,40),op=f*.72,mode=1,ac=.9,blur=200); coat(st,60,40,92,t,2,op=f,n=40); cell(st,60,40,92*back(t,739.2,740.4),t,STEM,seed=2,op=f)
    if t<739.5:
        for i in range(22):
            a=((t-731)*.22+h1(i,2))%1
            if t<732.4+h1(i,2): continue
            y0=lerp(-230,240,h1(i,4))*1.1; x0=60-y0*.2; x=lerp(x0,900+300*h1(i,5),a**.9); y=lerp(y0,(h1(i,6)-.5)*1100,a); o=ss(a,0,.1)*(1-ss(a,.85,1))*(1-ss(t,738.4,739.4)); r=lerp(14,48,a); rbc(st,x,y,r,.5+.5*math.sin(t+i),t*.4+i,t,o,seed=i) if h1(i,8)<.7 else wbc(st,x,y,r*1.1,t,i,o)
def o1(st,t): card(st,t,5,['Blood and','meristems'],727.6,732.0); T(st,'One single cell type',960,190,120,t,739.7,744.2,w=650); T(st,'Hematopoietic stem cell',960,1000,120,t,741.5,744.2,w=660,col='#ffc79a')
def e2(st,t):
    hx,hy=TR['HSC'][:2]; st.cam(*keys(t,[(744.2,hx+190,hy,2.3),(753.4,hx+200,hy,2.45),(755.4,20,0,.96),(772.6,20,0,.96)])); bgd(st,PLUM); 
    htree(st,t if t<773 else 780,op=1)
def tlab(st,t,b,full=False):
    A=lambda a:-99 if full else a
    pt=lambda x,y:((x-20)*.96+960,y*.96+540)
    for n,x,y,a in (('HSC',-760,192,755.2),('Myeloid',-420,-275,755.2),('Lymphoid',-420,446,756.5)): p=pt(x,y); S_(st,n,p[0],p[1],46,t,A(a),b,anchor='m')
    for k,y,nm,par,cy,a in FN: p=pt(490 if k!='mega' else 560,y); S_(st,nm,p[0]+10,p[1]+15,44,t,A(a+.3),b)
def o2(st,t):
    st.cam(20,0,.96); tlab(st,t,771.8); T(st,'Symmetric',1010,440,120,t,750.9,753.5,anchor='l',w=660,col='#bfe6ff'); S_(st,'it renews itself',1018,520,56,t,751.8,753.5,w=500); T(st,'Asymmetric',1010,520,120,t,754.6,758.4,anchor='l',w=660,col=GO); S_(st,'it makes a restricted cell',1018,600,56,t,755.6,758.4,w=500); T(st,'A tree of blood',1010,560,120,t,745.6,750.4,anchor='l',w=660); S_(st,'platelets',1560,744,38,t,766.4,771.8,col=GO,w=500) if 0 else None
def e3(st,t):
    st.cam(0,0,1); bgd(st,DARK); cell(st,0,-120,170,t,STEM,seed=2); coat(st,0,-120,170,t,2) if 0 else None
    a=eio(t,775.8,776.8); arrow(st,(0,-120),(-330,-120),a,'#ffc79a',w=7,ra=205,rb=0,head=26); b=eio(t,785.4,786.4); arrow(st,(0,-120),(330,-120),b,GO,w=7,ra=205,rb=0,head=26)
    for i,(m,n) in enumerate(((LYM,'e'),(TERM,'m'),(PLT,'n'))): g=back(t,783.6+i*.4,784.2+i*.4); [st.body([('b',0,0,0,0,30*max(g,.01),26*max(g,.01),0,14)],m,at=(620-3.5*64+j*64,170+i*62),op=ss(t,783.6+i*.4,783.9+i*.4),scl=50,seed=j+i) for j in range(8)] if g>.02 else None
def o3(st,t):
    b=787.6; tagline(st,t,'warn',['One cell, two names'],772.6,b,x=960,y=1010,size=110,at=[773.6]); S_(st,'Your book',300,330,50,t,774.6,b,anchor='m',col='#e6dcf2'); T(st,'Pluripotent',300,450,104,t,775.6,b,w=650); S_(st,'The paper',1620,330,50,t,778.8,b,anchor='m',col='#e6dcf2'); T(st,'Multipotent',1610,450,104,t,786.3,b,w=660,col=GO); S_(st,'pluripotent: any cell',1610,610,44,t,781.2,b,anchor='m',w=500); S_(st,'of the 3 germ layers',1610,664,44,t,781.6,b,anchor='m',w=500)
def e4(st,t): st.cam(20,0,.96); bgd(st,PLUM); htree(st,t,full=True,cyt=ss(t,792.0,793)); 
def o4(st,t):
    b=797.5; tlab(st,t,b,True)
    for i,(k,y,nm,par,cy,a) in enumerate(FN):
        if not cy: continue
        py=TR[par][1]; X=(150-20)*.96+960; Y=(lerp(py,y,.5))*.96+540-(22 if k not in('mono',) else -52); S_(st,cy,X,Y,38,t,792.6+i*.22,b,anchor='m',col='#ff9ccb',w=650)
    T(st,'Cytokines',330,150,130,t,791.9,b,w=660,col='#ff9ccb') ; S_(st,'extracellular growth factors',330,212,42,t,792.6,b,anchor='m',w=500)
def e5(st,t):
    if t<806.0:
        c=keys(t,[(797.6,0,0,1.0),(801,0,0,1.),(806.3,0,40,1.08)]); st.cam(*c); bgd(st,GREEN); st.body([('b',0,0,0,0,1300,520,0,10)],PROG,at=(0,390),op=.30,scl=700,spec=0,rimk=0,halo=0,ac=.5); bilayer(st,[(-1150+j*50,-140+16*math.sin(j*.35)) for j in range(47)],t); X=-300
        lg=eio(t,799.4,800.6); cl=lerp(70,34,ss(t,800.4,801))
        for sg in (-1,1): st.body([('c',0,8,X+sg*cl*1.35,-262,19,X+sg*cl,-190,17),('c',0,6,X+sg*cl,-190,14,X+sg*cl,-90,14),('c',0,8,X+sg*cl,-90,18,X+sg*cl*1.3,10,22)],c16_4.CADH,at=(0,0),scl=150,T=16); mol(st,X+sg*cl*1.9,20,34,'#ffb52a',t,seed=sg+3); 
        mol(st,X+(1-lg)*160,lerp(-560,-292,lg),44,'#ff5aa8',t,seed=5,n=6)
        on=ss(t,800.8,801.4); ring(st,X,20,130+8*math.sin(t*6),GO,op=on,w=4); nucleus(st,420,330,250,t,3,shade=.95)
        for k,ph in enumerate((0,.33,.66)):
            for i in range(7): u=((t-801)*.5+i/7+ph)%1; p=fly((X+60,60+k*20),(330,250+k*70),u,(-.22,0,.22)[k]); st.body([('e',0,0,0,0,11,11,0)],(PLT,REGM,TERM)[k],at=p,op=on*math.sin(u*math.pi)**.5,emis=.4,scl=22)
        q=ss(t,804.2,805.2)
        if q>0:
            H=[(250+i*15,330+38*math.sin(i*.55+t)) for i in range(24)]; H2=[(250+i*15,330-38*math.sin(i*.55+t)) for i in range(24)]; [st.line([a,b_],'#ffe07a',w=4,inten=.7*q,halo=.05,halor=8) for a,b_ in zip(H[::2],H2[::2])]; st.line(H,'#fff0c0',w=9,inten=1.*q,halo=.15,halor=12,alpha=.6); st.line(H2,'#ffd27d',w=9,inten=1.*q,halo=.15,halor=12,alpha=.6)
    else:
        st.cam(0,0,1); bgd(st,GREEN); k=ss(t,805.6,807.2); 
        for i,(x,y,r,a0) in enumerate([(0,-60,150,0),(-520,60,105,.35),(520,40,105,.5),(-300,-300,80,.7),(330,-290,80,.9)]):
            k=ss(t,805.9+a0,807.0+a0); 
            if k<1: m={**PROG,**{c:cmix(PROG[c],RBC[c],ss(k,0,.7)) for c in ('deep','base','rim')}}; cell(st,x,y,r,t,m,seed=i,op=1-ss(k,.8,1),nuc=0,organ=False); nucleus(st,x+r*1.5*ss(k,.3,1),y-r*.4*k,r*.40*(1-.4*k),t,i,op=1-ss(k,.75,1))
            if k>.6: rbc(st,x,y,r*.95,.25+.15*math.sin(t+i),.2*i+t*.15,t,ss(k,.6,.95),seed=i)
def o5(st,t):
    T(st,'Erythropoietin',800,170,130,t,799.2,805.6,w=660,col='#ff9ccb',anchor='l') if t<806.4 else None; label(st,'Receptor',-250,-60,-0-0+130,-0+90,t,800.6,805.4,size=50) if 0 else None
    S_(st,'signal pathways switch on',1380,250,50,t,801.2,805.6,anchor='m',w=500); S_(st,'gene expression changes',1380,1010,54,t,804.8,805.6,anchor='m',col=GO); T(st,'More erythrocytes',960,1000,140,t,806.3,807.9,w=660,col='#ffb0a8')
# ---------- plantas
LEAF=M(deep='#0a2a10',base='#56c24a',rim='#d8ff9a',ac=.95,ae=1,rimk=.7,sss=.8,spec=.5,tex=.25,gran=0,halo=.01,stripe=.22,stripef=44,stripea=1.0)
STM=M(deep='#0c3012',base='#7ad05a',rim='#e4ffb0',ac=1,ae=1,rimk=.6,sss=.6,spec=.35,tex=.2,gran=0,halo=0)
def leaf(st,x,y,l,ang,t,op=1.,seed=0,mat=LEAF,shade=1.):
    a=ang+.05*math.sin(t*.9+seed); c,s=math.cos(a),math.sin(a); st.body([('c',0,l*.2,l*.10,0,l*.04,l*.52,0,l*.21),('c',0,l*.2,l*.52,0,l*.21,l,0,l*.015)],mat,at=(x,y),ang=a,op=op,scl=l*.8,T=l*.20,seed=seed,shade=shade); st.line([(x+c*l*.08*0,y),(x+c*l*.92,y+s*l*.92)],'#e4ffb0',w=max(2,l*.018),inten=.35*op*shade,halo=0,alpha=.4*op)
def plant(st,x,y,s,t,g=1.):
    H=720*s*g; P=[(x+18*s*math.sin(i*.5+t*.5)*(i/12),y-H*i/12) for i in range(13)]; st.body([('c',0,2,*a,(26-1.2*i)*s,*b,(25-1.2*i)*s) for i,(a,b) in enumerate(zip(P,P[1:]))],STM,at=(0,0),scl=200*s,T=22*s)
    for i in range(9): p=P[2+i]; sg=1 if i%2 else -1; l=(330-26*i)*s*clamp(g*1.6-i*.07); leaf(st,p[0],p[1],l,(-.55 if sg>0 else math.pi+.55),t,seed=i)
    e=P[-1]; [leaf(st,e[0],e[1],(110-14*abs(k))*s,-math.pi/2+k*.42,t,seed=20+k) for k in (-2,2,-1,1)]
    return e
def _mer():
    C=54; P=[]; j=0
    for r in range(-9,15):
        for c in range(-19,20): P.append((c*C+(r%2)*C/2+18*(h1(c+40,r+20)-.5),r*C*.88+18*(h1(c+80,r+50)-.5)))
    def ins(x,y):
        if (x/335)**2+((y-250)/420)**2<1 and y<520: return True
        for sg in (-1,1):
            dx,dy=x-sg*640,y-190; c,s=math.cos(sg*.32),math.sin(sg*.32); u,v=dx*c+dy*s,-dx*s+dy*c
            if (u/195)**2+(v/330)**2<1: return True
        return y>330+90*math.sin(abs(x)*.0055) and abs(x)<880
    V=voronoi(P,[0]*len(P),gap=5,box=70); return [(q,p) for q,p in zip(V,P) if q and ins(*p)]
_MC=None
def zone(x,y):
    if abs(x)<120 and y<10-abs(x)*.15: return 'CZ'
    if abs(x)<165 and y<230: return 'RZ'
    if abs(x)<340 and y<235: return 'PZ'
    return None
ZM={'CZ':M(deep='#4a0a10',base='#ff5a5a',rim='#ffc8b8',ac=.85,ae=.97,rimk=.7,sss=.5,spec=.2,tex=.35,gran=.3,halo=0),'PZ':M(deep='#0a3a14',base='#58d84a',rim='#d0ffb8',ac=.85,ae=.97,rimk=.7,sss=.5,spec=.2,tex=.35,gran=.3,halo=0),'RZ':M(deep='#0a1c5a',base='#4a8aff',rim='#c0dcff',ac=.85,ae=.97,rimk=.7,sss=.5,spec=.2,tex=.35,gran=.3,halo=0)}
PLC=M(deep='#141c18',base='#6a8a78',rim='#c0d8c8',ac=.85,ae=.97,rimk=.6,sss=.4,spec=.15,tex=.4,gran=.3,halo=0)
NUCP=dict(NUC); NUCP.update(base=_c('#d8e8ff'),deep=_c('#2a3a6a'),rim=_c('#ffffff'))
def meristem(st,t,zt=None,X=0,Y=0,s=1.,op=1.):
    global _MC
    if _MC is None: _MC=_mer()
    for i,(q,p) in enumerate(_MC):
        x,y=p; z=zone(x,y); m=PLC; hot=0; k=1. if zt is None else (ss(t,zt[z],zt[z]+.6) if z else 0)
        if z and k>0:
            m={**ZM[z],**{c:cmix(PLC[c],ZM[z][c],k) for c in ('deep','base','rim')}}; f={'CZ':.25,'PZ':1.1,'RZ':.6}[z]; hot=.55*k*max(0,math.sin(t*f*2+i*2.7))**6
        q2=[(X+a*s,Y+b*s) for a,b in q]; polycell(st,q2,m,t,i,op=op,nuc=.42,rnd=10*s,front=False,hot=hot,shade=1 if z else .72,nmat=NUCP)
def e6(st,t):
    if t<814.6:
        c=keys(t,[(808,0,-80,.80),(811.4,0,-80,.84),(814.9,0,-395,3.2)]); st.cam(*c); st.bg('#030a08','#0c3428','#6a7a3a',light=(.1,-.45,3)); dust(st,t,col='#f4ffb0'); e=plant(st,0,430,1.1,t,eo(t,807.4,809.8)); ring(st,e[0],e[1],44,'#ffd27d',op=ss(t,812.4,813.2)*(1-ss(t,814,814.6)),w=4)
    else:
        c=keys(t,[(814.4,0,120,.86),(819,0,120,.90),(823,0,60,1.12),(833.4,0,70,1.16)]); st.cam(*c); st.bg('#030806','#0a2820','#2c4430',light=(0,-.5,3)); meristem(st,t,{'CZ':823.6,'PZ':827.4,'RZ':830.4})
        g=eio(t,828.6,830.2); [leaf(st,sg*320,60,330*g,(-.75 if sg>0 else math.pi+.75),t,op=ss(g,0,.2)*(1-.0),seed=sg+2) for sg in (-1,1)] if g>0 else None
def o6(st,t):
    if t<814.9: T(st,'Plants have them too',960,1010,130,t,811.0,813.7,w=650)
    else:
        scrim(st,800,1060,.8*(1-ss(t,819,820))) if t<820 else None
        T(st,'Shoot apical meristem',960,1000,120,t,815.0,819.2,w=650); 
        label(st,'Central zone',20,-110,250,-60,t,823.8,832.8,size=60,acc='#ffb8a8',sub='slow · renews the meristem',plate=.5); label(st,'Peripheral zone',-270,60,-110,-250,t,827.6,832.8,size=60,acc='#c8ffb0',sub='fast · makes leaves',plate=.5); label(st,'Rib zone',60,150,360,170,t,830.6,832.8,size=60,acc='#b8d4ff',sub='centre of the stem',plate=.6)
BARK=M(deep='#2a0f08',base='#a8583a',rim='#ffc89a',ac=1,ae=1,rimk=.5,sss=.3,spec=.1,tex=.8,texf=1.3,gran=0,bump=.6,bumpf=1.1,halo=0,stripe=.5,stripef=60)
FOL=M(deep='#04180c',base='#2f8a48',rim='#c0f090',ac=1,ae=1,rimk=.6,sss=.5,spec=.1,tex=.8,texf=1.4,gran=.5,granf=1.2,bump=.6,bumpf=1.6,halo=0)
def sequoia(st,x,y,s,t,g=1.):
    H=1500*s*g; w=95*s*lerp(.25,1,g); st.body([('c',0,40*s,x,y,w*1.25,x,y-H*.16,w*.92),('c',0,30*s,x,y-H*.16,w*.92,x,y-H,w*.16)],BARK,at=(0,0),scl=220*s,T=w*.9)
    L_=[]
    for i in range(150): u=lerp(.34,1.0,h1(i,2)**.8); R=lerp(300,26,((u-.34)/.66)**1.2)*s*lerp(.3,1,g); a=TAU*h1(i,3); L_.append((math.sin(a),x+R*math.cos(a)*lerp(.4,1,h1(i,4)),y-H*u-14*s*math.sin(a),lerp(82,34,(u-.34)/.66)*s*lerp(.35,1,g),i))
    for d,X,Y,r,i in sorted(L_): st.body([('e',0,0,0,0,r*1.25,r*.72,0),('e',0,r*.3,r*.7,r*.15,r*.6,r*.42,0),('e',0,r*.3,-r*.7,r*.2,r*.6,r*.42,0)],FOL,at=(X+3*s*math.sin(t*.8+i),Y),op=1,scl=r*2.6,seed=i%40,T=r*.6,wob=r*.12,wobf=1.6,shade=lerp(.42,1.05,(d+1)/2))
    return x,y-H-24*s
def e7(st,t):
    c=keys(t,[(833,200,260,1.25),(841,0,0,.62),(846.5,0,-20,.64)]); st.cam(*c); d=t*1.5; day=.5+.5*math.sin(d*1.4) if t<841 else lerp(.5+.5*math.sin(841*1.5*1.4),.75,ss(t,841,842)); st.bg(cmix('#02040c','#0a1c2c',day),cmix('#0a1430','#2a5a6a',day),cmix('#1a1c40','#c08a4a',day),light=(.3*math.cos(d*.7) if t<841 else .2,-.35,2.6)); dust(st,t,n=60,col='#fff0c0')
    st.body([('e',0,0,0,0,2600,300,0)],STM,at=(0,860),op=1,shade=.22,T=200,scl=1000,tex=.8); yr=3000*ramp(t,834.6,840.8)**1.6; g=lerp(.10,1,ramp(t,833.6,840.8)**.7); tip=sequoia(st,300,590,.86,t,g); st.dots([(tip[0],tip[1],9/st.z*.7,2,4,3,1.2,1,0)]); ring(st,tip[0],tip[1],30/st.z,'#ffd27d',op=ss(t,841.6,842.6)*(.7+.3*math.sin(t*4)),w=4)
def o7(st,t):
    if t>834.4: y=int(3000*ramp(t,834.6,840.8)**1.6); T(st,f'{y:,}',150,470,230,99 if t<845.3 else t+0,0,845.4 if t>=845.3 else 1e9,anchor='l',w=660,mode='rise',op=ss(t,834.4,834.9)) ; S_(st,'years and still growing' if t>841 else 'years',160,560,60,t,834.8,845.4,col=GO)
    T(st,'Nearly immortal',160,250,96,t,834.6,845.4,anchor='l',w=650); S_(st,'the same meristem, all its life',160,640,50,t,842.6,845.4,w=500)
def e8(st,t):
    st.cam(0,0,1); bgd(st,PLUM); htree(st,t,full=True,X=-440,Y=-60,s=.55,op=ss(t,846.4,847.2)); meristem(st,t,{'CZ':853.8,'PZ':854.2,'RZ':854.6},X=500,Y=-110,s=.48,op=ss(t,853.0,853.8))
def o8(st,t): T(st,'The blood tree',500,960,110,t,848.0,857.3,w=650); T(st,'The meristem',1460,960,110,t,854.2,857.3,w=650); S_(st,'guided by cytokines',500,1030,48,t,851.6,857.3,anchor='m',col='#ff9ccb'); S_(st,'the same role, for centuries',1460,1030,48,t,855.6,857.3,anchor='m',col='#c8ffb0')
SC=[(713.4,c16_4.d11,c16_4.o11),(727.3,e1,o1),(744.6,e2,o2),(772.2,e3,o3),(788.0,e4,o4),(797.9,e5,o5),(808.2,e6,o6),(833.2,e7,o7),(846.2,e8,o8)]
render=play(SC)
