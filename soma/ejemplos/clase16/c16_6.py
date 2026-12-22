from kit import *
from soma import _c
import c16_5,c16_3
from c16_3 import cluster,PK,rot3,blast,fibro,zona
ECT=M(deep='#0a2860',base='#5fb4ff',rim='#dff1ff',ac=.72,ae=.96,rimk=.9,sss=.6,spec=.5,tex=.35,gran=.35,granf=1.,bump=.08,halo=0)
MES=M(deep='#5a0c10',base='#ff6252',rim='#ffc8b4',ac=.75,ae=.96,rimk=.9,sss=.6,spec=.5,tex=.35,gran=.35,bump=.08,halo=0)
END=M(deep='#5a4206',base='#ffd23a',rim='#fff4b4',ac=.75,ae=.96,rimk=.9,sss=.6,spec=.5,tex=.35,gran=.35,bump=.08,halo=0)
def zygote(st,x,y,R,t,T_,op=1.,seed=0,yaw0=0,zon=True):
    """1→2→4→8 con divisiones reales en 3D. T_: tres tiempos de inicio"""
    yaw=yaw0+t*.25
    if zon: zona(st,x,y,R*1.42,t,op)
    e=[eio(t,a,a+1.5,2) for a in T_]; D=[(1,0,0),(0,1,0),(0,0,1)]
    r=R*[1,.80,.64,.52][0]; r=lerp(lerp(lerp(R*.98,R*.76,e[0]),R*.60,e[1]),R*.50,e[2]); L_=[]
    for i in range(8):
        s_=[(1 if (i>>k)&1 else -1) for k in range(3)]; p=[s_[k]*e[k]*r*.92 for k in range(3)]
        dup=any(e[k]<=0 and s_[k]>0 for k in range(3))
        if dup: continue
        X,Y,Z=rot3(p,yaw,.35); L_.append((Z,X,Y,i))
    for Z,X,Y,i in sorted(L_):
        cell(st,x+X,y+Y,r*(1+.10*Z/R),t,STEM,seed=2+(i if e[0]>.5 else 0)*0+i%3,op=op,organ=False,shade=lerp(.62,1,clamp(Z/R*.9+.6)),shadow=False)
def f1(st,t):
    c=keys(t,[(857.6,-420,0,.92),(862,-420,0,.92),(864.6,0,25,1.02),(873.8,0,25,1.02)]); st.cam(*c); bgd(st,TEAL); zygote(st,0,-20,235,t,(864.9,866.0,867.1) if t>860 else (858.6,1e9,1e9) if 0 else (864.9,866.0,867.1))
def o1(st,t):
    card(st,t,6,['Fate narrows','in development'],858.1,862.0,size=140); T(st,'Zygote',1180,985,120,t,863.7,865.1,w=650) if 0 else None
    for n,a,b in (('Zygote',863.6,865.0),('2 cells',865.5,866.2),('4 cells',866.7,867.4),('8 identical cells',868.0,873.2)): T(st,n,960,1000,130,t,a,b,w=650)
    S_(st,'neuron?',300,420,70,t,871.3,873.2,anchor='m',col='#dccfff'); S_(st,'muscle?',1620,420,70,t,872.4,873.2,anchor='m',col='#ffc0b0')
