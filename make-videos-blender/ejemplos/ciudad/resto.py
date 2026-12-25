"""3. separa la imagen en capas por profundidad y rellena lo que cada una tapaba -> t_fondo, t_viaducto, t_estribo, t_casas, t_pared"""
from mascaras import *
from sr import amplia
import time
full=cv2.imread('t_piso.png'); S=2.5
# --- viaducto
via=pol([(-9,-9),(144,-9),(201,79),(294,220),(413,402),(468,480),(478,530),(470,600),(330,600),(322,598),(300,581),(250,541),(249,512),(222,484),(205,484),(186,484),(170,474),(120,475),(113,487),(90,486),(88,508),(68,508),(64,480),(-9,492)])
# --- estribo izquierdo con casa y plataforma
s3=pol([(-9,440),(64,470),(75,512),(100,558),(128,625),(150,676),(150,642),(162,642),(164,684),(186,690),(200,697),(227,706),(228,742),(226,800),(232,803),(262,803),(266,824),(288,832),(297,841),(299,860),(299,886),(290,894),(238,896),(255,940),(275,985),(290,1030),(290,1100),(-9,1100)],[(122,658),(133,658),(133,690),(122,690)])
R2=lambda y: baranda(y)
# --- pared del puente (baranda, costado) : entre la baranda y su borde derecho
wall=((xx>=R-1)&(xx<=np.interp(yy,[975,1020,1230,1350,1456],[706,703,616,562,503]))&(yy>=968)).astype(np.uint8)*255
s5=(pol([(700,1030),(690,1016),(735,1004),(740,1000),(825,1002),(825,1465),(480,1465),(560,1350),(616,1230)]))
humo=pol([(262,745),(285,745),(302,800),(300,832),(284,836),(276,800),(262,785)],[(384,820),(400,820),(410,850),(408,882),(396,882),(390,850)],[(632,540),(690,540),(694,672),(676,678),(655,630),(636,590)])
import os
def capa(nom,img,al,extra=None):
    if os.environ.get('SOLO') and os.environ['SOLO'] not in nom: return
    big=amplia(np.clip(img,0,255).astype(np.uint8)); A=cv2.resize(al,(big.shape[1],big.shape[0]),interpolation=cv2.INTER_CUBIC); cv2.imwrite(nom,np.dstack([big,A]),[16,2]); print(nom)
if __name__=='__main__':
    t=time.time()
    # 1. FONDO: quita viaducto cercano, estribo, humos, borde de casas; solo hace falta una banda
    rv=np.hypot(xx-520,yy-560); hv=(dil(via,3)>0)&(rv>165); h3=dil(s3,4)>0; hh=dil(humo,3)>0; izqg=(yy>930)&(xx<BI+3)&(yy>np.interp(xx,[0,300,400,470,520,575],[996,962,945,925,905,885]))&(xx<590)
    h5=(dil(((s5>0)|(wall>0)).astype(np.uint8)*255,3)>0); abajo=(piso>0)|(yy>1000)
    hole=hv|h3|hh|izqg|h5|abajo; dentro=~hole; dist=cv2.distanceTransform((~dentro).astype(np.uint8),cv2.DIST_L2,5); banda=hole&(dist<72); bad=hole&~banda
    b=rellena(a[:1080],banda[:1080],bad=bad[:1080],plano=26,kd=.02,ky=.02,ener=3,seed=2,iters=(6,3)); b=np.vstack([b,a[1080:]]); mem=membrana(a,hole); b=np.where((bad)[...,None],mem,b); print('fondo',time.time()-t)
    capa('t_fondo.png',b,np.full((H,W),255,np.uint8))
    # 2. ESTRIBO
    h=((izqg)|(via>0))&(s3>0); fu=~(s3>0); b3=rellena(a,h&(yy<1040),bad=fu|(h&(yy>=1040)),plano=26,kd=.02,ky=.02,ener=3,seed=4,iters=(6,3)); b3=np.where(fu[...,None],membrana(b3,dil(fu.astype(np.uint8)*255,2)>0),b3); capa('t_estribo.png',b3,cv2.GaussianBlur(s3,(0,0),.7))
    # 3. VIADUCTO
    fu=dil((via<250).astype(np.uint8)*255,1)>0; bv=membrana(a,fu); av=cv2.GaussianBlur(via,(0,0),.7).astype(np.float32)*np.clip((rv-120)/45,0,1); capa('t_viaducto.png',bv,av.astype(np.uint8))
    # 4. CASAS de la derecha sin follaje
    fol=((yy>np.interp(xx,[480,560,600,640,700,760,816],[1200,1190,1200,1212,1262,1290,1330]))&(xx>470))
    lum=a.astype(np.float32).max(2); vent=dil(((lum>105)&fol).astype(np.uint8)*255,2)>0
    keep=pol(box(700,1262,816,1345),box(630,1352,660,1394))>0
    h=fol&(s5>0)&~keep; fu=~(s5>0); b5=rellena(a,h,bad=fu,plano=26,kd=.004,ky=.004,ener=3,seed=6,iters=(6,3)); b5=np.where(fu[...,None],membrana(b5,dil(fu.astype(np.uint8)*255,2)>0),b5); capa('t_casas.png',b5,cv2.GaussianBlur(s5,(0,0),.7))
    # 5. PARED con baranda
    folw=(fol&(wall>0)&(xx>np.interp(yy,[1190,1300,1456],[560,470,360])))|((dil(mg,2)>0)&(wall>0)&(xx<R+7)&(yy>1000)&(yy<1330)); fu=~(wall>0)
    ys=np.arange(968,H).astype(np.float32); u=np.linspace(0,1,320,dtype=np.float32); lo=baranda(ys)-1; hi=np.interp(ys,[975,1020,1230,1350,1456],[706,703,616,562,503]); mx=(lo[:,None]+(hi-lo)[:,None]*u[None]).astype(np.float32); my=np.repeat(ys[:,None],320,1)
    q=cv2.remap(a,mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE); qh=cv2.remap(folw.astype(np.uint8)*255,mx,my,cv2.INTER_LINEAR)>20; qf=rellena(q,qh,plano=20,kd=3.,ky=.002,ener=2.5,seed=8,iters=(6,3))
    uu=((xx-lo[np.clip(yy-968,0,len(ys)-1).astype(int)])/np.maximum((hi-lo)[np.clip(yy-968,0,len(ys)-1).astype(int)],1)*319).astype(np.float32); bk=cv2.remap(qf.astype(np.float32),uu,(yy-968).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    bw=np.where(folw[...,None],bk,a); bw=np.where(fu[...,None],membrana(bw,dil(fu.astype(np.uint8)*255,1)>0),bw); capa('t_pared.png',bw,cv2.GaussianBlur(wall,(0,0),.6)); print(time.time()-t)
