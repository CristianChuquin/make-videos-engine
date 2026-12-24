"""rotulo — logotipo de anime para el cierre: letras latinas macizas dibujadas a mano, encajadas en un bloque con volumen y contornos.
Cada letra cae convertida en lo que dice el nombre (petalo, hoja, pluma, copo, brasa) o entra con golpe o tinta.
    from rotulo import Rotulo
    LOGO=Rotulo(['FLORES','CARMESÍ'],japones='深紅の花',simbolo=(0,2,'amapola'),entrada='petalo')
    fr,z,dx,dy,giro,ab=LOGO.cuadro(fr,t,A)              A = segundo en que empieza
    SONIDO=LOGO.sonido(A)                                sus golpes, roces y aire, para sumar a los tuyos
Prueba: python3 rotulo.py "LUNA,ROTA" 壊れた月 pluma "#3c6ee0" 1,3:luna salida.jpg [1080x1920]"""
import sys,os
if __name__=='__main__' and len(sys.argv)>7: os.environ['POST_TAM']=sys.argv[7]
from post import *
from post import _F
from soma import gpath
import hashlib,inspect,tempfile
def _iv(x,a,b): return np.clip((x-a)/(b-a),0,1)
def _curva(P,n=90):
    P=np.float32(P); m=len(P); X=[]
    for i in range(m-1): a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(m-1,i+2)]; t=np.linspace(0,1,n//(m-1)+1)[:,None]; X.append((.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))[:-1 if i<m-2 else None])
    return np.concatenate(X)
# trazo de letra: (puntos, anchos [ini, medio, fin], corte ini, corte fin, punta)   caja 0-100, y hacia abajo
L={
'F':(70,[([(17,-6),(18,45),(11,118)],[25,29,24],-8,0,.42),([(6,13),(44,11),(88,1)],[25,24,17],6,-9,0),([(16,52),(40,51),(66,45)],[22,21,14],0,-8,0)]),
'L':(62,[([(18,-9),(17,45),(18,90)],[22,29,28],-9,0,0),([(8,89),(38,90),(78,78)],[28,26,15],0,-10,0)]),
'R':(84,[([(17,2),(17,50),(11,108)],[27,29,24],-6,0,.30),([(6,12),(56,6),(92,31),(58,59),(18,62)],[21,25,15],5,0,0),([(40,58),(66,84),(118,128)],[24,31,20],0,0,.55)]),
'R2':(84,[([(17,2),(17,50),(11,110)],[27,29,24],-6,0,.30),([(6,12),(56,6),(92,31),(58,59),(18,62)],[21,25,15],5,0,0),([(40,58),(66,80),(98,104)],[24,31,27],0,8,0)]),
'E':(66,[([(18,3),(17,50),(18,95)],[27,29,28],-7,0,0),([(9,13),(38,11),(74,3)],[25,23,16],0,-9,0),([(14,52),(36,51),(62,46)],[21,20,14],0,-8,0),([(9,92),(40,92),(80,82)],[26,24,15],0,-9,0)]),
'S':(70,[([(74,15),(50,5),(23,16),(21,39),(46,52),(62,70),(50,93),(24,97),(-8,84)],[17,31,21],7,0,.20)]),
'S2':(72,[([(90,3),(54,3),(23,16),(21,39),(46,52),(62,70),(50,93),(24,97),(-6,86)],[14,31,21],10,0,.18)]),
'C':(76,[([(80,20),(54,5),(24,19),(14,52),(28,86),(58,97),(96,80)],[17,34,20],8,0,.22)]),
'A':(100,[([(54,0),(37,48),(-4,114)],[20,24,20],0,0,.34),([(47,-4),(70,46),(102,104)],[23,29,27],-5,8,0),([(18,79),(50,77),(82,74)],[13,13,12],0,0,0)]),
'M':(106,[([(23,5),(19,52),(5,113)],[27,28,22],-6,0,.32),([(20,3),(37,38),(53,80)],[25,28,20],0,0,.15),([(86,-2),(69,34),(53,80)],[24,25,20],0,0,.15),([(85,-5),(90,46),(95,104)],[25,32,29],-6,6,0)]),
'I':(32,[([(17,24),(18,64),(11,126)],[27,29,24],-7,0,.40)])}
# el resto del abecedario, con la misma mano
_t=lambda *q:[([p for p in a],b,c,d,e) for a,b,c,d,e in q]
_P=([(17,2),(17,50),(11,112)],[27,29,24],-6,0,.32); _P0=([(17,2),(17,50),(17,97)],[27,29,28],-6,0,0)
L.update({
'B':(82,_t(_P0,([(6,11),(50,5),(78,27),(50,48),(18,50)],[22,24,14],5,0,0),([(18,50),(66,49),(90,73),(56,96),(5,93)],[14,28,24],0,0,0))),
'D':(90,_t(_P0,([(5,12),(58,5),(95,46),(66,92),(5,94)],[22,31,24],5,0,0))),
'G':(90,_t(([(80,20),(54,5),(24,19),(14,52),(28,86),(56,95),(80,80)],[17,34,22],8,0,0),([(83,50),(83,76),(76,118)],[24,26,20],-4,0,.38),([(50,58),(68,56),(96,49)],[17,18,14],0,-6,0))),
'H':(88,_t(_P,([(80,-4),(81,46),(80,99)],[25,29,28],-6,6,0),([(16,55),(48,52),(82,46)],[20,20,18],0,0,0))),
'J':(66,_t(([(54,2),(56,46),(48,82),(26,95),(-6,82)],[27,30,20],-6,0,.26),([(20,13),(48,10),(80,1)],[20,20,14],5,-8,0))),
'K':(84,_t(_P,([(88,-5),(60,32),(20,60)],[23,25,18],-7,0,0),([(40,46),(64,80),(112,126)],[24,30,20],0,0,.50))),
'N':(94,_t(_P,([(14,0),(48,46),(84,98)],[24,30,26],-6,0,0),([(86,-12),(85,40),(84,98)],[22,26,24],-6,5,0))),
'O':(94,_t(([(52,4),(20,14),(11,50),(24,88),(52,96),(84,82),(90,46),(76,13),(46,5)],[24,31,24],0,0,0))),
'P':(80,_t(_P,([(6,12),(54,5),(88,34),(56,64),(18,64)],[21,27,16],5,0,0))),
'Q':(96,_t(([(52,4),(20,14),(11,50),(24,88),(52,96),(84,82),(90,46),(76,13),(46,5)],[24,31,24],0,0,0),([(56,68),(76,92),(112,122)],[20,25,18],0,0,.50))),
'T':(82,_t(([(-2,15),(42,11),(92,0)],[27,26,17],7,-10,0),([(44,8),(43,56),(34,124)],[28,30,24],0,0,.40))),
'U':(90,_t(([(17,-6),(13,46),(22,84),(50,95),(76,84),(82,44),(84,-8)],[27,31,24],-7,6,0),)),
'V':(90,_t(([(6,-6),(24,46),(48,102)],[26,30,24],-6,0,.18),([(88,-10),(68,44),(42,116)],[22,26,20],-5,0,.34))),
'W':(124,_t(([(6,-6),(18,46),(34,100)],[25,28,22],-6,0,.18),([(62,14),(50,54),(32,108)],[22,23,18],0,0,.24),([(58,12),(70,54),(86,100)],[23,27,22],0,0,.18),([(122,-12),(106,44),(82,116)],[21,25,20],-5,0,.32))),
'X':(88,_t(([(6,-3),(44,48),(90,102)],[25,32,27],-7,7,0),([(88,-8),(48,48),(-6,118)],[21,27,20],-5,0,.40))),
'Y':(84,_t(([(3,-5),(22,28),(46,58)],[25,27,20],-6,0,0),([(90,-10),(62,42),(32,124)],[22,28,22],-5,0,.38))),
'Z':(84,_t(([(3,14),(44,11),(90,2)],[24,24,18],6,-6,0),([(80,8),(46,50),(12,92)],[21,24,22],0,0,0),([(2,91),(46,92),(100,80)],[27,26,15],0,-10,0))),
'0':(80,_t(([(44,4),(18,14),(11,50),(20,87),(43,96),(68,84),(74,46),(64,13),(38,5)],[24,30,24],0,0,0),)),
'1':(46,_t(([(30,-4),(31,48),(26,116)],[27,30,24],-8,0,.30),([(-6,30),(12,22),(28,4)],[12,18,20],0,0,0))),
'2':(76,_t(([(2,28),(26,5),(62,16),(58,46),(10,90)],[17,29,22],6,0,0),([(2,91),(42,92),(90,81)],[27,26,15],0,-10,0))),
'3':(74,_t(([(2,16),(36,3),(64,24),(32,46)],[17,28,15],7,0,0),([(28,47),(74,56),(60,92),(26,98),(-6,82)],[15,31,18],0,0,.24))),
'4':(84,_t(([(54,-6),(32,36),(0,70)],[22,24,20],-6,0,0),([(-2,70),(44,69),(94,58)],[22,22,14],0,-8,0),([(62,24),(61,66),(54,120)],[24,28,22],-4,0,.34))),
'5':(76,_t(([(16,12),(44,10),(82,0)],[24,24,16],0,-9,0),([(17,8),(15,28),(12,50)],[24,24,20],0,0,0),([(10,46),(56,42),(74,68),(52,95),(-6,86)],[18,32,18],0,0,.22))),
'6':(80,_t(([(74,2),(36,14),(12,52),(24,90),(54,95),(72,70),(48,50),(18,62)],[16,31,18],8,0,0),)),
'7':(78,_t(([(-2,15),(38,11),(80,3)],[26,25,22],7,0,0),([(76,6),(50,54),(26,122)],[23,29,22],0,0,.36))),
'8':(80,_t(([(44,3),(16,22),(40,46),(68,70),(44,96),(14,76),(38,48),(66,24),(40,4)],[22,25,22],0,0,0),)),
'9':(80,_t(([(62,40),(32,52),(12,28),(36,4),(68,20),(66,62),(48,118)],[17,31,20],0,0,.34),)),
'!':(34,_t(([(20,-8),(18,30),(12,72)],[31,28,16],-7,0,.20),([(12,86),(11,94),(10,101)],[23,25,22],0,0,0))),
})
def _trazo(P,w3,k0,k1,pu,esc,o):
    C=_curva(P,120); D=np.gradient(C,axis=0); T=D/(np.hypot(*D.T)[:,None]+1e-6); N=np.c_[-T[:,1],T[:,0]]; s=np.linspace(0,1,len(C)); w=np.interp(s,[0,.5,1],w3); w=cv2.GaussianBlur(w.astype(np.float32)[:,None],(1,41),0,borderType=cv2.BORDER_REPLICATE)[:,0] if len(w)>41 else w
    if pu: w=w*(1-_iv(s,1-pu,1.)**1.35*.97)
    A,B=C+N*w[:,None]/2,C-N*w[:,None]/2; f0,f1=(1-_iv(s,0,.16))[:,None],_iv(s,.84,1.)[:,None]; A=A+T*(k0*f0+k1*f1); B=B-T*(k0*f0+k1*f1); return np.r_[A,B[::-1]]*esc+o
def glifo(c,e,sx,g,incl=-.10):
    """mascara de una letra en su propio lienzo. e = px por unidad, sx = estrechez, g = grosor. Origen en (M,M)"""
    M=int(60*e); w,h=int((L[c][0]*sx+90)*e)+2*M,int(150*e)+2*M; q=cairo.ImageSurface(cairo.FORMAT_A8,w,h); k=cairo.Context(q)
    for P,w3,k0,k1,pu in L[c][1]:
        P=[(x*sx,y) for x,y in P]; Q=_trazo(P,[v*g for v in w3],k0,k1,pu,e,(0,0)); Q[:,0]+=(Q[:,1]-100*e)*incl; Q=Q+[M,M]; k.move_to(*Q[0]); [k.line_to(*p) for p in Q[1:]]; k.close_path(); k.fill()
    q.flush(); return np.frombuffer(q.get_data(),np.uint8).reshape(h,-1)[:,:w].copy(),M
def linea(T,x0,x1,y,sx,g,hueco,esc,dy,O=None):
    """encaja las letras por su silueta real (hueco minimo en px) y ajusta el tamano para llenar x0..x1. Devuelve [mascara por letra], e, centro de la O"""
    def monta(e):
        R=[]; bx=0; prev=None
        for i,c in enumerate(T):
            if c=='@': d=int(O*e*100); M=8; m=np.zeros((d+2*M,d+2*M),np.uint8); cv2.circle(m,(d//2+M,d//2+M),d//2,255,-1); oy=int((100*e-d)/2+dy[i]*e)-M; ox=M
            else: m,M=glifo(c,e*esc[i],sx,g); oy=int((1-esc[i])*100*e+dy[i]*e)-M; ox=M
            f=m>127; ys=np.arange(m.shape[0])+oy; hay=f.any(1); iz=np.where(hay,f.argmax(1),10**6); de=np.where(hay,m.shape[1]-1-f[:,::-1].argmax(1),-10**6); I=dict(zip(ys[hay],iz[hay])); D=dict(zip(ys[hay],de[hay]))
            if prev is None: X=-min(I.values())
            else:
                q=[]
                for yy,a in I.items():
                    for z in range(-hueco,hueco+1,4):
                        r=prev.get(yy+z)
                        if r is not None: q.append(r+math.sqrt(max(0,hueco*hueco-z*z))-a)
                X=int(max(q))
                if (c=='@' and T[i-1][0] in 'TVWYPF7') or (T[i-1]=='@' and c[0] in 'TVWYJ7'): X+=30      # el contorno de la figura no puede tapar el brazo de la letra
            prev={k:X+v for k,v in D.items()}; R.append((m,X,oy))
        ini=min(X+int(np.argmax((m>127).any(0))) for m,X,_ in R); fin=max(X+m.shape[1]-1-int(np.argmax((m>127).any(0)[::-1])) for m,X,_ in R); return R,ini,fin
    e=2.4
    for _ in range(5): R,a,b=monta(e); e*=(x1-x0)/(b-a)
    R,a,b=monta(e); O_=[]; c0=None
    for c,(m,X,oy) in zip(T,R):
        M=np.float32([[1,0,X-a+x0],[0,1,oy+y]]); O_.append(cv2.warpAffine(m,M,(W,H)))
        if c=='@': c0=(X-a+x0+m.shape[1]/2,oy+y+m.shape[0]/2,m.shape[0]-16)
    return O_,e,c0
def suave(m,r=4.2,rug=.10):
    """funde las uniones y deja el borde de pincel cargado"""
    a=cv2.GaussianBlur(m,(0,0),r).astype(np.float32)/255; n=D2[1][0][20:20+H,20:20+W]*.6+CRAYON[60:60+H,60:60+W]*.10; return np.clip((a-.5+rug*.55*n)/.22+.5,0,1)
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,)*2)
def dil(a,n): return cv2.GaussianBlur(cv2.dilate((a*255).astype(np.uint8),el(n)),(0,0),.9).astype(np.float32)/255
def barre(a,dx,dy):
    o=a.copy(); k=int(max(abs(dx),abs(dy))); i=1
    while i<=k: s=min(i,k); o=np.maximum(o,cv2.warpAffine(a,np.float32([[1,0,dx*s/k],[0,1,dy*s/k]]),(W,H))); i+=2
    return o
def mez(f,c,a): f+=(np.float32(c)-f)*a[...,None]; return f
def amapola(d,t=0.,ab=1.):
    """amapola plana de rotulo, con linea de tinta y sombra de dos tonos. RGBA d x d"""
    n=int(d*1.5); s=cairo.ImageSurface(cairo.FORMAT_ARGB32,n,n); c=cairo.Context(s); c.translate(n/2,n/2); c.scale(d/200,d/200); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    def pet(a,r,w,j,cl,os):
        c.save(); c.rotate(a); K=[(-w*.30,-14),(-w*1.02,-r*.38),(-w*.92,-r*.86),(-w*.42,-r*.95),(-w*.22,-r*1.03),(-w*.02,-r*.93),(w*.16,-r*.99),(w*.44,-r*1.04),(w*.98,-r*.84),(w*1.0,-r*.36),(w*.30,-14)]; K=[(x+(h1(i,j)-.5)*9,y+(h1(i,j+5)-.5)*7) for i,(x,y) in enumerate(K)]
        def cam():
            c.move_to(*K[0]); c.curve_to(*K[1],*K[1],*K[2]); c.curve_to(K[2][0]+6,K[2][1]-9,*K[3],*K[3]); c.curve_to(*K[4],*K[4],*K[5]); c.curve_to(*K[6],*K[6],*K[7]); c.curve_to(K[7][0]+22,K[7][1]+2,K[8][0]+2,K[8][1]-6,*K[8]); c.curve_to(*K[9],*K[9],*K[10]); c.close_path()
        cam(); c.set_source_rgb(*cl); c.fill_preserve(); c.save(); c.clip()
        c.set_source_rgb(*os); c.move_to(-w*.30,-10); c.curve_to(-w*.35,-r*.40,-w*.55,-r*.62,-w*1.05,-r*.80); c.line_to(-w*1.2,0); c.close_path(); c.fill(); c.move_to(-34,0); c.curve_to(-30,-46,-16,-r*.50,-9,-r*.62); c.curve_to(-6,-r*.45,4,-r*.42,8,-r*.58); c.curve_to(14,-r*.42,26,-46,34,0); c.close_path(); c.fill()
        c.set_source_rgb(1.,.46,.34); c.move_to(w*.30,-r*.92); c.curve_to(w*.62,-r*.95,w*.84,-r*.84,w*.86,-r*.62); c.curve_to(w*.70,-r*.76,w*.52,-r*.82,w*.30,-r*.92); c.fill(); c.restore()
        c.set_source_rgb(.10,.02,.05); c.set_line_width(1.5)
        for q in (-.52,-.2,.12,.46): c.move_to(w*q*.4,-38); c.curve_to(w*q*.7,-r*.5,w*q*.95,-r*.62,w*q*1.1,-r*(.80+.06*h1(int(q*50)+60,j))); c.stroke()
        cam(); c.set_line_width(4.6); c.stroke(); c.restore()
    R1,R2=(.80,.06,.09),(.50,.01,.07); R3,R4=(.95,.13,.12),(.66,.03,.09); r=100*ab
    for i,a in enumerate((.50,2.60,4.65)): pet(a,r*1.02,76*ab,i*13+1,R1,R2)
    for i,a in enumerate((1.55,3.62,5.72)): pet(a,r*.92,74*ab,i*17+4,R3,R4)
    N=30; c.set_source_rgb(.09,.02,.06)
    c.arc(0,0,27,0,math.tau); c.fill()
    for i in range(N): a=i/N*math.tau+.05*math.sin(i*5); q=31+9*h1(i,3); c.set_line_width(2.2); c.move_to(0,0); c.line_to(q*math.cos(a),q*math.sin(a)); c.stroke(); c.arc(q*math.cos(a),q*math.sin(a),2.9,0,math.tau); c.fill()
    c.set_source_rgb(.99,.80,.36); c.arc(0,0,14.5,0,math.tau); c.fill(); c.set_source_rgb(.80,.46,.10); c.arc(2,2.4,11.5,0,math.tau); c.fill(); c.set_source_rgb(.99,.86,.50); c.arc(-1,-1.2,9.5,0,math.tau); c.fill(); c.set_source_rgb(.30,.08,.05); c.set_line_width(1.5)
    for i in range(8): a=i/8*math.tau; c.move_to(0,0); c.line_to(12*math.cos(a),12*math.sin(a)); c.stroke()
    s.flush(); return np.frombuffer(s.get_data(),np.uint8).reshape(n,n,4).astype(np.float32).copy()
def grad(y0,y1,cs):
    u=np.clip((YY-y0)/(y1-y0),0,1); o=np.zeros((H,W,3),np.float32); k=len(cs)-1
    for ch in range(3): o[...,ch]=np.interp(u,np.linspace(0,1,k+1),[q[ch] for q in cs])
    return o
def bloque(f,ms,y0,y1,cs,cont,filo,sx=20,sy=34,lado=(26,6,70)):
    """un renglon: volumen, contorno negro, contorno de color y relleno con luz"""
    U=functools.reduce(np.maximum,ms); n=dil(U,25); v=barre(n,sx,sy); v2=barre(dil(U,15),sx,sy)
    f=mez(f,(12,5,9),v); f=mez(f,lado,np.clip(v2-n*0,0,1)*(v>0)); f=mez(f,(12,5,9),dil(U,24)); f=mez(f,cont,dil(U,13)); f=mez(f,(14,4,10),dil(U,3))
    ce=CERDA[20:20+H,20:20+W]; g=grad(y0,y1,cs)*(1+.035*ce+.02*CRAYON[60:60+H,60:60+W])[...,None]
    s=cv2.warpAffine(U,np.float32([[1,0,-8],[0,1,-10]]),(W,H)); os_=np.clip(U-s,0,1); g=g*(1-.42*os_)[...,None]; l=cv2.warpAffine(U,np.float32([[1,0,4],[0,1,6]]),(W,H)); lu=np.clip(U-l,0,1); lu=lu*np.clip(1-cv2.GaussianBlur(1-U,(0,0),2.0)*2.2,0,1); g+=(np.float32(filo)-g)*(lu*.75)[...,None]
    f+=(g-f)*U[...,None]; return f
def pon(f,im,cx,cy,ang=0.,e=1.):
    n=im.shape[0]; M=cv2.getRotationMatrix2D((n/2,n/2),ang,e); M[:,2]+=(cx-n/2,cy-n/2); p=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR); a=p[...,3]/255; return p,a
