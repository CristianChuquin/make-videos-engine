from kit import *
from soma import _c
import c16_6
from c16_6 import brainS
from c16_5 import leaf
DEAD=TERM
def necro(st,x,y,r,t,p,mat=TERM,seed=0,op=1.,spill=1.):
    """p: 0 normal → .55 hinchada → .6 rotura → 1 contenido derramado"""
    sw=ss(p,0,.55); br=ss(p,.56,.72); R=r*(1+.42*sw); m=dict(mat); 
    for c in ('deep','base','rim'): m[c]=cmix(mat[c],{'deep':'#2a1408','base':'#c87a5a','rim':'#ffd8b0'}[c],.55*sw)
    m['ac']=lerp(mat['ac'],.30,sw)*(1-.4*br); H=[(TAU*i/7+.5*h1(i,seed),lerp(.0,.52,br)*(.6+.7*h1(i,seed+1))) for i in range(7)]
    sh=[('e',0,0,0,0,R,R*.97,0)]+([('e',1,r*.10,R*1.02*math.cos(a),R*1.02*math.sin(a),R*w+1,R*w*.8+1,a) for a,w in H] if br>0 else [])
    if op<=0: return
    out=ss(p,.58,1.)
    if out>0 and spill>0:
        st.body([('e',0,0,0,0,R*1.1,R*1.1,0)],MUS,at=(x,y),op=.10*out*op,blur=r*.9*st.z,mode=2); D=[]
        for i in range(120):
            a=TAU*h1(i,seed+4); d=R*(.3+out*(.5+1.6*h1(i,seed+5))); D.append((x+d*math.cos(a)+6*math.sin(t*1.5+i),y+d*math.sin(a)+6*math.cos(t*1.3+i),r*lerp(.012,.04,h1(i,seed+6)),.4,*_c(('#ffb26b','#ff6f5a','#ffe08a','#b98cff')[i%4]),op*out*(1-.35*h1(i,2)),1))
        st.dots(D)
    st.body(sh,m,at=(x,y),op=op,seed=seed,scl=r*2,wob=r*lerp(.04,.09,sw),spec=0,T=R)
    for i in range(9):
        a=TAU*i/9+.4*h1(i,seed)+t*.03; d=R*lerp(.68,.70+1.0*h1(i,seed+7),out); q=r*lerp(.11,.15,sw); st.body([('e',0,0,0,0,q,q*lerp(.45,.92,sw),0)],MITO,at=(x+d*math.cos(a),y+d*math.sin(a)),ang=a+1.5+out*i,op=op*(1-.3*out),scl=q*2,stripe=.55*(1-.7*sw),seed=i)
    nb=ss(p,.60,.95); nr=r*.46*(1+.18*sw)
    if nb<1: nucleus(st,x,y,nr,t,seed,op=op*(1-nb),chrom=.75*(1-.6*sw))
    if nb>0: [st.body([('e',0,0,0,0,nr*lerp(.18,.34,h1(i,8)),nr*lerp(.14,.28,h1(i,9)),0)],NUC,at=(x+nr*lerp(.35,1.5*(.4+h1(i,3)),nb)*math.cos(i*2.4),y+nr*lerp(.35,1.5*(.4+h1(i,3)),nb)*math.sin(i*2.4)),ang=i,op=op*nb,scl=nr*.5,seed=i) for i in range(9)]
    st.body(sh,m,at=(x,y),op=op*(1-.5*br),seed=seed,scl=r*2,wob=r*lerp(.04,.09,sw),ac=.05,ae=.3,tex=.1,gran=0,halo=0,T=R)
def g1(st,t):
    c=keys(t,[(946,-470,0,1.),(949.8,-470,0,1.),(952,0,0,1.35),(955,0,0,1.4)]); st.cam(*c); bgd(st); sg=ss(t,953.2,954.4); [ring(st,0,0,(200+((t*.9+k/3)%1)*330)*1.,'#b06aff',op=sg*(1-((t*.9+k/3)%1)),w=6,halo=.2) for k in range(3)]; diamond(st,0,0,165,t); 
    if t>951: [st.body([('e',0,0,0,0,9,9,0)],PAN,at=(math.cos(a)*d*1.3,math.sin(a)*d),op=sg*ss(d,120,200),emis=.5,scl=18) for i in range(26) for a in [TAU*h1(i,2)] for d in [lerp(520,130,((t-953)*.5+h1(i,3))%1)]]
