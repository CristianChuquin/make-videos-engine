"""actos — repertorio de actuaciones para letreros. Cada una sirve para cualquier palabra:
    fr=actos.vuelo(fr,t,actos.fila('祭り',540,500,262),7.0,8.6,mask=mc,luz=1.2,tinta=dict(grueso=2,seco=.5,cont=5,corre=3))
letras = actos.fila(...) horizontal o actos.col(...) vertical, con la linea base y el tamano de siempre.
a = segundo en que ya se lee (el sonido o la silaba); b = segundo en que empieza a irse. **k: mask, G, sombra, luz, op.
Regla: profesional, no llamativo. Todas arrancan y frenan suave, llegan una letra tras otra, se quedan quietas para leerse y se van por una razon."""
from vivas import *
PT=[suelta(petalo,i,.6) for i in range(7)]
def fila(txt,x,y,z,tr=0.): return [(c,X,Y,z) for c,X,Y in sitio(txt,x,y,z,tr)]
def col(txt,x,y,z,alto=1.02): return [(c,X,Y,z) for c,X,Y in columna(txt,x,y,z,alto)]
def _S(c,z,i,tinta): d=dict(grueso=6,seco=.65,cont=9,corre=5,gotas=1.); d.update(tinta or {}); d.setdefault('sd',i); return pieza(c,z,**d)
def _chico(S,e): return Pieza([cv2.resize(I,None,fx=e,fy=e,interpolation=cv2.INTER_AREA) for I in S.im])
def _res(q,f,d,k): return k*math.exp(-q*d)*math.cos(q*f) if q>0 else 0.
def escribe(fr,t,letras,a,b,tinta=None,paso=.18,dur=.36,sale=.4,vida=None,**k):
    """se escribe a pincel y se queda. vida=(u,v,t)->(dx,dy) la mantiene viva (temblor, onda). Al irse se deshace fino"""
    for i,(c,x,y,z) in enumerate(letras):
        T=a-dur*.6+paso*i
        if t<T or t>b+sale: continue
        S=_S(c,z,i,tinta); w=ramp(t,b,b+sale); fr=actua(fr,t,[S],lambda tt:(P3(x,y),1.,0),borra=brocha(S,ramp(t,T,T+dur),i) if t<T+dur else deshace(S,w,11+i,.25,-.6,2) if w>0 else None,onda=vida,**k)
    return fr
def vuelo(fr,t,letras,a,b,tinta=None,que=None,paso=.13,D=.72,alto=430,viento=(520,-330),**k):
    """petalo, hoja, pluma...: baja, se mece y al ponerse de canto ya es letra; al final el viento se la lleva. que=[piezas]"""
    Q=que or PT
    for i,(c,x,y,z) in enumerate(letras):
        T=a+paso*i; X=b+.035*i; S=_S(c,z,i,tinta)
        def pose(tt):
            if tt<X:
                p=cae_en(tt,T,D,x,y,sd=i*5+3,vai=.55,alto=alto,cola=4.)
                if p is None: return None
                q=max(0,tt-T); return P3(*p[:3],rx=p[3],ry=p[4],rz=p[5]+1.1*math.sin(tt*1.9-y*.004)*ss(q,.2,1.),py=-z*.55 if p[6] and q>0 else 0),ss(tt,T-D,T-D+.17),0 if p[6] else 1
            v=se_va(tt,X,.62,i*3+1,*viento); return None if v is None else (P3(x+v[0],y+v[1],v[2],v[3],v[4],v[5]),1.,0 if v[6] else 1)
        fr=actua(fr,t,[S,_chico(Q[i%len(Q)],.55*z/212)],pose,**k)
    return fr