# ---- Fig. 22-7a
def yep(x): return -40+.00026*x*x*1.0+18*math.cos(x*.012)*0
def yhy(x): return 215-.00020*x*x*1.0
AMN=M(deep='#2a2c38',base='#c8ccd8',rim='#ffffff',ac=.55,ae=.92,rimk=.9,sss=.5,spec=.5,tex=.3,gran=.2,halo=0)
def gastr(st,t,k_end=0,k_mes=0,col=0,op=1.,X=0,Y=0,s=1.,jit=0,shade=1.):
    """embrión ~16 días: epiblasto, hipoblasto, amnioblastos, saco vitelino; dos oleadas de invaginación"""
    al0=st.alpha; st.alpha*=op; A=lambda x,y:(X+x*s,Y+y*s)
    P=[A(720*math.cos(a),40-430*math.sin(a)) for a in [math.pi*i/40 for i in range(41)]]; st.body([('c',0,60*s,X-520*s,Y+40*s,150*s,X+520*s,Y+40*s,150*s),('e',0,120*s,X,Y-20*s,700*s,390*s,0)],AMN,at=(0,0),op=.10,scl=900*s,T=200*s,ac=.5,spec=.4); st.line(P,'#dfe8ff',w=6*s,inten=.5,halo=.08,halor=14)
    for sg in (-1,1):
        for i in range(4): x,y=A(sg*(770+16*math.sin(i)),30-i*88); st.body([('c',0,8*s,0,-34*s,5*s,0,0,15*s),('c',0,8*s,0,0,15*s,0,34*s,5*s)],AMN,at=(x,y),ang=.15*sg*math.sin(i*2),scl=60*s,shade=shade); st.body([('e',0,0,0,0,8*s,11*s,0)],NUC,at=(x,y),scl=18*s)
    # hipoblasto y saco vitelino
    n=30
    for i in range(n):
        u=(i+.5)/n*2-1; x=u*760; y=yhy(x)+(0 if abs(u)<.93 else 0); sl=math.atan(-.0004*x); m=dict(END)
        e=ss(k_end*1.25,abs(u)*.9,abs(u)*.9+.25); base0=M(deep='#3a3a22',base='#b8b48a',rim='#f4f0d8',ac=.75,ae=.96,halo=0,gran=.3)
        for c in ('deep','base','rim'): m[c]=cmix(base0[c],END[c],e if col else 1)
        a,b=A(x,y); st.body([('b',0,0,0,0,29*s,15*s,0,13*s)],m,at=(a,b),ang=sl,seed=i,scl=40*s,shade=shade); st.body([('e',0,0,0,0,9*s,7*s,0)],NUC,at=(a,b),ang=sl,scl=18*s)
    for sg in (-1,1):
        for i in range(4): x,y=A(sg*(790-20*i*.3),110+i*72); st.body([('b',0,0,0,0,30*s,14*s,0,13*s)],END if not col else END,at=(x,y),ang=1.57-.2*sg,scl=40*s,seed=i,shade=shade*.9); st.body([('e',0,0,0,0,9*s,7*s,0)],NUC,at=(x,y),ang=1.57,scl=18*s)
    # células que migran
    def mig(i,wave):
        q=(k_end if wave==0 else k_mes); u=clamp(q*1.35-h1(i,wave+3)*.35); 
        if u<=0: return None
        sg=1 if i%2 else -1; X0=0; tx=sg*(60+620*h1(i,wave+7)); ty=(yhy(tx)-26 if wave==0 else lerp(yep(tx)+82,yhy(tx)-48,.35+.5*h1(i,wave+9)))
        if u<.35: f=u/.35; return X0+sg*6,lerp(-70,95,f),0,math.pi/2
        f=(u-.35)/.65; e=eio(f); return lerp(sg*8,tx,e),lerp(95,ty,min(1,e*1.6)),sg,0
    for wave,N in ((0,14),(1,34)):
        for i in range(N):
            r=mig(i+jit,wave); 
            if not r: continue
            x,y=A(r[0]+4*wob(t,i),r[1]+4*wob(t,i+7)); a=r[3] if r[3] else .25*math.sin(i*2+t*.6); m=END if wave==0 else MES; st.body([('c',0,10*s,-30*s,0,7*s,0,0,17*s),('c',0,10*s,0,0,17*s,30*s,0,7*s)],m,at=(x,y),ang=a,scl=50*s,seed=i,shade=shade); st.body([('e',0,0,0,0,10*s,8*s,0)],NUC,at=(x,y),ang=a,scl=20*s)
    # epiblasto columnar con surco
    op_=max(k_end,k_mes); gapw=lerp(0,30,ss(op_,0,.12))
    for sg in (-1,1):
        for i in range(19):
            x=sg*(gapw+20+i*36.5); y=yep(x); e=1 if not col else ss(col,.0+i*.02,.4+i*.02); m={**ECT,**({c:cmix({'deep':'#1c2438','base':'#8a9ac0','rim':'#e0e8ff'}[c],ECT[c],e) for c in ('deep','base','rim')} if col else {})}; h=lerp(106,62,(i/18)**2); a=math.atan(.00052*x)+(-sg*.22*math.exp(-i*.8)*ss(op_,0,.15)); p=A(x,y); st.body([('b',0,0,0,0,18.6*s,h*.5*s,0,15*s)],m,at=p,ang=a,seed=i+(20 if sg>0 else 0),scl=h*s*.7,T=17*s,shade=shade,wob=1.2*s); st.body([('e',0,0,0,h*.10*s*math.sin(i*2.3),9.5*s,13*s,0)],NUC,at=p,ang=a,scl=24*s,shade=shade)
    st.alpha=al0