def o1(st,t): card(st,t,7,['Programmed','cell death'],946.5,949.7); T(st,'Mission complete?',960,1000,150,t,952.0,954.4,w=650)
FL=M(deep='#5a1c14',base='#ffa98a',rim='#ffe2cc',ac=.98,ae=1,rimk=.7,sss=.8,spec=.35,tex=.2,gran=.15,halo=.01)
def g2(st,t):
    st.cam(0,0,1); bgd(st,PLUM); X=[-705,-235,235,705]; A=[957.8,960.2,961.8,964.6]; Y=-60
    for i in range(4): g=back(t,A[i]-.5,A[i]+.2); ring(st,X[i],Y,205*max(g,.01),'#d9b8ff',op=ss(t,A[i]-.5,A[i]),w=4)
    o=ss(t,957.3,957.8)
    if o>0:
        w=eio(t,958.6,960.6); x=X[0]; dg=[(-.95,95),(-.48,128),(0,140),(.46,130),(1.0,98)]; k=lerp(54,7,w)
        st.body([('e',0,20,0,55,62,58,0)]+[('c',0,k if j else 20,10*(j-2),40,21,l*math.sin(a),50-l*math.cos(a),17) for j,(a,l) in enumerate(dg)]+[('e',0,30,0,-14,96*(1-w)+1,72*(1-w)+1,0)],FL,at=(x,Y+20),op=o,scl=200,T=38)
        st.dots([(x+d*math.sin(a),Y+60-d*math.cos(a)-10*ramp(t,958.6,960.8),5,.6,1.,.35,.6,o*math.sin(clamp(w)*math.pi)*.9,1) for i in range(46) for a in [((i%4)-1.5)*.48+.12*(h1(i,3)-.5)] for d in [70+60*h1(i,4)]])
    o=ss(t,959.7,960.2)
    if o>0:
        w=eio(t,960.6,962.4); x=X[1]; P=[(60*math.cos(a)*lerp(1.2,.95,i/16)-10,72*math.sin(a)*1.05+8) for i in range(17) for a in [-1.7+3.9*i/16]]; n=int(lerp(17,11,w)); st.body([('e',0,24,-52,-86,58,50,-.4)]+[('c',0,12,*a,max(5,44-2.4*i),*b,max(5,44-2.4*(i+1))) for i,(a,b) in enumerate(zip(P[:n],P[1:n]))]+[('e',0,12,30,4,15,10,.5),('e',0,12,6,64,13,9,.7)],FL,at=(x+5,Y+5),op=o,scl=180,T=36); st.dots([(x-78,Y-88,8,.4,.02,.02,.05,o,1)]); e=P[14]; st.dots([(x+5+P[11+i%6][0]+18*(h1(i,2)-.5),Y+5+P[11+i%6][1]+18*(h1(i,3)-.5)-14*w,5,.5,1,.35,.6,o*math.sin(w*math.pi),1) for i in range(28)])
    o=ss(t,961.4,961.9)
    if o>0:
        x=X[2]; c16_6.c16_5.blood(st,'T',x-75,Y+55,62,t,o); c16_6.c16_5.blood(st,'B',x+80,Y+65,58,t,o); mol(st,x+15,Y-125,24,'#7ff0b8',t,o,seed=3); apop(st,x-10,Y-45,58,t,ramp(t,962.6,964.6),MUS,seed=5,op=o*(1-ss(t,964.8,966)),spread=.7)
    o=ss(t,964.1,964.6)
    if o>0:
        x=X[3]; w=eio(t,965.0,966.4); neuron(st,x-95,Y-20,.62,t,1,axon=False,op=o,seed=2); neuron(st,x+95,Y+25,.62,t,1,axon=False,op=o,seed=5)
        for i in range(9): y0=Y-120+i*31; keep=i in (3,5); st.line([(x-70+140*u,y0+20*math.sin(u*3.1+i)*(1 if i%2 else -1)) for u in [j/10 for j in range(11)]],GO if keep else '#ff8fc0',w=6 if keep else 4,inten=(1.1 if keep else .7*(1-w))*o,halo=.12,halor=9,alpha=.6)
def o2(st,t):
    for x,n,a in ((255,'No webbed fingers',958.6),(725,'No tail',960.8),(1195,'No self-attack',962.6),(1665,'No useless wiring',965.2)): 
        w=n.split(' '); m=2 if len(w)>2 else 1; L_=[' '.join(w[:m]),' '.join(w[m:])]; [T(st,l,x,790+j*76,72,t,a+j*.15,966.9,w=650) for j,l in enumerate(L_)]
    T(st,'A strange fate, but essential',960,150,100,t,955.0,966.9,w=650)
AUT=[{**c16_6.c16_5.LEAF,'deep':_c(d),'base':_c(b),'rim':_c(r)} for d,b,r in (('#4a1404','#ff7a2a','#ffd08a'),('#4a2a04','#ffb52a','#fff0a0'),('#3a0808','#e0402a','#ffb090'))]
def g3(st,t):
    st.cam(0,0,1); st.bg('#0a0406','#3a1810','#8a4418',light=(.2,-.5,3)); dust(st,t,col='#ffc88a'); W_=c16_6.c16_5.BARK
    st.body([('c',0,20,-1050,-560,46,-420,-430,30),('c',0,16,-420,-430,30,260,-470,18),('c',0,12,260,-470,18,820,-400,8),('c',0,10,-300,-440,17,-60,-330,7),('c',0,10,120,-462,13,420,-330,6),('c',0,10,-640,-470,20,-760,-330,7)],W_,at=(0,0),scl=300,T=28)
    for i in range(34):
        x0=-900+1700*h1(i,2); y0=-455+110*h1(i,3)+60*abs(x0)/1000; t0=968+h1(i,4)*13; q=max(0,t-t0); x=x0+70*math.sin(q*1.5+i)+20*q; y=y0+95*q+10*q*q
        if y<640: leaf(st,x,y,lerp(60,105,h1(i,5)),1.2+h1(i,6)*.8+(1.1*math.sin(q*1.9+i) if q>0 else .1*math.sin(t+i)),t,seed=i,mat=AUT[i%3])
def o3(st,t):
    T(st,'Apoptosis',960,640,300,t,968.8,972.8,w=660,fx='membrane',out='leaf')
    S_(st,'Greek: to fall off, like leaves',960,760,62,t,970.4,972.9,anchor='m',col='#ffe0b0') ; T(st,'A precise sequence',960,600,150,t,976.4,979.0,w=660); S_(st,'of changes in shape',960,700,62,t,977.4,979.0,anchor='m',col='#ffe0b0')
def PP(t): return [(979,0),(983.2,.02),(985.0,.12),(987.8,.27),(989.6,.36),(991.6,.47),(993.4,.58),(995.6,.80),(998.6,1.)]
def pw(t,K):
    if t<=K[0][0]: return K[0][1]
    for a,b in zip(K,K[1:]):
        if t<=b[0]: return lerp(a[1],b[1],(t-a[0])/(b[0]-a[0]))
    return K[-1][1]
def g4(st,t):
    c=keys(t,[(979.3,0,0,1.2),(983,0,-10,1.45),(988,0,-10,1.6),(993,0,0,1.25),(998.8,0,75,1.0)]); st.cam(*c); bgd(st,DARK); apop(st,0,0,215,t,pw(t,PP(t)),TERM,seed=4,spread=.95)
def o4(st,t):
    k=dict(size=62); label(st,'Shrinkage',165,-60,170,-190,t,983.8,987.8,**k); label(st,'Chromatin condenses',-70,-20,-130,-240,t,985.6,987.8,acc='#b8c4ff',sub='at the nuclear edge',size=58); label(st,'Nucleus breaks up',-30,40,-330,250,t,990.2,995,acc='#b8c4ff',**k); label(st,'Blebbing',165,-70,190,-170,t,992.3,994.2,**k); T(st,'Apoptotic bodies',960,1010,150,t,996.0,998.2,w=660,col='#ffc4e2')
