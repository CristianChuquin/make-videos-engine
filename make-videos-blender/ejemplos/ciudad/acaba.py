"""6. acabado: python3 acaba.py F 0-480   (despues: python3 sonido_ciudad.py; bash $MOTOR/monta.sh F ambiente.wav 20 'ciudad.mp4')"""
import sys,os
from acabado import *; from camara import Camara; from coreo import *
C=Camara.lee(); H,W=1920,1080; A=Acabado(C,W,H,lambda t:float(camY(t))); HU=np.load('humo.npz'); HU=[HU[k] for k in HU.files]
y=np.arange(C.H)[:,None]; M=cv2.GaussianBlur(np.load('m_aire.npy')*np.clip(.35+.9*np.exp(-((y-880)/150.)**2)+.35*np.exp(-((y-250)/260.)**2),0,1.2),(0,0),9).astype(np.float32); M=cv2.resize(M,(W,int(round(C.H*A.E))))[int(A.OY):int(A.OY)+H]
BAL=[(65,224,60,1.,0),(193,320,72,.75,.35),(230,333,78,.75,.6),(374,113,330,.55,.1),(394,120,330,.55,.7),(645,222,330,.55,.45),(462,465,200,.6,.9),(775,813,62,1.1,.2),(277,828,69,.9,.55)]; VIENEN=[a for a in autos() if a['d']<0]
def fuera(t):
    "faros que acaban de salir por la izquierda: su halo sigue entrando"
    m=np.zeros((H,240,3),np.float32); c=float(camY(t))
    for a in VIENEN:
        Z=float(a['Y'](t))-2.31-c
        if Z<12: continue
        for s in (-.6,.6):
            X=(C.VX+(a['U']+s)*C.F/Z+.5)*A.E-.5; Y=(C.VY+(C.HC-.672)*C.F/Z+.5)*A.E-.5-A.OY; r=.085*C.F/Z*A.E
            if -228<X<r: cv2.ellipse(m,(int((X+240)*16),int(Y*16)),(int(r*16),int(r*16)),0,0,360,(8.,11.6,13.38),-1,cv2.LINE_AA,4)
    return m
d=sys.argv[1]; os.makedirs(d,exist_ok=True); q=sys.argv[2]
for f in ([int(x) for x in q.split(',')] if '-' not in q else range(*[int(x) for x in q.split('-')])):
    t=f/24.; o=A.junta([('A/%04d.exr',0),('B/%04d.exr',1010)],f); A.neblina(o,t,M)
    for k,v in enumerate(((297,836,69,112,-34,.80,(.50,.58,.50)),(406,884,300,72,-20,.62,(.44,.47,.36)),(690,677,320,170,-56,.85,(.50,.58,.46)))): A.humo(o,HU[k][f],t,*v)
    for b in BAL: A.baliza(o,t,*b)
    cv2.imwrite(f'{d}/{f:04d}.png',A.cierra(o,f,fuera(t)),[16,1])
