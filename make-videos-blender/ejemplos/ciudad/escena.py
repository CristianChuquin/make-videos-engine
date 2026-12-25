"""5. la ciudad en Blender.  SPP=18 DN=1 python3 escena.py B 0-480 1010:1920   (abajo: gente, autos, piso)
                              SPP=7 python3 escena.py A 0-480 0:1040            (arriba: solo decorado, basta con pocas muestras)"""
import sys
from bl import *; from multitud import Multitud,Trafico; from coreo import *
C=Camara(816,1456,1400.,757.,912.,4.4); C.guarda(); inicia(C,1080,1920); VX,VY,F,HC=C.VX,C.VY,C.F,C.HC
fondo=lambda x,y:330-(330-62)*ss(x,712,745)*ss(y,800,960)
def viad(x,y): r=np.hypot(x-520,y-560); z=32000/np.maximum(r,97); return np.clip(z+(330-z)*(1-ss(r,120,166)),42,322)      # una pieza en fuga: 1/profundidad es lineal en la imagen
plano('fondo','t_fondo.png',fondo,(-60,-60,876,1200),60,80,alfa=False); plano('viaducto','t_viaducto.png',viad,(-10,-10,490,612),60,70); plano('estribo','t_estribo.png',70.,(-10,436,302,1096)); plano('pilar','t_pilar.png',94.,(660,790,718,992)); plano('casas','t_casas.png',45.,(478,994,826,1466))
plano('follaje','t_follaje.png',lambda x,y:np.minimum(24.,3.5*F/np.maximum(VX-x,1.)),(378,1166,826,1462),viento=.011)       # se dobla para quedar delante de la baranda
muro('pared','t_pared.png',-3.6,-4.6,1.05,8.6,108); piso('t_piso.png',-21.9,-3.5,9.6,205,1.,altura,desvio); mundo()
Trafico(autos(),DUR,camY,HC,altura,desvio); Multitud(gente(),DUR,altura,desvio,camY)
pt=lambda U,Y,z:(U+float(desvio(np.array(Y))),Y,float(altura(np.array(Y)))+z); hierro=mat('hierro',(.02,.022,.022),.38); sg=[]
def cerca(U,a,b,paso,alto,rieles,r): ys=np.arange(a,b,paso); return [(pt(U,y,0),pt(U,y,alto),r) for y in ys]+[(pt(U,ys[i],h),pt(U,ys[i+1],h),q) for i in range(len(ys)-1) for h,q in rieles]
tubos('cercas',cerca(-9.46,7.1,76,2.67,.88,((.80,.022),(.46,.022)),.055)+cerca(-21.75,30,200,2.4,1.05,((1.05,.055),(.68,.035),(.34,.035)),.06)+cerca(-5.8,86,186,2.6,1.,((1.,.04),(.55,.04)),.05),hierro)
tubos('luces',[(pt(U,y,.45),pt(U,y,.62),.085) for U,L in ((-18.95,(92,103,117,133,152,171)),(-9.5,(88,99,112,128,147,168))) for y in L],mat('luz',(.80,1.,.95),emi=9.))
animada(lambda t:((0,float(camY(t)),HC),(90,0,0)),DUR); rinde(sys.argv,DUR)