def f2(st,t):
    c=keys(t,[(873.4,0,-40,1.0),(877,0,-60,1.0),(884,0,10,1.10),(895.2,0,20,1.14)]); st.cam(*c); bgd(st,DARK)
    k=ss(t,875.6,877.2); ke=ramp(t,884.4,888.2); km=ramp(t,888.4,892.0); 
    if k<1: blast(st,0,-20,lerp(260,420,k),t,1-k,yaw=t*.1,hotI=.4*ss(t,874,875))
    if k>0: gastr(st,t,ke,km,col=ss(t,891.8,893.6) if t>891.5 else .0001,op=k)
def o2(st,t):
    T(st,'Gastrulation',960,1015,130,t,882.2,884.4,w=660); S_(st,'3 germ layers',960,72,60,t,878.4,884.0,anchor='m',col=GO)
    b=894.8; k=dict(size=60,plate=.55)
    if 879<t<884.6: [label(st,n,x,y,dx,dy,t,879.6+i*.4,884.0,size=48) for i,(n,x,y,dx,dy) in enumerate((('Epiblast',-300,-20,-60,-200),('Hypoblast',-250,200,-60,190),('Amnioblasts',765,-120,-40,-230),('Yolk sac',780,220,-110,150)))]
    label(st,'Endoderm',330,185,60,200,t,887.2,b,acc='#fff08a',sub='first cells in',**k); label(st,'Mesoderm',-330,110,-70,270,t,890.4,b,acc='#ffb0a0',sub='next wave',**k); label(st,'Ectoderm',300,-30,60,-230,t,893.6,b,acc='#bfe0ff',sub='those that stay',**k)
# tabla de derivados
def heart(st,x,y,s,t,op=1.): b=1+.05*max(0,math.sin(t*5))**4; st.body([('e',0,14*s,-22*s*b,-14*s*b,30*s*b,30*s*b,0),('e',0,14*s,22*s*b,-14*s*b,30*s*b,30*s*b,0),('c',0,18*s,0,0,34*s*b,10*s,48*s*b,8*s)],MUS,at=(x,y),op=op,scl=80*s,T=30*s,stripe=0,base='#e8303a'); st.body([('c',0,4*s,2*s,-34*s,9*s,-8*s,-66*s,8*s),('c',0,4*s,10*s,-34*s,9*s,30*s,-62*s,7*s)],RBC,at=(x,y),op=op,scl=40*s)
def lungs(st,x,y,s,t,op=1.):
    b=1+.05*math.sin(t*1.6); st.body([('c',0,3*s,0,-70*s,8*s,0,-28*s,8*s),('c',0,3*s,0,-28*s,7*s,-24*s,-6*s,5*s),('c',0,3*s,0,-28*s,7*s,24*s,-6*s,5*s)],MYE,at=(x,y),op=op,scl=50*s)
    for sg in (-1,1): st.body([('e',0,20*s,sg*34*s*b,-14*s,22*s*b,34*s*b,sg*.15),('e',0,20*s,sg*38*s*b,18*s,28*s*b,34*s*b,0)],EPI,at=(x,y),op=op,scl=80*s,T=26*s,base='#ff9aa0',tex=.6)
def liver(st,x,y,s,t,op=1.): st.body([('e',0,30*s,-24*s,-2*s,48*s,36*s,.2),('e',0,30*s,36*s,-10*s,40*s,22*s,.1)],MUS,at=(x,y),op=op,scl=100*s,T=30*s,stripe=0,base='#a8402e',rim='#ffb890'); st.body([('e',0,0,4*s,30*s,9*s,16*s,.2)],PROG,at=(x,y),op=op,scl=24*s)
def brainS(st,x,y,s,t,op=1.):
    m=M(deep='#5a1c38',base='#ffa8b8',rim='#ffe4e4',ac=1,ae=1,rimk=.6,sss=.6,spec=.4,tex=.2,gran=0,halo=0)
    st.body([('e',0,20*s,-20*s,-6*s,56*s,42*s,0),('e',0,20*s,34*s,4*s,36*s,34*s,0)],m,at=(x,y),op=op,scl=110*s,T=40*s,shade=.7)
    for i in range(16): a=TAU*i/16; q=lerp(.35,.92,h1(i,3)); X,Y=62*q*math.cos(a)-4,42*q*math.sin(a)-4; an=a+1.2+h1(i,4); st.body([('c',0,4*s,(X-13*math.cos(an))*s,(Y-13*math.sin(an))*s,8.5*s,X*s,(Y+5)*s,9*s),('c',0,4*s,X*s,(Y+5)*s,9*s,(X+13*math.cos(an))*s,(Y+13*math.sin(an))*s,8.5*s)],m,at=(x,y),op=op,scl=30*s,T=9*s)
    st.body([('c',0,6*s,20*s,34*s,12*s,28*s,62*s,8*s)],m,at=(x,y),op=op,scl=40*s,shade=.8)
