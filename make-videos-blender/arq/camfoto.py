"""camfoto.py - pone la camara de un frame de referencia (camara.json, medido con motor/camara.py) dentro del motor de arquitectura.
El edificio se modela con el frente hacia -Y, a la distancia real del frame: la camara esta en (0,0,HC) y mira a +Y.
    from arq3d import *; from camfoto import CamFoto
    C=CamFoto('camara.json',lambda t:(0,-2+t*.1,0))      # desplazamiento en metros respecto del encuadre del frame
Respeta el punto de fuga del frame aunque no este en el centro (desplaza el lente). Salida 16:9; para vertical, usar motor/bl.py."""
import sys,os,numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','motor'))
from arq3d import *
from camara import Camara
class CamFoto(CamA):
    def __init__(s,json_='camara.json',pose=lambda t:(0,0,0),f=11): s.F=Camara.lee(json_); s.pose=pose; F=s.F; s.k=1920/F.W; super().__init__([(0,(0,0,F.HC),(0,10,F.HC),None,F.F/F.W*36,f)],mano=0.,recta=True)
    def __call__(s,t,extra=None):
        super().__call__(t,np.array([s.pose(t),s.pose(t)],float)); F=s.F; s.sh=(F.VY-(F.H-1)/2)/F.W; s.sx=-(F.VX-(F.W-1)/2)/F.W
        if MB['fase']==0: Cam.c.shift_y=s.sh; Cam.c.shift_x=s.sx
        return s
    def pj(s,x): q=super().pj(x); q[0]-=s.sx*1920; return q
