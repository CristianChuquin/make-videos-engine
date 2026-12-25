"""camara de la imagen: punto de fuga, horizonte, escala. Todo sale de medir la foto.
Ejes: X derecha, Y al fondo, Z arriba, en metros. La camara esta en (0,0,HC) y mira a +Y.
  x = VX + X*F/Y        y = VY + (HC-Z)*F/Y
Uso:  python3 camara.py rejilla foto.png salida.jpg x0 y0 x1 y1 escala paso      (vista aclarada con coordenadas, para medir)
      python3 camara.py planta  foto.png salida.jpg X0 X1 Y0 Y1                  (el suelo visto desde arriba: la prueba de la calibracion)"""
import json,sys,numpy as np,cv2
class Camara:
    def __init__(s,W,H,F,VX,VY,HC): s.W,s.H,s.F,s.VX,s.VY,s.HC=int(W),int(H),float(F),float(VX),float(VY),float(HC)
    def guarda(s,p='camara.json'): json.dump(s.__dict__,open(p,'w')); return s
    @staticmethod
    def lee(p='camara.json'): return Camara(**json.load(open(p)))
    def pix(s,X,Y,Z): return s.VX+X*s.F/Y,s.VY+(s.HC-Z)*s.F/Y                      # mundo -> pixel
    def en(s,x,y,D): return (x-s.VX)*D/s.F,D,s.HC-(y-s.VY)*D/s.F                     # pixel a profundidad D -> mundo
    def suelo(s,x,y): Y=s.HC*s.F/np.maximum(y-s.VY,1e-3); return (x-s.VX)*Y/s.F,Y    # pixel del suelo (Z=0) -> mundo
def fuga(rectas):
    "punto de fuga: cruce por minimos cuadrados de rectas (x1,y1,x2,y2) que en la realidad son paralelas"
    A=[];b=[]
    for x1,y1,x2,y2 in rectas: n=np.array([y2-y1,x1-x2],float); n/=np.linalg.norm(n); A.append(n); b.append(n@[x1,y1])
    p,r,_,_=np.linalg.lstsq(np.array(A),np.array(b),rcond=None); return p,float(np.sqrt(np.mean((np.array(A)@p-b)**2)))
def por_personas(L,alto=1.72):
    "L: [(y_pies,y_cabeza),...] de gente de pie en el mismo suelo -> (horizonte VY, altura de camara HC)"
    p=np.array([q[0] for q in L],float); h=np.array([q[0]-q[1] for q in L],float); w=np.ones(len(L))
    for _ in range(12): a,b=np.polyfit(p,h,1,w=w); r=h-(a*p+b); w=1/(1+(r/max(3,np.median(np.abs(r))*1.5))**2)
    return -b/a,alto/a
def rejilla(foto,out,x0,y0,x1,y1,esc=2.,paso=50,gam=.5):
    a=cv2.imread(foto) if isinstance(foto,str) else foto; b=np.clip((a[y0:y1,x0:x1]/255.)**gam*255,0,255).astype(np.uint8); d=cv2.resize(b,None,fx=esc,fy=esc,interpolation=cv2.INTER_CUBIC)
    for x in range((x0//paso+1)*paso,x1,paso): X=int((x-x0)*esc); cv2.line(d,(X,0),(X,d.shape[0]),(200,200,0) if x%100==0 else (100,100,0),1); cv2.putText(d,str(x),(X+2,12),0,.42,(255,255,255),1)
    for y in range((y0//paso+1)*paso,y1,paso): Y=int((y-y0)*esc); cv2.line(d,(0,Y),(d.shape[1],Y),(200,200,0) if y%100==0 else (100,100,0),1); cv2.putText(d,str(y),(2,Y-3),0,.42,(255,255,255),1)
    cv2.imwrite(out,d,[1,89])
def planta(foto,cam,out,X0,X1,Y0,Y1,gam=.55,ancho=1000):
    a=cv2.imread(foto) if isinstance(foto,str) else foto; k=ancho/(X1-X0); alto=int(min(1500,(Y1-Y0)*k)); XX,YY=np.meshgrid(np.linspace(X0,X1,ancho,dtype=np.float32),np.linspace(Y1,Y0,alto,dtype=np.float32)); mx,my=cam.pix(XX,YY,0.); e=a.shape[1]/cam.W
    b=cv2.remap(a,(mx*e).astype(np.float32),(my*e).astype(np.float32),cv2.INTER_LINEAR); b=np.clip((b/255.)**gam*255,0,255).astype(np.uint8); p=1 if Y1-Y0<30 else 2 if Y1-Y0<80 else 5
    for X in range(int(np.ceil(X0)),int(X1)+1): i=int((X-X0)/(X1-X0)*ancho); cv2.line(b,(i,0),(i,alto),(120,120,0),1); cv2.putText(b,str(X),(i+2,12),0,.45,(255,255,255),1)
    for Y in range(int(np.ceil(Y0)),int(Y1)+1,p): j=int((Y1-Y)/(Y1-Y0)*alto); cv2.line(b,(0,j),(ancho,j),(120,120,0),1); cv2.putText(b,str(Y),(2,j-2),0,.45,(255,255,255),1)
    cv2.imwrite(out,b,[1,89])
if __name__=='__main__':
    q=sys.argv
    if q[1]=='rejilla': rejilla(q[2],q[3],*[int(v) for v in q[4:8]],float(q[8]),int(q[9]))
    elif q[1]=='planta': planta(q[2],Camara.lee(),q[3],*[float(v) for v in q[4:8]])