def boneS(st,x,y,s,t,op=1.): st.body([('c',0,14*s,-46*s,20*s,11*s,46*s,-20*s,11*s),('e',0,8*s,-52*s,12*s,15*s,15*s,0),('e',0,8*s,-46*s,30*s,15*s,15*s,0),('e',0,8*s,46*s,-30*s,15*s,15*s,0),('e',0,8*s,53*s,-12*s,15*s,15*s,0)],BONE,at=(x,y),op=op,scl=90*s,T=14*s)
ROW=[(-620,ECT,'Ectoderm',896.8,'#bfe0ff',[('nervous system',898.0,lambda x,y,g,t,o:brainS(None,0,0,0,0) if 0 else None,'brain'),('epidermis',899.4,None,'epi'),('hair, mammary glands',900.4,None,'hair')]),(0,MES,'Mesoderm',902.0,'#ffb8a8',[('muscle, connective tissue',903.3,None,'mus'),('skeleton',905.4,None,'bone'),('heart, blood',906.6,None,'heart')]),(620,END,'Endoderm',908.2,'#fff08a',[('gut epithelium',909.4,None,'gut'),('liver, pancreas',911.2,None,'liver'),('lungs',912.6,None,'lungs')])]
def icon(st,k,x,y,s,t,o):
    if k=='brain': brainS(st,x,y,s,t,o)
    elif k=='epi': epith(st,x,y+8*s,.72*s,t,1,op=o)
    elif k=='hair': [st.body([('c',0,1,x+(dx+18*math.sin(u*2))*s,y+(56-110*u)*s,(7-5*u)*s,x+(dx+18*math.sin((u+.12)*2))*s,y+(56-110*(u+.12))*s,(7-5*(u+.12))*s) for u in [j/8 for j in range(8)]],s04h,at=(0,0),op=o,scl=50*s,T=6*s) for dx in (-34,-8,18)]
    elif k=='mus': muscle(st,x-14*s,y,.52*s,t,1,ang=-.4,op=o)
    elif k=='bone': boneS(st,x,y,s,t,o)
    elif k=='heart': heart(st,x,y+8*s,s,t,o)
    elif k=='gut': minivillus(st,x,y,.62*s,t,o)
    elif k=='liver': liver(st,x,y,s,t,o)
    else: lungs(st,x,y,s,t,o)
import c16_4
s04h=c16_4.HAIR
def f3(st,t):
    st.cam(0,0,1); bgd(st,PLUM)
    for X,m,n,a,c,R_ in ROW:
        e=back(t,a-.3,a+.5); 
        if e>.02: [st.body([('b',0,0,0,0,29*e,26*e,0,14*e)],m,at=(X+(j-3.5)*62,-405+6*math.sin(t*1.5+j)),op=ss(t,a-.3,a),scl=50,seed=j,halo=.02) for j in range(8)]; [st.body([('e',0,0,0,0,10*e,10*e,0)],NUC,at=(X+(j-3.5)*62,-405+6*math.sin(t*1.5+j)),op=ss(t,a-.3,a),scl=20) for j in range(8)]
        for i,(l,b,_,k) in enumerate(R_): g=back(t,b,b+.6); icon(st,k,X-195,-120+i*205,1.15*g,t,ss(t,b,b+.3)) if g>.03 else None
    for x in (-310,310): st.line([(x,-300+j*40,2.4,math.sin(j/19*math.pi)) for j in range(20)],'#ffd9c0',inten=.3,halo=.06,halor=16)
def o3(st,t):
    b=913.1
    if t<896.8: T(st,'What does each layer form?',960,560,130,t,895.3,896.4,w=650)
    for X,m,n,a,c,R_ in ROW:
        T(st,n,960+X,255,96,t,a,b,w=660,col=c)
        for i,(l,q,_,k) in enumerate(R_):
            w=l.split(', '); [S_(st,x+(',' if len(w)>1 and j==0 else ''),960+X-95,435+i*205+(0 if len(w)==1 else -26)+j*54,46,t,q+.15+j*.2,b) for j,x in enumerate(w)]
