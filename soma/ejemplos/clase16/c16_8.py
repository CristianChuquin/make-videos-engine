from kit import *
from soma import _c
import c16_7
from c16_3 import cluster,blast,fibro,zona,rot3,fibo,TRO,vial
from c16_6 import ECT,MES,END
from c16_7 import casp,pw,necro,balance
ENA=M(deep='#7a8a9c',base='#f2f6fa',rim='#ffffff',ac=1,ae=1,rimk=.7,sss=.5,spec=1.,tex=.08,gran=0,bump=.03,halo=.02,halor=24)
DEN=M(deep='#5a3a10',base='#f0bc62',rim='#fff0c0',ac=1,ae=1,rimk=.4,sss=.5,spec=.25,tex=.2,texf=1.2,gran=.1,halo=0,stripe=.14,stripef=60)
PUL=M(deep='#5a0a0e',base='#ff6a56',rim='#ffd0b8',ac=1,ae=1,rimk=.6,sss=.6,spec=.35,tex=.45,gran=.4,bump=.12,halo=0)
GUM=M(deep='#5a1026',base='#f0708a',rim='#ffd0d4',ac=1,ae=1,rimk=.6,sss=.6,spec=.6,tex=.2,gran=0,halo=0)
LIG=M(deep='#5a1430',base='#d8607e',rim='#ffc0c8',ac=1,ae=1,rimk=.3,sss=.4,spec=.1,tex=.3,gran=0,halo=0,stripe=.4,stripef=70)
CEM=M(deep='#5a4a2a',base='#e0cf9a',rim='#fff8dc',ac=1,ae=1,rimk=.3,sss=.4,spec=.2,tex=.2,gran=0,halo=0)
def root(o,s,L_=0): return [('c',0,30*s,-82*s,-30*s,(88+o)*s,-92*s,120*s,(62+o)*s),('c',0,14*s,-92*s,120*s,(62+o)*s,-128*s,(345+L_)*s,(17+o*.7)*s),('c',0,30*s,82*s,-30*s,(88+o)*s,92*s,120*s,(62+o)*s),('c',0,14*s,92*s,120*s,(62+o)*s,128*s,(345+L_)*s,(17+o*.7)*s)]
def crown(o,s): return [('e',0,40*s,-88*s,-185*s,(112+o)*s,(105+o)*s,0),('e',0,40*s,88*s,-185*s,(112+o)*s,(105+o)*s,0),('b',0,40*s,0,-110*s,(182+o)*s,(80+o*.6)*s,0,50*s)]
def tooth(st,x,y,s,t,op=1.,g=None,niche=0.,tissue=True,cells=1.,vess=1.):
    """diente en corte (Figure 2). g: función nombre→opacidad para construir por capas"""
    g=g or (lambda n:1.); B=lambda sh,m,n,**k: st.body(sh,m,at=(x,y),op=op*g(n),scl=300*s,**k) if op*g(n)>.01 else None
    if tissue:
        o=op*g('bone')
        if o>.01:
            for sg in (-1,1): st.body([('b',0,0,sg*250*s,215*s,135*s,215*s,0,40*s)],BONE,at=(x,y),op=o,scl=300*s,T=40*s,shade=.92); [st.body([('e',0,0,0,0,lerp(9,20,h1(i,3))*s,lerp(8,15,h1(i,4))*s,i)],MAR,at=(x+sg*(200+175*h1(i,1))*s,y+(60+340*h1(i,2))*s),op=o*.75,scl=30*s,blur=1.5) for i in range(16)]
            st.body([('b',0,0,0,400*s,380*s,60*s,0,30*s),('c',0,40*s,0,330*s,40*s,0,400*s,70*s)],BONE,at=(x,y),op=o,scl=300*s,T=40*s,shade=.92)
        if g('gum')*op>.01:
            for sg in (-1,1): st.body([('c',0,20*s,sg*200*s,-28*s,30*s,sg*375*s,-2*s,36*s)],GUM,at=(x,y),op=op*g('gum'),scl=160*s,T=30*s)
    B(root(20,s,8),LIG,'lig',T=40*s); B(root(7,s,2),CEM,'cem',T=40*s)
    B(crown(0,s)+[('b',1,20*s,0,60*s,400*s,100*s,0,10*s)],ENA,'enamel',T=60*s); B(root(0,s)+[(a,b,c*.8,*r) for a,b,c,*r in crown(-34,s)],DEN,'dentine',T=70*s)
    P=[('e',0,30*s,0,-105*s,96*s,52*s,0),('c',0,24*s,-52*s,-120*s,34*s,-66*s,-190*s,12*s),('c',0,24*s,52*s,-120*s,34*s,66*s,-190*s,12*s),('c',0,24*s,-60*s,-80*s,44*s,-88*s,110*s,24*s),('c',0,8*s,-88*s,110*s,24*s,-126*s,352*s,7*s),('c',0,24*s,60*s,-80*s,44*s,88*s,110*s,24*s),('c',0,8*s,88*s,110*s,24*s,126*s,352*s,7*s)]
    B(P,PUL,'pulp',T=34*s)
    v=op*g('pulp')*vess
    if v>.01:
        for sg in (-1,1):
            for k,(c,o_) in enumerate((('#ff2f3a',-7),('#6f8bff',0),('#ffe27a',7))):
                f=lambda u:(x+sg*lerp(126,lerp(88,46,ss(u,.45,1)),min(1,u/.5))*s+o_*s*(1-.4*u)+5*s*math.sin(u*14+k*2),y+lerp(352,-150,u)*s); Q=[f(j/24) for j in range(25)]; st.line(Q,c,w=6.5*s,inten=.85*v,halo=.04,halor=8*s,alpha=.9*v)
                for j in range(5): u=.58+j*.09; a=f(u); an=-1.57+(-1)**j*(.7+.2*k)+sg*.2; st.line([a,(a[0]+26*s*math.cos(an),a[1]+26*s*math.sin(an)),(a[0]+44*s*math.cos(an+.4),a[1]+44*s*math.sin(an+.4))],c,w=3.6*s,inten=.8*v,halo=.03,halor=6*s,alpha=.8*v)
    if cells*g('pulp')>.01:
        for i in range(12): sg=1 if i%2 else -1; u=i/12; px,py=(sg*lerp(30,58,h1(i,2)),lerp(-135,-60,h1(i,3))) if i<7 else (sg*lerp(70,104,(i-7)/5),lerp(0,210,(i-7)/5)); cell(st,x+px*s,y+py*s,12.5*s,t,STEM,seed=i,op=op*g('pulp')*cells,organ=False,shadow=False,emis=.35+.3*niche*math.sin(t*4+i))
