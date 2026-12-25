"""ambiente.py — sonido ambiental (modo AMBIENTAL). La toma se genera con Seed Audio 1.5; aquí se escribe el prompt y se arma la pista.
python3 ambiente.py prompt lluvia mar cascada piedra "un trueno lejano hacia la mitad"        → texto listo para generate_audio (sin voz ni música)
python3 ambiente.py revisa toma.wav                                                            → duración, silencios, nivel y si hay cambios bruscos
python3 ambiente.py pista salida.wav <duración s> mar.wav:-20 lluvia.wav:-24:12-40 …          → capas en bucle sin costura; archivo:nivel LUFS:entra-sale en segundos"""
import sys,subprocess as S,re,numpy as np,soundfile as sf
CAPA=dict(lluvia='steady rain falling on stone paving and leaves, individual drops close by, soft wash of rain further away',tormenta='heavy rain in gusts, water running along stone gutters, distant low thunder',mar='slow ocean swell breaking against rocks below, long hiss of foam pulling back',cascada='a tall thin waterfall landing in a stone pool, continuous and full',estanque='gentle water lapping in a stone basin, small drips',viento='wind moving around tall stone walls, slow gusts, no whistling',jardin='leaves and palm fronds rustling, a few distant birds',noche='night insects far away, very light air',piedra='the space is large and made of stone, long natural reverberation',interior='inside a vast stone hall, deep quiet room tone, slow drips with long echo',fuego='torches burning, soft low crackle',puerto='wooden hulls creaking, ropes tightening, water under a pier',madera='old timber beams creaking softly now and then')
def prompt(c):
    a=[CAPA.get(x,x) for x in c]; return ('Environmental field recording, 48 kHz stereo, realistic and natural. '+'Continuous from the first instant to the last: no fade in, no fade out, no silence, no cuts. '+'Layers: '+'; '.join(f'({i+1}) {x}' for i,x in enumerate(a))+'. Every layer keeps a steady level so the recording can be looped. '+'Absolutely no speech, no voices, no singing, no music, no melody, no interface sounds.')
def lufs(x,sr):
    r=S.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(sr),'-ac',str(x.shape[1]),'-i','-','-af','ebur128','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode(); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
def lee(p):
    x,sr=sf.read(p,always_2d=True); assert sr==48000,f'{p}: {sr} Hz; pásalo a 48000 con ffmpeg'; x=np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]; return x,sr
def nivel(x,sr,v=.05): k=int(v*sr); n=len(x)//k; return 20*np.log10(np.sqrt((x[:n*k].reshape(n,-1)**2).mean(1))+1e-9)
def limpia(x,sr):
    """quita el silencio de los bordes y los huecos internos (Seed Audio deja 1-1,7 s)"""
    q=nivel(x,sr); u=np.median(q)-22; ok=q>u; k=int(.05*sr); i=np.flatnonzero(ok); x=x[i[0]*k:(i[-1]+1)*k]; ok=ok[i[0]:i[-1]+1]; T=[];a=0
    for j in range(1,len(ok)+1):
        if j==len(ok) or ok[j]!=ok[j-1]: T.append((a,j,ok[a])); a=j
    P=[x[a*k:b*k] for a,b,s in T if s or b-a<8]; o=P[0]
    for p in P[1:]: o=cruza(o,p,int(min(.4*sr,len(o)//3,len(p)//3)))
    return o
def cruza(a,b,n):
    if n<2: return np.vstack([a,b])
    w=np.linspace(0,np.pi/2,n)[:,None]; return np.vstack([a[:-n],a[-n:]*np.cos(w)+b[:n]*np.sin(w),b[n:]])
def bucle(x,sr,d,c=4.):
    """repite hasta d segundos con cruces de potencia constante; cada vuelta empieza en otro punto para que no se note la repetición"""
    n=int(d*sr); r=np.random.RandomState(7); o=x; c=int(min(c*sr,len(x)//4))
    while len(o)<n: s=r.randint(0,max(1,len(x)//3)); o=cruza(o,x[s:],c)
    return o[:n].copy()
def pista(out,d,capas):
    sr=48000; M=np.zeros((int(d*sr),2))
    for q in capas:
        p=q.split(':'); x,_=lee(p[0]); x=bucle(limpia(x,sr),sr,d); x*=10**((float(p[1] if len(p)>1 else -20)-lufs(x,sr))/20)
        if len(p)>2: a,b=map(float,p[2].split('-')); t=np.arange(len(x))/sr; x*=(np.clip((t-a)/3,0,1)*np.clip((b-t)/3,0,1))[:,None]**.5
        M+=x
    f=int(min(1.2,d/6)*sr); M[:f]*=np.linspace(0,1,f)[:,None]**.5; M[-2*f:]*=np.linspace(1,0,2*f)[:,None]**.5; k=10**((-18-lufs(M,sr))/20); M=np.tanh(M*k/.84)*.84; sf.write(out,M,sr,subtype='PCM_24'); revisa(out)
def revisa(p):
    x,sr=sf.read(p,always_2d=True); q=nivel(x,sr,.1); u=q[10:-20] if len(q)>40 else q; e=S.run(['ffmpeg','-hide_banner','-i',p,'-af','silencedetect=n=-50dB:d=0.4','-f','null','-'],capture_output=True,text=True).stderr; print(f'{p}: {len(x)/sr:.2f} s · {lufs(x,sr):.1f} LUFS · pico {20*np.log10(abs(x).max()+1e-9):.1f} dB · silencios {len(re.findall("silence_start",e))} · salto mayor en 0,1 s: {abs(np.diff(u)).max():.1f} dB')
if __name__=='__main__':
    a=sys.argv[1:]; {'prompt':lambda:print(prompt(a[1:])),'revisa':lambda:revisa(a[1]),'pista':lambda:pista(a[1],float(a[2]),a[3:])}[a[0]]()
