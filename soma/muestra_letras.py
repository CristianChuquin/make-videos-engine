"""muestra_letras — hoja con cada efecto de texto en el tiempo (fila = entrada/salida). python3 muestra_letras.py salida.jpg"""
from piezas import *
import sys,letras
F_=['membrane','focus','flip','drop','slam','trace','dust','slice']; U=(.13,.25,.40,.60,1.2,2.15)
if __name__=='__main__':
    st=Stage(prev=.2); R=[]
    for i,f in enumerate(F_):
        r=[]
        for u in U:
            st.alpha=1.; st.fade=1.; t=i*3+u; st.begin(t); st.cam(0,0,1); bgd(st,[DARK,PLUM,TEAL,WARM][i%4]); T(st,'Stem cells',960,560,300,t,i*3+.05,i*3+1.95,fx=f,w=650); S_(st,'two different futures',960,730,84,t,i*3+.5,i*3+1.95,anchor='m',fx=['glide','lumen','scan'][i%3]); g=st.end().copy(); 
            if u==U[0]: cv2.putText(g,f'{f} / {letras.PAIR[f]}',(8,st.H-10),0,.5,(255,255,255),1,cv2.LINE_AA)
            r.append(g)
        R.append(np.hstack(r))
    cv2.imwrite(sys.argv[1] if len(sys.argv)>1 else 'letras.jpg',np.vstack(R),[1,86])
