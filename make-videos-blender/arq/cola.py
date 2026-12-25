"""cola.py <escena.py> <carpeta> [procesos] — render reanudable de una escena entera. Salta los cuadros hechos: si se corta, se lanza igual.
Sin GPU: 1 proceso. En la GPU no se usa esto sino gpu/trabajo.py.
Variables: LIM segundos máximos (585 por tanda aquí) · PC % de 1920x1080 (100, u 85 = 1632x918) · SPP muestras de luz · DEV CPU|OPTIX|CUDA · PASO 1 = todos los cuadros, 6 = 5 por segundo (borrador)"""
import subprocess,sys,os,time,glob
e,out,n=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 1; T=time.time(); LIM=float(os.environ.get('LIM','585')); K=int(os.environ.get('PASO','1')); os.makedirs(out,exist_ok=True); a=len(glob.glob(out+'/*.json'))
P=[]
for k in range(n): P.append(subprocess.Popen([sys.executable,e,out,str(K*n),str(K*k)],env=dict(os.environ,TH=os.environ.get('TH',str(max(1,(os.cpu_count() or 2)//n)))),stdout=open(f'{out}/log_{k}.txt','a'),stderr=subprocess.STDOUT))
while any(p.poll() is None for p in P) and time.time()-T<LIM: time.sleep(1)
fin=all(p.poll() is not None for p in P); [p.terminate() for p in P if p.poll() is None]; [p.wait() for p in P]; b=len(glob.glob(out+'/*.json'))
print(f'{b} cuadros (+{b-a} en {time.time()-T:.0f} s)','TERMINADA' if fin and all(p.returncode==0 for p in P) else 'ERROR: mira log_*.txt' if fin else 'sigue: lánzala otra vez')