def reverso(fr,t,letras,a,b,dorso,tinta=None,paso=.18,**k):
    """un objeto se da la vuelta y detras esta la letra (mascara, carta, moneda, espejo). dorso=pieza"""
    for i,(c,x,y,z) in enumerate(letras):
        T=a-.36+paso*i; X=b+.07*i; S=_S(c,z,i,tinta); l=1 if i%2==0 else -1
        def pose(tt):
            if tt<T: return None
            u=eio(tt,T,T+.46,2.6); w=eio(tt,X,X+.34,2.2); ry=l*(180*(1-u)+7*math.sin((tt-T)*2.1+i)*u*(1-w)+90*w); return P3(x,y+26*(1-u),1-.04*math.sin(pi*u),0,ry,-3*l*(1-u)),ss(tt,T,T+.12)*(1-ss(tt,X+.24,X+.34)),0 if math.cos(rad(ry))>0 else 1
        fr=actua(fr,t,[S,_chico(dorso,z/430)],pose,**k)
    return fr
def cambia(fr,t,l1,l2,a,m,b,tinta=None,tinta2=None,**k):
    """una palabra gira sobre si misma y al volver es otra. m = segundo del cambio"""
    for i,((c,x,y,z),(d,_,_,_)) in enumerate(zip(l1,l2)):
        A=_S(c,z,i,tinta); B=_S(d,z,i,tinta2 or tinta); T=a-.24+.12*i; m0,m1=m-.25+.05*i,m+.25+.05*i
        def pose(tt): u=eio(tt,m0,m1,2.6); ry=180*u; an=-7*math.sin(pi*ramp(tt,m0-.16,m0+.02)); return (P3(x,y,1-.05*math.sin(pi*u),0,an+(ry if ry<90 else ry-180)),1-ss(tt,b,b+.28),0 if ry<90 else 1) if tt>=T else None
        fr=actua(fr,t,[A,B],pose,borra=brocha(A,ramp(t,T,T+.40),1+i) if t<T+.40 else None,**k)
    return fr
def golpe(fr,t,letras,a,b,tinta=None,paso=0.,vibra=9.,**k):
    """llega con peso, se aplasta y vibra como un parche; al final se suelta y cae"""
    for i,(c,x,y,z) in enumerate(letras):
        T=a+paso*i; X=b+.05*i; S=_S(c,z,i,tinta); q0=max(0,t-T)
        def pose(tt):
            if tt<T-.10: return None
            u=ramp(tt,T-.10,T); q=tt-T; e=_res(q,24,8,.13); g=max(0,tt-X); l=1 if i%2 else -1; return P3(x,y+1700*g*g,1+.55*(1-u)**2,24*g,0,l*(5*(1-u)+76*g*g),ex=1+e,ey=1-e*1.25,py=z*.38),u**.8*(1-ss(g,.26,.42)),0
        fr=actua(fr,t,[S],pose,onda=(lambda u,v,tt:(vibra*math.exp(-q0*4.5)*math.sin(q0*46)*u*(1-v*v),vibra*.8*math.exp(-q0*4.5)*math.sin(q0*46)*v)) if q0<.9 else None,**k)
    return fr
def salta(fr,t,letras,a,b,tinta=None,paso=.10,desde=(-300,160),**k):
    """da un salto en arco y aterriza con peso"""
    for i,(c,x,y,z) in enumerate(letras):
        T=a+paso*i; S=_S(c,z,i,tinta)
        def pose(tt):
            u=ramp(tt,T-.26,T)
            if u<=0: return None
            e=_res(tt-T,20,8,.11); g=max(0,tt-b-.05*i)/.30; return P3(x+desde[0]*(1-u),y-620*u*(1-u)+desde[1]*(1-u)-270*g*g,1+.35*g*g,0,0,-13*(1-u)+7*g,ex=1+e,ey=1-e*1.2,py=z*.38),ss(u,0,.35)*(1-ss(g,.55,1)),0
        fr=actua(fr,t,[S],pose,**k)
    return fr
