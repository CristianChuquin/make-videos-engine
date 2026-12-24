"""Ejemplo completo: postproduccion de un anime vertical de 73 s, plano por plano. t = segundo del video final; n = fotograma. Los tiempos son de ese video: copia las recetas, no los segundos."""
from post import *
from ejemplo_logo import LOGO
import ejemplo_letreros as L
P1=PET(4.0,7,4.2,60,190,9,20); P2=PET(24.2,4,1.6,60,130,6,41,-1); P3=PET(56.9,8,2.6,40,150,8,63,1,.2,.9); P4=PET(61.8,18,.8,120,420,12,80,1); P5=PET(62.6,5,1.0,260,520,22,120,-1); P6=PET(66.4,12,2.6,60,260,10,140,1,-.3,1.1); P7=PET(40.4,6,1.4,60,150,6,171,-1); P8=PET(49.4,8,.5,200,460,20,190,1); P9=PET(52.78,8,.8,110,300,12,210,-1); P10=PET(70.45,5,.9,110,300,14,300,1); P11=PET(71.6,5,2.0,40,110,6,330,-1); P12=[(75.0+.42*i,2.6+h1(i,7),.1+.95*h1(i,8),-.08,-.15+.95*h1(i,9),1.1,46+90*h1(i,10),3+9*h1(i,11),360+i) for i in range(9)]
PARADAS=[(54,2),(359,3),(396,3),(863,2)]   # pa, don, dodon, vidrio
ZAWA=[(150,300,96,-8),(420,190,70,6),(800,1560,120,5),(250,1290,130,-6),(560,1180,84,4),(910,250,64,9),(130,1000,74,-12),(480,1660,150,3),(860,1330,82,-7),(330,520,64,5),(150,1740,110,8),(700,1760,72,-5),(520,360,58,-4),(930,1730,92,10)]
def cuadro(fr,n):
    t=n/FPS; x0=fr; z,dx,dy,rot,cx,cy=1.,0.,0.,0.,W/2,H/2; ab=0.; A=dict(ct=.34,frio=.12,rojo=.10,halo=.42)
    # ================= 1 · la flor
    if t<9:
        if 2.15<=t<3.09:
            fr=L.pa(fr,t,m_norojo(x0,62,True))
            fr=lineas(fr,t,540,760,.75*(1-ramp(t,2.2,2.62)),(235,240,250),r0=620,n=70)
        a,b,c=sacude(t,2.25,26,.5,3); dx+=a;dy+=b;rot+=c; z+=.10*pulso(t,2.25,.16)+(.03 if 2.2<t<2.9 else 0); cy=760; ab+=.010*pulso(t,2.25,.12)
        # titulo en el cielo, detras de ella
        if 5.9<t<9:
            q=eio(t,6.4,8.6,2); M=sim(540,520,1.16-.16*q); mc=m_cielo(x0,.70)
            fr=capa(fr,lambda s:motas(s,t,46,60,1150,'#ffd9b0',.7*ss(t,6.4,7),7),t,mask=mc)
            fr=L.titulo(fr,t,mc,M)
        fr=petalos(fr,t,P1); A.update(ct=.30,frio=.10,halo=.40)
        if t>8.72: fr=zoomblur(fr,.22*ramp(t,8.72,9)**2,540,700)
    # ================= 2 · el festival
    elif t<14:
        mc=None
        if 9.5<t<11.4:
            mc=m_cielo(x0,.55,v=52,s=80,cierra=9); g=1+.05*(t-9.6)
            fr=L.kamen(fr,t,np.maximum(mc,.10),sim(540,500,g))
        if 11.05<t<12.1:   # rugido que sale con el dragon
            u=ramp(t,11.08,11.95); e=.42+1.5*u**2.2; M=sim(540,860,e,-12-6*u,dy=520-160*u)
            fr=L.rugido(fr,t,M,1-ss(t,11.8,12.02))
        a,b,c=sacude(t,11.35,34,1.3,11); dx+=a;dy+=b;rot+=c; z+=.05*(1 if 11.35<t<12.65 else 0)
        fr=zoomblur(fr,.20*ss(t,11.45,11.85)*(1-ss(t,12.0,12.25)),540,900); ab+=.007*ss(t,11.4,11.8)*(1-ss(t,12,12.5))
        if t<9.2: fr=zoomblur(fr,.16*(1-ramp(t,9,9.2)),540,900)
        z+=.035*eio(t,12.6,14); A.update(ct=.42,frio=.06,rojo=.22,halo=.85)
        if t>13.8: fr=dirblur(fr,0,90*ramp(t,13.8,14))
    # ================= 3 · danza
    elif t<17.42:
        if t<14.17: fr=dirblur(fr,0,90*(1-ramp(t,14,14.17)))
        if 14.86<=t<16.3:
            fr=L.don(fr,t,m_norojo(x0),sim(540,480,1+.03*(t-15),-5))
        if 16.39<=t<16.99:
            fr=L.dodon(fr,t,sim(540,1450,1,6))
        for t0,am in ((14.96,40),(16.46,58)):
            a,b,c=sacude(t,t0,am,.55,int(t0)); dx+=a;dy+=b+am*.8*pulso(t,t0,.07);rot+=c; z+=.11*pulso(t,t0,.13); ab+=.012*pulso(t,t0,.10)
            if t0<=t<t0+.4: fr=lineas(fr,t,540,1000,.7*(1-ramp(t,t0+.08,t0+.4)),(230,238,250),r0=760,n=80,sd=int(am))
        z+=.03; A.update(ct=.46,frio=.10,rojo=.20,halo=.50)
    # ================= 4 · silencio y boca
    elif t<20.05:
        if t<17.55: fr=destello(fr,.0)
        cb=(540,1010)
        if 17.85<t<19.75:
            fr=L.shiin(fr,t,cb)
        z+=.05*ss(t,17.5,19.0); fr=zoomblur(fr,.34*ss(t,19.2,19.7)*(1-ss(t,19.95,20.05)),*cb); ab+=.008*ss(t,19.1,19.7); A.update(ct=.44,rojo=.18,frio=.10,halo=.5,vig=1.)
        if 17.42<t<19.2: fr=cv2.convertScaleAbs(fr,alpha=1-.16*ss(t,17.5,18.1)*(1-ss(t,19,19.2)))
    # ================= 5 · el aula: florecio
    elif t<26:
        fr=capa(fr,lambda s:motas(s,t,60,100,1700,'#cdb8ff',.75,31,18),t)
        if 24.4<t:
            u=ss(t,24.5,25.9)
            fr=L.saita(fr,t,sim(842,420,1+.05*u))
        fr=petalos(fr,t,P2); z+=.03*ss(t,24,26); cx,cy=620,800; A.update(ct=.36,frio=.20,rojo=.05,halo=.55)
        if t<20.3: fr=destello(fr,.32*(1-ramp(t,20.05,20.3)),(235,215,225))
    # ================= 6 · el ojo
    elif t<27.5:
        c0=(610,960)
        if 26.21<=t<27.4:
            fr=L.ha(fr,t,sim(540,1500,1,-7),c0)
            fr=lineas(fr,t,*c0,.95*(1-ramp(t,26.4,26.95)),(14,8,18),r0=700,n=110,sd=9)
        a,b,c=sacude(t,26.21,20,.4,26); dx+=a;dy+=b; z+=.07*pulso(t,26.21,.15)+.03+.20*ramp(t,26.95,27.5)**2; cx,cy=c0; fr=zoomblur(fr,.36*ramp(t,27.05,27.5)**2,*c0); ab+=.010*pulso(t,26.21,.12)+.012*ramp(t,27,27.5); A.update(ct=.30,rojo=.12,frio=.04,halo=.3)
    # ================= 7 · la plaga avanza
    elif t<32.5:
        if t<27.72: fr=zoomblur(destello(fr,.8*(1-ramp(t,27.5,27.66)),(8,4,40)),.3*(1-ramp(t,27.5,27.72)))
        if 28.1<t<29.1:   # 道 tumbado en el camino, la camara le pasa por encima
            Z_=lambda tt:suelo(0,lerp(1.9,.38,ramp(tt,28.12,28.98)**.8),1.25,.80,.31,1.1,1.75); fr=L.michi(fr,t,Z_,ss(t,28.10,28.2)*(1-ss(t,28.92,29.04)))
        if 28.92<t<29.9:  # 屋根 sobre los tejados
            u=ramp(t,28.92,29.86); fr=L.yane(fr,t,m_norojo(x0),sim(540,760,.62+.72*u**1.4))
        if 29.84<t<30.95: # 全部: cada letra por un lado de la calle
            fr=L.zenbu(fr,t,np.maximum(m_norojo(x0),.82))
        if t>30.9:        # 赤 sale detras del pueblo como un sol
            u=eo(t,30.9,31.7,3); fr=capa(fr,lambda s:motas(s,t,40,100,1100,'#ff8a60',.9,71,60),t); mk=m_norojo(x0,44); mk[int(H*.56):]=0; mk=np.minimum(mk,cv2.GaussianBlur(mk,(0,0),2))
            fr=capa(fr,lambda s:flare(s,540,560,900,'#ff4020',.5*pulso(t,31.3,.35)+.10,7),t,mask=mk,luz=3.2); fr=L.aka(fr,t,mk)
        a,b,c=sacude(t,30.94,30,.6,31); dx+=a;dy+=b;rot+=c; z+=.03+.05*pulso(t,30.94,.2); dx+=5*math.sin(t*9)*(t<30.9); dy+=5*math.sin(t*11.3)*(t<30.9); ab+=.004+.006*pulso(t,30.94,.2); A.update(ct=.40,rojo=.12,frio=.10,halo=.6)
        if t>32.36: fr=dirblur(fr,80*ramp(t,32.36,32.5),0)
    # ================= 8 · la ventana
    elif t<37.21:
        if t<32.66: fr=dirblur(fr,80*(1-ramp(t,32.5,32.66)),0)
        fr=L.zawa(fr,t,ZAWA)
        if 35.94<=t<37:
            u=ramp(t,35.96,36.8); fr=L.barin(fr,t,np.maximum(m_norojo(x0),.80*(1-ramp(t,36.35,36.9))),sim(540,700,1+.10*u,-12))
            fr=lineas(fr,t,760,900,.8*(1-ramp(t,36,36.5)),(240,244,255),r0=600,n=90)
        z+=.045*ss(t,33,35.6)+.02; am=6*ss(t,34.6,35.66)*(35.66>t); dx+=(h1(n,1)-.5)*am; dy+=(h1(n,2)-.5)*am
        a,b,c=sacude(t,35.66,16,.3,35); dx+=a;dy+=b; a,b,c=sacude(t,35.96,60,.8,36); dx+=a;dy+=b;rot+=c; z+=.05*(t>35.96)+.12*pulso(t,35.96,.15); ab+=.014*pulso(t,35.96,.16); cx,cy=760,900
        k=ss(t,33.2,35.6); A.update(ct=.40+.1*k,rojo=.08+.2*k,frio=.14,halo=.5+.4*k)
    # ================= 9 · la flor sin nombre
    elif t<41.79:
        if t>38.9:
            fr=capa(fr,lambda s:motas(s,t,40,80,1500,'#ffdca8',.8*ss(t,39,39.8),91,16),t)
            fr=papel(fr,[(62,84),(300,66),(286,1010),(74,1034)],t,entra=eo(t,38.95,39.45,2),k=1-ss(t,41.5,41.75),sd=3)
            fr=L.nombre(fr,t)
        fr=petalos(fr,t,P7); z+=.045*ss(t,39.4,41.8); cx,cy=700,700; A.update(ct=.34,frio=-.06,rojo=.10,halo=.45)
        if t>41.62: fr=dirblur(fr,110*ramp(t,41.62,41.79),0)
    # ================= 10 · la gente cambia
    elif t<50.5:
        if t<41.98: fr=dirblur(fr,110*(1-ramp(t,41.79,41.98)),0)
        nr=lambda: m_norojo(x0)
        if 42.05<t<43.95:   # 人 se vuelve 花
            fr=L.hito(fr,t,nr(),sim(540,560,1+.035*(t-42.1)),1-ss(t,43.62,43.9))
        for c_,a0,ta,te,an in (('笑',45.52,46.18,46.98,-.32),('声',46.94,47.36,48.08,.30)):
            if a0<t<te:
                fr=L.tajada(fr,t,c_,a0,ta,te,an,nr())
                a,b,c=sacude(t,ta,9,.22,int(ta*9)); dx+=a;dy+=b; z+=.018*pulso(t,ta,.10)
        z+=.02
        if 49.56<=t:
            fr=L.giro(fr,t,sim(540,1650,1+.05*(t-49.6),-7))
            k=(.9*pulso(t,49.74,.45)+.22)*(t>49.62)
            fr=capa(fr,lambda s:(flare(s,325,905,420,'#ff2010',k,5),flare(s,760,905,420,'#ff2010',k,5)),t,luz=1.3)
            fr=lineas(fr,t,540,900,.85*(1-ramp(t,49.72,50.2)),(16,8,30),r0=760,n=110,sd=5); a,b,c=sacude(t,49.62,34,.45,49); dx+=a;dy+=b;rot+=c; z+=.03+.07*ramp(t,49.62,50.5)+.10*pulso(t,49.62,.12); cy=900; ab+=.012*pulso(t,49.62,.15)
        A.update(ct=.44,frio=.10,rojo=.10 if t<49.6 else .2,halo=.7)
        if t>50.36: fr=zoomblur(fr,.25*ramp(t,50.36,50.5),540,900)
    # ================= 11 · sin cara
    elif t<54.5:
        if t<50.64: fr=zoomblur(fr,.2*(1-ramp(t,50.5,50.64)),540,700)
        if 51.95<t<54.5:
            ca=ramp(t,53.35,54.0)**2; q=1.5+9*pulso(t,52.83,.4); jx,jy=(h1(int(t*24),6)-.5)*2*q,(h1(int(t*24),16)-.5)*2*q; g_=-3-16*ca; Mt=sim(540,1490,1+.05*eo(t,52.83,53.1),g_,jx-160*ca,jy+820*ca)
            pol=[tuple(Mt[:2]@np.array([x,y,1.])) for x,y in ((-60,1250),(1140,1205),(1140,1715),(-60,1760))]; mk=None
            fr=papel(fr,pol,t,entra=eo(t,51.95,52.25,2),sd=1,mask=mk)
            fr=L.kyofu(fr,t,Mt)
        a,b,c=sacude(t,52.83,44,.7,52); dx+=a;dy+=b;rot+=c; z+=.035*ss(t,50.6,52.6)+.02+.08*pulso(t,52.83,.18); cy=650; ab+=.010*pulso(t,52.83,.2); fr=petalos(fr,t,P9); A.update(ct=.46,rojo=.24,frio=.08,halo=.7)
    # ================= 12 · latidos
    elif t<56.46:
        P_=sum(pulso(t,t0,.16)+.6*pulso(t,t0+.2,.12) for t0 in (55.40,55.98))
        if t>=55.38: fr=L.dokun(fr,t,sim(178,1450,1+.05*P_+.03*(t-55.4),-5),1-ss(t,56.1,56.25))
        z+=.055*P_; ab+=.007*P_
        if P_>.02: fr=cv2.addWeighted(fr,1,(255-VIG)[...,None]*np.uint8([0,0,1]),.9*min(1,P_),0)
        z+=.02; cx,cy=450,700; A.update(ct=.42,frio=.12,rojo=.10,halo=.5)
    # ================= 13 · hermosas y dan miedo
    elif t<59.75:
        mc=m_cielo(x0,.60,v=48,s=80)
        fr=capa(fr,lambda s:motas(s,t,60,40,1000,'#ffe6c8',.75*ss(t,56.6,57.2),111,30),t,mask=mc)
        if t<58.9: fr=L.kirei(fr,t,mc,sim(540,420,1+.03*(t-56.6)))
        if t>58.4:
            fr=L.kowai(fr,t,mc,sim(540,460,1+.10*ramp(t,58.5,59.75)**2))
        fr=petalos(fr,t,P3); k=ss(t,58.4,59.6); z+=.05*k; cx,cy=560,1150; A.update(ct=.40+.1*k,frio=.20-.1*k,rojo=.02+.14*k,halo=.5)
        if t<57.0: fr=cv2.convertScaleAbs(fr,alpha=ss(t,56.46,56.95))
    # ================= 14 · locura
    elif t<62.75:
        mc=m_cielo(x0,.62,v=44,s=80,cierra=3)
        fr=capa(fr,lambda s:motas(s,t,40,40,1200,'#ffd9b0',.7,131,30),t,mask=mc)
        if t>=61.70:
            fr=L.kyoki(fr,t,mc)
            fr=lineas(fr,t,640,900,.6*(1-ramp(t,61.9,62.4)),(230,238,250),r0=760,n=90)
        if t>61.44: z+=.02*ss(t,61.44,61.75)
        a,b,c=sacude(t,61.79,48,.9,61); dx+=a;dy+=b;rot+=c; z+=.02+.12*pulso(t,61.79,.16)+.05*ramp(t,61.8,62.75); cx,cy=640,800; ab+=.014*pulso(t,61.79,.2)+.003*(t>61.8); fr=petalos(fr,t,P4+P5); A.update(ct=.42,frio=.12,rojo=.10+.12*(t>61.8),halo=.55)
    # ================= 15 · te mira
    elif t<66.46:
        fr=petalos(fr,t,P5); z+=.02+.085*eio(t,62.75,66.4,2); cx,cy=440,640
        if 64.0<t<65.6: k=math.sin(pi*ramp(t,64.0,65.2))**2; fr=capa(fr,lambda s:flare(s,452,600,300,'#ffe6d0',.55*k,3),t)
        ab+=.0025+.004*pulso(t,65.62,.3); A.update(ct=.40,frio=.08,rojo=.14,halo=.38,vig=1.)
        if t>66.3: fr=dirblur(fr,0,120*ramp(t,66.3,66.46))
    # ================= 16 · fin
    else:
        if t<66.66: fr=dirblur(fr,0,120*(1-ramp(t,66.46,66.66)))
        fr=petalos(fr,t,P6); z+=.02+.05*ss(t,70,72.8); cx,cy=560,1150; A.update(ct=.40,frio=.16,rojo=.10,halo=.45)
        if t>70.65:
            fr,z,dx,dy,rot,ab=LOGO.cuadro(fr,t,70.95,P10+P11+P12[1::2]); cx,cy=W/2,910; A.update(ct=.40,frio=.08,rojo=.10,halo=.36); fr=petalos(fr,t,[p for p in P12[::2] if p[0]>75.6])
    fr=camara(fr,z,dx,dy,rot,cx,cy); fr=aberra(fr,ab,cx,cy); fr=acabado(fr,n,**A)
    fr=impactos(fr,n,t,((54,(0,),(540,760)),(359,(0,1),(540,1000)),(395,(1,0),(540,1000)),(863,(1,0),(760,900)),(1191,(1,0),(540,900)),(1483,(1,0),(640,800))))
    if 11.92<t<12.04: fr=destello(fr,.35,(10,10,120))
    if t>78.9: fr=cv2.convertScaleAbs(fr,alpha=1-ss(t,78.9,79.6))
    return fr

