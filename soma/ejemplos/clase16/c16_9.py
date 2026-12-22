import numpy as np
from kit import *
from soma import _c
import c16_8,c16_7,c16_4
from c16_8 import tooth,brain
def i1(st,t):
    c=keys(t,[(1336.6,0,-440,3.6),(1338.6,0,-440,3.4),(1343.4,-0,0,.98),(1345,0,0,.98)]); st.cam(*c); bgd(st); fig1(st,t,0,0,1,None,line=eio(t,1341.4,1344.4,2),death=.98,halos=ss(t,1341,1342.5)*.6)
def o1(st,t): T(st,'From birth to death',960,1025,120,t,1341.6,1344.4,w=650) if 0 else None
def i2(st,t):
    c=keys(t,[(1344.5,-0,0,.98),(1347,-330,0,1.0),(1353.2,-330,10,1.0),(1356.6,-270,60,1.13)]); st.cam(*c); bgd(st); f=ss(t,1353.4,1354.6); fig1(st,t,0,0,1,None,line=1 if t<1346 else eio(t,1346.4,1352.8,1),halos=ss(t,1350.6,1351.6),death=.98 if t<1352.8 else ramp(t,1353.4,1356.6),dim=None if f<=0 else set('BDX'),pulse=1)
def o2(st,t):
    b=1353.2; tagline(st,t,'key',['A cell is born,','its fate narrows'],1345.2,b,x=130,y=560,size=100,anchor='l',at=[1348.6,1351.0]); 
    if t>1353: scrim(st,0,0,.88*ss(t,1353.2,1354)*(1-ss(t,1355.9,1356.5)),x0=1050,x1=250)
    T(st,'and dying',130,480,146,t,1353.6,1356.2,anchor='l',w=650); T(st,'is a fate too',130,640,146,t,1355.0,1356.2,anchor='l',w=650,col='#ffc4e2')
Q=[(1358.0,1361.4,['Which two properties','define a stem cell?'],0),(1361.4,1364.7,['Identical daughters:','why different fates?'],1),(1364.7,1367.4,['Where do gut stem','cells live?'],2),(1367.4,1371.7,['How long from','crypt to villus tip?'],3),(1371.7,1374.6,['No beta-catenin:','what about hair?'],4),(1374.6,1377.7,['Apoptosis','or necrosis?'],5),(1377.7,1381.7,['Fas ligand comes from outside:','why is it still apoptosis?'],6)]
def i3(st,t):
    st.cam(0,0,1); bgd(st,PLUM); i=max([k for k,q in enumerate(Q) if t>=q[0]],default=-1)
    if i<0: [ring(st,0,-40,(260+k*120)+20*math.sin(t*2+k),'#d9b8ff',op=.4*ss(t,1356.4,1357.2)) for k in range(3)]; return
    a,b=Q[i][:2]; st.alpha=ss(t,a,a+.35)*(1-ss(t,b-.3,b)); X,Y=560,-40; u=t-a
    if i==0: coat(st,X,Y,175,t,2); cell(st,X,Y,175,t,STEM,seed=2); curl(st,X,Y,175,eio(u,.4,1.6),side=1)
    elif i==1: s_=eio(u,.4,1.8); [cell(st,X+sg*lerp(120,185,s_),Y,122,t,STEM,seed=5) for sg in (-1,1)]
    elif i in(2,3): minivillus(st,X,Y,2.6,t); [ring(st,X,Y+165,95,GO,op=.8*(.6+.4*math.sin(t*4)),w=5)] if i==2 else arrow(st,(X+190,Y+190),(X+190,Y-250),eio(u,.4,2.6,2),'#eaff7a',w=9,head=30)
    elif i==4: switch(st,X,Y,1.25,t,1-eio(u,.5,1.1))
    elif i==5: c16_7.apop(st,X-165,Y-30,105,t,.5+.06*math.sin(t),TERM,seed=4) if 0 else apop(st,X-165,Y-30,105,t,.5+.06*math.sin(t),TERM,seed=4); c16_7.necro(st,X+185,Y-30,88,t,.55+.02*math.sin(t*2),TERM,seed=4)
    else: [st.body([('e',0,0,0,0,40,38,0)],TERM,at=(X+dx,Y-190+dy),scl=70,ac=.95,seed=k) for k,(dx,dy) in enumerate(((-32,14),(32,14),(0,-30)))]; arrow(st,(X,Y-190),(X,Y),eio(u,.4,1.2),'#ffc4e2',w=8,ra=85); apop(st,X,Y+130,115,t,ramp(u,1.2,4.2)*.62,TERM,seed=4)
    st.alpha=1