PHA=M(deep='#4a2404',base='#ff9026',rim='#ffc878',ac=.50,ae=.93,rimk=1,sss=.65,spec=.7,tex=.45,gran=.6,granf=1.1,bump=.1,halo=.02)
def phago(st,t,x,y,r,C,e,cl,t0,op=1.,BD=None):
    """fagocito que rodea (e) y cierra (cl) sobre el centro C los cuerpos BD=[(dx,dy,r)]"""
    _g=ss(t,t0,t0+3.2); C=(lerp(C[0],x+(C[0]-x)*.42,_g),C[1]); dx,dy=C[0]-x,C[1]-y; L_=math.hypot(dx,dy); ux,uy=dx/L_,dy/L_; Rb=r*.62; sh=[('e',0,0,0,0,r,r*.95,0)]
    if e>0 and cl<1:
        for sg in (-1,1):
            q=[(ux*r*.5-uy*sg*r*.55,uy*r*.5+ux*sg*r*.55)]
            for j in range(1,8): a=math.pi-j/7*math.pi*.98*e; q.append((dx+ux*Rb*math.cos(a)-uy*sg*Rb*math.sin(a),dy+uy*Rb*math.cos(a)+ux*sg*Rb*math.sin(a)))
            sh+=[('c',0,r*.22,*a,r*lerp(.26,.10,i/7),*b,r*lerp(.26,.10,(i+1)/7)) for i,(a,b) in enumerate(zip(q,q[1:]))]
    if cl>0: sh.append(('e',0,r*.4,dx,dy,Rb*1.12*cl*(1-.35*_g),Rb*1.08*cl*(1-.35*_g),0))
    st.body(sh,PHA,at=(x,y),op=op,seed=2,scl=r*2,T=r*.9,wob=r*.05,spec=0); mitos(st,x-ux*r*.2,y,r*.9,t,3,n=7,op=op); nucleus(st,x-ux*r*.45,y-uy*r*.3,r*.36,t,2,op=op,sq=1.15)
    dg=ss(t,t0,t0+3.0)
    for i,(a,b,q) in enumerate(BD or []): k=1-.85*dg; X,Y=lerp(C[0]+a,x+dx*.35+a*.8,ss(dg,0,1)*.6),lerp(C[1]+b,y+b*.8,.3*dg); (st.body([('e',0,0,0,0,q*1.35,q*1.35,0)],PHA,at=(X,Y),op=op*cl*(1-dg),ac=.2,ae=.95,rimk=1.4) if cl>0 else None); st.body([('e',0,0,0,0,q*k,q*k,0)],TERM,at=(X,Y),op=op*(1-ss(dg,.6,1)),seed=i,scl=q*2,wob=q*.04); st.body([('e',0,0,0,0,q*.42*k,q*.42*k,0)],CHROM,at=(X,Y),op=op*(1-ss(dg,.6,1)),base='#6d7cff')
    st.body(sh,PHA,at=(x,y),op=op,seed=2,scl=r*2,T=r*.9,wob=r*.05,ac=.04,ae=.28,tex=.12,gran=0,halo=0)
def g5(st,t):
    c=keys(t,[(998.2,0,0,1.0),(1004,-60,0,1.12),(1009.3,-60,0,1.12)]); st.cam(*c); bgd(st,DARK); BD=[(105*math.cos(i*1.05+.3)*(.35+.65*(i%3)/2),95*math.sin(i*1.05+.3)*(.35+.65*(i%3)/2),lerp(20,38,h1(i,2))) for i in range(9)]
    for i,(x,y) in enumerate([(720,-330),(760,60),(700,400),(-820,-380),(-850,390)]): cell(st,x+6*wob(t,i),y+6*wob(t,i+5),145,t,[PROG,REST,GOB,ENT,EPI][i],seed=i+3,op=ss(t,998.5,999.5)*.9,shade=.75)
    x=lerp(-900,-250,eio(t,998.6,1000.8,2)); phago(st,t,x,0,235,(175,0),eio(t,1000.2,1001.8,2),eio(t,1001.6,1002.6),1003.2,BD=BD)
def o5(st,t): T(st,'Phagocytosis',960,1000,150,t,1000.6,1002.6,w=660); T(st,'A controlled demolition',960,950,120,t,1002.9,1008.4,w=650); S_(st,'the neighbours never notice',960,1030,58,t,1006.9,1008.4,anchor='m',col=GO)
RING=[(330*math.cos(TAU*i/6+.3),300*math.sin(TAU*i/6+.3)) for i in range(6)]
def g6(st,t):
    c=keys(t,[(1008.8,0,0,1.0),(1013,0,0,1.12),(1017,0,0,1.0),(1023.4,0,0,.92)]); st.cam(*c); inf=ss(t,1018.4,1021.5); st.bg(cmix(DARK['c0'],'#120204',inf),cmix(DARK['c1'],'#4a0c0c',inf),cmix(DARK['c2'],'#7a1c14',inf),light=(-.1,-.3,3)); dust(st,t)
    p=pw(t,[(1014.6,0),(1017.9,.56),(1018.6,.72),(1022.5,1.)]); push=eio(t,1018,1019.5)
    if t<1014.8: st.dots([(lerp(900,150,((t-1011)*.8+h1(i,2))%1)*math.cos(a),lerp(900,150,((t-1011)*.8+h1(i,2))%1)*math.sin(a),7,.5,1.6,.5,.2,ss(t,1011.2,1012),1) for i in range(40) for a in [-.8+.6*(h1(i,3)-.5)]])
    for i,(x,y) in enumerate(RING): d=ss(t,1019.2+i*.1,1021+i*.1); m={**ENT,**{k:cmix({'deep':PROG['deep'],'base':PROG['base'],'rim':PROG['rim']}[k],{'deep':'#1c1010','base':'#7a4a40','rim':'#c09080'}[k],d*.85) for k in ('deep','base','rim')}}; k=1+.16*push; cell(st,x*k*1.12,y*k*1.12,122,t,m,seed=i+2,wobk=.045+.05*d,shade=lerp(1,.75,d))
    necro(st,0,0,165,t,p,TERM,seed=4)
    for i in range(6): a=TAU*i/6+.8; e=eio(t,1020.6+i*.12,1022.6+i*.12,2); wbc(st,lerp(1250,560,e)*math.cos(a),lerp(900,430,e)*math.sin(a),78,t,i,op=ss(e,0,.2)) if e>0 else None
