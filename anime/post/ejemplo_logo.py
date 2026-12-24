"""titulo japones 深紅の花 dibujado trazo a trazo (hojas de sable) y logotipo aprobado «Flores Carmesí»"""
from post import *
from rotulo import Rotulo,_iv
# cada trazo: (tipo, puntos en caja 0-100, peso). h horizontal, s vertical, p cae a la izquierda, n cae a la derecha, d gota, t sube, g con gancho, o curva
G={
'深':[('d',[(6,3),(14,9),(24,21)],1.1),('d',[(-3,31),(6,36),(16,47)],1.1),('t',[(1,99),(12,84),(30,53)],1.15),
      ('d',[(37,9),(36,20),(31,33)],.9),('gh',[(35,16),(66,14),(97,12),(86,33)],.95),('p',[(56,22),(52,36),(34,49)],.9),('gv',[(73,21),(73,35),(80,41),(94,40),(96,31)],.85),
      ('h',[(30,62),(64,60),(101,57)],1.),('s',[(65,43),(65,72),(64,112)],1.1),('p',[(63,61),(52,80),(27,98)],1.05),('n',[(66,61),(79,78),(103,93)],1.15)],
'紅':[('z',[(27,-3),(9,22),(27,31)],.85),('z',[(41,13),(25,35),(7,50),(27,48),(43,44)],.8),('d',[(35,33),(41,41),(47,53)],.95),('s',[(26,49),(26,72),(25,103)],1.05),('p',[(14,61),(11,73),(2,89)],.95),('d',[(36,59),(42,68),(48,82)],1.),
      ('h',[(53,20),(73,18),(98,16)],1.1),('s',[(75,18),(75,50),(74,86)],1.2),('h',[(36,91),(74,87),(114,82)],1.25)],
'の':[('o',[(55,17),(50,45),(33,76),(17,80),(9,58),(20,30),(50,12),(80,20),(93,48),(82,76),(50,101)],1.35)],
'花':[('h',[(-50,25),(40,20),(105,15)],.95),('s',[(31,0),(33,16),(36,37)],.8),('p',[(68,-5),(66,16),(58,37)],.8),
      ('p',[(37,33),(27,53),(-3,76)],.92),('s2',[(24,50),(24,78),(22,113)],.95),('p',[(92,43),(76,58),(44,71)],.86),('gv',[(53,35),(53,74),(58,91),(78,97),(104,92),(116,54)],1.0)]}
