"""ambiente sintetizado y atado a la escena (0 creditos). Todo en estereo a 48 kHz. Al final: guarda('ambiente.wav',M)
    S=Pista(20); S.rumor(); S.gente(P,camY); S.autos(A,camY); S.clic(16.15); S.guarda('ambiente.wav',-23)"""
import numpy as np,scipy.io.wavfile as wv
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000
f=lambda x,w,b,o=2: sosfilt(butter(o,w,b,fs=SR,output='sos'),x)
def ste(x,p): p=np.clip(p,-1,1); return np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)],1)
class Pista:
    def __init__(s,dur): s.D=dur; s.n=int(SR*dur); s.t=np.arange(s.n)/SR; s.M=np.zeros((s.n,2)); s.r=np.random.RandomState(9)
    def ru(s,k): return np.random.RandomState(100+k).normal(size=s.n)
    def len_(s,k,per): q=np.random.RandomState(k).normal(size=int(s.D/per)+4); return np.interp(s.t/per,np.arange(len(q)),q)
    def rumor(s,grave=.16,medio=.030,aire=.0045):
        "ciudad lejana, viento o sala: baja los tres para un interior"
        for c in (0,1): s.M[:,c]+=f(s.ru(c),[35,150],'band')*grave*(1+.18*s.len_(c,3.))+f(s.ru(5+c),[180,900],'band')*medio*(1+.3*s.len_(3+c,2.2))+f(s.ru(9+c),[2500,9000],'band')*aire
    def pon(s,t0,x,pan=0.):
        b=int(t0*SR)
        if 0<=b<s.n: x=x[:s.n-b]; s.M[b:b+len(x)]+=ste(x,np.full(len(x),float(pan)))
    def paso(s,g): L=int(.11*SR); w=np.arange(L)/SR; r=s.r; return (np.sin(2*np.pi*(95+r.uniform(-12,18))*w)*np.exp(-w*60)*.7+f(r.normal(size=L),[700+r.uniform(-150,300),3600],'band')*np.exp(-w*85)*1.1+f(r.normal(size=L),[3000,9500],'band')*np.exp(-((w-.018)/.022)**2)*.55)*g
    def gente(s,P,camY,alcance=48):
        "un golpe de talon por cada apoyo real de cada peaton cercano"
        from gente import Persona
        for i,p in enumerate(P):
            k=dict(p['k']);k.pop('color',0); q=Persona(100+i,nl=6,**k); z=(.62+.36*(p['v']/1.2))*1.42*q.H/1.72
            for a in range(int(np.ceil(q.rz*2)),int((q.rz+p['v']*s.D/z)*2)+1):
                ts=(a/2-q.rz)*z/p['v']
                if not 0<=ts<s.D-.12: continue
                Y=p['Y0']+p['d']*p['v']*ts-float(camY(ts)); d=np.sqrt(Y*Y+p['U']**2+19.)
                if d<=alcance and Y>-14: s.pon(ts,s.paso(.16*(8./d)**1.5*(1 if Y>0 else .7)*s.r.uniform(.7,1.2)),p['U']/d*1.1)
    def autos(s,A,camY,mojado=1.):
        g_=np.linspace(0,s.D,401); cy=np.interp(s.t,g_,[float(camY(q)) for q in g_])
        for i,a in enumerate(A):
            dy=np.interp(s.t,g_,[float(a['Y'](q)) for q in g_])-cy; X=a['U']; d=np.sqrt(dy**2+X**2+19.)
            if d.min()>120: continue
            g=np.minimum(1,(15./d)**1.55)*np.where(dy<-25,np.exp((dy+25)/14),1.); ag=f(s.ru(40+i),[900,6500],'band')*.10*g*mojado+f(s.ru(70+i),[250,900],'band')*.10*g; ph=2*np.pi*np.cumsum((58+4*(i%4))*(1-np.gradient(d,1/SR)/343.))/SR; mo=(np.sin(ph)*.5+np.sin(2*ph+.6)*.42+np.sin(3*ph)*.2+np.sin(4*ph+1)*.16)*(1+.2*np.sin(ph/2))*.030*g; s.M+=ste(ag+mo,X/np.maximum(d,1)*1.1)
    def clic(s,t0,g=.10,pan=0.):
        "interruptor: dos golpes"
        w=np.arange(int(.12*SR))/SR; c=lambda z,d: sum(np.sin(2*np.pi*a*w+k)*np.exp(-w*b) for k,(a,b) in enumerate(((z,d),(z*2.7,d*1.6),(z*5.1,d*2.4))))+s.r.normal(size=len(w))*np.exp(-w*900)*1.4; s.pon(t0-.045,c(950,240)*g*.55,pan); s.pon(t0,c(620,170)*g,pan)
    def guarda(s,p,rms=-23,eco=.42,cola=1.9):
        L=int(cola*SR); w=np.arange(L)/SR; R=[]
        for c in (0,1): ir=f(np.random.RandomState(300+c).normal(size=L),[120,3600],'band')*np.exp(-w*3.1)*np.clip(w/.012,0,1); ir/=np.sqrt((ir**2).sum()); R.append(fftconvolve(s.M[:,c]*.6+s.M[:,1-c]*.4,ir)[:s.n])
        M=s.M+eco*np.stack(R,1); M=np.stack([f(M[:,c],28,'high') for c in (0,1)],1)*(np.clip(s.t/.7,0,1)*np.clip((s.D-s.t)/.9,0,1))[:,None]; M*=10**(rms/20)/np.sqrt((M**2).mean()); M=np.tanh(M*1.15)/1.15; M*=min(1.,.5/np.abs(M).max()); wv.write(p,SR,(np.clip(M,-.98,.98)*32767).astype(np.int16)); print('rms %.1f dB  pico %.1f dB (tope -6)'%(20*np.log10(np.sqrt((M**2).mean())),20*np.log10(np.abs(M).max())))
