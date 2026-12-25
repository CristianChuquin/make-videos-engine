"""quien pasa, por donde y a que ritmo. Todo es funcion del segundo"""
import numpy as np
from multitud import llena
DUR=20; RETRO=5.; RP,Y0R,Y1R,SH=.0657,84.,185.,-.041; sp=lambda x,w:w*np.logaddexp(0,x/w)
altura=lambda Y:RP*(sp(Y-Y0R,2.)-sp(Y-Y1R,3.)); desvio=lambda Y:SH*sp(Y-Y0R,2.)            # rampa del puente y su curva
def camY(t):                                                                              # retrocede 5 m y termina en el encuadre de la imagen
    s=np.clip(t/DUR,0,1); a=.10; g=lambda s:np.where(s<a,s*s/(2*a),np.where(s>1-a,1-a-(1-s)**2/(2*a),s-a/2)); return RETRO*(1-g(s)/(1-a))
def gente():
    # los de cerca se colocan a mano: (carril, Y al terminar, sentido, m/s, ropa). El resto se llena sin choques
    F=[(-5.45,14.6,1,1.10,dict(abrigo='largo',alto=1.80)),(-4.62,14.3,1,1.10,dict(abrigo='medio',alto=1.76)),(-4.75,19.8,1,1.02,dict(abrigo='medio',mochila=True,sombrero='gorra',alto=1.78)),(-9.0,24.6,-1,1.12,dict(abrigo='corto',alto=1.80)),(-8.45,22.4,-1,1.12,dict(abrigo='corto',alto=1.72)),(-5.0,30.4,1,1.12,dict(abrigo='corto',alto=1.78,bolso='maletin')),(-6.8,35.6,1,1.20,dict(abrigo='falda',sexo=1,alto=1.66,sombrero='largo',bolso='bolso',color=2)),(-7.8,33.6,1,1.24,dict(abrigo='corto',alto=1.76)),(-4.5,34.6,1,1.08,dict(abrigo='largo',sombrero='capucha',alto=1.74)),(-5.6,39.6,1,1.10,dict(abrigo='largo',color=1,alto=1.75)),(-7.3,45.,1,1.16,dict(abrigo='falda',sexo=1,alto=1.60,sombrero='largo',color=3)),(-6.3,49.5,1,1.2,dict(abrigo='largo',alto=1.80)),(-4.15,8.9,1,1.12,dict(abrigo='largo',sombrero='ala',alto=1.80)),(-4.62,10.2,1,1.12,dict(abrigo='medio',alto=1.77)),(-6.6,25.4,1,1.2,dict(abrigo='largo',alto=1.79,sombrero='ala')),(-7.5,17.5,1,1.18,dict(abrigo='medio',sexo=1,sombrero='capucha',alto=1.68))]
    P=[dict(U=u,Y0=y-d*v*DUR,d=d,v=v,k=k) for u,y,d,v,k in F]; llena(P,24,(-9.05,-4.5),(50,110),DUR,.7); llena(P,22,(-9.05,-6.2),(110,190),DUR,.6,semilla=5); n=len(P); llena(P,46,(-21.2,-19.4),(36,120),DUR,.5,(.95,1.3),7); llena(P,26,(-21.2,-19.4),(120,190),DUR,.5,(.95,1.3),8); return P
def autos():
    v=lambda t,q,f:q*t+.55*np.sin(2*np.pi*t/13.+f)-.55*np.sin(f)                             # velocidad casi constante, igual para todo el carril
    A=[dict(U=u,Y=lambda t,y=y:y-v(DUR,6.4,.6)+v(t,6.4,.6),d=1,tipo=k,c=c) for y,u,k,c in ((30.6,-12.75,'sedan',0),(44.8,-12.3,'cupe',1),(70.,-12.4,'sedan',2),(97.,-12.2,'cupe',0),(121.,-12.4,'sedan',3),(150.,-12.3,'cupe',1),(170.,-12.4,'sedan',0),(203.,-12.3,'sedan',4),(231.,-12.4,'cupe',0),(262.,-12.3,'sedan',1),(300.,-12.4,'sedan',2))]
    return A+[dict(U=-16.6+.15*np.sin(i*2),Y=lambda t,y=y:y-v(t,7.1,2.),d=-1,tipo=k,c=c) for i,(y,k,c) in enumerate(((46.,'cupe',0),(79.,'sedan',4),(104.,'sedan',0),(141.,'cupe',3),(172.,'sedan',1),(205.,'sedan',0),(246.,'cupe',2),(281.,'sedan',0),(318.,'sedan',1)))]