def aspira(fr,t,letras,a,b,hacia,tinta=None,paso=.24,**k):
    """flota como bajo el agua y algo la aspira, estirandola hacia un punto (boca, ojo, puerta)"""
    n=len(letras)
    for i,(c,x,y,z) in enumerate(letras):
        T=a+paso*i; X=b+.07*(n-1-i); S=_S(c,z,i,tinta); dx,dy=hacia[0]-x,hacia[1]-y; an=math.degrees(math.atan2(dy,dx)); an=an if abs(an)<=90 else an-180*(1 if an>0 else -1); R=P3(0,0,1,rz=an); R=R/R[2,2]; Ri=np.linalg.inv(R)
        def pose(tt):
            if tt<T: return None
            u=eo(tt,T,T+.85,2.4); w=ramp(tt,X,X+.56)**2.3; es=math.sin(pi*min(1,w*1.25))*1.5; e=max(.03,1-w); f=np.array([[1,0,x+dx*w],[0,1,y+dy*w+30*(1-u)+10*math.sin(tt*1.15+i*1.7)*(1-w)],[0,0,1.]]); return f@R@np.diag([e*(1+es),e/(1+es*.45),1.])@Ri@P3(0,0,1,rz=2.2*math.sin(tt*.9+i)),ss(tt,T,T+.55)*(1-ss(w,.82,1)),0
        fr=actua(fr,t,[S],pose,onda=lambda u,v,tt:(6*np.sin(v*2.6+tt*1.7+i),4*np.sin(u*2.4+tt*1.3+i)),**k)
    return fr
def brota(fr,t,letras,a,b,tinta=None,paso=.15,**k):
    """se despliega desde arriba o desde un capullo y se queda meciendose como un tallo"""
    for i,(c,x,y,z) in enumerate(letras):
        T=a-.30+paso*i; S=_S(c,z,i,tinta)
        def pose(tt):
            if tt<T: return None
            u=eo(tt,T,T+.50,3); return P3(x,y-z*.37*(1-u),.3+.7*u,-62*(1-u),0,-20*(1-u)+1.6*math.sin(tt*1.7-.6*i)*u,py=-z*.45),ss(tt,T,T+.16)*(1-ss(tt,b,b+.35)),0
        fr=actua(fr,t,[S],pose,**k)
    return fr
def mirada(fr,t,letras,a,b,tinta=None,paso=.055,**k):
    """las letras giran hacia ti como cabezas, una tras otra, y se quedan clavadas"""
    for i,(c,x,y,z) in enumerate(letras):
        T=a-.04+paso*i; S=_S(c,z,i,tinta)
        def pose(tt):
            if tt<T: return None
            u=eo(tt,T,T+.20,3.4); return P3(x,y,.94+.06*u,0,-96*(1-u),0,px=-z*.27),ss(tt,T,T+.05)*(1-ss(tt,b,b+.2)),0
        fr=actua(fr,t,[S],pose,**k)
    return fr
def late(fr,t,letras,golpes,b,tinta=None,paso=.06,**k):
    """el latido baja por la palabra como por una arteria. golpes=[segundos]"""
    for i,(c,x,y,z) in enumerate(letras):
        S=_S(c,z,i,tinta); T=golpes[0]+paso*i
        def pose(tt):
            if tt<T: return None
            q=lambda g:(lambda s:0 if s<0 else (s/.05 if s<.05 else math.exp(-(s-.05)/.13)))(tt-g-paso*i); p=sum(q(g)+.55*q(g+.20) for g in golpes); u=eo(tt,T,T+.12,2.4); return P3(x,y,.7+.3*u,ex=1+.17*p,ey=1+.05*p),u*(1-ss(tt,b,b+.2)),0
        fr=actua(fr,t,[S],pose,**k)
    return fr