CTX=M(deep='#5a2436',base='#f0a0ac',rim='#ffe0e0',ac=1,ae=1,rimk=.6,sss=.6,spec=.35,tex=.2,gran=.1,bump=.1,halo=.01)
WHM=M(deep='#6a5a58',base='#f4e8dc',rim='#ffffff',ac=1,ae=1,rimk=.3,sss=.5,spec=.15,tex=.2,gran=0,halo=0)
def brain(st,x,y,s,t,op=1.,dmg=1.,heal=0.,vess=1.,shade=1.):
    """corte coronal con región isquémica a la derecha (Fig. 3)"""
    W_=lambda k:[('e',0,30*s,-138*s,-20*s,168*k*s,205*k*s,.10),('e',0,30*s,138*s,-20*s,168*k*s,205*k*s,-.10),('e',0,40*s,-210*s,110*s,118*k*s,92*k*s,.35),('e',0,40*s,210*s,110*s,118*k*s,92*k*s,-.35),('e',0,30*s,0,110*s,80*k*s,70*k*s,0)]
    st.body(W_(1),CTX,at=(x+16*s,y+30*s),op=op,mode=1,ac=.6,blur=34*s*st.z)
    sul=[]; 
    for sg in (-1,1):
        for i in range(11):
            a=-1.45+i*.33; cx_,cy_,rx,ry=(sg*138,-20,168,205) if a<.75 else (sg*200,110,128,98); q=a if sg>0 else math.pi-a; ox,oy=cx_+rx*1.02*math.cos(q),cy_+ry*1.02*math.sin(q); l=lerp(34,64,h1(i,4+sg)); b=q+.35*(h1(i,6+sg)-.5); sul.append(('c',1,7*s,ox*s,oy*s,5.5*s,(ox-l*math.cos(b))*s,(oy-l*math.sin(b))*s,4*s))
    sul.append(('c',1,8*s,0,-240*s,8*s,0,-60*s,4*s))
    st.body(W_(1)+sul,CTX,at=(x,y),op=op,T=34*s,scl=300*s,shade=shade,seed=3); st.body(W_(.74)+[(a,b,c,*r[:2],r[2]*1.6,*r[3:5],r[5]*1.4) for a,b,c,*r in sul[:-1]],WHM,at=(x,y),op=op,T=40*s,scl=300*s,shade=shade*.96)
    for sg in (-1,1): st.body([('e',0,14*s,sg*92*s,48*s,42*s,56*s,sg*.3),('e',0,14*s,sg*140*s,40*s,20*s,62*s,sg*.25)],CTX,at=(x,y),op=op,scl=100*s,T=30*s,shade=shade*.85); st.body([('c',0,10*s,sg*14*s,-22*s,10*s,sg*66*s,-62*s,17*s)],NUC,at=(x,y),op=op,scl=60*s,T=12*s,shade=.35,chrom=0)
    st.body([('c',0,4*s,0,30*s,6*s,0,90*s,7*s)],NUC,at=(x,y),op=op,scl=60*s,T=6*s,shade=.35,chrom=0)
    d=dmg*(1-heal)
    if d>.01: st.body([('e',0,60*s,228*s,20*s,84*s,118*s,-.2),('e',0,60*s,205*s,95*s,92*s,66*s,0)],NUC,at=(x,y),op=op*d*.78,blur=26*s*st.z,mode=2,base='#1c2c6a',tex=.5,halo=0); st.body([('e',0,60*s,228*s,20*s,70*s,100*s,-.2),('e',0,60*s,205*s,95*s,80*s,56*s,0)],NUC,at=(x,y),op=op*d,blur=34*s*st.z,mode=1,ac=.45)
    if vess>0:
        for sg in (-1,1):
            for i in range(7):
                a0=-1.0+i*.36; P=[]; k=1. if sg<0 else lerp(1,lerp(.34,1,heal),dmg)
                for j in range(15): u=j/14*k; r=u; P.append((x+sg*(26+ (215*math.cos(a0)*r+18*math.sin(u*9+i)*u))*s,y+(172-190*u*(1-.0)+ (150*math.sin(a0))*u*.9+14*math.cos(u*8+i)*u)*s,(9-6*u)*s))
                st.line(P,'#ff2a3a',inten=.95*op*vess,halo=.05,halor=7*s,alpha=.9*op)
        st.line([(x-70*s,y+178*s,11*s),(x,y+186*s,13*s),(x+70*s,y+178*s,11*s)],'#ff2a3a',inten=.95*op*vess,halo=.05,halor=7*s,alpha=.9*op)
        if dmg>0 and heal<1: st.body([('e',0,0,0,0,15*s,12*s,0),('e',0,6*s,10*s,-8*s,11*s,9*s,0)],RBC,at=(x+100*s,y+118*s),op=op*(1-heal),scl=24*s,shade=.5)
