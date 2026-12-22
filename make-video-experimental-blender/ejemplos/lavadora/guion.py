# guion.py — textos (inglés) y transiciones de la lavadora, atados a la voz. Se ejecuta dentro de rotula.py
import estado as es
FUENTES=dict(A=os.environ.get('SA','rA'),B=os.environ.get('SB','rB'),C=os.environ.get('SC','rC'))
tq,t2,tb,W19=es.tq,es.t2,es.tb,V(19)
PISTA=[(0,tq,'A'),(tq,W19-.02,'B'),(W19-.02,tb,'C'),(tb,t2+1.25,'B'),(t2+1.25,150,'A')]
def compone(t,f,im,d,k):
    if tq<=t<tq+2.7:
        fa=Fu['A'].cerca(int(tq*30)); A_,_=Fu['A'](fa); cap=compone.c if hasattr(compone,'c') else capas_(Fu['A'],fa); compone.c=cap
        p=[float(lerp(-.05,1.05,ss(t,tq+.05+i*.30,tq+1.05+i*.36))) for i in (0,1,2)]; I=franjas([A_,cap[2],cap[1],cap[0]],p); a=1-ss(t,tq+1.75,tq+2.35); o=panel(im,I,d['panel'],float(a),float(1-ss(t,tq+2.2,tq+2.65))); return o,d
    if t2<=t<t2+1.25:
        A_,_=Fu['A'](f); cap=capas_(Fu['A'],f)
        p=[float(lerp(-.05,1.05,ss(t,t2+i*.12,t2+.80+i*.15))) for i in (0,1,2)]; return franjas([im,cap[0],cap[1],A_],p),d
    if W19-.17<=t<W19-.02: return mez(im,Fu['C'](f)[0],float(ss(t,W19-.17,W19-.02))),d
    if tb-.13<=t<tb: return mez(im,Fu['B'](f)[0],float(ss(t,tb-.13,tb))),d
    return im,d