def _sprite(fn):
    """capa suelta con transparencia: se dibuja sobre negro y sobre blanco"""
    n=fn(np.zeros((H,W,3),np.float32)); b=fn(np.full((H,W,3),255,np.float32)); a=np.clip(255-(b-n).mean(2),0,255); return np.dstack([np.clip(n,0,255),a]).astype(np.uint8)
# ---------------- color: la pareja aprobada (carmesi y hueso) girada al tono que pida la historia
def _tono(c,col):
    """lleva los rojos de la paleta aprobada al tono de col; crema y negros se quedan"""
    if col is None: return c
    r,g,b=[int(col[i:i+2],16) for i in (1,3,5)]; h,s,v=cv2.cvtColor(np.uint8([[[b,g,r]]]),cv2.COLOR_BGR2HSV)[0,0].astype(float); H0,S0,V0=cv2.cvtColor(np.uint8([[list(c)]]),cv2.COLOR_BGR2HSV)[0,0].astype(float)
    if S0<95 and V0>200: return c
    return tuple(int(x) for x in cv2.cvtColor(np.uint8([[[h%180,min(255,S0*(.45+.55*s/235)),min(255,V0*(.55+.45*v/205))]]]),cv2.COLOR_HSV2BGR)[0,0])
VIVO=dict(cs=[(44,52,246),(26,20,206),(26,0,92)],cont=(218,238,252),filo=(150,170,255),lado=(26,6,70))          # relleno de color, contorno crema
HUESO=dict(cs=[(222,241,255),(206,232,252),(132,176,246)],cont=(24,16,182),filo=(255,255,255),lado=(34,8,92))    # relleno crema, contorno de color
def _pal(P,col): return {k:([_tono(c,col) for c in v] if k=='cs' else _tono(v,col)) for k,v in P.items()}
# ---------------- figuras que sustituyen una letra redonda. fn(diametro, t, abertura 0-1) -> RGBA cuadrada en BGR
def _lz(d): n=int(d*1.5); s=cairo.ImageSurface(cairo.FORMAT_ARGB32,n,n); c=cairo.Context(s); c.translate(n/2,n/2); c.scale(d/200,d/200); c.set_line_join(cairo.LINE_JOIN_ROUND); return n,s,c
def _sale(s,n): s.flush(); return np.frombuffer(s.get_data(),np.uint8).reshape(n,n,4).astype(np.float32).copy()
def luna(d,t=0.,ab=1.):
    """luna llena con mares y sombra de dos tonos"""
    n,s,c=_lz(d); r=98*ab; c.arc(0,0,r,0,math.tau); c.set_source_rgb(.97,.90,.68); c.fill_preserve(); c.save(); c.clip(); c.set_source_rgb(.86,.70,.42)
    for x,y,q in ((-34,-30,26),(-8,-46,15),(26,-14,20),(-46,14,14),(6,30,28),(44,34,12),(-22,58,13)): c.save(); c.translate(x,y); c.rotate(x*.03); c.scale(1.15,.86); c.arc(0,0,q,0,math.tau); c.restore(); c.fill()
    c.set_source_rgba(.42,.24,.36,.62); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.arc(0,0,r+4,0,math.tau); c.new_sub_path(); c.arc(-30,-24,r*1.02,0,math.tau); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING); c.restore(); c.arc(0,0,r,0,math.tau); c.set_source_rgb(.10,.04,.08); c.set_line_width(5); c.stroke(); return _sale(s,n)