def h1_(st,t):
    st.cam(-330,0,1); bgd(st,TEAL); tooth(st,150,-20,.95,t)
def o1(st,t): card(st,t,8,['Dental pulp','stem cells'],1205.7,1210.3); S_(st,'Gancheva et al., 2019 · Frontiers in Neurology',150,1010,44,t,1208.2,1210.3,w=500,col='#d8ecec')
def h2(st,t):
    c=keys(t,[(1210.6,-300,0,1.0),(1214,-300,0,1.05),(1218,-240,0,1.12),(1223.8,-240,0,1.12)]); st.cam(*c); bgd(st,DARK); d=ss(t,1213.8,1215.4); brain(st,120,10,1.18,t,dmg=d); 
    if d>0: ring(st,120+215*1.18,10+55*1.18,(120+10*math.sin(t*3))*1.18,'#ff6a5e',op=d*.9,w=5,halo=.15)
def o2(st,t):
    b=1223.0; T(st,'Stroke',110,350,220,t,1213.9,b,anchor='l',w=660,col='#ffb8b0'); S_(st,'a leading cause of',118,440,56,t,1215.0,b,w=500); S_(st,'permanent disability',118,510,56,t,1215.9,b,w=500); T(st,'No proven drug',110,720,110,t,1219.6,b,anchor='l',w=650,col=GO); S_(st,'beyond rehabilitation',118,800,52,t,1218.4,b,w=500)