def o6(st,t):
    scrim(st,780,1060,.75*ss(t,1014.6,1015.4)); scrim(st,330,70,.7); T(st,'Now, the contrast',960,150,110,t,1009.3,1013,w=650); T(st,'Necrosis',960,170,170,t,1014.9,1022.6,w=660,col='#ffb08a')
    for n,a,b in (('It swells',1016.6,1017.7),('It bursts',1018.0,1019.9),('It harms its neighbours',1020.2,1021.4),('Inflammation',1021.7,1022.6)): T(st,n,960,1010,130,t,a,b,w=650,col='#ff9d92' if n=='Inflammation' else IV)
def g7(st,t):
    st.cam(0,0,1); bgd(st,PLUM); st.line([(0,-420+j*42,2.4,math.sin(j/20*math.pi)) for j in range(21)],'#ffd9c0',inten=.4,halo=.1,halor=22); apop(st,-480,-90,135,t,lerp(.15,.98,ramp(t,1024.6,1028.4)),TERM,seed=4,spread=.7); necro(st,480,-90,125,t,pw(t,[(1028.6,0),(1030.4,.56),(1032.4,.98)]),TERM,seed=7); f=ss(t,1030.8,1031.8); [wbc(st,480+sg*330,-90+k*150,52,t,k+3,op=f) for sg in (-1,1) for k in (-1,1)]
def o7(st,t):
    b=1035.6; S_(st,'Key idea',960,110,50,t,1023.4,b,anchor='m',col=GO,w=650); T(st,'Apoptosis',480,830,120,t,1025.4,b,w=660,col='#ffc4e2'); S_(st,'orderly · no inflammation',480,910,54,t,1026.8,b,anchor='m'); T(st,'Necrosis',1440,830,120,t,1029.0,b,w=660,col='#ffb08a'); S_(st,'disorderly · inflammation',1440,910,54,t,1030.4,b,anchor='m')
ROWS=[('Number of cells','single cells, small groups','large numbers',1036.3,1038.0,1042.0),('Cell volume','shrinks','swells until it lyses',1045.0,1046.4,1049.0),('Plasma membrane','intact','compromised',1051.5,1053.2,1055.1),('Cytoplasm','kept in apoptotic bodies','released outside',1057.1,1058.4,1060.6),('Nucleus','condensed (pyknosis)','fragmented',1063.1,1064.4,1068.7),('Inflammation','absent','usually present',1072.4,1073.7,1075.4)]
def g8(st,t):
    st.cam(0,0,1); bgd(st,PLUM,n=40); n=max(sum(t>=r[3] for r in ROWS)-1,0); t0=ROWS[n][3]; u=t-t0; X1,X2,Y=-70,560,-415
    if n==0:
        st.cam(0,0,1); [cell(st,X1+(i-1)*70,Y,30,t,TERM if i==1 else TIS_,seed=i,organ=False) if i!=1 else apop(st,X1,Y,36,t,ramp(t,1039,1042),TERM,seed=4,spread=.5) for i in range(3)]; [necro(st,X2+(i-2)*66,Y,28,t,ramp(t,1042.6+i*.1,1044.6+i*.1),TERM,seed=i,spill=.6) for i in range(5)]
    elif n==1: apop(st,X1,Y,74*lerp(1,.72,ss(t,1047,1048.6)),t,.10*ss(t,1046.4,1048),TERM,seed=4); necro(st,X2,Y,56,t,pw(t,[(1049,0),(1050.6,.56),(1051.4,.9)]),TERM,seed=4,spill=.6)
    elif n==2: apop(st,X1,Y,66,t,.50,TERM,seed=4,spread=.5); ring(st,X1,Y,92,GR,op=ss(t,1053.2,1054)); necro(st,X2,Y,52,t,.66,TERM,seed=4,spill=.3)
    elif n==3: apop(st,X1,Y,62,t,lerp(.5,.92,ss(t,1058.4,1060.4)),TERM,seed=4,spread=.55); necro(st,X2,Y,48,t,lerp(.62,1,ramp(t,1060.6,1062.4)),TERM,seed=4,spill=.8)
    elif n==4: st.body([('e',0,0,0,0,70,70,0)],TERM,at=(X1,Y),op=.5); p=ss(t,1064.4,1066.4); nucleus(st,X1,Y,52*(1-.25*p),t,2,chrom=.75*(1-p),shade=1-.35*p); [st.body([('e',0,0,0,0,40,40,0),('e',1,6,-20*math.cos(a),-20*math.sin(a),45,45,0)],CHROM,at=(X1+4*math.cos(a),Y+4*math.sin(a)),op=p,scl=60,T=10,base='#8f9bff',emis=.2) for a in (0.4,1.97,3.54,5.11)]; necro(st,X2,Y,50,t,lerp(.58,1,ramp(t,1068.8,1071)),TERM,seed=4,spill=.4)
    else: apop(st,X1,Y,58,t,.95,TERM,seed=4,spread=.5); necro(st,X2-60,Y,44,t,.95,TERM,seed=4,spill=.6); f=eio(t,1075.4,1076.4); [wbc(st,X2+lerp(320,60+i*62,f),Y+(-22 if i%2 else 22),36,t,i,op=f) for i in range(3)] if f>0 else None
