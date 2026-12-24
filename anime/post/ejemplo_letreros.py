"""la actuacion de cada letrero de «Flores Carmesi». Mismo tamano, dibujo y sitio que antes; cambia el movimiento.
Regla: profesional, no llamativo. Arrancar y frenar suave, llegar una letra tras otra, tener peso, quedarse quieto para leerse, irse por una razon."""
from vivas import *
PT=[suelta(petalo,i,.6) for i in range(7)]; CZ=[suelta(ceniza,i,.8) for i in range(5)]
def vuela(c): return None if c is None else (P3(*c[:3],rx=c[3],ry=c[4],rz=c[5]),1.,0 if c[6] else 1)
def pop(t,T,D=.16): u=ramp(t,T,T+D); return eo(u,0,1,3)
# 1 · パッ  la flor se abre: las dos letras salen de su corazon como petalos y se despliegan
def pa(fr,t,mask):
    for i,(c,x,y) in enumerate((('パ',300,560),('ッ',800,500))):
        T=2.47+.05*i; S=pieza(c,330,grueso=8,seco=.55,cont=13,corre=5,tinta_=(28,10,150),gotas=1.2,cgotas=(28,10,150),sd=i); y-=119
        def pose(tt,T=T,x=x,y=y,i=i):
            if tt<T: return None
            u=eo(tt,T,T+.26,3.2); q=tt-T-.26; b=ramp(tt,2.88+.03*i,3.09); k=b*b; l=-1 if i==0 else 1
            return P3(lerp(540,x,u)+l*330*k,lerp(760,y,u)-420*k,.12+.88*u+.05*muelle(q,11,7)*(q>0)+.5*k,0,l*(100*(1-u)**1.3)+l*70*k,-l*22*(1-u)+l*18*k,py=0),1-ss(b,.55,1),0
        fr=actua(fr,t,[S],pose,mask=mask,sombra=.6,luz=1.)
    return fr
# 2 · 赤い花の祭り  cada letra baja del cielo como petalo en su silaba, se mece como farol y el viento se la lleva
TIT=[('赤',868,150+212*.88-76,212,6.70,'#ff3326')]+[(c,x,y,212,6.83+.13*i,'#f4e6cc') for i,(c,x,y) in enumerate(columna('い花の',868,362,212,1.0))]+[(c,x,y,262,7.20+.15*i,'#f4e6cc') for i,(c,x,y) in enumerate(columna('祭り',214,300,262,.98))]
def titulo(fr,t,mask,G):
    for i,(c,x,y,z,a,col) in enumerate(TIT):
        S=pieza(c,z,col=col,grueso=2,seco=.5,cont=5,corre=3,gotas=.5,sd=i); T=a+.26; X=8.50+.035*i
        def pose(tt):
            if tt<X:
                p=cae_en(tt,T,.72,x,y,sd=i*5+3,vai=.55,alto=430,cola=4.)
                if p is None: return None
                q=max(0,tt-T); br=1.1*math.sin(tt*1.9-y*.004)*ss(q,.2,1.); return P3(*p[:3],rx=p[3],ry=p[4],rz=p[5]+br,py=-z*.55 if p[6] and q>0 else 0),ss(tt,T-.72,T-.55),0 if p[6] else 1
            v=se_va(tt,X,.62,i*3+1,520,-330); return None if v is None else (P3(x+v[0],y+v[1],v[2],v[3],v[4],v[5]),1.,0 if v[6] else 1)
        S2=PT[i%7]; fr=actua(fr,t,[S,Pieza([cv2.resize(S2.im[0],None,fx=.55*z/212,fy=.55*z/212,interpolation=cv2.INTER_AREA)])],pose,mask=mask,G=G,sombra=.35,luz=1.4)
    return fr