def _curva2(P,n=90,ang=()):
    P=np.float32(P); m=len(P); X=[]
    for i in range(m-1):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(m-1,i+2)]
        if i in ang: a=b-(c-b)*.0+0*(b-a); 
        if i+1 in ang: d=c
        if i in ang: a=b
        t=np.linspace(0,1,n//(m-1)+1)[:,None]; X.append((.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))[:-1 if i<m-2 else None])
    return np.concatenate(X)
def trazo(tp,P,peso,g,u=1.):
    """poligono de un trazo, dibujado hasta la fraccion u. g = grosor en unidades de la caja"""
    C=_curva2(P,96,(1,) if tp=='z' else (2,) if tp=='gh' else ()); D=np.gradient(C,axis=0); L=np.hypot(*D.T)+1e-6; T=D/L[:,None]; N=np.c_[-T[:,1],T[:,0]]; s=np.cumsum(L); s=(s-s[0])/(s[-1]-s[0])
    v=np.abs(T[:,1]); w=g*peso*(.50+.50*v**1.1)                                             # contraste de mincho: vertical grueso, horizontal fino
    if tp=='h': w*=_iv(s,-.02,.20)**.8*(1-_iv(s,.93,1.0)**2*.9); 
    elif tp in('s','s2'): w*=(.62+.38*_iv(s,0,.10))*(1-_iv(s,.62,1.)**2.0*.97)*(1-.12*np.sin(np.pi*s))
    elif tp=='p': w=g*peso*1.02*(.45+.55*_iv(s,0,.12))*(1-_iv(s,.12,1.)**1.25*.985)
    elif tp=='n': w=g*peso*1.22*(.10+.90*_iv(s,0,.70)**1.15)*(1-_iv(s,.70,1.)**1.3*.985)
    elif tp=='d': w=g*peso*1.15*(.04+.96*_iv(s,0,.68)**.9)*(1-_iv(s,.72,1.)**1.8*.93)
    elif tp=='t': w=g*peso*1.15*(.35+.65*_iv(s,0,.16))*(1-_iv(s,.16,1.)**1.05*.985)
    elif tp=='z': w=g*peso*(.45+.40*v)*(.5+.5*_iv(s,0,.1))*(1-_iv(s,.86,1.)*.75)
    elif tp=='gh': w=np.where(s<.76,g*peso*.52*(.25+.75*_iv(s,0,.12)),g*peso*1.05*(1-_iv(s,.78,1.)**1.1*.97))
    elif tp=='gv': w=g*peso*(.66+.36*v)*(.6+.4*_iv(s,0,.08))*(1-_iv(s,.80,1.)**.9*.985)
    elif tp=='o': a=np.arctan2(T[:,1],T[:,0]); w=g*peso*(.34+.80*np.abs(np.sin(a+.55))**1.3)*(.25+.75*_iv(s,0,.07))*(1-_iv(s,.80,1.)**1.2*.98)
    k=max(2,int(round(u*len(C)))); A,B=C[:k]+N[:k]*w[:k,None]/2,C[:k]-N[:k]*w[:k,None]/2
    if u<1: A=np.r_[A,[C[k-1]+T[k-1]*w[k-1]*1.4]]                                            # punta de avance
    Q=[np.r_[A,B[::-1]]]
    if tp=='h' and u>.96:                                                                      # escama triangular del final
        e=C[-6]; r=T[-6]; h_=g*peso; Q.append(np.float32([e-r*h_*1.25-[0,0],e+np.float32([-.25,-1.0])*h_*.98,e+r*h_*.62+np.float32([0,.12])*h_]))
    if tp=='s' and u>.1: c0=C[1]; h_=g*peso; Q.append(np.float32([c0+[-h_*.62,-h_*.30],c0+[h_*.50,h_*.02],c0+[h_*.36,h_*.85],c0+[-h_*.31,h_*.55]]))    # corte de entrada
    if tp in('p','gv') and u>.1: c0=C[1]; h_=g*peso; Q.append(np.float32([c0+[-h_*.50,-h_*.38],c0+[h_*.52,-h_*.02],c0+[h_*.22,h_*.62],c0+[-h_*.32,h_*.42]]))
    return Q

def kanji(c):
    for ch,x,z,gr in (('深',-228,86,15),('紅',-108,86,15.5),('の',12,66,17),('花',112,88,15.5)):
        for tp,P,p in G[ch]:
            P=[(min(108,max(-8,a_)),min(106,b_)) for a_,b_ in P]
            for Q in trazo(tp,P,p,gr): Q=Q*z/100+[x,-z/2+(8 if ch=='の' else 0)]; c.move_to(*Q[0]); [c.line_to(*p_) for p_ in Q[1:]]; c.close_path(); c.fill()
LOGO=Rotulo(['FLORES','CARMESÍ'],'深紅の花',(0,2,'amapola'),'petalo',y=640,caja=(58,1000),dib_cinta=kanji,
 ajuste={0:((1.16,1.,1.,1.03,.97,1.12),(3,2,0,-1,1,-4)),1:((1.16,1.,.98,1.,.98,1.02,1.08),(-2,2,2,2,2,1,5))},
 posa=[((0,0),1.60),((0,3),1.76),((0,1),1.90),((0,5),2.02),((0,4),2.16),((1,0),2.10),((1,3),2.26),((1,1),2.38),((1,5),2.48),((1,2),2.58),((1,4),2.68),((1,6),2.80)])