# sonido anadido bajo la voz: (segundo, dB, tono inicial, tono final, duracion, ruido)
SONIDO=dict(
 golpes=[(14.96,-7),(16.46,-5),(35.96,-6),(49.62,-9),(52.83,-8),(61.79,-5),(2.22,-15,120,70,.35,.8),(30.94,-9,80,40,1.3,.2),(55.40,-12,70,38,.5,.1),(55.98,-11,64,36,.6,.1),(74.02,-8,74,38,1.5,.12),(46.18,-16,100,60,.3,.6),(47.36,-16,100,60,.3,.6)],
 aire=[(8.62,.5,-20),(11.1,.95,-17),(13.72,.45,-21),(19.1,.8,-21),(26.95,.62,-18),(28.15,.8,-21),(28.95,.8,-22),(29.9,.9,-20),(32.2,.42,-21),(41.5,.42,-21),(50.22,.4,-21),(66.2,.42,-20)]+[(70.9,1.6,-23,220,1500,.45),(72.2,1.5,-24,220,1500,.45),(73.95,.9,-20,300,2600,.25)],
 sube=[(34.7,1.25,-16),(60.95,.84,-16),(30.2,.74,-19),(73.05,.95,-20)],
 tajos=[46.18,47.36],
 pincel=[(39.2,.32),(39.4,.3),(39.6,.32),(39.8,.32),(42.15,.5),(43.02,.45),(45.52,.4),(46.94,.4),(52.12,.36),(52.38,.36),(58.5,.5),(58.86,.35),(74.70,.5,-18)],
 papel=[(T-.10,.24,-25) for T in (6.96,7.09,7.22,7.35,7.46,7.61,8.60,8.75)]+[(9.55,.4,-22),(9.73,.4,-22),(24.62,.5,-24),(24.98,.3,-26),(25.13,.3,-26),(40.70,.4,-25),(40.95,.4,-25),(42.90,.45,-22),(46.40,.45,-23),(47.58,.45,-23)]+[(38.95,.5,-22),(51.95,.4,-20),(53.35,.7,-20)]+[(70.95+T-.06,.24,-25) for T in (1.60,1.76,1.90,2.02,2.16,2.26,2.38,2.48,2.58,2.68,2.80,4.05)],
 voz=[(4.7,7.95),(9.6,12.5),(21.5,25.7),(28.1,31.4),(38.2,40.9),(41.8,45),(45.4,47.8),(56.5,59.9),(63.7,65.7)], fin=78.5)
