"""Plantilla: copia este archivo como escenas.py y escribe un bloque por plano. Medidas en pixeles del video (W x H).
t = segundo del video final; n = fotograma. Cada receta funciona sola: quita las que no uses."""
from post import *
from rotulo import Rotulo
import actos as A_                                   # el repertorio de actuaciones: mira referencia_actos.jpg
PARADAS=[(24,3)]                                     # el golpe se queda 3 fotogramas y luego alcanza
PET1=PET(3.2,8,1.6,60,200,9,20)                       # petalos (u hojas) desenfocados delante de la camara
SONIDO=dict(golpes=[(1.0,-7)],aire=[(2.8,.4,-20)],pincel=[(3.2,.4),(4.7,.4)],papel=[(4.4,.45,-21)],voz=[],fin=7.6)
LOGO,TL=Rotulo(['LUNA','ROTA'],japones='壊れた月',simbolo=(1,1,'luna'),entrada='pluma',color='#3c6ee0'),7.6     # 5 · titulo del anime y segundo en que empieza
for k,v in LOGO.sonido(TL).items(): SONIDO[k]=SONIDO.get(k,[])+v
SONIDO['fin']=TL+LOGO.G+4.6
def cuadro(fr,n):
    t=n/FPS; x0=fr; z,dx,dy,rot,cx,cy=1.,0.,0.,0.,W/2,H/2; ab=0.; A=dict(ct=.40,frio=.10,rojo=.10,halo=.45); u=min(W,H)
    if t<3:                                          # 1 · GOLPE: onomatopeya, temblor, lineas y tinta
        if t>=.88:
            fr=A_.golpe(fr,t,A_.fila('ドン',W/2,H*.36,u*.44,-.06),1.0,1.8,tinta=dict(grueso=11,seco=.74,cont=13,corre=6,gotas=1.6),mask=m_norojo(fr),G=sim(W/2,H*.3,1+.03*(t-1),-5),luz=.9)
            if t>=1.0: fr=lineas(fr,t,W/2,H*.55,.7*(1-ramp(t,1.1,1.4)),r0=u*.7)
        a,b,c=sacude(t,1.0,42,.55,1); dx+=a; dy+=b; rot+=c; z+=.04+.11*pulso(t,1.0,.13); ab+=.012*pulso(t,1.0,.10)
        if t>2.8: fr=dirblur(fr,110*ramp(t,2.8,3),0)  # barrido de salida
    elif t<4.4:                                      # 2 · CIELO: kanji que baja como petalo detras del personaje
        if t<3.2: fr=dirblur(fr,110*(1-ramp(t,3,3.2)),0)
        fr=A_.vuelo(fr,t,A_.fila('空',W/2,H*.52,u*.55),3.45,4.1,mask=m_cielo(x0,.7),G=sim(W/2,H*.35,1+.03*(t-3)),tinta=dict(grueso=7,seco=.68,cont=9,corre=5),luz=1.2,sombra=.4)
        fr=petalos(fr,t,PET1); z+=.03*ss(t,3,4.4)
    elif t<6:                                        # 3 · PAPEL ENCERADO: tira pegada con tinta negra
        y=H*.72; h_=u*.21; fr=papel(fr,[(-60,y-h_),(W+60,y-h_*1.18),(W+60,y+h_),(-60,y+h_*1.1)],t,entra=eo(t,4.4,4.7,2),sd=1)
        fr=A_.escribe(fr,t,A_.fila('恐怖',W/2,y+u*.13,u*.36),4.85,99,tinta=dict(col=TN,grueso=6,seco=.76,cont=0,gotas=1.4),vida=A_.tiembla(1+3*ss(t,5.2,5.8)),sombra=0); z+=.03*ss(t,4.4,6)
    elif t>=TL-.25:                                  # 5 · LOGOTIPO: el nombre del anime, siempre al final
        fr,z,dx,dy,rot,ab=LOGO.cuadro(fr,t,TL); A.update(ct=.40,frio=.08,halo=.36)
    else:                                            # 4 · TAJO: la palabra se parte por la linea del corte
        fr=A_.parte(fr,t,A_.fila('声',W/2,H*.48,u*.55)[0],6.05,6.8,7.45,-.3,tinta=dict(grueso=9,seco=.68,cont=10,corre=6),vida=A_.sonora(5*(t<6.75)),sombra=.4,luz=.85); a,b,c=sacude(t,6.8,9,.22,7); dx+=a; dy+=b
    fr=camara(fr,z,dx,dy,rot,cx,cy); fr=aberra(fr,ab,cx,cy); fr=acabado(fr,n,**A)      # siempre al final y en este orden
    if t>TL: fr=cv2.convertScaleAbs(fr,alpha=1-ss(t,SONIDO['fin']-.7,SONIDO['fin']))       # fundido a negro
    return impactos(fr,n,t,[(24,(0,1),(W/2,H*.55))])
