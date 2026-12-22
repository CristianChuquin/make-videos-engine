"""hoja.py <carpeta> <salida.jpg> [columnas] [cada] — hoja de contacto de los EXR de una carpeta, ya revelados y con su segundo"""
import sys,glob,os; A=sys.argv[1:]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import revela,cv2,numpy as np
n=int(A[2]) if len(A)>2 else 3; k=int(A[3]) if len(A)>3 else 1; F=sorted(glob.glob(A[0]+'/*.exr'))[::k]; I=[]
for f in F: i=cv2.resize((revela.revela(f,(960,540))[0][...,::-1]*255).astype(np.uint8),(640,360),interpolation=cv2.INTER_AREA).copy(); cv2.putText(i,'%.2f'%(int(f[-9:-4])/30),(8,26),0,.8,(0,255,255),2); I.append(i)
I+=[I[0]*0]*(-len(I)%n); cv2.imwrite(A[1],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,85]); print(len(F),'cuadros →',A[1])