# 3 · 仮面  dos caretas se dan la vuelta: detras esta la palabra
def kamen(fr,t,mask,G):
    for i,(c,x,y) in enumerate((('仮',292,505),('面',792,560))):
        S=pieza(c,430,grueso=5,seco=.62,cont=8,corre=5,gotas=.9,sd=i); a=9.52+.18*i; b=10.78+.07*i; y-=155
        def pose(tt):
            if tt<a: return None
            u=eio(tt,a,a+.46,2.6); w=eio(tt,b,b+.34,2.2); g=max(0,tt-b-.20); ry=180*(1-u)+7*math.sin((tt-a)*2.1+i)*u*(1-w)+90*w; ry=ry if i==0 else -ry
            return P3(x,y+26*(1-u)+0*g,1-.04*math.sin(pi*u),0,ry,(-3 if i==0 else 3)*(1-u)),ss(tt,a,a+.12)*(1-ss(tt,b+.24,b+.34)),0 if math.cos(rad(ry))>0 else 1
        fr=actua(fr,t,[S,suelta(careta,0,.4)],pose,mask=mask,G=G,sombra=.35,luz=1.5)
    return fr
# 4 · ゴォォォ  el rugido sale de la boca y ondula como el cuerpo del dragon
def rugido(fr,t,G,op):
    for i,(c,x,y) in enumerate(sitio('ゴォォォ',540,940,290,.005)):
        S=pieza(c,290,col='#ffc23a',grueso=6,seco=.55,cont=12,corre=5,tinta_=(20,6,70),gotas=1.3,cgotas=(20,6,70),sd=i); T=11.08+.055*i
        def pose(tt):
            if tt<T: return None
            u=eo(tt,T,T+.24,2.6); w=tt*8.5-i*1.05; return P3(lerp(540,x,u),y+(34*math.sin(w))*u,.35+.65*u,0,0,9*math.cos(w)*u),ss(tt,T,T+.06),0
        fr=actua(fr,t,[S],pose,G=G,op=op,luz=.8,sombra=.5,onda=lambda a,b,tt:(5*np.sin(b*5-tt*26),0*a))
    return fr
# 5 · ドン  golpe de taiko: la letra llega con peso, se aplasta y el parche vibra
def don(fr,t,mask,G):
    for i,(c,x,y) in enumerate(sitio('ドン',540,620,500,-.06)):
        S=pieza(c,500,grueso=11,seco=.74,cont=13,corre=6,gotas=1.6,sd=i); T=14.96
        def pose(tt):
            if tt<T-.10: return None
            u=ramp(tt,T-.10,T); q=tt-T; k=.13*math.exp(-q*8)*math.cos(q*24) if q>0 else 0; g=max(0,tt-15.80-.05*i); return P3(x,y+190*0+1700*g*g,1+.55*(1-u)**2,24*g,0,(-1 if i==0 else 1)*(5*(1-u)+38*g*g*2),ex=1+k,ey=1-k*1.25,py=190),u**.8*(1-ss(g,.26,.42)),0
        q=max(0,t-T); fr=actua(fr,t,[S],pose,mask=mask,G=G,sombra=.6,luz=1.,onda=(lambda a,b,tt:(9*math.exp(-q*4.5)*math.sin(q*46)*a*(1-b*b),7*math.exp(-q*4.5)*math.sin(q*46)*b)) if q<.9 else None)
    return fr
# 6 · ドドン  tres golpes seguidos, cada uno empuja al anterior
def dodon(fr,t,G):
    for i,(c,x,y) in enumerate(sitio('ドドン',540,1590,385,-.07)):
        S=pieza(c,385,col='#f0281a',grueso=8,seco=.68,cont=14,corre=6,gotas=2.,sd=3+i); T=16.46+.075*i
        def pose(tt):
            if tt<T-.07: return None
            u=ramp(tt,T-.07,T); q=tt-T; k=.12*math.exp(-q*9)*math.cos(q*26) if q>0 else 0; w=ramp(tt,16.80,16.99)**2; return P3(x+(x-540)*.7*w,y,1+.5*(1-u)**2+.7*w,0,0,0,ex=1+k,ey=1-k*1.25,py=145),u**.8*(1-ss(w,.3,1)),0
        fr=actua(fr,t,[S],pose,G=G,sombra=.7,luz=.9)
    return fr
