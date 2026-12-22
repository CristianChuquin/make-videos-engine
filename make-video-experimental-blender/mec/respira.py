"""respira.py <master.wav> <words.json> <duración objetivo> <salida.wav> — abre las pausas entre beats y entre frases (ninguna pasa de .95 s) para llegar a la duración pedida; reescribe los tiempos en words.json"""
import sys,json,re,numpy as np,soundfile as sf
a,sr=sf.read(sys.argv[1],always_2d=True); W=json.load(open(sys.argv[2])); goal=float(sys.argv[3]); L=[(b,i,w,t) for b in sorted(W,key=int) for i,(w,t) in enumerate(W[b])]
m=np.abs(a).mean(1); k=int(.01*sr); e=np.sqrt((m[:len(m)//k*k].reshape(-1,k)**2).mean(1)); q=20*np.log10(e+1e-9)<-42
def pausa(t):                                    # tramo mudo que precede a la palabra que empieza en t
    i=int(t/.01)+6; best=None
    for j in range(i,max(0,i-90),-1):
        if q[min(j,len(q)-1)]:
            s=j
            while s>0 and q[s-1]: s-=1
            f=j
            while f<len(q)-1 and q[f+1]: f+=1
            if best is None or f-s>best[1]-best[0]: best=(s,f)
            if f-s>=15: break
    return best
P=[]
for n in range(1,len(L)):
    if L[n][0]!=L[n-1][0] or L[n-1][2][-1] in '.?!:': 
        g=pausa(L[n][3])
        if g and g[1]-g[0]>=12: P.append([(g[0]+g[1])/2*.01,(g[1]-g[0]+1)*.01,L[n][0]!=L[n-1][0],L[n][3]])
ini=fin=.6; falta=goal-len(a)/sr-ini-fin; tope=[max(0,.93-p[1]) for p in P]; peso=[1.6 if p[2] else .55 for p in P]; add=[0]*len(P)
for _ in range(60):
    r=falta-sum(add); lib=[i for i in range(len(P)) if add[i]<tope[i]-1e-6]
    if r<1e-4 or not lib: break
    z=sum(peso[i] for i in lib)
    for i in lib: add[i]=min(tope[i],add[i]+r*peso[i]/z)
o=[np.zeros((int(ini*sr),a.shape[1]))]; c=0
for p,d in zip(P,add): s=int(p[0]*sr); o+=[a[c:s],np.zeros((int(d*sr),a.shape[1]))]; c=s
o+=[a[c:],np.zeros((int(fin*sr),a.shape[1]))]; x=np.concatenate(o); N=int(goal*sr); x=x[:N] if len(x)>N else np.r_[x,np.zeros((N-len(x),a.shape[1]))]; sf.write(sys.argv[4],x,sr)
for b in W: W[b]=[[w,round(t+ini+sum(d for p,d in zip(P,add) if p[0]<t+.03),3)] for w,t in W[b]]
json.dump(W,open('words.json','w'),ensure_ascii=False); print(f'{len(x)/sr:.2f} s · pausas abiertas {len(P)} · la mayor queda en {max(p[1]+d for p,d in zip(P,add)):.2f} s')
