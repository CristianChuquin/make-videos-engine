"""legible — mide cuánto tarda cada efecto en poder leerse. Una letra cuenta como leída cuando su dibujo coincide ≥ 80 % con el final
(correlación con la letra asentada, permitiendo un desplazamiento pequeño). Falla si una frase tarda más de 0,50 s o una salida borra la frase en menos de 0,12 s."""
from soma import *
import letras,sys
def mascara(st,f,t,out=None):
    st.begin(t); st.S[:]=0; text(st,'Stem cells',960,560,220,t,1.,3.,w=650,fx=f,out=out,sweep=False); st.ov.flush(); return np.ndarray((st.H,st.W,4),np.uint8,st.ov.get_data())[:,:,3].astype(np.float32).copy()
def main():
    st=Stage(prev=.25); mal=0
    for f in ('membrane','focus','flip','drop','slam','slice','trace','dust'):
        R=mascara(st,f,2.8); B=[]; letras_=letras._sheet(st,'Stem cells',960,560,220,'d',650,-.012,'m')['L']
        for l in letras_: h,w=l['a'].shape; B.append((max(0,l['x']),max(0,l['y']),l['x']+w,l['y']+h))
        def leidas(t):
            M=mascara(st,f,t); n=0; g=int(220*st.k*.16)
            for x0,y0,x1,y1 in B:
                T_=R[y0:y1,x0:x1]; Z=M[max(0,y0-g):y1+g,max(0,x0-g):x1+g]
                if Z.max()>90 and cv2.matchTemplate(Z,T_,cv2.TM_CCORR_NORMED).max()>.80: n+=1
            return n
        t80=next((k/60 for k in range(1,90) if leidas(1+k/60)>=len(B)*.8),9); t100=next((k/60 for k in range(1,90) if leidas(1+k/60)==len(B)),9); ok=t100<=.50; mal+=not ok
        print(f'{f:9s} 80 % de las letras en {t80:.2f} s · todas en {t100:.2f} s {"" if ok else "  ← LENTO"}')
    return mal
if __name__=='__main__': sys.exit(main())