TIS_=M(deep='#1d0c34',base='#7a4a9c',rim='#c9a6e8',ac=.80,ae=.96,rimk=.75,sss=.5,spec=.35,tex=.4,gran=.4,halo=0)
def o8(st,t):
    b=1077.3; cx=st.cx; n=sum(t>=r[3] for r in ROWS)-1
    T(st,'Apoptosis',890,268,84,t,1036.2,b,w=660,col='#ffc4e2'); T(st,'Necrosis',1520,268,84,t,1036.4,b,w=660,col='#ffb08a')
    cx.save(); cx.scale(st.k,st.k); e0=1-ss(t,b,b+.4)
    for i,r in enumerate(ROWS):
        y=300+i*124; e=eo(t,r[3]-.2,r[3]+.5)*e0; cur=1 if i==n else .35
        if e>0: cx.set_source_rgba(1,.86,.72,.05+.09*cur*e); cx.rectangle(70,y,1780*e,114); cx.fill(); cx.set_source_rgba(1,.82,.49,.9*e*(1 if i==n else .3)); cx.rectangle(70,y,8,114*e); cx.fill()
    cx.restore()
    for i,r in enumerate(ROWS): y=300+i*124+73; S_(st,r[0],110,y,48,t,r[3],b,w=650,col=GO); S_(st,r[1],600,y,46,t,r[4],b,w=600); S_(st,r[2],1290,y,46,t,r[5],b,w=600)
# ---------- vías de apoptosis (figura Process of Apoptosis)
CA8,CA9,CAE='#ffb06a','#ffb06a','#ffd23a'
def casp(st,x,y,r,t,on=0.,col=CA8,op=1.,seed=0,cut=False):
    """caspasa: heterotetrámero de dos mitades; al activarse brilla y se abre"""
    b=_c(col); m=M(deep=b*.12,base=b*lerp(.38,1,on),rim=b*.4+.6*lerp(.5,1,on),ac=.96,ae=1,rimk=.8,sss=.6,spec=.7,tex=.25,gran=0,bump=.14,halo=.10*on,halor=r*.6,emis=.30*on); w=r*(.10+.10*on+(.12*math.sin(t*9) if cut else 0)*on)
    for sg in (-1,1): st.body([('e',0,0,sg*(r*.45+w),-r*.12,r*.50,r*.56,sg*.2),('e',0,r*.2,sg*(r*.42+w),r*.42,r*.34,r*.32,0),('e',0,r*.2,sg*(r*.80+w),r*.05,r*.24,r*.36,0)],m,at=(x,y),op=op,seed=seed+sg,scl=r*2,T=r*.42)
def bigmito(st,x,y,w,h,t,op=1.,hole=0.,shade=1.):
    OM=M(deep='#5a1410',base='#ff8a5a',rim='#ffe0b8',ac=.96,ae=1,rimk=.7,sss=.6,spec=.5,tex=.25,gran=0,bump=.06,halo=.01); st.body([('e',0,0,0,0,w,h,0)],OM,at=(x+14,y+26),op=op,mode=1,ac=.6,blur=24*st.z); st.body([('e',0,0,0,0,w,h,0)],OM,at=(x,y),op=op,T=h*.35,scl=w,shade=shade,wob=5); st.body([('e',0,0,0,0,w-24,h-24,0)],MITO,at=(x,y),op=op,T=30,scl=w,stripe=0,base='#5a1018',deep='#200408',shade=shade)
    C=M(deep='#5a1a18',base='#ff9a7a',rim='#ffe0c8',ac=.98,ae=1,rimk=.7,sss=.6,spec=.45,tex=.15,gran=0,halo=0)
    n=11
    for i in range(n):
        u=(i+.5)/n*2-1; X=x+u*(w-50); H=(h-30)*math.sqrt(max(0,1-u*u)); sg=1 if i%2 else -1; y0=y-sg*H*.98; y1=y+sg*H*.42; ph=t*.8+i; st.body([('c',0,6,X+8*math.sin(ph*.7+k)*(k/5),lerp(y0,y1,k/5),11,X+8*math.sin(ph*.7+k+1)*((k+1)/5),lerp(y0,y1,(k+1)/5),11+(3 if k==4 else 0)) for k in range(5)],C,at=(0,0),op=op,scl=80,T=11,shade=shade)
    st.dots([(x+(w-60)*(h1(i,2)*2-1)*.9,y+(h-50)*(h1(i,3)*2-1)*.8,5.5,.4,*_c('#7fe0ff'),op*.9*(1-hole*.6*h1(i,6)),1) for i in range(46) if ((h1(i,2)*2-1)*.9)**2+((h1(i,3)*2-1)*.8)**2<.8])