# 7 · しーん  el silencio: flota bajo el agua, el trazo largo se estira y la boca lo aspira
def shiin(fr,t,cb):
    for i,(c,x,y) in enumerate((('し',190,470),('ー',540,350),('ん',890,470))):
        S=pieza(c,250,'hina',col='#ffffff',grueso=2,seco=.45,cont=4,corre=2,gotas=.3,sd=i); T=17.88+.24*i; y-=90; b=18.98+.07*(2-i)
        def pose(tt):
            if tt<T: return None
            u=eo(tt,T,T+.85,2.4); w=ramp(tt,b,b+.56)**2.3; dx,dy=cb[0]-x,cb[1]-y; an=math.degrees(math.atan2(dy,dx)); es=math.sin(pi*min(1,w*1.25))*1.5; an=an if abs(an)<=90 else an-180
            f=np.array([[1,0,x+dx*w],[0,1,y+dy*w+30*(1-u)+10*math.sin(tt*1.15+i*1.7)*(1-w)],[0,0,1.]]); R=P3(0,0,1,rz=an); e=max(.03,1-w); Q=np.linalg.inv(R/R[2,2]); return f@(R/R[2,2])@np.diag([e*(1+es),e/(1+es*.45),1.])@Q@P3(0,0,1,rz=2.2*math.sin(tt*.9+i),ex=1+(.22*ss(tt,T+.2,19) if c=='ー' else 0)),ss(tt,T,T+.55)*(1-ss(w,.82,1)),0
        fr=actua(fr,t,[S],pose,sombra=.95,luz=.6,onda=lambda a,b_,tt:(6*np.sin(b_*2.6+tt*1.7+i),4*np.sin(a*2.4+tt*1.3+i)))
    return fr
# 8 · 咲いた  florece: el kanji se abre desde el capullo y las otras dos brotan detras
def saita(fr,t,G):
    S=pieza('咲',370,col='#f0281a',grueso=6,seco=.72,gotas=1.1,cgotas=(26,30,196),sd=2); T=24.58; x,y=842,470-133
    for k in range(5):
        a=k/5*360+14
        def pp(tt,a=a,k=k):
            if tt<T: return None
            u=eo(tt,T+.02*k,T+.50,2.6); g=max(0,tt-T-.26-.035*k); r_=150*u; o=.62*(1-ss(g,.05,.42)); return P3(x+math.sin(rad(a))*(r_+260*g)+40*math.sin(g*4+k)*g,y-math.cos(rad(a))*(r_+60*g)+330*g*g,.24+.44*u,rx=70*(1-u)+30*g,rz=a+30*g*(1 if k%2 else -1)),o*ss(tt,T,T+.08),0
        fr=actua(fr,t,[PT[k]],pp,G=G,sombra=.0)
    def pose(tt):
        if tt<T+.10: return None
        u=eo(tt,T+.10,T+.62,3); return P3(x,y,.18+.82*u,46*(1-u),0,-34*(1-u)+1.3*math.sin(tt*1.7)*u,py=60),ss(tt,T+.10,T+.22),0
    fr=actua(fr,t,[S],pose,G=G,sombra=0,luz=1.6)
    for i,(c,x_,y_) in enumerate(columna('いた',842,500,190,.92)):
        Q=pieza(c,190,col='#f0281a',grueso=6,seco=.72,gotas=1.,cgotas=(26,30,196),sd=3+i); T2=24.96+.15*i
        def pose2(tt):
            if tt<T2: return None
            u=eo(tt,T2,T2+.48,3); return P3(x_,y_-70*(1-u),.5+.5*u,-62*(1-u),0,1.8*math.sin(tt*1.7-.6*(i+1))*u,py=-90),ss(tt,T2,T2+.16),0
        fr=actua(fr,t,[Q],pose2,G=G,sombra=0,luz=1.6)
    return fr
