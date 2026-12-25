"""PLANTILLA minima (punto de partida, no resultado): una imagen, su suelo, dos peatones y la camara que retrocede hasta el encuadre original.
1) mide:  python3 $MOTOR/camara.py rejilla foto.png r.jpg 0 700 816 1456 2 50   y pon los numeros en Camara(...)
2) prueba: FMT=PNG PC=40 SPP=8 python3 escena.py ver 0,119       3) final: SPP=18 DN=1 python3 escena.py R 0-120"""
import sys
from bl import *; from multitud import Multitud
C=Camara(816,1456,1400.,757.,912.,4.4); C.guarda()                       # ancho, alto, focal, punto de fuga x, horizonte y, altura de camara
DUR=5; ATRAS=2.; camY=lambda t: ATRAS*(1-ss(t/DUR,0,1))                  # empieza 2 m adelante y termina en el encuadre de la imagen
inicia(C,1080,1920)
plano('fondo','foto.png',300.,alfa=False)                                # cada capa nueva: plano(nombre, 't_x.png', profundidad, caja=(x0,y0,x1,y1))
piso('foto.png',-21.,-3.6,9.6,84,mojado=.6)                              # en un trabajo real: t_piso.png, ya sin gente ni autos
mundo()
Multitud([dict(U=-6.,Y0=12.,d=1,v=1.1,k=dict(abrigo='largo',sombrero='ala',alto=1.8)),dict(U=-7.4,Y0=20.,d=-1,v=1.,k=dict(abrigo='falda',sexo=1,alto=1.66,sombrero='largo',color=2))],DUR,cam=camY)
animada(lambda t:((0,float(camY(t)),C.HC),(90,0,0)),DUR); rinde(sys.argv,DUR)
