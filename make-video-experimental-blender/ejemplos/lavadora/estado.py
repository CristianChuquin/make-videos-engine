"""estado.py — reloj físico único de la lavadora: rpm(t), escala de tiempo ts(t), ángulo th(t), nivel de agua, desequilibrio. t = segundo de la voz."""
import sys,os; _a=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ.get("MEC",os.path.join(_a,"..","..","mec")),_a]
import numpy as np; from tiempos import V
R=.245; Rc=.268; Lc=.365; C0=np.array([0,0,.47]); g=9.81
s=lambda a,b,x: (lambda u:u*u*(3-2*u))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
tq=V(3); tg=V(7,'gira'); tac=V(26,'acelera'); t60=V(28,'sesenta'); tcae=V(28,'cae'); tpeg=V(29); tmil=V(30); tnada=V(30,'nada'); tdes=V(33); tapo=V(38); tfin=V(39); t2=V(41)
HZ=600; _t=np.arange(0,151*HZ)/HZ
def _rpm(t):
    r=45+s(2.6,5.2,t)*1155; r=np.where(t>18,45*s(tg-1.2,tg+.4,t),r); r=np.where(t>tac-.3,45+s(tac-.2,t60+.6,t)*15.5+s(t60+.6,tpeg,t)*35,r); return np.where(t>tpeg,95.5+s(tpeg+.2,tmil+1.2,t)*1104.5,r)
def _ts(t):
    k=1-s(tq-1.2,tq-.1,t); k=np.where(t>18,1.,k); k=np.where(t>tmil,1-.98*s(tmil+1.0,tmil+2.4,t),k); return np.where(t>tapo-3,.02+.98*s(tapo+.2,tapo+1.6,t),k)
_r=_rpm(_t); _k=_ts(_t); _w=_r*2*np.pi/60; _th=np.r_[0,np.cumsum(_w*_k)[:-1]]/HZ; _tau=np.r_[0,np.cumsum(_k)[:-1]]/HZ
I=lambda a,t: float(np.interp(t,_t,a))
rpm=lambda t:I(_r,t); ts=lambda t:I(_k,t); th=lambda t:I(_th,t); tau=lambda t:I(_tau,t)
ge=lambda t:(rpm(t)*2*np.pi/60)**2*R/g                     # veces la gravedad en la pared
# agua: litros → altura desde el fondo de la cuba
_h=np.linspace(0,.26,400); _v=(Rc**2*np.arccos((Rc-_h)/Rc)-(Rc-_h)*np.sqrt(2*Rc*_h-_h**2))*Lc*1000
tc=V(10,'cae'); tl=V(12,'litros'); tb=V(23); 
litros=lambda t: float(15*s(tc+.3,tl+.4,t)*(1-s(tb+.4,tb+3.8,t)))
nivel=lambda t: float(np.interp(litros(t),_v,_h))-Rc        # z relativo al eje
# desequilibrio: 300 g a R; masa suspendida ≈ 45 kg con bloque → amplitud me/M (por encima de la resonancia)
M_SUSP=45.; AMP=.3*R/M_SUSP; FN=.3*(1200*2*np.pi/60)**2*R; KGF=FN/g; fid=.62   # fid: ángulo del bulto en el tambor
def desp(t,ex=1.):
    r=rpm(t); w=r/60; f0=5.; q=(w/f0)**2; a=AMP*q/np.sqrt((1-q)**2+(2*.18*w/f0)**2) if r>1 else 0; ph=th(t)+fid+np.pi*(1 if w>f0 else 0); return a*ex*np.array([np.cos(ph),0,np.sin(ph)])
if __name__=='__main__':
    for t in (0,4,8,14,18,24,50,88,92,95,97,99,101,103,120,132,148): print(t,'rpm %.0f ts %.3f g %.2f L %.1f nivel %.3f'%(rpm(t),ts(t),ge(t),litros(t),nivel(t)))
    print('300 g → %.0f N = %.0f kgf · amplitud %.2f mm'%(FN,KGF,AMP*1000), 'th final',th(150))
