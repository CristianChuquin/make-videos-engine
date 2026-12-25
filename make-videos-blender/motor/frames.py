"""frames de referencia: ficha de una carpeta y comparacion con lo que se va construyendo.
 python3 frames.py ficha CARPETA salida.jpg        hoja numerada + ficha.json (tamano, luz, paleta de 6 colores, contraste)
 python3 frames.py compara frame.png render.png salida.jpg     lado a lado, con paletas y diferencia de luz, color y contraste
 python3 frames.py calco   frame.png render.png salida.jpg     bordes del render en cian sobre el frame: dice si lo modelado cae en su sitio"""
import sys,os,re,glob,json,cv2,numpy as np
def orden(p): n=re.findall(r'\d+',os.path.basename(p)); return (int(n[0]) if n else 10**9,os.path.basename(p).lower())
def paleta(a,k=6):
    b=cv2.resize(a,(160,int(160*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA); L=cv2.cvtColor(b.astype(np.float32)/255,cv2.COLOR_BGR2LAB).reshape(-1,3); cv2.setRNGSeed(1); _,l,c=cv2.kmeans(L,k,None,(3,40,.3),4,cv2.KMEANS_PP_CENTERS); w=np.bincount(l.ravel(),minlength=k)/len(l); o=np.argsort(-w); return c[o],w[o]
def hexa(lab): b=np.clip(cv2.cvtColor(np.float32([[lab]]),cv2.COLOR_LAB2BGR)[0,0]*255,0,255).astype(int); return '#%02x%02x%02x'%(b[2],b[1],b[0])
def datos(a): L=cv2.cvtColor(a.astype(np.float32)/255,cv2.COLOR_BGR2LAB); c,w=paleta(a); return dict(ancho=a.shape[1],alto=a.shape[0],luz=round(float(L[...,0].mean()),1),contraste=round(float(L[...,0].std()),1),calidez=round(float(L[...,2].mean()),1),saturacion=round(float(np.hypot(L[...,1],L[...,2]).mean()),1),paleta=[[hexa(q),round(float(x),2)] for q,x in zip(c,w)])
def tira(a,h=34):
    c,w=paleta(a); t=np.zeros((h,a.shape[1],3),np.uint8); x=0
    for q,p in zip(c,w): n=int(round(p*a.shape[1])); s=hexa(q); t[:,x:x+n]=[int(s[5:7],16),int(s[3:5],16),int(s[1:3],16)]; x+=n
    return t
def ficha(d,out,alto=420,n=5):
    F=sorted([p for p in glob.glob(d+'/*') if p.lower().endswith(('.png','.jpg','.jpeg','.webp'))],key=orden); D={}; I=[]
    for i,p in enumerate(F,1): a=cv2.imread(p); D[i]=dict(archivo=os.path.basename(p),**datos(a)); s=alto/a.shape[0]; b=cv2.resize(a,(int(a.shape[1]*s),alto),interpolation=cv2.INTER_AREA); b=np.vstack([b,tira(b)]); cv2.putText(b,str(i),(10,44),0,1.5,(0,0,0),7); cv2.putText(b,str(i),(10,44),0,1.5,(0,255,255),3); I.append(b)
    n=min(n,len(I)); m=max(b.shape[1] for b in I); I=[cv2.copyMakeBorder(b,4,4,(m-b.shape[1])//2+4,m-b.shape[1]-(m-b.shape[1])//2+4,cv2.BORDER_CONSTANT) for b in I]; I+=[I[0]*0]*(-len(I)%n); cv2.imwrite(out,np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,88]); json.dump(D,open('ficha.json','w'),ensure_ascii=False,indent=1)
    for i,q in D.items(): print(i,q['archivo'],f"{q['ancho']}x{q['alto']}",'luz',q['luz'],'contraste',q['contraste'],'calidez',q['calidez'],' '.join(c for c,_ in q['paleta'][:4]),'' if min(q['ancho'],q['alto'])>=1000 else 'AVISO: resolucion baja')
def compara(f,r,out,alto=1000):
    a,b=cv2.imread(f),cv2.imread(r); A,B=datos(a),datos(b); e=lambda i: (lambda q:np.vstack([q,tira(q)]))(cv2.resize(i,(int(i.shape[1]*alto/i.shape[0]),alto),interpolation=cv2.INTER_AREA)); cv2.imwrite(out,np.hstack([e(a),e(b)]),[1,90]); pa,wa=paleta(a); pb,wb=paleta(b); dp=float(sum(w*np.linalg.norm(pb-q,axis=1).min() for q,w in zip(pa,wa))); print({k:(A[k],B[k]) for k in ('luz','contraste','calidez','saturacion')},'| distancia de paleta %.1f'%dp); print('CERCA' if dp<9 and abs(A['luz']-B['luz'])<7 and abs(A['contraste']-B['contraste'])<6 else 'LEJOS: corrige luz, luego color, luego contraste')
def calco(f,r,out):
    a=cv2.imread(f); b=cv2.resize(cv2.imread(r),(a.shape[1],int(round(cv2.imread(r).shape[0]*a.shape[1]/cv2.imread(r).shape[1]))),interpolation=cv2.INTER_AREA); h=min(a.shape[0],b.shape[0]); a=a[(a.shape[0]-h)//2:][:h]; b=b[(b.shape[0]-h)//2:][:h]; g=cv2.GaussianBlur(cv2.cvtColor(b,cv2.COLOR_BGR2GRAY),(0,0),1.2); v=np.median(g); e=cv2.dilate(cv2.Canny(g,.5*v,1.1*v),np.ones((2,2)))>0; o=(a*.75).astype(np.uint8); o[e]=(255,255,0); cv2.imwrite(out,o,[1,91])
if __name__=='__main__': q=sys.argv; dict(ficha=ficha,compara=compara,calco=calco)[q[1]](*q[2:])