# 9 · ハッ  el aliento se corta: tiron corto, tension y todo se va hacia la pupila
def ha(fr,t,G,c0):
    for i,(c,x,y) in enumerate((('ハ',300,1700),('ッ',740,1720))):
        S=pieza(c,400,col='#140a14',grueso=13,seco=.82,gotas=2.,sd=4+i); T=26.21+.07*i; y-=144; b=26.98+.03*i
        def pose(tt):
            if tt<T: return None
            q=tt-T; u=eo(tt,T,T+.10,2.4); k=.16*math.exp(-q*10)*math.cos(q*30); w=ramp(tt,b,b+.34)**2.2; return P3(lerp(x,c0[0],w),lerp(y,c0[1]+60,w),(.72+.28*u)*(1-.9*w),0,0,(4 if i else -4)*math.exp(-q*9)*math.cos(q*28)+30*w*(1 if i else -1),ex=1-k,ey=1+k),1-ss(w,.55,.95),0
        q=max(0,t-T); am=5*math.exp(-q*3)+1.2; fr=actua(fr,t,[S],pose,G=G,sombra=0,onda=lambda a,b_,tt:(am*np.sin(b_*9+int(tt*24)*2.1),am*np.sin(a*8+int(tt*24)*1.7)))
    return fr
# 10 · 道  se pinta en el camino a medida que la camara avanza y el paso levanta sus petalos
def michi(fr,t,M,op):
    S=pieza('道',980,grueso=10,seco=.62,cont=8,corre=4,tinta_=(20,6,90)); u=eio(t,28.10,28.52,1.6); y=XY(S.w,S.h)[1]/S.h; b=np.clip((u*1.25-(1-y)-.05*_ruido_(S)+.02)/.05,0,1)*deshace(S,ramp(t,28.70,29.05)**1.3*.9,4,0,-1.)
    return actua(fr,t,[S],lambda tt:(M(tt)@np.array([[1,0,W/2],[0,1,H/2],[0,0,1.]]),op,0),sombra=.7,borra=b)
def _ruido_(S): from vivas import _ruido; return _ruido(S.w,S.h,8)
# 11 · 屋根  las dos letras saltan de un tejado a otro y aterrizan con peso
def yane(fr,t,mask,G):
    for i,(c,x,y) in enumerate(sitio('屋根',540,560,400,.005)):
        S=pieza(c,400,grueso=7,seco=.6,cont=9,corre=5,tinta_=(22,8,80),gotas=1.,sd=i); T=29.14+.10*i
        def pose(tt):
            u=ramp(tt,T-.26,T)
            if u<=0: return None
            q=tt-T; k=.11*math.exp(-q*8)*math.cos(q*20) if q>0 else 0; b=max(0,tt-29.56-.05*i)/.30; return P3(x-300*(1-u),y-250*4*u*(1-u)*.62+160*(1-u)-900*b*b*.30,1+.35*b*b,0,0,-13*(1-u)+7*b,ex=1+k,ey=1-k*1.2,py=150),ss(u,0,.35)*(1-ss(b,.55,1)),0
        fr=actua(fr,t,[S],pose,mask=mask,G=G,sombra=.5,luz=.9)
    return fr
# 12 · 全部  telas colgadas a los dos lados de la calle: se despliegan y la camara pasa entre ellas
def zenbu(fr,t,mask):
    for i,(c,l,a) in enumerate((('全',-1,29.86),('部',1,30.08))):
        S=pieza(c,460,grueso=8,seco=.6,cont=10,corre=5,tinta_=(22,8,80),gotas=1.,sd=1+2*i)
        def pose(tt):
            if tt<a: return None
            u=eo(tt,a,a+.30,2.6); w=ramp(tt,30.44,30.92)**2; e=1+.10*ramp(tt,a,30.6)+1.5*w; return P3(540+l*(262+60*ramp(tt,a,30.6)+560*w),800-70*w,e,-70*(1-u),l*(30+16*w)*-1,l*1.5,py=-190,f=1100),ss(tt,a,a+.08)*(1-ss(w,.5,1)),0
        fr=actua(fr,t,[S],pose,mask=mask,sombra=.6,luz=.7,onda=lambda x,y,tt:(6*np.sin(y*3.2-tt*9)*(y+1),0*x))
    return fr