M=lambda n: f'{int(round(n)):,}'
def textos(st,t,d):
    w=lambda s,p=None,n=0: V(s,p,n); e=lambda k:d.get(k,[960,540,1])
    if t<tq:
        banda_(st,640,1080,.62*float(ss(t,.3,.9)*(1-ss(t,tq-.5,tq))))
        tit(st,t,'How a washing machine works',.6,2.2,y=975,size=92,fx='membrane',out='melt')
        dato(st,t,3.0,w(2)-.15,M(es.rpm(t)),'RPM','DRUM SPEED')
        dato(st,t,w(1,'cien'),w(2)-.1,M(es.rpm(t)*2*np.pi/60*es.R*3.6),'km/h','DRUM EDGE',x=760); dato(st,t,w(1,'cuatrocientas')-.2,w(2)-.05,M(es.ge(t)),'× gravity','FORCE ON THE CLOTHES',x=1290)
        tit(st,t,'Why doesn’t it walk away?',w(2)+.1,tq-.25,y=975,size=96,fx='focus')
    elif t<w(9):
        eti(st,t,'Tub',e('cuba'),150,-120,w(5,'cuba')-.15,w(7)-.15,'stands still, holds the water'); eti(st,t,'Drum',e('tambor'),-190,-110,w(7,'adentro'),w(7,'agujeros')-.5,'spins with the clothes'); eti(st,t,'Holes',e('agujero'),-200,-120,w(7,'agujeros')-.15,w(8)-.1,'let the water through'); eti(st,t,'3 lifters',e('aleta'),230,-230,w(8,'aletas')-.1,w(8)+2.05,'raise the clothes',fija=(1575,190))
    elif t<w(14):
        eti(st,t,'Inlet valve',e('valvula'),210,-130,w(9,'válvula')-.1,w(10,'agua')+.5,'opens',acc=AC); eti(st,t,'Detergent',e('cajon'),260,-150,w(10,'arrastra'),w(10,'cae')-.1,'swept along by the water',acc=AC2)
        dato(st,t,w(11),w(13)+.2,'%.0f'%es.litros(t),'L','WATER IN THE TUB',acc=AC2,y=950); eti(st,t,'Heater',e('resis'),270,150,w(13,'resistencia')-.15,w(14)-.15,'warms it to 40 °C')
    elif t<W19:
        dato(st,t,w(14,'cuarenta')-.1,w(17)-.2,M(es.rpm(t)),'RPM','SLOW ROTATION',y=950); eti(st,t,'Lifters',e('aleta'),240,-60,w(15,'aletas')-.1,w(15,'alta')-.4,'carry the clothes up',fija=(1510,330)) if e('aleta')[0]>0 else None
        tit(st,t,'Gravity wins',w(15,'gravedad'),w(16,'estrella')+.2,x=1810,y=230,size=96,anchor='r',fx='drop',out='fall'); banda_(st,700,1080,.55*float(ss(t,w(17),w(17)+.5)*(1-ss(t,W19-.6,W19-.1)))); tit(st,t,'It doesn’t rub the clothes.',w(17,'idea'),w(18,'deja')-.15,y=960,size=92); tit(st,t,'It drops them.',w(18,'deja'),W19-.45,y=970,size=124,fx='drop',out='fall')
    elif t<tb:
        eti(st,t,'Grease stain',e('grasa'),220,-170,w(19,'través'),w(20,'química'),'stuck to the fibers'); eti(st,t,'Head',e('cabeza'),-230,-120,w(21,'cabeza')-.1,w(22)-.2,'loves water',acc=AC2); eti(st,t,'Tail',e('cola'),230,-170,w(21,'cola')-.1,w(22)-.2,'seeks grease')
        tit(st,t,'Surround. Lift. Rinse.',w(22,'rodean')-.1,tb-.35,y=985,size=88,acc=AC2)
    elif t<w(24): eti(st,t,'Drain pump',e('bomba'),260,120,w(23,'bomba')-.1,w(23,'llega')+.3,'pushes the dirty water out')
    elif t<w(27):
        eti(st,t,'Motor',e('motor'),-260,60,w(24,'motor')-.1,w(24,'correa')+.4,None); eti(st,t,'Drum pulley',[e('polea')[0]-230,e('polea')[1]+200,1],-250,60,w(25,'vueltas')-.1,w(26)-.1,None); tit(st,t,'12 : 1',w(25,'doce')-.05,w(26)-.1,x=110,y=230,size=150,anchor='l',fx='slam',out='evaporate'); sub(st,t,'motor turns per drum turn',w(25,'vueltas'),w(26)-.1,x=114,y=300,anchor='l'); dato(st,t,w(26)-.05,w(27)+.1,M(es.rpm(t)*12),'RPM','MOTOR',y=950); 
    elif t<w(33):
        c='#ff9a3a'; dato(st,t,w(27)+.1,w(30,'nada')-.4,M(es.rpm(t)),'RPM','DRUM SPEED',y=950); tit(st,t,'Above 60 RPM, nothing falls',w(28,'sesenta')-.1,w(29,'pared')+.7,y=170,size=88,fx='slam',out='through')
        dato(st,t,w(30,'doscientas'),w(30,'nada')-.4,M(es.ge(t)),'× gravity','AT THE WALL',x=1330,y=950); num(st,'SLOW MOTION ×0.02',110,1046,32,float(ss(t,es.tmil+2.4,es.tmil+2.8)*(1-ss(t,w(33)-.3,w(33)))),'#dfeaf0',600,tab=False)
        eti(st,t,'Water escapes',e('hueco'),-420,250,w(30,'escapa')-.1,w(31)-.15,'straight out through the holes',acc=AC2); tit(st,t,'The clothes stay. The water leaves.',w(31,'ropa'),w(33)-.3,y=930,size=78,acc=AC2)
    elif t<w(36):
        tit(st,t,'Imbalance',w(34,'desequilibrio')-.1,w(35)-.05,x=110,y=240,size=150,anchor='l',fx='slam',out='evaporate'); eti(st,t,'300 g',e('bulto'),-300 if e('bulto')[0]<960 else 300,-60,w(35)+.1,w(35,'tiran')-.1,'badly spread out',fija=(1400,270)); dato(st,t,w(35,'ciento')-.1,w(36)-.1,M(es.KGF*float(eo(t,w(35,'ciento')-.1,w(35,'kilos')))),'kg','PULLS LIKE',x=110,y=950); dato(st,t,w(35,'veinte')-.1,w(36)-.1,'20','times per second','',x=1330,y=950,size=120); num(st,'SLOW MOTION ×0.02',110,1046,32,float(ss(t,w(33)+.3,w(33)+.7)*(1-ss(t,w(36)-.3,w(36)))),'#dfeaf0',600,tab=False)
    elif t<es.tapo:
        eti(st,t,'Springs',e('resorte'),230,-150,w(37,'resortes')-.2,w(37,'apoya')+.35,'hold the tub'); eti(st,t,'Dampers',e('amort'),280,130,w(37,'amortiguadores')-.15,w(37,'carga')+.25,'absorb the motion',acc=AC2); eti(st,t,'Concrete block',e('bloque'),260,-150,w(37,'bloque')-.1,es.tapo-.15,'over 20 kg')
    elif t<es.tfin:
        tit(st,t,'Resist',w(38,'resiste')-.1,w(38,'resortes')-.2,x=110,y=930,size=130,anchor='l',fx='slam'); tit(st,t,'Give',w(38,'ceden')-.15,w(38,'amortiguadores')-.1,x=110,y=930,size=130,anchor='l',fx='drop'); tit(st,t,'Absorb',w(38,'tragan')-.15,es.tfin-.2,x=110,y=930,size=130,anchor='l',acc=AC2); num(st,'MOTION ×8',110,1046,32,float(ss(t,es.tapo+.2,es.tapo+.6)*(1-ss(t,es.tfin-.3,es.tfin))),'#dfeaf0',600,tab=False)
    elif t<t2:
        banda_(st,700,1080,.5*float(ss(t,w(39),w(39)+.5)*(1-ss(t,t2-.8,t2-.2)))); tit(st,t,'Not force. Balance.',w(39,'secreto'),w(40)-.75,y=975,size=112); [tit(st,t,x,a,t2-.45,x=X,y=975,size=92) for x,a,X in (('Lift',w(40,'levantar'),480),('Drop',w(40,'dejar'),960),('Spin',w(40,'hacer'),1440))]