def o3(st,t):
    T(st,'Test yourself',960,560,190,t,1356.6,1357.7,w=660)
    for n,(a,b,L_,k) in enumerate(Q):
        if a<=t<=b+.4: sz=92 if k==6 else 112; T(st,'?',130,330,200,t,a,b-.35,anchor='l',w=680,col='#ff9e7a'); [T(st,l,130,500+j*sz*1.15,sz if twidth(l,sz,'d',650)<1080 else 74,t,a+.15+j*.45,b-.35,anchor='l',w=650) for j,l in enumerate(L_)]
D7=[('Self-renewal','stem cell niches',1384.4,1387.0,STEM),('Asymmetric division','stem cell niches',1385.7,1387.2,REST),('Potency','reprogramming',1387.8,1388.8,EPI),('Progenitor cell','hematopoiesis',1389.8,1391.2,PROG),('Beta-catenin','the Wnt pathway',1392.3,1393.5,GOB),('Terminal differentiation','epigenetics',1395.0,1396.4,TERM),('Apoptosis','Bcl-2 family and caspases',1397.8,1398.8,PAN)]
def i4(st,t):
    st.cam(0,0,1); bgd(st,PLUM,light=(-.3,0,3))
    for i,(n,to,a,b,m) in enumerate(D7):
        y=-410+i*137; on=ss(t,a,a+.5); cell(st,-820,y,44*(1+.12*on*math.exp(-3*max(0,t-a))),t,m,seed=i+3,op=back(t,1382+i*.1,1382.6+i*.1) if t<1383.5 else 1,organ=False,shade=lerp(.30,1,on),shadow=False); ring(st,-820,y,60,m['rim'],op=on*.8); arrow(st,(120,y),(250,y),eio(t,b-.4,b+.2),GO,w=6,head=20)
def o4(st,t):
    b=1401.1
    for i,(n,to,a,c,m) in enumerate(D7): y=130+i*137+22; S_(st,str(i+1),232,y,60,t,1382.3+i*.1,b,col=GO); T(st,n,300,y+4,78,t,a,b,anchor='l',w=650); S_(st,to,1240,y,47,t,c,b,w=600,col='#ffe6b8')
def i5(st,t):
    c=keys(t,[(1401.3,0,0,1.0),(1406.8,0,0,1.0),(1409.6,260,-40,.82),(1414,520,-70,.70)]); st.cam(*c); bgd(st,DARK,n=130); o=1-ss(t,1407.6,1409.2)
    if o>0: tooth(st,-560,20,.78,t,op=o*ss(t,1402.8,1403.6),tissue=False,niche=1) if t>1402.7 else None; brain(st,560,10,.95,t,op=o*ss(t,1405.2,1406.0),dmg=1,heal=ss(t,1405.8,1407.4)) if t>1405.1 else None
    e=eio(t,1404.4,1413.6,1); n=60; g=float(np.interp(t,[1404.2,1407.2,1413.6],[0,.54,1])); n=60; P=[(-560+u*2050,-40-230*math.sin(u*5.2)*(1-.35*u)-260*u*u,13*(1-.35*u),1) for u in [j/n*g for j in range(n+1)]]
    if g>.005: st.line(P,'#ff2f92',inten=1.25,halo=.34,halor=22,alpha=.85); hx,hy=P[-1][:2]; k=ss(t,1408.4,1409.6); ring(st,hx,hy,120,STEM['rim'],op=k*.7); cell(st,hx,hy,78*max(.05,k),t,STEM,seed=2,op=k,organ=True); st.dots([(hx,hy,18,8,3,1.2,2.2,1-k,0)])
    if t>1408: [cell(st,hx+dx,hy+dy,r,t,m,seed=i+4,op=.5*ss(t,1408.6+i*.3,1410+i*.3),blur=14,organ=False,shadow=False) for i,(dx,dy,r,m) in enumerate(((420,-250,60,REST),(640,120,90,PROG),(300,330,50,TERM),(820,-420,110,GOB)))]
def o5(st,t):
    scrim(st,640,1060,.55*ss(t,1407,1408)); T(st,'How far can we guide',960,850,140,t,1407.0,1412.9,w=660); T(st,'a cell’s fate?',960,1005,140,t,1408.7,1412.9,w=660,col=GO); S_(st,'from a tooth…',400,960,56,t,1403.6,1406.5,anchor='m'); S_(st,'…to a brain?',1520,960,56,t,1405.6,1406.7,anchor='m')
SC=[(1326.5,c16_8.h9,c16_8.o9),(1337.05,i1,o1),(1344.7,i2,o2),(1356.4,i3,o3),(1381.8,i4,o4),(1401.5,i5,o5)]
_r=play(SC)
def render(st,t): _r(st,t); st.fade=1-ss(t,1413.0,1413.62)
