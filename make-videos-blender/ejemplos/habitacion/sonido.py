"""ambiente muy suave de noche y el clic del interruptor"""
import numpy as np,scipy.io.wavfile as wv
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; n=SR*18; t=np.arange(n)/SR; r=np.random.RandomState(5); f=lambda x,w,b,o=2: sosfilt(butter(o,w,b,fs=SR,output='sos'),x); OFF=16.15
def cuarto(s): x=r.normal(size=n); return f(x,[70,420],'band')*.020*(1+.25*np.sin(2*np.pi*t/7.3+s))+f(r.normal(size=n),[900,5200],'band')*.0016
est=np.stack([cuarto(0),cuarto(1.7)],1)
# grillos lejanos, mas presentes al pasar por la ventana (~10,4 s) y al apagarse la luz
g=.25+.9*np.exp(-((t-10.4)/2.2)**2)+.55*np.clip((t-OFF-.2)/1.,0,1)
for fr,rit,fa,pan,a in ((4300,2.1,.0,.35,.010),(4720,1.7,.4,.7,.008)): ch=(np.mod(t*rit+fa,1)<.34)*np.abs(np.sin(2*np.pi*t*31))**2; ch=np.convolve(ch,np.ones(200)/200,'same'); s=np.sin(2*np.pi*fr*t+.6*np.sin(2*np.pi*31*t))*ch*a*g; est[:,0]+=s*(1-pan); est[:,1]+=s*pan
def pega(x,t0,g=1.): i=int(t0*SR); est[i:i+len(x)]+=x[:max(0,n-i),None]*g
q=np.arange(int(.12*SR))/SR
def clic(fz,d): return sum(np.sin(2*np.pi*a*q+k)*np.exp(-q*b) for k,(a,b) in enumerate(((fz,d),(fz*2.7,d*1.6),(fz*5.1,d*2.4))))+r.normal(size=len(q))*np.exp(-q*900)*1.4
amb=est.copy(); est[:]=0
pega(clic(950,240),OFF-.045,.055); pega(clic(620,170),OFF,.10)
est*=10**(-15/20)/np.abs(est).max(); amb*=10**(-34/20)/amb.std(); est+=amb
L=int(.5*SR); w=np.arange(L)/SR; ir=f(np.random.RandomState(2).normal(size=L),[200,5000],'band')*np.exp(-w*13); ir/=np.sqrt((ir**2).sum()); est+=.22*np.stack([fftconvolve(est[:,k],ir)[:n] for k in (0,1)],1)
e=np.clip(t/.5,0,1)*np.clip((18-t)/.6,0,1); est*=e[:,None]; print('pico',np.abs(est).max().round(3)); est*=min(1,.7/np.abs(est).max()); wv.write('ambiente.wav',SR,(est*32767).astype(np.int16))
