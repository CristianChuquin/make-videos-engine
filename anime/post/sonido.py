"""sonido de la postproduccion: golpes de tambor, aire, pincel y papel, siempre por debajo de la voz. Lo llama hacer.py con el dict SONIDO de las escenas"""
import numpy as np,subprocess,json,math
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; rs=np.random.RandomState(3); db=lambda x:10**(x/20); bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
_s=rs.randn(int(.9*SR))*np.exp(-np.arange(int(.9*SR))/SR*6.5); _s=bp(_s,120,3800); _s/=np.sqrt((_s**2).sum())
def rev(x,k=.35): return np.r_[x,np.zeros(len(_s))]+k*fftconvolve(np.r_[x,np.zeros(len(_s))],_s)[:len(x)+len(_s)]
def taiko(f0=88,f1=44,d=.9,ruido=.5): t=np.arange(int(d*SR))/SR; f=f1+(f0-f1)*np.exp(-t*22); return rev(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*6.2)+ruido*bp(rs.randn(len(t)),180,1600)*np.exp(-t*48),.4)
def pincel(d=.42): n=int(d*SR); t=np.arange(n)/n; return bp(rs.randn(n),1500,6200)*np.sin(np.pi*t**.6)**1.5*(.55+.45*np.interp(np.arange(n),np.linspace(0,n,26),rs.rand(26)))
def aire(d=.5,a=300,b=2600,pico=.7): n=int(d*SR); t=np.arange(n)/n; x=rs.randn(n); return (bp(x,a,a*2.6)*(1-t*.6)+bp(x,b*.5,b*1.5)*t)*np.where(t<pico,(t/pico)**2.4,((1-t)/(1-pico))**1.6)
def hoja(d=.55):
    n=int(d*SR); x=np.zeros(n)
    for _ in range(46): p,q=rs.randint(0,max(1,n-2600)),rs.randint(300,2500); q=min(q,n-p); x[p:p+q]+=rs.randn(q)*np.exp(-np.arange(q)/q*5)*rs.rand()
    return bp(x,900,7500)*np.sin(np.pi*np.linspace(0,1,n)**.7)
def mide(f): r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vn','-af','loudnorm=I=-14:TP=-1.5:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; return float(json.loads(r[r.rindex('{'):r.rindex('}')+1])['input_i'])
def mezcla(base,out,S):
    B=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',base,'-vn','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2); N=len(B); F=np.zeros((N+3*SR,2),np.float32)
    def pon(x,t,g,pan=0.):
        i=max(0,int(t*SR)); x=x/(np.abs(x).max()+1e-9)*db(g); x=x[:len(F)-i]; F[i:i+len(x),0]+=x*min(1,1-pan); F[i:i+len(x),1]+=x*min(1,1+pan)
    for q in S.get('golpes',[]): pon(taiko(*q[2:]),q[0],q[1])
    for i,q in enumerate(S.get('aire',[])): pon(aire(q[1],*q[3:]),q[0],q[2],.25*(-1)**i)
    for q in S.get('sube',[]): pon(aire(q[1],180,3400,.985),q[0],q[2])
    for t in S.get('tajos',[]): pon(aire(.2,1500,5200,.35),t-.07,-17)
    for q in S.get('pincel',[]): pon(pincel(q[1]),q[0]+.03,q[2] if len(q)>2 else -25,rs.uniform(-.3,.3))
    for q in S.get('papel',[]): pon(hoja(q[1]),q[0],q[2])
    T=np.arange(len(F))/SR; du=np.ones(len(F),np.float32)
    for a,b in S.get('voz',[]): du=np.minimum(du,1-.35*np.clip(np.minimum((T-a)/.12,(b-T)/.12)+1,0,1))
    M=B+F[:N]*du[:N,None]
    if S.get('fin'): M=M*(1-np.clip((T[:N]-S['fin'])/max(.2,N/SR-S['fin']-.03),0,1))[:,None]**1.3
    g=1.
    for _ in range(3):
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','alimiter=limit=0.84:attack=3:release=60:level=false','-c:a','pcm_s16le',out],input=(M*g).astype(np.float32).tobytes(),check=True); l=mide(out)
        if abs(l+14)<.35 or not math.isfinite(l): break
        g*=db(min(6,-14-l))
    print(out,f'{N/SR:.2f} s, {l:.1f} LUFS')
