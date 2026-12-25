"""control de calidad con numeros. Cada orden dice si pasa.
 python3 revisa.py hoja CARPETA 0,60,120 columnas escala salida.jpg          hoja de contacto (PNG o EXR)
 python3 revisa.py encuadre foto.png cuadro.png salida.jpg                   color y contraste zona por zona contra la imagen original
 python3 revisa.py parpadeo CARPETA 330,331,332,333,334                      ruido que cambia entre cuadros seguidos
 python3 revisa.py saltos CARPETA                                            cambios bruscos, brillo y nitidez en toda la toma
 python3 revisa.py video archivo.mp4 cuadros                                 cuadros, duracion y decodificacion"""
import sys,os,glob,subprocess,cv2,numpy as np
def lee(p):
    if p.endswith('.exr'):
        from acabado import exr,l2s; return np.clip(l2s(np.clip(exr(p),0,1))*255+.5,0,255).astype(np.uint8)
    return cv2.imread(p)
def arch(d,i): p=f'{d}/{int(i):04d}'; return p+'.png' if os.path.exists(p+'.png') else p+'.exr'
def hoja(d,L,n,e,out): I=[cv2.resize(lee(arch(d,i)),None,fx=e,fy=e,interpolation=cv2.INTER_AREA) for i in L]; [cv2.putText(I[k],str(L[k]),(8,24),0,.7,(0,255,255),2) for k in range(len(I))]; I+=[I[0]*0]*(-len(I)%n); cv2.imwrite(out,np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,90])
def encuadre(foto,cuadro,out,n=(8,5)):
    a=lee(foto); b=lee(cuadro); E=b.shape[1]/a.shape[1]; f=cv2.resize(a,(b.shape[1],int(round(a.shape[0]*E))),interpolation=cv2.INTER_AREA if E<1 else cv2.INTER_LANCZOS4); y=(f.shape[0]-b.shape[0])//2; f=f[y:y+b.shape[0]] if y>=0 else f; b=b[:len(f)]; H,W=f.shape[:2]; mal=[]; M=np.hstack([f,b]).copy()
    for i in range(n[0]):
        for j in range(n[1]):
            s=np.s_[H*i//n[0]:H*(i+1)//n[0],W*j//n[1]:W*(j+1)//n[1]]; d=b[s].reshape(-1,3).mean(0)-f[s].reshape(-1,3).mean(0); k=np.abs(d).max(); mal.append((k,i,j,d.round(0).tolist()))
            if k>9: cv2.rectangle(M,(W+W*j//n[1],H*i//n[0]),(W+W*(j+1)//n[1],H*(i+1)//n[0]),(0,0,255),3)
    mal.sort(reverse=True); cv2.imwrite(out,cv2.resize(M,None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA),[1,88]); k=sum(m[0]>9 for m in mal); print('zonas lejos de la imagen (fila, columna, dif BGR):',[(m[1],m[2],m[3]) for m in mal[:6]]); print('PASA' if k<=n[0]*n[1]*.15 else 'NO PASA',f'- {k} de {n[0]*n[1]} zonas difieren mas de 9/255. Las que tienen gente o autos nuevos son normales')
def parpadeo(d,L,lado=90):
    I=[cv2.cvtColor(lee(arch(d,i)),cv2.COLOR_BGR2GRAY).astype(np.float64) for i in L]; H,W=I[0].shape; R=[]
    for y in range(0,H-lado,lado):
        for x in range(0,W-lado,lado):
            c=[q[y:y+lado,x:x+lado] for q in I]; r=[]
            for k in range(len(c)-1): (u,v),_=cv2.phaseCorrelate(c[k],c[k+1]); r.append(np.abs(cv2.warpAffine(c[k],np.float32([[1,0,u],[0,1,v]]),(lado,lado),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)-c[k+1])[6:-6,6:-6].mean())
            R.append((np.mean(r),x,y))
    v=np.array([r[0] for r in R]); print('residuo mediano %.2f/255'%np.median(v),'peores',[(round(a,1),x,y) for a,x,y in sorted(R,reverse=True)[:5]]); print('PASA' if np.median(v)<2.6 else 'NO PASA: mas muestras o DN=1')
def saltos(d):
    F=sorted(glob.glob(d+'/*.png') or glob.glob(d+'/*.exr')); p=None;D=[];B=[];S=[]
    for a in F: q=cv2.cvtColor(lee(a),cv2.COLOR_BGR2GRAY); s=cv2.resize(q,(270,int(270*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_AREA).astype(np.float32); B.append(s.mean()); S.append(cv2.Laplacian(cv2.GaussianBlur(q,(0,0),1),cv2.CV_32F).std()); D.append(0 if p is None else np.abs(s-p).mean()); p=s
    D=np.array(D[1:]);B=np.array(B);S=np.array(S); j=np.abs(np.diff(D)); m=max(np.median(D),.2); r=[(int(k)+2,round(float(j[k]),2)) for k in np.argsort(-j)[:5]]; b=np.abs(np.diff(B)); print(len(F),'cuadros. movimiento %.2f-%.2f'%(D.min(),D.max()),'| saltos mayores',r,'| brillo entre cuadros max %.2f en %d'%(b.max(),b.argmax()+1),'| nitidez pares %.2f impares %.2f'%(S[::2].mean(),S[1::2].mean())); ok=j.max()<.3*m+.12 and b.max()<.6 and abs(S[::2].mean()/S[1::2].mean()-1)<.03; print('PASA' if ok else 'MIRA los cuadros senalados: puede ser algo que entra o sale, o un fallo')
def video(p,n): o=subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,nb_frames,duration','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip(); e=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','null','-'],capture_output=True,text=True).stderr; print(o,'| %.0f MB'%(os.path.getsize(p)/1e6)); print('PASA' if not e and f',{n}' in o.split('\n')[0] else 'NO PASA '+e[:200])
if __name__=='__main__':
    q=sys.argv; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); L=lambda s:[int(x) for x in s.split(',')]
    dict(hoja=lambda:hoja(q[2],L(q[3]),int(q[4]),float(q[5]),q[6]),encuadre=lambda:encuadre(*q[2:5]),parpadeo=lambda:parpadeo(q[2],L(q[3])),saltos=lambda:saltos(q[2]),video=lambda:video(q[2],int(q[3])))[q[1]]()