def ojo(d,t=0.,ab=1.):
    """iris encendido con pupila rasgada; ab lo abre"""
    n,s,c=_lz(d); r=98; c.save(); c.scale(1,max(.06,ab)); c.arc(0,0,r,0,math.tau); c.restore(); c.save(); c.clip(); c.set_source_rgb(.95,.60,.12); c.paint(); c.set_source_rgb(.72,.20,.06); c.set_line_width(3)
    for i in range(44): a=i/44*math.tau; q=r*(.55+.3*h1(i,3)); c.move_to(26*math.cos(a),26*math.sin(a)); c.line_to(q*math.cos(a),q*math.sin(a)); c.stroke()
    c.set_source_rgb(.45,.07,.06); c.set_line_width(24); c.arc(0,0,r,0,math.tau); c.stroke(); c.set_source_rgb(.07,.02,.05); c.move_to(0,-74); c.curve_to(26,-24,26,24,0,74); c.curve_to(-26,24,-26,-24,0,-74); c.fill(); c.set_source_rgb(1,.96,.88); c.arc(-34,-38,14,0,math.tau); c.fill(); c.restore()
    c.save(); c.scale(1,max(.06,ab)); c.arc(0,0,r,0,math.tau); c.restore(); c.set_source_rgb(.08,.02,.05); c.set_line_width(5); c.stroke(); return _sale(s,n)