def wl(st,txt,x,y,t,a,b=1e9,size=46,col=IV,anchor='m',dy=0): p=st.P(x,y); S_(st,txt,p[0]/st.k,p[1]/st.k+dy,size,t,a,b,col=col,anchor=anchor,w=650)
RX,RY=-560,-335
def memY(x): return -335+.00005*(x)*(x)-14
TP=dict(lig=1088.8,bind=1094.2,fadd=1098.6,c8=1100.9,stress=1104.4,bh3=1108.4,block=1111.2,bax=1114.8,pore=1116.4,cyt=1119.4,apaf=1122.6,c9=1125.2,bid=1130.0,bid2=1132.6,exe=1135.4,kill=1138.6)
def path(st,t,full=False,op=1.):
    T0={k:(-99 if full else v) for k,v in TP.items()}; al0=st.alpha; st.alpha*=op; e=lambda k,d=.9,p=2:eio(t,T0[k],T0[k]+d,p); q=lambda k:(max(.01,back(t,T0[k],T0[k]+.6)),ss(t,T0[k],T0[k]+.3))
    st.body([('b',0,0,0,240,1300,560,0,10)],PAN,at=(0,0),op=.22,scl=900,spec=0,rimk=0,ac=.5,halo=0,shade=.6); bilayer(st,[(-1350+j*48,memY(-1350+j*48)) for j in range(57)],t,col='#a9a0f0',tail='#c0a878')
    dv=1 if full else ss(t,1080.8,1081.8); [st.line([(-190,-250+i*46),(-190,-250+i*46+22)],'#ffffff',w=4,inten=.35*dv,halo=.03,halor=8) for i in range(13)]
    # extrínseca
    my=memY(RX); b=e('bind',.8); c8=ss(t,T0['c8'],T0['c8']+.6)
    for k in (-1,0,1): st.body([('c',0,6,RX+k*36,my-92,17,RX+k*lerp(44,34,b),my-20,15),('c',0,5,RX+k*lerp(44,34,b),my-20,12,RX+k*lerp(44,34,b),my+42,12),('e',0,8,RX+k*lerp(46,36,b),my+78,20,24,0)],TRO2,at=(0,0),scl=120,T=14,emis=.25*b)
    l=eio(t,T0['lig'],T0['bind']+.4,2); 
    if l>0: X,Y=lerp(RX+330,RX,l),lerp(my-330,my-138,l); [st.body([('e',0,0,0,0,30,28,0)],TERM,at=(X+dx,Y+dy),scl=60,seed=i,op=ss(l,0,.1),ac=.95) for i,(dx,dy) in enumerate(((-24,10),(24,10),(0,-22)))]
    f=e('fadd'); 
    if f>0: [mol(st,lerp(RX+300,RX+k*36,f),lerp(my+260,my+126,f),24,'#a8e85a',t,seed=k+3,op=ss(f,0,.2)) for k in (-1,0,1)]
    g=eio(t,T0['c8']-1.2,T0['c8']); casp(st,lerp(RX-260,RX,g),lerp(110,my+212,g),46,t,c8,CA8,op=ss(g,0,.3) if not full else 1); 
    # intrínseca
    g,o=q('stress'); P_=(110,-205)
    if o>0: st.body([('e',0,0,0,0,44*g,40*g,0)]+[('c',0,8,0,0,26*g,(82+14*math.sin(t*7+i*2))*g*math.cos(TAU*i/11)*1.25,(82+14*math.sin(t*7+i*2))*g*math.sin(TAU*i/11)*.85,3) for i in range(11)],PLT,at=P_,op=o,scl=120,T=24,emis=.25+.15*math.sin(t*6),halo=.05,base='#ffe14a')
    bl=e('block',1.); fr=e('bax',.9); g,o=q('bh3'); bh=(lerp(110,330,bl),lerp(-45,-70,bl)); ps=(425,-85)
    if o>0: arrow(st,P_,(110,-60),e('bh3',.5),GO,w=5,ra=60,rb=26,op=1-bl*.6)
    oo=ss(t,T0['bh3']-1.0,T0['bh3']) if not full else 1
    for k,(x0,x1) in enumerate(((0,0),(150,0))): mol(st,ps[0]+k*140,ps[1]-14*k+4*math.sin(t+k),40,'#5fd07a',t,seed=k+6,op=oo*(1-.45*bl))
    if o>0: [mol(st,lerp(110+k*56-28,ps[0]+k*140-46,bl),lerp(-45,ps[1]-14*k+30,bl),27*g,'#ffa62a',t,seed=k+1,op=o,n=4) for k in (0,1)]
    po=ss(t,T0['pore'],T0['pore']+.8); bigmito(st,640,185,270,150,t,hole=po,op=1 if full else ss(t,1080,1081))
    for k in range(5):
        x1=492+k*52; y1=185-150*math.sqrt(max(0,1-((x1-640)/270)**2))+8; x0,y0=ps[0]-20+k*70,ps[1]+36; mm='#6fb8ff' if k%2 else '#4f9aff'; f_=eio(t,T0['bax']+k*.12,T0['pore']+k*.1+.3,2); mol(st,lerp(x0,x1,f_),lerp(y0,y1,f_),24,mm,t,seed=k+9,op=1 if full else ss(t,T0['bh3']-1,T0['bh3']),n=4)
    if po>0: [st.body([('e',0,0,0,0,11,15,0)],MITO,at=(518+k*52*2,185-150*math.sqrt(max(0,1-((518+k*104-640)/270)**2))+8),op=po,mode=1,ac=.95,blur=3) for k in range(2)]
    # citocromo c, APAF1, apoptosoma
    AP=(215,150); cy=T0['cyt']
    ap=e('apaf',1.2); c9=ss(t,T0['c9'],T0['c9']+.6)
    for i in range(24):
        a0=cy+i*.09; u=eio(t,a0,a0+1.8,2) if not full else 1
        if u<=0: continue
        s0=(518+104*(i%2),60); M_=(330+90*(h1(i,3)-.5)+30*(h1(i,2)-.5),90+120*(h1(i,4)-.5)); x,y=lerp(s0[0],M_[0],u),lerp(s0[1],M_[1],u)-70*math.sin(u*math.pi)
        if i<7: an=TAU*i/7+t*.25; x,y=lerp(x,AP[0]+92*math.cos(an),ap),lerp(y,AP[1]+92*math.sin(an),ap)
        st.dots([(x+4*math.sin(t*2+i),y+4*math.cos(t*2+i),10,.4,*_c('#5fe0ff'),ss(u,0,.1),1)])
    vis=1 if full else ss(t,1118.6,1119.6)
    if vis>0:
        for i in range(7): an=TAU*i/7+t*.25*(1 if ap>0 else 0); r0=lerp(130+30*h1(i,2),34,ap); a2=an; st.body([('c',0,6,AP[0]+r0*.7*math.cos(a2),AP[1]+r0*.7*math.sin(a2),13,AP[0]+(r0+34)*math.cos(a2),AP[1]+(r0+34)*math.sin(a2),9)],PAN,at=(0,0),op=vis,scl=60,T=11)
        if ap>.6: casp(st,AP[0],AP[1],34,t,c9,CA9,op=ss(ap,.6,1))
    # convergencia
    EX=(-190,345); g1=e('exe',.9)
    bd=e('bid',1.0); bd2=e('bid2',1.0)
    if bd>0 or full:
        arrow(st,(RX,my+212),(-190,10),bd,CA8,w=5,ra=70,rb=44); mol(st,-190,10,36,'#ffc02a',t,seed=4,op=ss(bd,.4,.8)); 
        if bd2>0: arrow(st,(-190,10),(470,30),bd2,GO,w=5,ra=48,rb=20,dash=True,bow=-.10)
    if g1>0: arrow(st,(RX,my+212),EX,g1,CA8,w=7,ra=70,rb=96); arrow(st,AP,EX,g1,CA9,w=7,ra=140,rb=96)
    on=ss(t,T0['exe']+.8,T0['exe']+1.5)
    if on>0: casp(st,EX[0]-46,EX[1],50,t,on,CAE,cut=t>T0['kill'],op=on); casp(st,EX[0]+56,EX[1]+8,50,t+1,on,CAE,cut=t>T0['kill'],seed=5,op=on)
    st.alpha=al0
