"""reparte.py - reparte en la GPU el render de una escena hecha con motor/bl.py (paquete_motor.sh la mete como trabajo.py).
TRABAJOS="A@0-480@0:1040@7 B@0-480@1010:1920@18@DN"   carpeta @ cuadros @ franja (o 'todo') @ muestras @ DN si limpia ruido
MODO=medir: 8 cuadros repartidos de cada trabajo y segundos por cuadro · MODO=render: 1 de cada PASO y despues el resto; reanudable
ESCENA=escena.py · N=procesos · DEV=OPTIX · LIM=segundos. Escribe estado.json a cada rato"""
import subprocess as S,os,sys,time,glob,json
X=os.environ.get; os.chdir(os.path.dirname(os.path.abspath(__file__))); T0=time.time(); LIM=float(X('LIM','3300')); N=int(X('N','6')); E=X('ESCENA','escena.py'); R=dict(modo=X('MODO','medir'),pasos=[])
def lista(q): return [int(x) for x in q.split(',')] if '-' not in q else list(range(*[int(x) for x in q.split('-')]))
J=[(lambda p:dict(d=p[0],L=lista(p[1]),fr=None if p[2]=='todo' else p[2],spp=p[3],dn='1' if len(p)>4 else '0'))(j.split('@')) for j in X('TRABAJOS').split()]
def guarda(**k): R.update(k,t=round(time.time()-T0,1),hechos={j['d']:len(glob.glob(j['d']+'/*.exr')) for j in J}); json.dump(R,open('estado.json','w'),indent=1)
def corre(j,d,L):
    L=[f for f in L if not os.path.exists(f'{d}/{f:04d}.exr')]
    if not L: return True
    n=min(N,len(L)); t=time.time(); os.makedirs(d,exist_ok=True); P=[S.Popen([sys.executable,E,d,','.join(map(str,L[k::n]))]+([j['fr']] if j['fr'] else []),env=dict(os.environ,SPP=j['spp'],DN=j['dn'],TH=str(max(1,(os.cpu_count() or 2)//n)),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'),stdout=open(f'{d}/log_{k}.txt','a'),stderr=S.STDOUT) for k in range(n)]
    while any(p.poll() is None for p in P):
        time.sleep(1); guarda()
        if time.time()-T0>LIM: [p.kill() for p in P]; print('LIMITE',flush=True); return False
    q=sorted(os.path.getmtime(f'{d}/{f:04d}.exr') for f in L if os.path.exists(f'{d}/{f:04d}.exr')); r=dict(carpeta=d,pedidos=len(L),hechos=len(q),pared=round(time.time()-t,1),errores=[x.strip() for k in range(n) for x in open(f'{d}/log_{k}.txt',errors='ignore') if ('Error' in x or 'out of memory' in x) and 'opening' not in x][:3])
    if len(q)>n: r['s_por_cuadro']=round((q[-1]-q[n-1])/(len(q)-n),3)
    R['pasos'].append(r); print(json.dumps(r),flush=True); guarda(); return True
if R['modo']=='medir': [corre(j,'m_'+j['d'],j['L'][::max(1,len(j['L'])//max(8,3*N))]) for j in J]
else:
    for p in (int(X('PASO','10')),1):
        if not all(corre(j,j['d'],j['L'][::p]) for j in J): sys.exit()
guarda(fin=True); print('FIN',round(time.time()-T0),flush=True)
