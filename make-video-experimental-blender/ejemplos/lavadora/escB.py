"""escB.py — parte de estudio: 14,8-64,3 s y 80,4-144,5 s. Cada toma: ventana, cámara y qué se resalta, atado a la palabra."""
import sys,os; _a=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("MEC",os.path.join(_a,"..","..","mec")),_a]
from lavadora import *; from tomas import CA,CZ
L=Lav(); estudio((0,0,.45),.62,k=.8,hdri=.3); PI=suelo(3.0)
W=lambda s,p=None,n=0: V(s,p,n)
X0=tq; te=W(4,'dos'); t9=W(9,'válvula'); tcub=W(5,'afuera'); ttam=W(7,'adentro'); tag=W(7,'agujeros'); tal=W(8,'aletas'); taj=W(8)+1.9
TOMA=[  # (t0, Cam)
 (X0,  Cam([(X0,*CA[-1][1:]),(X0+1.7,(-.95,-1.75,.92),(0,0,.45),None,42,5.6),(te-.2,(-1.30,-1.72,1.02),(0,-.02,.46),None,42,5.6),(tcub+1.2,(-1.62,-1.55,1.0),(0,-.06,.45),(0,.15,.45),42,7),(ttam+1,(-1.42,-1.72,.92),(0,-.12,.45),(0,-.55,.47),42,7),(tal,(-1.05,-1.75,.86),(0,-.30,.46),(0,-.65,.47),46,7),(taj+.4,(-.85,-1.75,.85),(0,-.2,.46),(0,-.6,.47),44,7)])),
 (W(9),Cam([(W(9),(-.74,.86,1.02),(-.18,.17,.775),(-.20,.25,.785),52,4),(t9+1.2,(-.70,.62,1.04),(-.19,.12,.785),(-.20,.23,.785),52,4),(W(10,'cajón'),(-.80,-.55,1.22),(-.19,-.08,.77),(-.192,-.10,.78),54,4),(W(10,'detergente'),(-.68,-.80,1.18),(-.19,-.17,.76),(-.20,-.17,.765),56,4),(tc-.2,(-.86,-1.02,.86),(-.13,-.10,.60),(-.15,-.10,.68),48,5),(W(11),(-.80,-1.42,.66),(-.02,-.02,.42),(-.05,-.15,.4),44,6),(tl,(-.66,-1.38,.50),(0,0,.37),(0,-.2,.33),46,6),(W(13)+.5,(-.50,-1.02,.33),(0,-.02,.27),(-.02,-.16,.215),52,5),(W(14),(-.34,-.92,.30),(0,-.02,.255),(0,-.16,.215),52,5)])),
 (W(14),Cam([(W(14),(-.42,-1.62,.66),(0,-.02,.47),(0,-.12,.47),46,6),(W(15,'alta'),(-.12,-1.50,.60),(0,-.02,.475),(0,-.12,.5),46,6),(W(16,'agua'),(.20,-1.48,.52),(0,-.02,.46),(0,-.1,.4),46,6),(W(18),(.10,-1.36,.50),(0,-.02,.47),(0,-.1,.45),46,6),(W(19)+.2,(-.10,-1.30,.52),(0,-.02,.47),(0,-.1,.45),50,6)])),
 (tb, Cam([(tb,(-.80,-.98,.36),(-.08,-.12,.17),(-.13,-.18,.09),50,4.5),(tb+2.0,(-.70,-.98,.30),(-.10,-.12,.14),(-.13,-.18,.08),52,4.5),(W(24),(-1.05,-.92,.55),(-.13,.02,.30),(-.2,-.1,.2),44,5)])),
 (W(24),Cam([(W(24),(.78,1.42,.46),(.20,.2,.29),(.10,.2,.12),46,5),(W(24,'correa'),(.60,1.50,.52),(.24,.2,.34),(.05,.21,.3),46,6),(W(25,'tambor'),(.36,1.50,.58),(.26,.2,.38),(0,.21,.4),44,6),(tac-.3,(.20,1.46,.54),(.26,.2,.37),(.03,.21,.35),44,6),(W(27)+.1,(.02,1.44,.50),(.17,.2,.36),(.03,.21,.34),46,6)])),
 (W(27),Cam([(W(27),(.36,-1.46,.58),(0,-.02,.47),(0,-.12,.5),46,6),(t60,(.10,-1.38,.54),(0,-.02,.475),(0,-.12,.55),46,6),(tpeg,(-.12,-1.30,.55),(0,-.02,.475),(0,-.1,.6),47,6),(tmil+1.2,(-.02,-1.18,.58),(.02,-.02,.49),(.05,-.12,.62),48,7),(W(30,'sujeta',1),(.21,-.82,.70),(.165,-.10,.645),(.17,-.165,.645),62,6),(W(30,'agujeros')+.4,(.245,-.70,.700),(.178,-.10,.645),(.18,-.165,.645),68,6),(W(33),(.20,-.78,.72),(.150,-.10,.665),(.15,-.165,.66),64,6)])),
 (W(33),Cam([(W(33),(-.36,-2.32,.62),(0,0,.45),(0,-.2,.5),42,6),(W(35,'tiran'),(-.06,-2.26,.58),(0,0,.45),(0,-.15,.5),42,6),(W(36),(.27,-2.20,.60),(0,0,.45),(0,-.15,.5),44,6)])),
 (W(36),Cam([(W(36),(-1.30,-1.42,.86),(0,0,.45),None,44,6),(W(37,'resortes')+.1,(-1.00,-.86,1.05),(-.10,0,.66),(-.23,-.07,.72),48,4.5),(W(37,'apoya')-.1,(-1.00,-.88,.98),(-.10,0,.60),(-.23,-.07,.66),48,4.5),(W(37,'amortiguadores')+.05,(-1.02,-.98,.42),(-.10,0,.20),(-.22,-.08,.15),48,4.5),(W(37,'carga'),(-1.02,-1.02,.44),(-.10,0,.21),(-.22,-.08,.16),48,4.5),(W(37,'bloque')+.5,(-.92,-1.20,1.22),(0,.04,.72),(0,-.02,.78),46,5),(tapo,(-1.05,-1.45,.98),(0,.02,.52),(0,-.05,.6),42,6)])),
 (tapo,Cam([(tapo,(1.15,-1.40,.92),(0,.02,.50),(0,-.05,.6),42,6),(tapo+3.2,(1.05,-1.30,.70),(.02,.02,.46),(.1,-.05,.45),44,6),(tfin,(.90,-1.38,.52),(.02,.02,.40),(.1,-.05,.3),44,6)])),
 (tfin,Cam([(tfin,(1.55,-1.70,.95),(0,0,.44),None,42,6),(tfin+4.2,(.60,-2.20,.98),(0,0,.44),None,42,6),(t2-1.4,(-.35,-2.02,.84),(0,0,.46),None,42,5.6),(t2-.1,*CZ[0][1:])])),
 (t2-.1,Cam(CZ)),
]
_c=Cam(CA); _c(X0); _p,_R,_L=_c.P.copy(),_c.R.copy(),_c.L; _d=.95; PANEL=[_p+_R@np.array([x*18/_L*_d,y*18/_L*_d*9/16,-_d]) for x,y in ((-1,1),(1,1),(1,-1),(-1,-1))]
def frame(t):
    i=max(k for k,x in enumerate(TOMA) if x[0]<=t+1e-6 or k==0); ex=8. if tapo<=t<tfin else 1.
    e=pulso(t,te-.1,taj+.9,1.1) if t<30 else 0.
    L.pon(t,ex=ex,expl=e); TOMA[i][1](t); c=TOMA[i][1]
    if quieto(): return
    n=i; Z=dict(acento=0,ac2=0,fan=0,rim=0,malla=0,brillo=0,barr=0); q={o.name:dict(Z) for o in L.TODO}
    def s(G,**k):
        for o in (G if isinstance(G,(list,tuple)) else [G]): q[o.name].update(k)
    def ac(G,a,b,br=.12,k='acento',e=.3): v=pulso(t,a,b,e); [q[o.name].update({k:max(v,q[o.name][k]),'brillo':max(br*v,q[o.name]['brillo'])}) for o in (G if isinstance(G,(list,tuple)) else [G])]
    fin=t>=tfin; bar=9.
    if n==0: bar=float(lerp(.90,-.02,ss(X0+2.0,X0+3.55,t)))
    elif fin: bar=float(lerp(-.02,.90,ss(tfin+3.6,t2-.5,t)))
    if n==0 or fin: s(L.CAS,barr=1,bar=bar); fd=0. 
    else: s(L.CAS,fan=1)
    s([L.vid],fan=.82,rim=1.) if n==0 or fin else None
    ver(L.FIN,(n==0 and bar>.80) or (fin and bar>.84)); s(L.FUE,fan=0 if W(35)-.2<t<tfin else 1); ver(L.fle,W(35,'tiran')-.2<t<W(36))
    if W(35)-.2<t<tfin: s(L.bul,acento=.75)
    g=lambda G,f,r=.0: s(G,fan=f,rim=r)
    if n==0:
        k=float(ss(te-.5,te+.5,t)); g(L.RES+L.AMO+L.MOT+L.CON+L.BOM+L.ENT+L.MAN+L.LUG+L.ANC+[L.pol,L.marca,L.cor,L.motM,L.res,L.base,L.rod,L.chas,L.pol_],k); ac(L.CUBA,tcub-.1,W(7)-.1,.06); ac([L.tamF,L.tamB,L.tamS,L.arana],ttam-.1,tag-.6,.05); ac(L.tamS,tag-.35,tal-.1,.10); ac(L.alet,tal-.15,taj+.6,.22)
        if t>tal-.4: g([L.tamF],.0); g(L.tamS,float(ss(tal-.4,tal+.2,t))*.999,.55)
        P(L.pol_,fan=k)
    elif n==1:
        g(L.CUBA,1,.55); k=float(ss(tc-.6,tc+.4,t)); g([L.conF],1,.25); g(L.CON[:2],float(ss(W(10),W(10)+.8,t))*(1-float(ss(W(11),W(11)+.6,t))),.35); g([L.man,L.baj],1,.8); g(L.alet,k*.0); ac([L.val,L.valT],t9-.1,W(10,'agua')+.9,.25); ac(L.res,W(13,'resistencia')-.3,W(14)+.5,1.6*float(ss(W(13,'resistencia'),W(14)-.6,t))+.1); u=float(ss(W(13)-.2,W(13)+.7,t)); g(L.tamF,u,.45)
        if u>.01: g(L.tamS,u,.35); g(L.alet,u*.9,.4)
    elif n in (2,5,6):
        g(L.CUBA,1,.5); g(L.tamF,1,.32); g(L.conF,1,.22); g(L.ENT+L.MAN,0); g(L.chas,1,.45)
        if n==2: ac(L.alet,W(15,'aletas')-.1,W(15,'alta')+.3,.2)
        if n==5: k=float(ss(tmil+.9,tmil+2.2,t)); g(L.chas,1,.45*(1-k)); g(L.RES+[L.dep,L.baj,L.man,L.val,L.valT,L.pol_],k); g(L.tamF,1,.32*(1-k)); g(L.CUBA,1,.5+.35*k); ac(L.tamS,W(30,'agujeros')-.2,W(31)+.2,.12)
    elif n==3: g(L.CUBA,1,.55); g(L.man2,1,.8); g(L.man3,1,.7); g(L.bomT,1,.7); ac([L.bom,L.imp],W(23,'bomba')-.1,W(23,'sucia'),.2)
    elif n==4: ac(L.MOT,W(24,'motor')-.1,W(24,'correa')-.1,.15); ac(L.cor,W(24,'correa')-.05,W(25,'vueltas'),.12); ac(L.pol,W(25,'vueltas')-.05,tac+.2,.10); g(L.man3,1,.35)
    elif n==7: g(L.CUBA,1,.6); ac(L.RES,W(37,'cuelga')-.1,W(37,'apoya')+.2,.35); ac(L.AMO,W(37,'amortiguadores')-.25,W(37,'carga')+.3,.3,'ac2'); ac(L.CON,W(37,'bloque')-.15,tapo+.1,.10)
    elif n==8: g(L.CUBA,1,.6); ac(L.CON,W(38,'bloque')-.1,W(38,'resortes')-.1,.10); ac(L.RES,W(38,'resortes')-.1,W(38,'amortiguadores')-.1,.35); ac(L.AMO,W(38,'amortiguadores')-.1,tfin+.2,.3,'ac2')
    elif n>=9: f=1-float(ss(tfin+.2,tfin+1.2,t)); g(L.CUBA,f,.6) if f>.01 else None
    [P(o,**q[o.name]) for o in L.TODO]; PI['visible']=1.; ver(L.ropa,True)
    if q[L.pol_.name]['fan']>.35: ver(L.pol_,False)                       # 1.500 granos transparentes agotan los rebotes y salen negros
    r=lambda *p:c.pj(p); o=C0+L.d; Y=.34*e; th_=th(t)+fid
    return dict(toma=n,cuba=r(.24,.02+Y,.58),tambor=r(-.13,-.18-.5*e,.70),aleta=r(*(o+np.array([.215*math.cos(th(t)),-.15-.5*e,.215*math.sin(th(t))]))),agujero=r(-.18,-.05-.5*e,.62),valvula=r(-.20,.25,.80),cajon=r(-.21,-.18,.76),nivel=r(-.10,-.20,nivel(t)+.47),resis=r(.03,-.13,.215),bomba=r(-.135,-.18,.09),motor=r(.10,.10,.14),polea=r(-.08,YP,.55),motp=r(.10,YP,.115),bulto=r(*(o+np.array([(R-.04)*math.cos(th_),-.05,(R-.04)*math.sin(th_)]))),flecha=r(*(o+np.array([(R+.17)*math.cos(th_),-.02,(R+.17)*math.sin(th_)]))),resorte=r(-.24,-.075,.73),amort=r(-.225,-.08,.15),bloque=r(0,-.06,.78),centro=r(0,-.18,.47),hueco=r(.257*math.cos(.72),-.168,.47+.257*math.sin(.72)),panel=[c.pj(q) for q in PANEL],ojo=c.pj(_p))
if __name__=='__main__': run(frame,[(X0-.6 if 0 else X0,W(19)),(tb-.15,t2+1.3)])