TRO2=M(deep='#0c2a5a',base='#6fc0ff',rim='#e0f4ff',ac=.97,ae=1,rimk=.9,sss=.5,spec=.7,tex=.15,gran=0,halo=.02,halor=14)
def g9(st,t):
    c=keys(t,[(1077.4,0,40,1.0),(1086.8,0,30,1.0),(1088.8,-560,-330,1.5),(1096.5,-540,-300,1.65),(1100,-540,-200,1.65),(1103.2,-520,-190,1.6),(1105.2,260,-110,1.6),(1111,330,-70,1.65),(1118.4,500,30,1.6),(1121,390,90,1.75),(1127,290,120,1.8),(1129.4,-200,-30,1.12),(1135,-150,60,1.08),(1138,-190,170,1.35),(1141.4,-190,170,1.4)]); st.cam(*c); bgd(st,PLUM,n=40); path(st,t)
def o9(st,t):
    a0,b0=1080.9,1087.4; T(st,'Extrinsic',420,1000,110,t,1082.9,b0,w=660,col='#bfe0ff'); S_(st,'starts outside',420,1062,44,t,1084.2,b0,anchor='m',w=500); T(st,'Intrinsic',1400,1000,110,t,1085.0,b0,w=660,col='#ffc79a'); S_(st,'starts inside',1400,1062,44,t,1086.3,b0,anchor='m',w=500)
    my=memY(RX)
    if t<1104: wl(st,'Ligand',RX+80,my-150,t,1089.6,1103.6,54,'#ffc4e2','l'); wl(st,'FasL · TNF',RX+80,my-114,t,1090.6,1103.6,44,'#ffc4e2','l'); wl(st,'Death receptor',RX-90,my-40,t,1095.6,1103.6,54,'#bfe0ff','r'); wl(st,'FADD',RX+95,my+140,t,1099.6,1103.6,54,'#d0ff9a','l'); wl(st,'Caspase-8',RX+100,my+228,t,1101.4,1103.6,58,'#ffd0a0','l')
    if 1104<t<1119.6: wl(st,'Cell stress',200,-215,t,1105.4,1113.5,54,'#fff08a','l'); wl(st,'BH3-only',60,-30,t,1110.2,1112.2,54,'#ffd08a','r'); wl(st,'Pro-survival proteins',500,-160,t,1112.4,1118.6,50,'#b8ffc8'); wl(st,'BAX · BAK',760,20,t,1115.0,1118.8,60,'#bfe0ff','l'); wl(st,'Mitochondrion',640,338,t,1116.8,1118.8,50,'#ffc79a')
    if 1119<t<1128.5: wl(st,'Cytochrome c',420,-10,t,1120.4,1127.6,54,'#a8f0ff'); wl(st,'APAF1',50,60,t,1123.6,1127.6,54,'#dcc4ff','r'); wl(st,'Caspase-9',50,190,t,1125.6,1127.6,58,'#ffd0a0','r')
    if t>1128: wl(st,'Caspase-8',RX,my+290,t,1129.8,1137,44,'#ffd0a0'); wl(st,'BID',-190,75,t,1131.6,1137,50,GO) ; wl(st,'Caspase-9',215,300,t,1130.4,1137,44,'#ffd0a0'); wl(st,'Caspase-3 · Caspase-7',-185,440,t,1136.8,1141,58,'#fff08a'); T(st,'The executioners',960,1040,110,t,1138.8,1140.8,w=660,col='#fff08a')
def g10(st,t):
    st.cam(0,0,1); bgd(st,DARK); x,y=0,-150; [st.body([('e',0,0,0,0,38,36,0)],TERM,at=(x+dx,y+dy+8*math.sin(t*1.5)),scl=70,seed=i,ac=.95,halo=.06) for i,(dx,dy) in enumerate(((-30,14),(30,14),(0,-28)))]
    for sg in (-1,1): e=eio(t,1149.6+(sg>0)*1.2,1150.6+(sg>0)*1.2); arrow(st,(0,-110),(sg*430,120),e,'#ffc79a',w=8,ra=95,rb=0,head=28)
    o=ss(t,1150.4,1151); apop(st,-600,170,110,t,.50+.06*math.sin(t),TERM,seed=4,op=o) if o>0 else None; o=ss(t,1151.6,1152.2); necro(st,600,170,95,t,.55+.02*math.sin(t*2),TERM,seed=4,op=o) if o>0 else None
def o10(st,t): T(st,'The signal comes from outside…',960,190,100,t,1145.2,1154.3,w=650); S_(st,'TNF · Fas ligand',960,530,54,t,1145.4,1154.3,anchor='m',col='#ffc4e2') if 0 else None; T(st,'Apoptosis?',360,960,130,t,1150.6,1154.3,w=660,col='#ffc4e2'); T(st,'Necrosis?',1560,960,130,t,1151.8,1154.3,w=660,col='#ffb08a')
def g11(st,t):
    st.cam(0,0,1); bgd(st,DARK); x=-480; p=pw(t,[(1160.4,.0),(1163.6,.05),(1165.2,.26),(1167.0,.58),(1169.2,.98)]); on=ss(t,1160.6,1161.6)*(1-ss(t,1167,1168)); apop(st,x,60,180,t,p,TERM,seed=4,spread=.9)
    for i in range(8): a=TAU*i/8+t*.3; casp(st,x+122*math.cos(a),60+116*math.sin(a),17,t+i,on,CAE,op=on,cut=True,seed=i)
def o11(st,t):
    b=1168.9; T(st,'Not where the signal comes from,',960,170,84,t,1156.2,b,w=600,col='#cfc4dc'); T(st,'but what happens next',960,270,100,t,1158.9,b,w=660,col=GO)
    for i,(n,a) in enumerate([('its own caspase program',1161.0),('it shrinks',1163.8),('the membrane stays intact',1164.7),('apoptotic bodies',1166.7),('no inflammation',1168.1)]):
        y=440+i*118; S_(st,n,1000,y,60,t,a,b); g=eo(t,a+.1,a+.6)
        if g>0 and t<b+.3: check(st,930-960,y-20-540,24,g,w=9)
