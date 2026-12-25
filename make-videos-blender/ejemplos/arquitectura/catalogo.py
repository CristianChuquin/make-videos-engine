"""EJEMPLO · catálogo de piezas: torre con cúpula, figura tallada con escultura(), muro con arco y tejado, sobre adoquín mojado.
La figura es un maniquí de prueba: enseña cómo se funden volúmenes, no es el listón de calidad de una estatua. FR=.2 PC=40 SPP=10 python3 catalogo.py ver 1 0"""
import sys,os; sys.path[:0]=[os.environ.get('MEC',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../arq'))]
from arq3d import *
SI=pbr('sillar','large_sandstone_blocks_01',tam=6.,musgo=.2,chorreo=.5,tinte='#ece6dc',sat=.8); FI=pbr('figura','rock_face_03',tam=9.,sat=.35,luz=1.35,tinte='#cfd2cf',isla=False,chorreo=.7,musgo=.18,var=0.); LO=pbr('losa','cobblestone_floor_04',charco=1.,isla=False); TE=pbr('teja','rock_face_03',tam=1.4,tinte='#c8653a',musgo=.25,var=.4)
obj('torre',*mueve(torre(3.2,11,talud=.03,huecos=[(-90,1.2,1.5,4.2),(-60,.8,6.5,8.2),(-120,.8,6.5,8.2)]),(-8,6,0)),SI); obj('cup',*mueve(cupula(3.1,alto=1.25),(-8,6,11)),SI)
obj('casa',*mueve(muro(8,5,.6,huecos=[(-1,1,0,2.4,'medio')]),(9,5,0)),SI); obj('ar',*mueve(arco(2.,.7,.5),(9,4.95,2.4)),SI); obj('tej',*mueve(tejado(8.6,4.),(9,4.5,4.86),'x',28),TE)
# figura: guardián con manto que sostiene un cuenco (diseño inventado para la prueba)
Y=6.; pl=lambda X,Y_,Z: .07*np.sin(np.arctan2(Y_-6,X)*26+np.sin(Z*.7)*1.2)*np.clip((8.6-Z)/3,0,1)*np.clip(Z/1.,0,1)
fig=[('cono',(0,Y,0.),(0,Y,7.4),2.0,1.25),('cono',(0,Y,7.2),(0,Y,9.6),1.15,1.35),('cono',(-1.35,Y,9.5),(1.35,Y,9.5),.62,.62),('cono',(0,Y,10.),(0,Y,10.9),.42,.42),('elip',(0,Y-.05,11.75),(.66,.78,.95)),('elip',(0,Y+.25,11.9),(.85,.8,1.15)),
('cono',(-1.7,Y,9.3),(-1.9,Y-.9,7.6),.5,.42),('cono',(-1.9,Y-.9,7.6),(-.55,Y-2.1,8.0),.42,.3),('cono',(1.7,Y,9.3),(1.9,Y-.9,7.6),.5,.42),('cono',(1.9,Y-.9,7.6),(.55,Y-2.1,8.0),.42,.3),('elip',(0,Y-2.2,8.35),(1.15,1.05,.62)),('menos','elip',(0,Y-2.2,8.75),(.98,.88,.6)),('caja',(0,Y,-.2),(5.6,5.2,1.),.08)]
import time; a=time.time(); V,F=escultura(fig,.055,.22,pl); print('escultura',len(V),'%.1f s'%(time.time()-a)); obj('fig',V+[0,0,.6],F,FI,ang=60)
obj('suelo',[(-60,-40,0),(60,-40,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],LO); cielo('belfast_sunset_puresky',1.,giro=150,sat=.9); s,d=sol(230,20,3.2,'#ffdfb8',1.); clima(mojado=.8,charco=.7,lluvia=0.)
C=CamA([(0,(-2.,-19,1.7),(0,6,6.6),None,24,8)],recta=True)
def frame(t):
    C(t)
    if not quieto(): return aire(C,t,niebla=.003,alto=20,cn='#b9bdc4',sol_=d,halo=.5,contraste=1.25,sat=1.08)
if __name__=='__main__': run(frame,[(0,1)])