WED=M(deep='#0c2a5a',base='#4a9aff',rim='#d0e8ff',ac=.95,ae=1,rimk=.8,sss=.5,spec=.6,tex=.12,gran=0,halo=.03,halor=20)
def wedge(st,x,y0,y1,w0,w1,g,op=1.): 
    y1=lerp(y0+10,y1,g); w1=lerp(w0,w1,g); st.body([('p',0,0,x,(y0+y1)/2,[(-w0,-(y1-y0)/2),(w0,-(y1-y0)/2),(w1,(y1-y0)/2),(-w1,(y1-y0)/2)],10)],WED,at=(0,0),op=op,scl=300,T=40)
RY=[-345,-120,105,330]; LV=[('Totipotent',['every cell of development,','extra-embryonic tissues too'],1231.4,1232.8,'#ffc79a'),('Pluripotent',['any cell of the','3 germ layers'],1238.0,1239.4,'#ffe07a'),('Multipotent',['the cells of','their own tissue'],1242.0,1243.3,'#b9ffdf'),('Unipotent',['one single','cell type'],1245.6,1246.8,'#ffa3d8')]
def h3(st,t):
    st.cam(0,0,1); bgd(st,PLUM); g=eio(t,1227.6,1230.2,2); wedge(st,-790,-450,450,95,14,g) if t>1227.4 else None
    if t<1231: 
        o=1-ss(t,1230.2,1230.9); cluster(st,120,-60,62,30,t,STEM,yaw=t*.25,op=o*ss(t,1223.6,1224.6)); return
    f=[(ss(t,l[2],l[2]+.4),max(.01,back(t,l[2],l[2]+.7))) for l in LV]
    o,q=f[0]; [zona(st,-560,RY[0],104*q,t,o),cell(st,-560,RY[0],74*q,t,STEM,seed=2,op=o,organ=False)] if o>0 else None
    o,q=f[1]; cluster(st,-560,RY[1],30*q,14,t,REST,yaw=t*.3,op=o) if o>0 else None
    o,q=f[2]; [fibro(st,-560+dx,RY[2]+dy,.85*q,a,t,op=o,seed=i,mat=PROG) for i,(dx,dy,a) in enumerate(((0,-34,.2),(-24,16,-.3),(34,48,.5)))] if o>0 else None
    o,q=f[3]; diamond(st,-560,RY[3],50*q,t,op=o) if o>0 else None
def o3(st,t):
    T(st,'Ordered by potency',960,960,130,t,1227.4,1230.6,w=650); b=1248.5
    for i,(n,sub,a,a2,c) in enumerate(LV): y=RY[i]+540; T(st,n,560,y+30,112,t,a,b,anchor='l',w=660,col=c); [S_(st,l,1240,y-8+k*58,46,t,a2+k*(1.9 if i==0 else .3),b,w=500) for k,l in enumerate(sub)]
def h4(st,t):
    st.cam(0,0,1); bgd(st,PLUM); st.line([(0,-420+j*42,2.4,math.sin(j/20*math.pi)) for j in range(21)],'#ffd9c0',inten=.4,halo=.1,halor=22); e=ss(t,1253.0,1254.0); n=ss(t,1255.6,1256.2)
    blast(st,-480,-70,215,t,1,yaw=t*.2,hotT=.55*e,hotI=.3); cluster(st,480+215*.47*math.cos(-2.2),-70+215*.47*math.sin(-2.2),215*.155,14,t,STEM,yaw=t*.1,hot=.3,seed=3); [st.body([('b',0,0,0,0,27,14,0,12)],TRO,at=(480+215*math.cos(TAU*i/26),-70+215*math.sin(TAU*i/26)),ang=TAU*i/26+1.57,op=.22,shade=.6) for i in range(26)]; cross(st,480+165,-70+150,52,eo(t,1255.7,1256.3),w=15)
