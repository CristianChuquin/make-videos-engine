"""ropa.py — simula la ropa de todo el video con el reloj de estado.py y guarda ropa.npz (int16, 1/100 mm)"""
import sys,os; _a=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("MEC",os.path.join(_a,"..","..","mec")),_a]
from estado import *; from tela import *; import time
PRENDAS=[('camiseta',.46,.40,'#b23a55',.03),('camiseta',.42,.38,'#d9b45a',.03),('pantalon',.26,.46,'#2c3f63',.05),('toalla',.40,.26,'#efe9dc',.06),('media',.10,.19,'#e9e3d6',.04),('media',.10,.19,'#7f9a6a',.04)]
def prendas(): return Prendas(PRENDAS,s=.0115,rho=.0050)
VENT=[(0,tq+.1),(tg-1.3,65.),(80.,tmil+2.6)]                # cuadros en que la ropa cambia; fuera de ahí queda pegada a la pared
if __name__=='__main__':
    P=prendas(); S=Sim(P,roce=.4); print(P.n,'puntos',flush=True); q=time.time()
    for k in range(200): S.paso(1/30,45*2*np.pi/60*(k-200)/30,45*2*np.pi/60)       # arranque: 6,7 s ya girando
    X=[];T=[]
    for f in range(int(105*30)):
        t=f/30; dt=tau(t+1/30)-tau(t)
        if any(a-.04<=t<=b+.04 for a,b in VENT): X.append(np.round(S.x*1e5).clip(-32767,32767).astype(np.int16)); T.append(f)
        if dt>1e-5 and (t<66 or t>78): w0,w1=rpm(t)*2*np.pi/60,rpm(t+1/30)*2*np.pi/60; S.paso(dt,th(t),w0,(w1-w0)/dt,nivel(t) if litros(t)>1 else -9.,cap=20.,ns=max(4,int(dt/.0011)))
        if f%300==0: print(f,'%.0f s'%(time.time()-q),flush=True)
    np.savez_compressed('ropa.npz',X=np.array(X),T=np.array(T)); print('listo',len(T),np.isfinite(S.x).all())
