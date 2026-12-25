"""trabajo.py — reparte el render en la GPU. ESCENAS="escA.py:rA escB.py:rB" · MODO=medir|render|empacar
(un tercer dato fija las muestras de esa escena: "escA.py:rA:40"; sin él manda SPP)
medir: segundos por cuadro de cada escena con SPP y N dados (FR_<carpeta>=segundos sueltos; si no, reparte MUE cuadros)
render: primero 1 de cada PASO cuadros de todo el video (se puede mirar entero enseguida) y luego el resto. Reanudable.
empacar: revela y deja <carpeta>.mp4 (10 bits) + .json. LIM corta. Escribe estado.json a cada rato."""
import subprocess as S,os,sys,time,glob,json
X=os.environ.get; W=os.path.dirname(os.path.abspath(__file__)); os.chdir(W); T0=time.time(); LIM=float(X('LIM','3300')); N=int(X('N','8')); EE=[e.split(':') for e in X('ESCENAS','').split()]; ESC=[e[:2] for e in EE]; MUES={e[1]:e[2] for e in EE if len(e)>2}; MODO=X('MODO','medir'); R=dict(modo=MODO,pasos=[])
def guarda(**k): R.update(k,t=round(time.time()-T0,1),hechos={d:len(glob.glob(d+'/*.json')) for _,d in ESC}); json.dump(R,open('estado.json','w'),indent=1)
def corre(e,d,paso,n,**env):
    os.makedirs(d,exist_ok=True); a=len(glob.glob(d+'/*.json')); t=time.time(); P=[S.Popen([sys.executable,e,d,str(paso*n),str(paso*k)],env=dict(os.environ,TH=str(max(1,(os.cpu_count() or 2)//n)),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',**env),stdout=open(f'{d}/log_{k}.txt','a'),stderr=S.STDOUT) for k in range(n)]
    while any(p.poll() is None for p in P):
        time.sleep(1); guarda()
        if time.time()-T0>LIM: [p.kill() for p in P]; print('LIMITE',flush=True); break
    h=len(glob.glob(d+'/*.json'))-a; w=time.time()-t; r=dict(escena=e,paso=paso,n=n,hechos=h,pared=round(w,1),mal=[k for k,p in enumerate(P) if p.poll() not in (0,None)]); R['pasos'].append(r); print(json.dumps(r),flush=True); guarda(); return time.time()-T0<LIM
if MODO=='medir':
    for e,d in ESC:
        L=X('FR_'+d,'').split(',')
        P=[S.Popen([sys.executable,e,'m_'+d,'1','0'],env=dict(os.environ,FR=','.join(L[k::N]),TH=str(max(1,(os.cpu_count() or 2)//N)),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'),stdout=open(f'lm_{d}_{k}.txt','w'),stderr=S.STDOUT) for k in range(min(N,len(L)))]; t=time.time()
        while any(p.poll() is None for p in P):
            time.sleep(.3)
            if time.time()-T0>LIM: [p.kill() for p in P]
        q=sorted(os.path.getmtime(f) for f in glob.glob('m_'+d+'/*.json')); m=len(P); r=dict(escena=e,hechos=len(q),pared=round(time.time()-t,1),errores=[x.strip() for k in range(m) for x in open(f'lm_{d}_{k}.txt',errors='ignore') if ('Error' in x or 'out of memory' in x) and 'opening' not in x][:3])
        if len(q)>m: r['s_por_cuadro']=round((q[-1]-q[m-1])/(len(q)-m),3)
        R['pasos'].append(r); print(json.dumps(r),flush=True); guarda()
    import revela,cv2,numpy as np; F=[f for _,d in ESC for f in sorted(glob.glob('m_'+d+'/*.exr'))[::max(1,len(glob.glob('m_'+d+'/*.exr'))//2)][:2]]; g=[cv2.resize((revela.revela(f)[0][...,::-1]*255).astype(np.uint8),(960,540),interpolation=cv2.INTER_AREA) for f in F]; g+=[g[0]*0]*(len(g)%2); cv2.imwrite('hoja.jpg',np.vstack([np.hstack(g[i:i+2]) for i in range(0,len(g),2)]),[1,85])
if MODO=='render':
    for p in ([int(X('PASO','10'))] if int(X('PASO','10'))>1 else [])+([1] if X('SOLO_PASO') is None else []):
        for e,d in ESC:
            if not corre(e,d,p,N,**({'SPP':MUES[d]} if d in MUES else {})): sys.exit()
if MODO=='empacar':
    for e,d in ESC: S.run([sys.executable,'revela.py',d,d+'.mp4'],check=True); guarda()
guarda(fin=True); print('FIN',round(time.time()-T0),flush=True)