# 13 · 赤  sale detras del pueblo como un sol, el calor lo ondula y la tinta escurre
def aka(fr,t,mask):
    S=pieza('赤',960,grueso=12,seco=.78,cont=12,corre=7,sd=5,gotas=2.2); S=chorrea(S,ramp(t,31.45,32.5)*.8,2,6,.26) if t>31.45 else S
    def pose(tt): u=eo(tt,30.90,31.80,3.2); return P3(540,860-346+640*(1-u),1+.055*eio(tt,31.2,32.5,1.6)),1.,0
    return actua(fr,t,[S],pose,mask=mask,sombra=.35,luz=1.1,onda=lambda a,b,tt:(5*np.sin(b*9-tt*6)*(.6+.4*b),2.5*np.sin(a*5+tt*3)))
# 14 · ざわざわ  el murmullo: los susurros se arrastran hacia la ventana, se contagian y al romperse el vidrio salen despedidos
def zawa(fr,t,Z):
    ve=(760,820); ex=ramp(t,35.96,36.46)
    for i,(x,y,z,g) in enumerate(Z):
        a0=33.05+2.0*(i/len(Z))**.8
        if t<a0 or ex>=1: continue
        dx,dy=ve[0]-x,ve[1]-y; d=math.hypot(dx,dy)+1; ux,uy=dx/d,dy/d; col='#f3d9d2' if i%3 else '#ff5a48'; ph=h1(i,21)*6.28; ola=.5+.5*math.sin(t*3.1-d*.0062+1.2)
        for j,c in enumerate('ざわ'):
            S=pieza(c,z,col=col,grueso=2,seco=.5,cont=4,corre=2,sd=(i+j*3)%7); T=a0+.10*j
            def pose(tt):
                if tt<T: return None
                q=tt-T; u=eo(tt,T,T+.55,2.4); av=min(1,q/2.6); p=(tt*1.55+h1(i,3)); n=math.floor(p); paso=(n+ss(p-n,.0,.55))/1.55-(math.floor(T*1.55+h1(i,3)))/1.55; an=min(d*.35,46*paso)            # avanza a pasitos, no resbala
                te=ss(tt,34.5,35.64); fz=tt>35.66; tt_=min(tt,35.66); lat=9*math.sin(tt_*2.3+ph+j*.9); X=x+(j-.5)*z*1.005+ux*an-uy*lat-ux*70*(1-u); Y=y-.36*z+uy*an+ux*lat-uy*70*(1-u)
                rz=g+(7+5*te)*math.sin(tt_*(4.2+2.5*te)+ph+j*2.4); e=.86+.14*u+.05*math.sin(tt_*3.1-d*.0062+1.2)
                w=ramp(tt,35.96+.05*h1(i,40),36.46)**1.7; X-=ux*1500*w-(j-.5)*160*w; Y-=uy*1500*w-260*w*w
                return P3(X,Y,e*(1+1.4*w),rx=150*w*(h1(i,41+j)-.5)*2,ry=150*w*(h1(i,43+j)-.5)*2,rz=rz+90*w*(1 if (i+j)%2 else -1)),ss(tt,T,T+.45)*(1-w),0
            fr=actua(fr,t,[S],pose,op=(.55+.4*h1(i,9))*(.80+.20*ola),sombra=.35,luz=.12,onda=lambda a,b,tt:(z*.030*np.sin(b*3.4+min(tt,35.66)*6.5+ph+j),z*.022*np.sin(a*3.0-min(tt,35.66)*5.2+ph)))
    return fr