def o4(st,t):
    b=1256.8; tagline(st,t,'warn',['The difference: outside the embryo'],1249.2,b,x=960,y=1010,size=88,at=[1250.6]); T(st,'Totipotent',480,130,96,t,1251.8,b,w=660,col='#ffc79a'); T(st,'Pluripotent',1440,130,96,t,1255.4,b,w=660,col='#ffe07a')
# ---- Figure 1 del artículo
N1={'Z':(0,-430,46),'E':(0,-272,62),'EC':(-430,-105,44),'ME':(40,-105,44),'EN':(420,-105,44),'NE':(-430,45,42),'NT':(-650,205,46),'NC':(-215,205,44),'NSC':(-650,375,44),'DP':(-215,375,48),'MSC':(110,140,40),'FB':(330,330,44),'IP':(740,-272,56)}
TN={'Z':1259.5,'E':1260.8,'EC':1264.4,'ME':1264.7,'EN':1265.0,'NE':1265.8,'NT':1266.6,'NC':1267.7,'NSC':1269.4,'DP':1271.0,'MSC':1264.9,'FB':1281.4,'IP':1284.0}
LN=[('Z','E'),('E','EC'),('E','ME'),('E','EN'),('EC','NE'),('NE','NT'),('NE','NC'),('NT','NSC'),('NC','DP'),('ME','MSC'),('MSC','FB')]
NM={'Z':'Zygote','E':'ES cells','EC':'Ectoderm','ME':'Mesoderm','EN':'Endoderm','NT':'Neural tube','NC':'Neural crest','NSC':'Neural stem cells','DP':'Dental pulp stem cells','FB':'Fibroblast','IP':'iPSC'}
def layer(st,x,y,r,t,m,op=1.): [st.body([('b',0,0,0,0,r*.42,r*.52,0,r*.24)],m,at=(x+(i-1.5)*r*.88,y),op=op,scl=r,seed=i) for i in range(4)]; [st.body([('e',0,0,0,0,r*.17,r*.17,0)],NUC,at=(x+(i-1.5)*r*.88,y),op=op,scl=r*.3) for i in range(4)]
def ntube(st,x,y,r,t,op=1.,crest=0.):
    n=16; [st.body([('b',0,0,0,0,r*.34,r*.19,0,r*.12)],ECT,at=(x+r*.72*math.cos(TAU*i/n),y+r*.86*math.sin(TAU*i/n)),ang=math.atan2(math.sin(TAU*i/n)*.86,math.cos(TAU*i/n)*.72),op=op,scl=r*.5,seed=i) for i in range(n)]
    if crest>0: [st.body([('e',0,0,0,0,r*.17,r*.14,0)],MES,at=(x+sg*r*(.35+.35*i+.05*math.sin(t+i)),y-r*(1.18-.20*i)),op=op*crest,scl=r*.3,emis=.3) for sg in (-1,1) for i in range(4)]
def tree8(st,t,full=False,s=1.,X=0,Y=0,rep=True):
    g=lambda n:1. if full else eio(t,TN[n],TN[n]+.8,2); P=lambda n:(X+N1[n][0]*s,Y+N1[n][1]*s)
    for a,b in LN:
        e=g(b); p,q=P(a),P(b); arrow(st,p,q,e,'#bfb0d4',w=4.5*s,ra=N1[a][2]*1.25*s,rb=N1[b][2]*1.35*s,inten=.6,head=15*s) if e>0 else None
    ln=['Z','E','EC','NE','NC','DP']; pk=[]
    for a,b in zip(ln,ln[1:]):
        e=g(b); p,q=P(a),P(b); pk+=[(lerp(p[0],q[0],u/8*e),lerp(p[1],q[1],u/8*e)) for u in range(9)] if e>0 else []
    if len(pk)>1: st.line(pk,'#ff2f92',w=10*s,inten=1.1,halo=.28,halor=16*s,alpha=.8)
    for n,(x0,y0,r) in N1.items():
        if n=='IP' and not rep: continue
        o=ss(g(n),.3,1); 
        if o<=0: continue
        x,y=P(n); r*=s*lerp(.6,1,o)
        if n=='Z': zona(st,x,y,r*1.35,t,o); cell(st,x,y,r,t,STEM,seed=2,op=o,organ=False)
        elif n=='E': blast(st,x,y,r,t,o,yaw=t*.2)
        elif n in('EC','ME','EN'): layer(st,x,y,r,t,{'EC':ECT,'ME':MES,'EN':END}[n],o)
        elif n=='NE': layer(st,x,y,r*.85,t,ECT,o)
        elif n=='NT': ntube(st,x,y,r*1.15,t,o)
        elif n=='NC': [st.body([('c',0,6*s,-20*s,0,5*s,0,0,12*s),('c',0,6*s,0,0,12*s,20*s,0,5*s)],MES,at=(x+dx*s,y+dy*s),ang=a,op=o,scl=40*s) for dx,dy,a in ((-30,-14,.2),(24,-20,-.3),(-6,18,.1),(38,16,.4))]
        elif n=='NSC': cell(st,x,y,r,t,M(**{**STEM,'deep':'#10306a','base':'#6fb4ff','rim':'#dff0ff'}),seed=6,op=o,organ=False)
        elif n=='DP': cell(st,x,y,r,t,STEM,seed=2,op=o,organ=False,emis=.2); ring(st,x,y,r*1.35,PK,op=o)
        elif n=='MSC': fibro(st,x,y,.62*s,.3,t,op=o,seed=2,mat=PROG)
        elif n=='FB': fibro(st,x,y,1.0*s,-.25,t,op=o,seed=4)
        elif n=='IP': cluster(st,x,y,r*.36,14,t,STEM,yaw=t*.4,op=o,hot=.25)