GN=[(-1,'Bcl-2','#5fd07a',1171.8),(-1,'Bcl-xL','#5fd07a',1173.3),(1,'Bax','#6fb8ff',1176.4),(1,'Bcl-xS','#6fb8ff',1177.2),(1,'caspases',CAE,1180.6),(1,'Fas','#ff7ab8',1183.0)]
def balance(st,t,X=0,Y=0,s=1.,full=False,op=1.):
    A=lambda a:-99 if full else a; al0=st.alpha; st.alpha*=op; wt=sum(sg*ss(t,A(a)+.35,A(a)+.9)*(1.0 if sg<0 else .72) for sg,n,c,a in GN); th=.085*wt+.02*math.sin(t*1.3); 
    if t>1187 and not full: th=lerp(th,.12*math.sin((t-1187)*1.6),ss(t,1187,1188))
    MT_=M(deep='#2a1c10',base='#c89a5a',rim='#fff0c8',ac=1,ae=1,rimk=.8,sss=.3,spec=.9,tex=.15,gran=0,halo=.01); piv=(X,Y-250*s); L_=520*s; st.body([('b',0,0,0,60*s,13*s,310*s,0,10*s),('b',0,30*s,0,375*s,150*s,15*s,0,13*s),('e',0,10*s,0,-250*s,26*s,26*s,0)],MT_,at=(X,Y),scl=300*s,T=14*s); c,sn=math.cos(th),math.sin(th); st.body([('c',0,3,-L_*c,-L_*sn,9*s,0,0,15*s),('c',0,3,0,0,15*s,L_*c,L_*sn,9*s)],MT_,at=piv,scl=300*s,T=13*s); out={}
    for sg in (-1,1):
        px,py=piv[0]+sg*L_*c,piv[1]+sg*L_*sn; W_=215*s; by=py+250*s; [st.line([(px,py),(px+k*W_*.92,by)],'#e8d0a0',w=4*s,inten=.6,halo=0,alpha=.8) for k in (-1,1)]; IT=[g for g in GN if g[0]==sg]; k=0
        for i,(_,n,cl,a) in enumerate(IT):
            f=eio(t,A(a),A(a)+.7,2); 
            if f<=0: continue
            m=len(IT); xx=px+(i-(m-1)/2)*(110*s if m>2 else 130*s); yy=lerp(by-620*s,by-46*s,f); (casp(st,xx,yy,34*s,t,1,CAE) if n=='caspases' else mol(st,xx,yy,40*s,cl,t,seed=i+3)); out[n]=(xx,yy,ss(f,.8,1))
        st.body([('e',0,0,0,0,W_,20*s,0),('e',1,10*s,0,-16*s,W_*.95,18*s,0)],MT_,at=(px,by),scl=200*s,T=12*s); out[sg]=(px,by)
    st.alpha=al0; return out
_BO={}
def g12(st,t): st.cam(0,0,1); bgd(st,PLUM); _BO.clear(); _BO.update(balance(st,t,0,-10)) if t>1169 else None
def o12(st,t):
    b=1189.8; 
    for sg,n,c,a in GN:
        if n in _BO: x,y,o=_BO[n]; p=st.P(x,y); S_(st,n,p[0]/st.k,p[1]/st.k-(62 if n not in('caspases',) else 62)-(44 if n in('Bcl-xS','Fas') else 0),40,t,a+.5,b,anchor='m',w=650)
    if -1 in _BO:
        for sg,n,s_,a,c in ((-1,'Brakes','they prevent apoptosis',1174.6,'#b8ffc8'),(1,'Accelerators','they promote it',1179.4,'#ffc79a')): T(st,n,480 if sg<0 else 1440,900,104,t,a,b,w=660,col=c); S_(st,s_,480 if sg<0 else 1440,970,48,t,a+.5,b,anchor='m',w=500)
    T(st,'Genetic control',960,130,100,t,1170.0,1183.8,w=650); tagline(st,t,'warn',['A balance, not a list'],1184.9,b,x=960,y=205,size=100,at=[1186.2]) ; S_(st,'Fas starts it',1440,1035,46,t,1183.2,b,anchor='m',col='#ffc4e2')
def g13(st,t):
    st.cam(0,0,1); bgd(st,DARK); o=ss(t,1191.2,1191.8); apop(st,-690,-215,86,t,.9+.05*math.sin(t),TERM,seed=4,op=o,spread=.75); o=ss(t,1195.0,1195.6); necro(st,-690,190,84,t,.92,TERM,seed=4,op=o,spill=.8) if o>0 else None
    o=ss(t,1198.0,1198.8)
    if o>0: st.alpha=o; casp(st,-130-140,-230,44,t,1,CA8); casp(st,-130+140,-230,44,t,1,CA9,seed=3); arrow(st,(-270,-230),(-150,40),eio(t,1198.8,1199.6),CA8,w=7,ra=70,rb=70); arrow(st,(10,-230),(-110,40),eio(t,1198.8,1199.6),CA8,w=7,ra=70,rb=70); casp(st,-130,95,64,t,1,CAE,cut=True); st.alpha=1
    o=ss(t,1200.6,1201.3); balance(st,t,520,-30,.54,full=True,op=o) if o>0 else None
def o13(st,t):
    b=1202.6; S_(st,'apoptosis: orderly',90,545,50,t,1191.6,b); S_(st,'necrosis: chaotic',90,915,50,t,1195.4,b); S_(st,'two pathways, one end',830,780,50,t,1199.0,b,anchor='m'); S_(st,'genes tip the balance',1480,830,50,t,1201.0,b,anchor='m'); T(st,'Dying well is also an art',960,1010,130,t,1202.6,1204.9,w=660,col=GO)
SC=[(935.4,c16_6.f6,c16_6.o6),(946.2,g1,o1),(954.8,g2,o2),(967.4,g3,o3),(979.6,g4,o4),(998.5,g5,o5),(1009.0,g6,o6),(1023.1,g7,o7),(1036.1,g8,o8),(1077.7,g9,o9),(1141.2,g10,o10),(1154.9,g11,o11),(1169.3,g12,o12),(1190.3,g13,o13)]
render=play(SC)