def ondula(fr,t,letras,a,b,tinta=None,paso=.055,sale_de=None,amp=34,**k):
    """rugido, viento, serpiente: sale de un punto y recorre la palabra en ola"""
    for i,(c,x,y,z) in enumerate(letras):
        S=_S(c,z,i,tinta); T=a+paso*i; ox=sale_de or (letras[0][1],y)
        def pose(tt):
            if tt<T: return None
            u=eo(tt,T,T+.24,2.6); w=tt*8.5-i*1.05; return P3(lerp(ox[0],x,u),lerp(ox[1],y,u)+amp*math.sin(w)*u,.35+.65*u,0,0,9*math.cos(w)*u),ss(tt,T,T+.06)*(1-ss(tt,b,b+.22)),0
        fr=actua(fr,t,[S],pose,onda=lambda u,v,tt:(5*np.sin(v*5-tt*26),0*u),**k)
    return fr
def despega(fr,t,letras,a,b,tinta=None,que=None,paso=.20,**k):
    """escrita en papel: cada letra se despega y se va; queda la huella"""
    Q=que or PT; k.setdefault('sombra',0); so=k.pop('sombra')
    for i,(c,x,y,z) in enumerate(letras):
        T=a-.2+paso*i; X=b+.13*i
        if t<T: continue
        S=_S(c,z,i,dict(col='#1c0c18',cont=0,grueso=3,seco=.72)|(tinta or {}))
        if t>X: fr=actua(fr,t,[S],lambda tt:(P3(x,y),1.,0),sombra=0,**{**k,'op':.13*ss(t,X,X+.2)*k.get('op',1)})
        def pose(tt):
            if tt<X: return P3(x,y),1.,0
            u=(tt-X)/.80
            if u>=1: return None
            m=u*u*(3-2*u); ry=205*u**1.5; return P3(x+560*m,y-150*m+34*math.sin(u*6+i),1-.25*u,-24*math.sin(pi*u),ry,16*u*(1 if i%2 else -1),px=-z*.3*(1-u)),1-ss(u,.78,1),0 if ry<90 else 1
        fr=actua(fr,t,[S,_chico(Q[(i+2)%len(Q)],.5)],pose,sombra=.28 if t>X else so,borra=brocha(S,ramp(t,T,T+.36),i) if t<T+.36 else None,**k)
    return fr
def rompe(fr,t,letras,a,b,centro=None,tinta=None,n=8,**k):
    """aparece entera un instante, se raja, los pedazos se separan despacio y caen. b = segundo en que ya no queda nada"""
    cx=sum(l[1] for l in letras)/len(letras); cy=sum(l[2] for l in letras)/len(letras); cx,cy=centro or (cx,cy)
    for i,(c,x,y,z) in enumerate(letras):
        S=_S(c,z,i,dict(gotas=0)|(tinta or {}))
        if t<a+.09: fr=actua(fr,t,[S],lambda tt:None if tt<a-.02 else (P3(x,y,1+.35*(1-eo(tt,a-.02,a+.06))),1.,0),**k); continue
        for j,(Q,p,r) in enumerate(trozos(S,n,i)):
            m=i*n+j; ox,oy=x+p-cx,y+r-cy
            def pose(tt): q=max(0,tt-a-.08); s=eo(q,0,.42,2.)*(.10+.09*h1(m,1)); v=max(0,q-.26-.10*h1(m,2)); r3=lambda u,A,B:(h1(m,u)-.5)*(A*min(1,q*3)+B*v); return P3(x+p+ox*(s+1.1*v)+90*(h1(m,3)-.5)*v,y+r+oy*s-60*v+1700*v*v,1+.5*v,r3(4,26,620),r3(5,30,620),r3(6,12,260)),1-ss(tt,b-.33,b),0
            fr=actua(fr,t,[Q],pose,**{**k,'sombra':k.get('sombra',.4)*.7})
    return fr