def h5(st,t):
    c=keys(t,[(1257,0,-150,1.15),(1261,0,-200,1.2),(1265.5,-100,-40,1.05),(1269,-180,60,1.10),(1272.2,-180,70,1.10),(1274.5,0,-10,.98),(1286.5,0,-10,.98)]); st.cam(*c); bgd(st,DARK); wedge(st,-865,-450,450,60,8,1,op=.9*ss(t,1257.2,1258)) ; tree8(st,t)
    r=eio(t,1281.8,1284.6,2)
    if r>0:
        K=[(395,330),(740,330),(740,-190)]; d=[345,520]; tot=sum(d)*r; 
        for (a,b),l in zip(zip(K,K[1:]),d):
            f=clamp(tot/l); tot-=l; m=int(l/46*f)
            for i in range(m): u0=i*46/l; u1=u0+26/l; st.line([(lerp(a[0],b[0],u0),lerp(a[1],b[1],u0)),(lerp(a[0],b[0],u1),lerp(a[1],b[1],u1))],'#ff4a4a',w=7,inten=1,halo=.15,halor=12,alpha=.7)
            if tot<=0: break
    for i,(n,a) in enumerate((('OCT4',1276.1),('SOX2',1277.3),('KLF4',1278.5),('MYC',1279.8))): g=back(t,a,a+.6); u=eio(t,1282+i*.2,1283.6+i*.2,2); mol(st,600+(i%2)*0,-20+i*92,30*max(g,.01),('#ffb52a','#5fd0ff','#7ff06a','#ff7ab8')[i],t,seed=i+3,op=ss(t,a,a+.3)) if g>.02 else None
def o5(st,t):
    b=1285.8
    for n,l in NM.items():
        if t<TN[n]+.2: continue
        x,y,r=N1[n]; p=st.P(x,y+(r*1.35 if n not in('EC','ME','EN') else r*.8)); X,Y_=p[0]/st.k,p[1]/st.k
        if n in('Z','E'): p=st.P(x+r*1.4,y); S_(st,l,p[0]/st.k+16,p[1]/st.k+12,42,t,TN[n]+.2,b)
        elif n in('EC','ME','EN'): p=st.P(x+{'EC':-50,'ME':112,'EN':52}[n],y-r*.95); S_(st,l,p[0]/st.k,p[1]/st.k-8,40,t,TN[n]+.2,b,anchor='m')
        elif n=='IP': p=st.P(x-r*1.5,y); S_(st,l,p[0]/st.k-10,p[1]/st.k+12,42,t,TN[n]+.2,b,anchor='r',col='#ffb0a8')
        elif n in('NT','NC'): p=st.P(x+r*1.5,y); S_(st,l,p[0]/st.k+10,p[1]/st.k+12,42,t,TN[n]+.2,b)
        else: S_(st,l,X,Y_+44,40 if n!='DP' else 42,t,TN[n]+.2,b,anchor='m',col=IV if n not in('DP','IP') else ('#ffb0d4' if n=='DP' else '#ffb0a8'))
    if t>1272: T(st,'The way back',1640,120,84,t,1273.2,b,w=650,col='#ffb0a8')
    for i,(n,a) in enumerate((('OCT4',1276.2),('SOX2',1277.4),('KLF4',1278.6),('MYC',1279.9))): p=st.P(552,-20+i*92); S_(st,n,p[0]/st.k,p[1]/st.k+14,42,t,a,b,anchor='r')