# 15 · バリン  se raja, los pedazos se separan despacio y luego caen girando
def barin(fr,t,mask,G):
    for i,(c,x,y) in enumerate(sitio('バリン',540,790,262,-.05)):
        S=pieza(c,262,col='#ffffff',grueso=6,seco=.62,cont=12,corre=5,gotas=0,sd=6+i); T=35.96
        if t<T+.09: fr=actua(fr,t,[S],lambda tt:None if tt<T-.02 else (P3(x,y,1+.35*(1-eo(tt,T-.02,T+.06))),1.,0),mask=mask,G=G,sombra=.7,luz=.9); continue
        for k,(Q,a,b) in enumerate(trozos(S,8,i)):
            m=i*9+k; ox,oy=x+a-540,y+b-700
            def pose(tt):
                q=max(0,tt-T-.08); s=eo(q,0,.42,2.)*(.10+.09*h1(m,1)); v=max(0,q-.26-.10*h1(m,2)); return P3(x+a+ox*s+ox*1.1*v+90*(h1(m,3)-.5)*v,y+b+oy*s-60*v+1700*v*v,1+.5*v,(h1(m,4)-.5)*(26*min(1,q*3)+620*v),(h1(m,5)-.5)*(30*min(1,q*3)+620*v),(h1(m,6)-.5)*(12*min(1,q*3)+260*v)),1-ss(tt,36.62,36.95),0
            fr=actua(fr,t,[Q],pose,mask=mask,G=G,sombra=.4,luz=.5)
    return fr
# 16 · 花の名は  se escribe en el papel y se borra: cada letra se despega y se va; queda la huella
def nombre(fr,t):
    for i,(c,x,y) in enumerate(columna('花の名は',180,136,200,1.0)):
        S=pieza(c,200,col='#1c0c18',grueso=3,seco=.72,gotas=.8,sd=2+i); T=39.20+.20*i; X=40.62+.13*i
        if t<T: continue
        fr=actua(fr,t,[S],lambda tt:(P3(x,y),1.,0),op=.13*ss(t,X,X+.2),sombra=0) if t>X else fr
        def pose(tt):
            if tt<X: return P3(x,y),1.,0
            u=(tt-X)/.80; 
            if u>=1: return None
            k=u*u*(3-2*u); ry=205*u**1.5; return P3(x+560*k,y-150*k+34*math.sin(u*6+i),1-.25*u,-24*math.sin(pi*u),ry,16*u*(1 if i%2 else -1),px=-60*(1-u)),1-ss(u,.78,1),0 if ry<90 else 1
        pe=PT[(i+2)%7]; fr=actua(fr,t,[S,Pieza([cv2.resize(pe.im[0],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)])],pose,sombra=.28 if t>X else 0,borra=brocha(S,ramp(t,T,T+.36),i) if t<T+.36 else None)
    return fr
# 17 · 人 -> 花  la persona gira sobre si misma; cuando vuelve a mirar ya es flor
def hito(fr,t,mask,G,op):
    A=pieza('人',640,grueso=9,seco=.68,cont=10,corre=6,sd=1,gotas=1.3); B=pieza('花',640,col='#ff3020',grueso=9,seco=.68,cont=10,corre=6,sd=1,gotas=1.3); a,b=42.84,43.34; x,y=540,760-230
    def pose(tt):
        if tt<42.15: return None
        u=eio(tt,a,b,2.6); ry=180*u; an=-7*math.sin(pi*ramp(tt,a-.16,a+.02)); return P3(x,y,1-.05*math.sin(pi*u),0,an+(ry if ry<90 else ry-180)),1.,0 if ry<90 else 1
    fr=actua(fr,t,[A,B],pose,mask=mask,G=G,sombra=.5,luz=1.7,op=op,borra=brocha(A,ramp(t,42.15,42.55),1) if t<42.55 else None); m=(a+b)/2
    for k in range(7):
        def pp(tt,k=k):
            q=tt-m-.02*k
            if q<0: return None
            an=k/7*6.28+.4; return P3(x+math.cos(an)*(110+330*eo(q,0,.9,2)),y+math.sin(an)*(130+230*eo(q,0,.9,2))+210*q*q,.12+.10*h1(k,3),rx=200*q*(h1(k,1)-.3),ry=240*q*(h1(k,2)-.5),rz=k*51+120*q),1-ss(q,.45,.85),0
        fr=actua(fr,t,[PT[k]],pp,mask=mask,G=G,sombra=.2)
    return fr