def f4(st,t):
    c=keys(t,[(913.2,-330,0,1.0),(926.9,-330,10,1.05)]); st.cam(*c); bgd(st); fig1(st,t,0,0,1,None,line=eio(t,922.6,925.4,2),halos=ss(t,916.6,918.4),death=.98,pulse=0)
def o4(st,t): tagline(st,t,'key',['Precursors','lose','potential'],913.8,926.2,x=140,y=760,size=150,anchor='l',at=[915.4,917.0,917.6]); S_(st,'fewer and fewer',146,850,54,t,920.8,926.2,w=500,col='#e6dcf2'); S_(st,'cell types',146,918,54,t,921.4,926.2,w=500,col='#e6dcf2')
def f5(st,t):
    st.cam(0,0,1); bgd(st,TEAL); 
    for sg,j in ((-1,0),(1,17)): gastr(st,t+j,1,1,col=1,X=sg*480,Y=-40,s=.55,jit=j)
    st.line([(0,-420+j*42,2.4,math.sin(j/20*math.pi)) for j in range(21)],'#ffd9c0',inten=.4,halo=.1,halor=22)
def o5(st,t): S_(st,'Embryo 1',480,190,54,t,927.4,934.9,anchor='m'); S_(st,'Embryo 2',1440,190,54,t,927.8,934.9,anchor='m'); T(st,'The path varies',960,870,100,t,929.2,934.9,w=650); T(st,'The fate of each layer does not',960,1000,100,t,932.9,934.9,w=650,col=GO)
def f6(st,t):
    c=keys(t,[(935,0,0,1.0),(943.5,0,0,1.0),(946.6,600,-10,2.2)]); st.cam(*c); bgd(st,DARK); o=1-ss(t,943.4,944.4); st.alpha=o
    cluster(st,-560,-40,78,8,t,STEM,yaw=t*.25,op=o); arrow(st,(-370,-40),(-200,-40),eio(t,937.6,938.4),'#ffc79a',w=8,head=26)
    for i,m in enumerate((ECT,MES,END)):
        for j in range(7): g=back(t,938.2+i*.4+j*.05,938.8+i*.4+j*.05); st.body([('b',0,0,0,0,30*g,28*g,0,14*g)],m,at=(-110+j*62,-125+i*86+5*math.sin(t*1.5+j+i)),op=o*clamp(g),scl=50,seed=i*7+j) if g>.03 else None
    st.alpha=1
    # puertas que se cierran, y una abierta
    d=ss(t,940.4,941.0)
    if d>0:
        for k in range(4):
            x=520+(k-1.5)*150 if k<3 else 595; 
        W_=M(deep='#1a0c08',base='#8a5030',rim='#ffc890',ac=1,ae=1,rimk=.5,sss=.2,spec=.4,tex=.7,texf=1.4,gran=0,halo=0,stripe=.35,stripef=26,stripea=1.57); 
        for k,x in enumerate((430,600,770)):
            cl=eio(t,941.0+k*.35,941.9+k*.35) if k!=1 else 0; al=d*(1 if k==1 else o); st.body([('b',0,0,0,0,66,150,0,6)],PIG,at=(x,-20),op=al,scl=200,shade=.35,T=20,gran=0)
            st.body([('b',0,0,0,0,56,140,0,4)],TERM if k==1 else PLT,at=(x,-20),op=al*(1-cl*.96)*(.9 if k==1 else .5),scl=200,emis=.7+.3*math.sin(t*3)*(k==1),blur=6,halo=.15*(1-cl),halor=40); w=lerp(8,56,cl); st.body([('b',0,0,0,0,w,140,0,4)],W_,at=(x-56+w,-20),op=al,scl=200,T=16)
def o6(st,t): S_(st,'8 equal cells',400,760,54,t,936.8,943.4,anchor='m'); S_(st,'3 germ layers',1040,760,54,t,938.8,943.4,anchor='m'); T(st,'Every division closes doors',960,985,120,t,940.7,943.4,w=650); T(st,'The strangest door',960,1010,130,t,944.0,945.8,w=660,col='#ffc4e2')
SC=[(846.2,c16_5.e8,c16_5.o8),(857.9,f1,o1),(873.6,f2,o2),(895.1,f3,o3),(913.4,f4,o4),(926.6,f5,o5),(935.4,f6,o6)]
render=play(SC)