def h6(st,t):
    c=keys(t,[(1286,0,0,.98),(1291.5,0,-20,1.0),(1294.5,0,-60,1.3),(1296.6,-60,130,1.55),(1298.2,-60,130,1.55)]); st.cam(*c); bgd(st,TEAL); T0={'bone':1286.6,'gum':1286.9,'lig':1287.2,'cem':1287.4,'enamel':1287.7,'dentine':1288.1,'pulp':1288.7}
    tooth(st,0,0,1.08,t,g=lambda n:ss(t,T0[n],T0[n]+.7),niche=ss(t,1290,1291),cells=ss(t,1290,1291))
def o6(st,t):
    b=1294.0; k=dict(size=50,plate=.5); label(st,'Enamel',170,-260,200,-60,t,1288.0,b,**k); label(st,'Dentine',-150,-150,-250,-90,t,1288.5,b,**k); label(st,'Gum',330,-20,190,-20,t,1287.4,b,**k); label(st,'Alveolar bone',-300,240,-160,60,t,1287.0,b,**k); label(st,'Dental pulp',20,-110,430,90 if 0 else -20,t,1289.2,b,acc='#ffb0a0',size=50,plate=.5) if 0 else None
    label(st,'Stem cells',60,-105,330,-150,t,1293.9,1295.4,size=56,acc='#ffc79a',plate=.6,sub='in the dental pulp'); label(st,'Root canal',-110,200,-190,-120,t,1296.1,1297.6,size=60,acc='#ffc79a',plate=.6)
def h7(st,t):
    st.cam(0,0,1); bgd(st,PLUM); st.line([(0,-420+j*42,2.4,math.sin(j/20*math.pi)) for j in range(21)],'#ffd9c0',inten=.4,halo=.1,halor=22); o=ss(t,1298.6,1299.4)
    bone(st,-690,-60,.52,t,ang=.2,op=o); [fibro(st,-360+dx,-60+dy,1.05*max(.01,back(t,1300.6+i*.2,1301.3+i*.2)),a,t,op=ss(t,1300.6+i*.2,1301+i*.2),seed=i,mat=PROG) for i,(dx,dy,a) in enumerate(((0,-110,.3),(-70,0,-.2),(60,30,.6),(-10,130,.1)))]
    o=ss(t,1304.9,1305.7); tooth(st,240,-60,.62,t,op=o,tissue=False) if o>0 else None; e=eio(t,1307.6,1309.8,2)
    if e>0: P=[(240+j/20*430*e,-120-120*math.sin(j/20*math.pi*e)) for j in range(21)]; st.line(P,'#ff2f92',w=12,inten=1.2,halo=.3,halor=18,alpha=.8); ntube(st,700,-60,110,t,ss(t,1308.8,1309.6),crest=ss(t,1309.6,1310.4))
def o7(st,t):
    b=1310.9; T(st,'Mesenchymal',480,830,92,t,1302.0,b,w=650,col='#b9ffdf'); S_(st,'most studied, easy to obtain',480,905,50,t,1303.3,b,anchor='m'); T(st,'Dental pulp',1440,830,92,t,1305.0,b,w=650,col='#ffc79a'); S_(st,'shares its origin with the nervous system',1440,905,46,t,1307.6,b,anchor='m'); S_(st,'neural crest',1660,680,50,t,1309.9,b,anchor='m',col='#ffb0d4')