# 18 · 笑 / 声  se escribe, vive un momento y un tajo limpio la parte
def tajada(fr,t,c,a,ta,te,an,mask):
    S=pieza(c,620,grueso=9,seco=.68,cont=10,corre=6,sd=3,gotas=1.2); x,y=540,760-223; k=dict(sombra=.4,luz=.85)
    if t<=ta+.08:
        def pose(tt):
            q=max(0,tt-a-.30); r_=-9*abs(math.sin(q*11))*math.exp(-q*2.2)*ss(q,0,.1) if c=='笑' else 0; return P3(x,y+r_,1.035-.035*eo(tt,a,a+.4),rz=.9*math.sin(q*11)*math.exp(-q*2.5) if c=='笑' else 0),1.,0
        q=max(0,t-a); fr=actua(fr,t,[S],pose,mask=mask,borra=brocha(S,ramp(t,a,a+.34),2) if t<a+.34 else None,onda=(lambda u,v,tt:(7*np.sin(v*7-tt*19)*min(1,q*4)*(1-ss(t,ta-.06,ta)),0*u)) if c=='声' else None,**k)
    else: fr=corta(fr,t,S,x,y,ta,an,te,mask=mask,**k)
    return filo(fr,t,ta,x,y,an,sentido=1 if c=='笑' else -1)
# 19 · ギロッ  tres miradas que giran hacia ti, una tras otra, y se quedan clavadas
def giro(fr,t,G):
    for i,(c,x,y) in enumerate(sitio('ギロッ',560,1790,330,-.04)):
        S=pieza(c,330,col='#ff2a1c',grueso=5,seco=.62,cont=12,corre=6,sd=2+i,tinta_=(16,6,14),gotas=1.6); T=49.56+.055*i
        def pose(tt):
            if tt<T: return None
            u=eo(tt,T,T+.20,3.4); return P3(x,y,.94+.06*u,0,-96*(1-u)+5*math.sin((tt-T)*3)*u*0,0,px=-90),ss(tt,T,T+.05),0
        fr=actua(fr,t,[S],pose,G=G,sombra=.6,luz=.9)
    return fr
# 20 · 恐怖  tinta sobre papel: tiembla cada vez mas y empieza a escurrir
def kyofu(fr,t,G):
    for i,(c,x,a) in enumerate((('恐',330,52.12),('怖',750,52.38))):
        S0=pieza(c,420,col='#1c0c18',grueso=6,seco=.76,sd=5+i,gotas=1.4,abajo=.25); S=chorrea(S0,ramp(t,52.80,54.1),7+i,5,.34) if t>52.80 else S0; k=.8+3.4*ss(t,52.75,53.4)
        if t<a: continue
        fr=actua(fr,t,[S],lambda tt:(P3(x,1630-151),1.,0),G=G,sombra=0,borra=brocha(S,ramp(t,a,a+.36),i) if t<a+.36 else None,onda=lambda u,v,tt:(k*np.sin(v*8+int(tt*12)*2.3+i),k*np.sin(u*7+int(tt*12)*1.9)))
    return fr
# 21 · ドクン  el latido baja por la palabra como por una arteria
def dokun(fr,t,G,op):
    for i,(c,x,y) in enumerate(columna('ドクン',178,1150,205,.98)):
        S=pieza(c,205,col='#140a14',grueso=6,seco=.66,sd=1+i,gotas=1.5)
        def pose(tt):
            a=55.40+.06*i
            if tt<a: return None
            q=lambda c0:(lambda s:0 if s<0 else (s/.05 if s<.05 else math.exp(-(s-.05)/.13)))(tt-c0-.06*i); p=sum(q(c0)+.55*q(c0+.20) for c0 in (55.40,55.98)); u=eo(tt,a,a+.12,2.4); return P3(x,y,.7+.3*u,ex=1+.17*p,ey=1+.05*p),u,0
        fr=actua(fr,t,[S],pose,G=G,sombra=0,op=op)
    return fr