def parte(fr,t,letra,a,ta,te,ang=-.32,tinta=None,vida=None,**k):
    """corte limpio. Se escribe en a, el tajo cruza en ta (en un silencio), aguanta entera, resbala por la linea del corte y cae; te = ya no esta"""
    c,x,y,z=letra; S=_S(c,z,3,tinta)
    if t<a or t>te+.2: return fr
    if t<=ta+.08: fr=actua(fr,t,[S],lambda tt:(P3(x,y,1.035-.035*eo(tt,a,a+.4)),1.,0),borra=brocha(S,ramp(t,a,a+.34),2) if t<a+.34 else None,onda=vida,**k)
    else: fr=corta(fr,t,S,x,y,ta,ang,te,**k)
    return filo(fr,t,ta,x,y,ang,largo=z*1.8,ancho=z*.045,sentido=1 if ang<0 else -1)
def murmullo(fr,t,txt,lugares,a,b,hacia,colores=('#f3d9d2','#f3d9d2','#ff5a48'),dura=2.,tinta=None,**k):
    """muchos susurros pequenos que se arrastran a pasitos hacia un punto y se contagian; en b salen despedidos. lugares=[(x,y,tamano,giro)]"""
    w0=lambda tt,i:ramp(tt,b+.05*h1(i,40),b+.50)**1.7
    if t>b+.5: return fr
    for i,(x,y,z,g) in enumerate(lugares):
        a0=a+dura*(i/len(lugares))**.8
        if t<a0: continue
        dx,dy=hacia[0]-x,hacia[1]-y; d=math.hypot(dx,dy)+1; ux,uy=dx/d,dy/d; ph=h1(i,21)*6.28; ola=.5+.5*math.sin(t*3.1-d*.0062+1.2); pr=lambda s:(math.floor(s)+ss(s%1,0,.55))/1.55
        for j,c in enumerate(txt):
            S=_S(c,z,(i+j*3)%7,dict(col=colores[i%len(colores)],grueso=2,seco=.5,cont=4,corre=2,gotas=0)|(tinta or {})); T=a0+.10*j; jj=j-(len(txt)-1)/2
            def pose(tt):
                if tt<T: return None
                u=eo(tt,T,T+.55,2.4); an=min(d*.35,46*(pr(tt*1.55+h1(i,3))-pr(T*1.55+h1(i,3)))); te=ss(tt,b-1.5,b-.3); s=min(tt,b-.3); lat=9*math.sin(s*2.3+ph+j*.9); w=w0(tt,i); X=x+jj*z*1.005+ux*(an-70*(1-u)-1500*w)-uy*lat+jj*160*w; Y=y-.36*z+uy*(an-70*(1-u)-1500*w)+ux*lat+260*w*w
                return P3(X,Y,(.86+.14*u+.05*math.sin(s*3.1-d*.0062+1.2))*(1+1.4*w),rx=300*w*(h1(i,41+j)-.5),ry=300*w*(h1(i,43+j)-.5),rz=g+(7+5*te)*math.sin(s*(4.2+2.5*te)+ph+j*2.4)+90*w*(1 if (i+j)%2 else -1)),ss(tt,T,T+.45)*(1-w),0
            fr=actua(fr,t,[S],pose,onda=lambda u,v,tt:(z*.030*np.sin(v*3.4+min(tt,b-.3)*6.5+ph+j),z*.022*np.sin(u*3.0-min(tt,b-.3)*5.2+ph)),**{**dict(sombra=.35,luz=.12),**k,'op':(.55+.4*h1(i,9))*(.80+.20*ola)*k.get('op',1)})
    return fr
tiembla=lambda amp:(lambda u,v,t:(amp*np.sin(v*7+int(t*12)*2.2),amp*np.sin(u*6+int(t*12)*1.8)))          # vida= para miedo
seda=lambda amp:(lambda u,v,t:(amp*np.sin(v*2.6-t*3.2)*(1+v)*.6,amp*.45*np.sin(u*2.8+t*2.4)))            # vida= para algo hermoso
sonora=lambda amp:(lambda u,v,t:(amp*np.sin(v*7-t*19),0*u))                                                  # vida= para voz o ruido