QD=[(-640,-250,1319.2),(640,-250,1321.6),(-640,230,1322.8),(640,230,1324.2)]
def h8(st,t):
    st.cam(0,0,1); bgd(st,DARK); hl=ss(t,1319.4,1325.5); brain(st,0,-10,1.0,t,dmg=1,heal=hl); C=(222,45)
    for i in range(7): e=eio(t,1311.8+i*.15,1313.6+i*.15,2); x,y=lerp(500,C[0]+46*math.cos(i*2.4)*math.sqrt(i/3),e),lerp(-520,C[1]+58*math.sin(i*2.4)*math.sqrt(i/3),e); cell(st,x,y,21,t,STEM,seed=i,op=ss(e,0,.2),organ=False,emis=.3)
    s_=ss(t,1314.4,1315.2)
    if s_>0: st.dots([(C[0]+d*math.cos(a),C[1]+d*math.sin(a),7,.4,*_c(('#ffd27d','#7ff0b8','#ff9ccb')[i%3]),s_*math.sin(u*math.pi)**.6,1) for i in range(84) for a in [TAU*h1(i,2)] for u in [(t*.35+h1(i,3))%1] for d in [30+190*u]])
    for k,(x,y,a) in enumerate(QD):
        g=max(.01,back(t,a-.3,a+.4)); o=ss(t,a-.3,a); 
        if o<=0: continue
        ring(st,x,y,132*g,'#d9b8ff',op=o,w=4)
        if k==0:
            for i in range(5):
                a0=-1.57+(i-2)*.62; e=eio(t,a+i*.12,a+1.4+i*.12,2); P=[(x+(8*math.sin(u*7+i)+105*u*math.cos(a0))*1.0,y+95-190*u*(.6+.4*math.sin(-a0)),11-7*u) for u in [j/12*e for j in range(13)]]; st.line(P,'#ff3a48',inten=.95*o,halo=.08,halor=9,alpha=.9*o)
        elif k==1: wbc(st,x,y,76,t*.4,3,o); ring(st,x,y,100,GR,op=o*ss(t,a+.5,a+1),w=6)
        elif k==2: neuron(st,x,y+6,.78,t,1,axon=False,op=o); ring(st,x,y,112+5*math.sin(t*3),'#ffe07a',op=o*ss(t,a+.3,a+.9),w=8,halo=.25)
        else: 
            neuron(st,x-62,y-22,.52,t,1,axon=False,op=o,seed=2); neuron(st,x+62,y+26,.52,t,1,axon=False,op=o,seed=6); e=ss(t,a+.3,a+1.2); [st.line([(x-46+92*u,y-16+36*u+18*math.sin(u*3.14)*(1 if i%2 else -1)*(1+i*.4)) for u in [j/8*e for j in range(9)]],GO,w=5,inten=1.1*o*(.6+.4*math.sin(t*6+i)),halo=.15,halor=9,alpha=.6) for i in range(4)] if e>0 else None
def o8(st,t):
    b=1326.0; T(st,'They secrete growth factors',960,1010,100,t,1314.6,1318.4,w=650)
    for (x,y,a),n in zip(QD,('New vessels','Calmer immunity','Protected neurons','More plasticity')): T(st,n,960+x*1.0,540+y+208,66,t,a,b,w=650)
def h9(st,t):
    st.cam(0,-20,1); bgd(st,TEAL); tooth(st,-600,-100,.68,t,tissue=False,niche=1); e=eio(t,1331.6,1334.6,2); P=[(-600+j/30*1130*e,-110-250*math.sin(j/30*math.pi*e)) for j in range(31)]; brain(st,560,-50,.92,t,dmg=1,heal=ss(t,1334.4,1336.2)); 
    if e>0: st.line(P,'#ff2f92',w=13,inten=1.2,halo=.32,halor=20,alpha=.85); st.dots([(*P[-1],15,5,3,1.2,2.2,1-ss(e,.95,1),0)])
def o9(st,t): tagline(st,t,'key',['Closer to the neural lineage,','better candidates'],1327.0,1336.4,x=960,y=1030,size=92,at=[1331.8,1335.0])
SC=[(1190.3,c16_7.g13,c16_7.o13),(1205.4,h1_,o1),(1210.7,h2,o2),(1223.4,h3,o3),(1248.8,h4,o4),(1257.2,h5,o5),(1286.2,h6,o6),(1297.8,h7,o7),(1311.2,h8,o8),(1326.5,h9,o9)]
render=play(SC)