# 22 · 綺麗  baja como seda y se marchita
def kirei(fr,t,mask,G):
    for i,(c,x) in enumerate((('綺',300),('麗',770))):
        S=pieza(c,410,'zen',col='#f3e2c4',grueso=2,seco=.5,sd=4+i); T=57.02+.22*i; b=57.88+.07*i; y=560-148; w=ramp(t,b,b+.74)
        def pose(tt):
            if tt<T-.62: return None
            r=1-eo(tt,T-.62,T+.12,2.6); l=1 if i else -1; w=ramp(tt,b,b+.74); return P3(x+l*46*math.sin(r*4)*r,y-150*r+6*math.sin(tt*1.5+i)+90*w*w,1,24*r+20*w,0,l*(9*r*math.cos(r*5)+7*w*w)),ss(tt,T-.62,T-.28),0
        fr=actua(fr,t,[S],pose,mask=mask,G=G,sombra=.25,luz=1.8,borra=deshace(S,w,11+i,.25,-.6,2) if w>0 else None,onda=lambda u,v,tt:(7*np.sin(v*2.6-tt*3.2+i)*(1+v)*.6+16*w*v*np.sin(u*3),3*np.sin(u*2.8+tt*2.4)+26*w*np.abs(u)*(v+1)*.5))
    return fr
# 23 · 怖い  donde estaba lo hermoso se escribe el miedo; crece hacia ti y escurre
def kowai(fr,t,mask,G):
    for i,(c,x,y,z,a) in enumerate((('怖',340,640-202,560,58.50),('い',810,600-144,400,58.86))):
        if t<a: continue
        S0=pieza(c,z,col='#ff2a1e',grueso=8,seco=.72,cont=9,corre=5,sd=6+i,tinta_=(20,4,40),gotas=1.6,cgotas=(24,24,190),abajo=.2); S=chorrea(S0,ramp(t,a+.45,60.1),3+i,5,.36) if t>a+.45 else S0; k=1.2+3.2*ramp(t,58.9,59.7)
        fr=actua(fr,t,[S],lambda tt:(P3(x,y,1,rx=-10*ramp(tt,58.6,59.75),py=z*.4),1.,0),mask=mask,G=G,sombra=.3,luz=1.8,borra=brocha(S,ramp(t,a,a+.40),i+1) if t<a+.40 else None,onda=lambda u,v,tt:(k*np.sin(v*6+int(tt*12)*2.1+i),k*np.sin(u*6+int(tt*12)*1.7)))
    return fr
# 24 · 狂気  entra firme y pierde el equilibrio: cada letra se desencaja a saltos, con su eco rojo
def kyoki(fr,t,mask):
    for i,(c,x,y,l) in enumerate((('狂',290,690,1),('気',815,640,-1))):
        S=pieza(c,540,grueso=11,seco=.74,cont=13,corre=7,sd=3+i,tinta_=(20,6,120),gotas=2.2,cgotas=(20,6,120)); E=pieza(c,540,col='#c81410',grueso=11,seco=.74,sd=3+i); T=61.79+.03*i; y-=194
        def pose(tt,ec=0):
            if tt<T-.09: return None
            u=ramp(tt,T-.09,T); q=max(0,tt-T); n=int(q*12); f=min(1,(q*12-n)*2.6); L_=ss(q,.18,.95); an=lambda m:(h1(m,60+i)-.5)*2*(3+15*L_); rz=lerp(an(n-1),an(n),f) if q>.16 else 0; k=.11*math.exp(-q*8)*math.cos(q*24) if q>0 else 0; sk=.16*L_*math.sin(n*1.9+i)
            return P3(x+ec*(10+26*L_)*l,y-ec*8*L_,1+.5*(1-u)**2+.13*ramp(tt,61.8,62.75),0,20*L_*math.sin(n*2.6+i),l*3+rz*(1-.35*ec),ex=1+k,ey=1-k,sk=sk),u**.8,0
        if t>T+.12: fr=actua(fr,t,[E],lambda tt:pose(tt-.085,1),mask=mask,sombra=0,op=.55*ss(t,T+.12,T+.5))
        fr=actua(fr,t,[S],pose,mask=mask,sombra=.4,luz=1.6)
    return fr