def recorta(ruta):
    """imagen propia (PNG con transparencia, o fondo liso que se quita solo) -> RGBA cuadrada"""
    im=cv2.imread(ruta,cv2.IMREAD_UNCHANGED); assert im is not None,ruta
    if im.ndim==3 and im.shape[2]==4 and im[...,3].min()<250: a=im[...,3]; b=im[...,:3]
    else: b=im[...,:3].copy(); m=np.zeros((b.shape[0]+2,b.shape[1]+2),np.uint8); [cv2.floodFill(b.copy(),m,p,0,(14,)*3,(14,)*3,4|cv2.FLOODFILL_MASK_ONLY|(255<<8)|cv2.FLOODFILL_FIXED_RANGE) for p in ((0,0),(b.shape[1]-1,0),(0,b.shape[0]-1),(b.shape[1]-1,b.shape[0]-1))]; a=cv2.GaussianBlur(cv2.erode(255-m[1:-1,1:-1],np.ones((3,3),np.uint8)),(0,0),.8)
    y,x=np.nonzero(a>40); b,a=b[y.min():y.max()+1,x.min():x.max()+1],a[y.min():y.max()+1,x.min():x.max()+1]; h,w=a.shape; n=max(h,w); o=np.zeros((n,n,4),np.float32); o[(n-h)//2:(n-h)//2+h,(n-w)//2:(n-w)//2+w]=np.dstack([b*(a[...,None]/255.),a]); return o
def _imagen(ruta):
    im=recorta(ruta)
    def f(d,t=0.,ab=1.): n=int(d*1.5); k=max(2,int(d*ab)); o=np.zeros((n,n,4),np.float32); p=cv2.resize(im,(k,k),interpolation=cv2.INTER_AREA); q=(n-k)//2; o[q:q+k,q:q+k]=p; return o
    return f
FIGURAS=dict(amapola=amapola,luna=luna,ojo=ojo)
ABRE=(.34,.46,.58,.70,.82,.93,1.03,1.)
# ---------------- la letra en el aire: cae como el objeto del nombre y, de canto, se vuelve letra
#            que          escala  vaiven  dura  giros  sentido (1 cae, -1 sube)
AIRE=dict(petalo=(petalo,.92,1.0,1.75,1.25,1),hoja=(hoja,.95,1.25,1.95,1.25,1),pluma=(pluma,1.0,1.45,2.25,1.0,1),copo=(copo,.72,.75,2.1,1.0,1),brasa=(brasa,.80,.7,1.5,1.0,-1))
def pega(f,p,c,e=1.,giro=0.,dx=0.,dy=0.,op=1.,rev=None):
    if abs(e-1)+abs(giro)+abs(dx)+abs(dy)>1e-4: M=cv2.getRotationMatrix2D(c,giro,e); M[:,2]+=(dx,dy); p=cv2.warpAffine(p,M,(W,H),flags=cv2.INTER_LINEAR)
    o=op if rev is None else op*rev[...,None]; p=p.astype(np.float32); return f*(1-p[...,3:]/255*o)+p[...,:3]*o
def cae(f,S,c,t,T,como='petalo',D=None,sd=0):
    """una letra cae como un petalo: se mece, gira sobre si misma y se posa en su sitio en el segundo T"""
    obj,esc,vai,D_,gi,sen=AIRE[como]; D=D or D_
    if t<T-D: return f
    r=max(0.,1-(t-T+D)/D); q=max(0.,t-T); ph=h1(sd,3)*6.28; lado=1 if h1(sd,5)>.5 else -1
    th=math.pi*2.5*r**1.15; fi=2*math.pi*gi*r+ph; sx=math.cos(th); am=r**.75
    dx=lado*vai*(165+70*h1(sd,7))*(math.sin(fi)-math.sin(ph)*(1-r))*am; dy=-sen*(1060+200*h1(sd,8))*max(1.,H/1920)*r**1.18+46*math.cos(2*fi)*am*r**.3; an=lado*(46*math.cos(fi))*am+(5*math.exp(-q*4.5)*math.sin(q*13)*lado if q>0 else 0); e=1+.30*r
    ax=max(.05,abs(sx)); a=math.radians(an); Rm=np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
    if th>1.5*math.pi: im=obj(sd%7,1.2).astype(np.float32); z=esc*e; A2=Rm@np.diag([ax*z,z]); M=np.c_[A2,np.array([c[0]+dx,c[1]+dy])-A2@np.array([210,210])]
    else: im=S.astype(np.float32); A2=Rm@np.diag([ax*e,e]); M=np.c_[A2,np.array([c[0]+dx,c[1]+dy])-A2@np.array(c)]
    x0,x1=int(max(0,c[0]+dx-330*e)),int(min(W,c[0]+dx+330*e)); y0,y1=int(max(0,c[1]+dy-360*e)),int(min(H,c[1]+dy+360*e))
    if x1-x0<4 or y1-y0<4: return f
    M[:,2]-=(x0,y0); p=cv2.warpAffine(im,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR); lz=.62+.38*ax if r>0 else 1.                 # se oscurece al ponerse de canto
    if r>.55: p=cv2.GaussianBlur(p,(0,0),1+5*(r-.55))
    R_=f[y0:y1,x0:x1]; f[y0:y1,x0:x1]=R_*(1-p[...,3:]/255)+p[...,:3]*lz; return f
def cae_golpe(f,S,c,t,T,sd=0):
    """se estampa: llega enorme y borrosa, rebota un poco"""
    if t<T-.16: return f
    u=ramp(t,T-.16,T); q=max(0.,t-T); e=1+1.9*(1-u)**1.6 if q==0 else 1-.07*math.exp(-q*11)*math.cos(q*30); p=S
    if u<.9: p=cv2.GaussianBlur(S,(0,0),1+9*(1-u))
    return pega(f,p,c,e,(1-u)*14*(1 if h1(sd,5)>.5 else -1),0,0,min(1,u*2.2))
_NT=None
def cae_tinta(f,S,c,t,T,sd=0):
    """la tinta empapa el papel desde el centro de la letra"""
    global _NT
    if t<T-.75: return f
    if _NT is None: _NT=np.clip(D2[2][0][20:20+H,20:20+W]*.30+CRAYON[60:60+H,60:60+W]*.07,-1,1)
    u=eo(t,T-.75,T,1.7); d=np.sqrt((XX-c[0])**2+(YY-c[1])**2)/230; return pega(f,S,c,1,0,0,0,1,np.clip((u*1.75-.12-d-_NT*.55)/.07,0,1))
def _cinta(f,txt,cx,cy,g_,col,dib=None):
    """titulo japones en una pincelada de color"""
    n=len(txt); a0=64+56*n; q=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(q); c.translate(cx,cy); c.rotate(math.radians(g_)); N=60; X=np.linspace(4-a0-8,a0+12,N); h=lambda i,k:(h1(i,k)-.5)
    c.move_to(-a0-42,6); [c.line_to(x,-49+7*h(i//3,3)+4*math.sin(i*.5)) for i,x in enumerate(X)]; [c.line_to(a0+x,y) for x,y in ((64,-30),(30,-12),(84,4),(28,18),(50,40))]; [c.line_to(x,50+7*h(i//3,8)+3*math.sin(i*.4)) for i,x in list(enumerate(X))[::-1]]; c.close_path(); c.fill(); q.flush(); a=suave(np.frombuffer(q.get_data(),np.uint8).reshape(H,-1)[:,:W].copy(),2.); hu=np.clip((CERDA[20:20+H,20:20+W]*.8+CRAYON[60:60+H,60:60+W]*.4-1.7)/.3,0,1)
    f=mez(f,(12,5,9),dil(a,9)); f=mez(f,_tono((24,14,176),col),a*(1-.75*hu)); q=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(q); c.translate(cx,cy); c.rotate(math.radians(g_))
    if dib: dib(c)
    else:
        F=_F[('boku',600)]
        for i,ch in enumerate(txt):
            kana='ぁ'<=ch<='ヿ'; z=104 if kana else 106; _,p,w=F.g(ch); k=z/F.u; c.save(); c.translate((i-(n-1)/2)*112-8-w*k/2,z*.37); c.new_path(); gpath(c,p,k); c.fill_preserve(); c.set_line_width(2.2); c.stroke(); c.restore()
    q.flush(); return mez(f,(214,236,250),np.frombuffer(q.get_data(),np.uint8).reshape(H,-1)[:,:W].astype(np.float32)/255)
AC={'Á':('A','´'),'É':('E','´'),'Í':('I','´'),'Ó':('O','´'),'Ú':('U','´'),'Ñ':('N','~'),'Ü':('U','¨')}
def _acento(tp,m,I):
    """el acento es un petalo suelto, encima de su letra ya colocada"""
    ys,xs=np.nonzero(m>.5); k=ys<ys.min()+30; tx,ty=(float(xs[k].mean()) if I else float(xs.min()+xs.max())/2),float(ys.min()); q=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(q); c.translate(tx+14 if I else tx+6,ty-34 if I else ty-46)
    def pe(): c.move_to(0,30); c.curve_to(-44,4,-30,-58,12,-82); c.curve_to(44,-46,40,4,0,30); c.fill()
    if tp=='´': c.rotate(.50); c.scale(.86,.86); pe()
    elif tp=='¨':
        for s in (-1,1): c.save(); c.translate(s*40-6,0); c.rotate(.2); c.scale(.62,.62); pe(); c.restore()
    else: c.rotate(-.06); c.move_to(-74,14); c.curve_to(-62,-44,-20,-46,4,-24); c.curve_to(26,-6,44,-14,62,-46); c.curve_to(72,6,34,34,0,12); c.curve_to(-26,-8,-48,-6,-74,14); c.fill()
    q.flush(); return suave(np.frombuffer(q.get_data(),np.uint8).reshape(H,-1)[:,:W].copy(),2.)
class Rotulo:
    """lineas: 1 a 3 palabras en mayusculas, de arriba abajo. Letras A-Z, Ñ, vocales con tilde, cifras y !
    simbolo=(linea, letra, 'amapola'|'luna'|'ojo'|ruta de una imagen|funcion) sustituye esa letra, mejor una O
    entrada: petalo hoja pluma copo brasa golpe tinta      color: '#rrggbb' cambia el rojo por el tono de la historia
    colores: por linea, 'vivo' o 'hueso'; se alternan solos    japones: titulo corto para la cinta, o '' sin cinta
    y: alto de la primera linea en px (None = centrado)   ajuste: {linea: (tamanos, subidas)} para retocar letra a letra   posa: segundos en que se posa cada letra"""
    def __init__(s,lineas,japones='',simbolo=None,entrada='petalo',color=None,colores=None,y=None,inclina=5.,ajuste=None,posa=None,caja=None,dib_cinta=None):
        s.li=[l.upper() for l in lineas]; s.jp=japones; s.sim=simbolo; s.ent=entrada; s.col=color; s.pal=colores or [('vivo','hueso')[i%2] for i in range(len(lineas))]; s.y=y; s.inc=inclina; s.aj=ajuste or {}; s.caja=caja; s.dib=dib_cinta; s._posa=posa; s._S=None
        mal={c for l in s.li for c in l if AC.get(c,(c,))[0] not in L}; assert not mal,f'sin dibujo: {mal}. Añade la letra a L'
        assert entrada in AIRE or entrada in('golpe','tinta'),entrada
        s.K=[(i,j) for i,l in enumerate(s.li) for j in range(len(l)) if not(simbolo and simbolo[:2]==(i,j))]; s.AK=[(i,j) for i,l in enumerate(s.li) for j,c in enumerate(l) if c in AC and not(simbolo and simbolo[:2]==(i,j))]
        if posa: s.P=[(tuple(k),T) for k,T in posa]
        else: k=sorted(s.K,key=lambda q:q[0]*.42+h1(q[0]*17+q[1],9)); pa=min(.12,1.25/max(1,len(k)-1)); a=dict(golpe=.55,tinta=.85).get(entrada,1.6); s.P=[(q,a+pa*i) for i,q in enumerate(k)]
        s.G=max(T for _,T in s.P)+.20
    def _piezas(s):
        n=len(s.li); anc=min(905,W*.838); x0,x1=s.caja or ((W-anc)/2-11,(W-anc)/2-11+anc); tope=(H*.62-60*n)/n if W>H else 330; usa={}; M=[]; y=0; O=None; e_=[]
        for i,l in enumerate(s.li):
            T=[]; 
            for j,c in enumerate(l):
                c=AC.get(c,(c,))[0]
                if s.sim and s.sim[:2]==(i,j): T.append('@'); continue
                usa[c]=usa.get(c,0)+1; T.append(c+'2' if usa[c]%2==0 and c+'2' in L else c)
            m=len(l); esc,dy=s.aj.get(i) or ([1.14 if j==0 and m>2 else 1.10 if j==m-1 and m>2 else .97+.06*h1(j,i+11) for j in range(m)],[round(5*(h1(j,i+5)-.5)) for j in range(m)])
            sx,g=(.56,.86) if i%2==0 else (.54,.86); a0,a1=(x0,x1) if i%2==0 else (x0+8,x1)
            for _ in range(5):
                ms,e,o=linea(T,a0,a1,900 if W<H else 300,sx,g,24 if i%2==0 else 22,esc,dy,1.02)
                if e*100<=tope or sx>=.86: break
                sx=min(.86,sx*max(1.05,e*100/tope))
            if e*100>tope: f=tope/(e*100); an=(a1-a0)*f; k=(a0+a1)/2; ms,e,o=linea(T,k-an/2,k+an/2,900 if W<H else 300,sx,g,int((24 if i%2==0 else 22)),esc,dy,1.02)
            M.append((ms,e,o,sx,T,esc,dy)); 
        extra=lambda i: 128 if any(c in AC and c!='Í' for c in s.li[i]) else 92 if 'Í' in s.li[i] else 78
        al=sum(int(100*m[1]) for m in M)+sum(extra(i) for i in range(1,n)); Y=s.y if s.y is not None else int((H-al-(165 if s.jp else 30))/2)+(20 if any(c in AC for c in s.li[0]) else 0); R=cv2.getRotationMatrix2D((W/2,Y+270),s.inc,1) if s.y is not None else cv2.getRotationMatrix2D((W/2,Y+al/2),s.inc,1); D={}; base=900 if W<H else 300; yy=Y
        for i,(ms,e,o,*_) in enumerate(M):
            if i: yy+=extra(i)
            Q=R.copy(); Q[:,2]+=Q[:,:2]@np.array([0,yy-base],float); r=3.4 if i%2==0 else 3.2
            for j,m in enumerate(ms):
                if s.sim and s.sim[:2]==(i,j): c=Q@np.array([o[0],o[1],1.]); O=(float(c[0]),float(c[1]),o[2])
                else: D[(i,j)]=suave(cv2.warpAffine(m,Q,(W,H)),r)
            yy+=int(100*e)
        return D,O
    def _hoja(s):
        if s._S: return s._S
        fig=s.sim and s.sim[2]; src=inspect.getsource(fig) if callable(fig) else str(fig)+(str(os.path.getmtime(fig)) if fig and fig not in FIGURAS else ''); ca=os.path.join(tempfile.gettempdir(),'rotulo_'+hashlib.md5(repr((s.li,s.jp,s.sim and s.sim[:2],src,s.col,s.pal,s.y,s.inc,s.aj,s.caja,W,H,s.dib and inspect.getsource(s.dib),open(os.path.abspath(__file__)).read())).encode()).hexdigest()[:12]+'.npz')
        if not os.path.exists(ca):
            D,O=s._piezas(); u=lambda M:functools.reduce(np.maximum,M); lim=lambda m:(np.nonzero(m.max(1)>.5)[0][0],np.nonzero(m.max(1)>.5)[0][-1]); S={}
            for i in range(len(s.li)):
                ms={j:m for (a,j),m in D.items() if a==i}; U=u(list(ms.values())); P=_pal(VIVO if s.pal[i]=='vivo' else HUESO,s.col); y0,y1=lim(U); pinta=lambda m:_sprite(lambda f:bloque(f,[m],y0,y1,P['cs'],P['cont'],P['filo'],lado=P['lado'])); S[f'l{i}']=pinta(U)
                for j,m in ms.items(): S[f'{i}_{j}']=pinta(m)
            for i,j in s.AK: ti=_acento(AC[s.li[i][j]][1],D[(i,j)],s.li[i][j]=='Í'); P=_pal(HUESO if s.pal[i]=='vivo' else VIVO,s.col); P.update(dict(cont=(214,236,250),filo=(190,200,255)) if s.pal[i]!='vivo' else {}); S[f'a{i}_{j}']=_sprite(lambda f:bloque(f,[ti],*lim(ti),P['cs'],P['cont'],P['filo'],lado=P['lado']))
            if O:
                F_=fig if callable(fig) else FIGURAS.get(fig) or _imagen(fig)
                def flor(f,ab): p,a=pon(f,F_(int(O[2]*1.04),0,ab),O[0],O[1],8); f=mez(f,(12,5,9),barre(dil(a,21),20,34)); f=mez(f,_tono((26,6,70),s.col),barre(dil(a,11),20,34)); f=mez(f,(12,5,9),dil(a,20)); f=mez(f,(218,238,252),dil(a,10)); return f*(1-a[...,None])+p[...,:3]
                for i in range(8): S[f'f{i}']=_sprite(lambda f:flor(f,ABRE[i]))
            if s.jp: ab=max(lim(u([m for (a,_),m in D.items() if a==len(s.li)-1]))); S['cinta']=_sprite(lambda f:_cinta(f,s.jp,W/2+20,ab+66,-s.inc,s.col,s.dib))
            C=np.array([[k,str(np.nonzero(v[...,3]>9)[1].mean()),str(np.nonzero(v[...,3]>9)[0].mean())] for k,v in S.items()]); t_=f'{ca}.{os.getpid()}.npz'; np.savez_compressed(t_,C=C,F=np.array(O or (0,0,0)),**S); os.replace(t_,ca)
        z=np.load(ca); s._S=({k:z[k] for k in z.files if k not in('C','F')},{r[0]:(float(r[1]),float(r[2])) for r in z['C']},z['F'] if s.sim else None); return s._S
    def _entra(s,f,k,t,T,sd,D=None):
        S,C,_=s._hoja(); a=(f,S[k],C[k],t,T); return cae_golpe(*a,sd) if s.ent=='golpe' else cae_tinta(*a,sd) if s.ent=='tinta' else cae(*a,s.ent,D,sd)
    def cuadro(s,fr,t,A,detras=(),apaga=.42):
        """fondo del video apagado -> letras que entran -> figura que se abre -> acentos y cinta. Devuelve cuadro, zoom, dx, dy, giro, aberracion"""
        S,C,fl=s._hoja(); G=A+s.G; k=ss(t,A-.25,A+.25); aire=s.ent in AIRE; que=AIRE[s.ent][0] if aire else petalo; sua=cv2.resize(cv2.GaussianBlur(cv2.resize(fr,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),3.6),(W,H)); fr=cv2.addWeighted(fr,1-k,cv2.convertScaleAbs(sua,alpha=apaga),k,0); fr=camara(fr,1+.010*max(0,t-A+.3)); fr=capa(fr,lambda q_:motas(q_,t,46,60,H-70,'#ff9a78' if s.col is None else s.col,.7*k,151,34),t); fr=petalos(fr,t,detras,.80,que); f=fr.astype(np.float32)
        q=max(0,t-G); re=math.sin(q*1.3)*4; fin=ss(t,G-.02,G+.22); n=len(s.li)          # fin: de letras sueltas a bloque unido, sin salto
        if fin<1:
            for i in range(n)[::-1]:
                for m,(kk,T) in enumerate(s.P):
                    if kk[0]==i: f=s._entra(f,f'{i}_{kk[1]}',t,A+T,m*5+2)
        if fin>0:
            for i in range(n)[::-1]: f=pega(f,S[f'l{i}'],C[f'l{i}'],1,0,0,re*.5,fin)
            if fl is not None and t>G+.02: b=ramp(t,G+.02,G+.72); m=min(7,int(eo(b,0,1,1.7)*7.99)) if b<1 else 7; e=.62+.38*back(t,G+.02,G+.66,1.6); f=pega(f,S[f'f{m}'],(float(fl[0]),float(fl[1])),e,-70*(1-eo(t,G,G+.95,3))+1.2*math.sin(q*1.1),0,re*.5,ss(t,G+.02,G+.10))
            for m,(i,j) in enumerate(s.AK): a=f'a{i}_{j}'; T=G+1.05+.16*m; f=s._entra(f,a,t,T,41+m,1.5) if t<T+.55 else pega(f,S[a],C[a],1,0,0,re*.5)
            if s.jp and t>G+.75: r=np.clip((eo(t,G+.75,G+1.25,2)*(W+180)-60-XX+26*CERDA[20:20+H,20:20+W])/40,0,1); f=pega(f,S['cinta'],C['cinta'],1,0,0,re*.5,1,r)
        fr=np.clip(f,0,255).astype(np.uint8); P=[]; sen=AIRE[s.ent][5] if aire else 1
        if aire:
            for m,((i,j),T) in enumerate(s.P):                        # lo que se suelta al posarse cada letra
                cx,cy=C[f'{i}_{j}']
                for h in range(2): P.append((A+T-.04,1.1+.7*h1(m,h),cx/W+(h1(m,h+2)-.5)*.06,(cy+60)/H,cx/W+(h1(m,h+4)-.5)*.42,cy/H+sen*(.24+.2*h1(m,h+6)),34+40*h1(m,h+8),1.5+2*h1(m,h),500+m*3+h))
        cx,cy=(float(fl[0]),float(fl[1])) if fl is not None else C['l0']
        if aire:
            for m in range(16): a=m/16*6.28+h1(m,1); d=.30+.35*h1(m,2); P.append((G+.10+.12*h1(m,3),1.3+.8*h1(m,4),cx/W,cy/H,cx/W+math.cos(a)*d*1.5,cy/H+math.sin(a)*d+.12*sen,50+90*h1(m,5),2+7*h1(m,6),600+m))
        fr=petalos(fr,t,P,.95,que); x=lambda c,tau: math.exp(-(t-c)/tau) if t>=c else 0; lb=.55*x(G+.12,.35)
        if lb>.02: fr=capa(fr,lambda q_:flare(q_,cx,cy,620,'#ff5a30' if s.col is None else s.col,lb,9),t,luz=1.)
        a=sacude(t,G+.06,15,.5,72); z=1+.016*eio(t,A,G)+.022*eio(t,G,G+5)+.045*x(G+.06,.22); ab=.004*x(G+.06,.2)
        if s.ent=='golpe':
            for m,(_,T) in enumerate(s.P): g=sacude(t,A+T,9,.22,80+m); a=tuple(p+q for p,q in zip(a,g)); z+=.012*x(A+T,.09)
        return fr,z,a[0],a[1],a[2],ab
    def sonido(s,A):
        """golpes, roces y aire del rotulo. Suma cada lista a la tuya de SONIDO"""
        G=A+s.G; Ts=[A+T for _,T in s.P]; o=dict(golpes=[(G+.07,-8,74,38,1.5,.12)],sube=[(G-.90,.95,-20)],aire=[],papel=[],pincel=[(G+.75,.5,-18)] if s.jp else [])
        if s.ent=='golpe': o['golpes']+=[(T,-11,92,48,.30,.35) for T in Ts]
        elif s.ent=='tinta': o['pincel']+=[(T-.5,.4,-22) for T in Ts[::2]]
        else: o['aire']=[(A-.05,1.6,-23,220,1500,.45),(A+1.25,1.5,-24,220,1500,.45),(G,.9,-20,300,2600,.25)]; o['papel']=[(T-.06,.24,-25) for T in Ts]+[(G+.99+.16*m,.24,-25) for m in range(len(s.AK))]
        return o
if __name__=='__main__':
    li,jp,ent,col,sim,out,*_=sys.argv[1:]; sim=None if sim in('','-') else (*[int(x) for x in sim.split(':')[0].split(',')],sim.split(':')[1]); R=Rotulo(li.split(','),jp if jp!='-' else '',sim,ent,None if col in('','-') else col); fondo=np.dstack([np.full((H,W),v,np.uint8) for v in (52,40,44)]); fondo=cv2.addWeighted(fondo,.6,cv2.GaussianBlur(np.random.RandomState(3).randint(0,255,(H//60,W//60,3),np.uint8).repeat(60,0).repeat(60,1)[:H,:W] if H%60==0 and W%60==0 else cv2.resize(np.random.RandomState(3).randint(0,255,(H//60,W//60,3),np.uint8),(W,H)),(0,0),50),.4,0); T=[.3,R.G*.35,R.G*.55,R.G*.75,R.G+.05,R.G+.45,R.G+2.4]; q=[]
    for t in T: fr,z,dx,dy,g,ab=R.cuadro(fondo.copy(),1+t,1.); q.append(cv2.resize(acabado(camara(fr,z,dx,dy,g),1,ct=.40,halo=.36),(W//3,H//3),interpolation=cv2.INTER_AREA))
    cv2.imwrite(out,np.hstack(q)); print(out,'segundos desde A:',[round(t,2) for t in T])
