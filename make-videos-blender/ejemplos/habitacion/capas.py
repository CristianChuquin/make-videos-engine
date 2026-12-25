"""separa la foto en objetos, rellena lo que tapan y calcula la version con la lampara apagada"""
import cv2,numpy as np
from scipy import ndimage as nd
from pintura import foto,ru,hx,aspero
H,W=foto.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); f_,VX,VY,ZC=1171.,371.,470.,1.15
def poli(p,af=.7): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.array(p,float)*16).astype(np.int32)],255,cv2.LINE_AA,4); return cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),af)
P=dict(
lamp=[(306,264),(318,264),(323,277),(319,284),(324,294),(375,296),(381,308),(399,356),(422,418),(445,476),(443,486),(319,490),(318,507),(336,509),(335,515),(319,518),(321,531),(317,545),(324,556),(319,566),(326,597),(326,612),(318,632),(320,640),(334,652),(338,666),(330,682),(328,690),(328,716),(341,726),(350,739),(360,742),(360,761),(329,773),(283,773),(246,764),(246,752),(256,741),(262,728),(277,718),(276,690),(273,682),(267,666),(271,652),(290,640),(292,632),(283,612),(283,597),(295,566),(291,556),(297,545),(293,531),(297,518),(281,515),(280,509),(296,507),(296,490),(164,487),(163,477),(200,404),(232,344),(246,312),(252,298),(301,294),(305,284),(301,277)],
mesa=[(35,800),(98,741),(385,740),(390,798),(389,813),(368,816),(366,1090),(372,1110),(346,1232),(303,1232),(309,1192),(313,1172),(300,1164),(286,1176),(270,1158),(262,1142),(141,1142),(139,1162),(124,1176),(101,1172),(94,1182),(102,1200),(106,1232),(50,1232),(38,1190),(30,1146),(46,1116),(56,1080),(60,950),(60,814),(36,812)],
cosas=[(131,628),(207,624),(212,738),(186,742),(184,769),(141,777),(127,764),(97,744),(100,729),(131,726)],
taza=[(182,706),(198,697),(230,697),(241,702),(245,712),(262,714),(268,730),(260,754),(243,765),(238,777),(208,782),(184,773)],
joya=[(93,776),(104,765),(128,763),(144,770),(145,782),(134,791),(106,792),(94,786)],
cabec=[(391,762),(389,690),(394,620),(402,592),(424,572),(456,549),(485,532),(508,512),(530,472),(556,442),(592,423),(638,414),(652,396),(690,375),(738,359),(760,358),(790,362),(820,353),(860,349),(890,356),(928,350),(928,762),(600,762)],
rosa=[(452,547),(464,545),(500,551),(566,553),(606,700),(608,732),(480,746),(462,748),(456,640)],
rosa2=[(840,540),(916,540),(928,560),(928,604),(840,604)],
fleco=[(544,512),(572,508),(610,512),(840,512),(847,520),(850,545),(862,575),(860,610),(660,600),(700,700),(694,754),(598,752),(596,700),(582,640),(560,560)],
fleco2=[(903,512),(928,506),(928,604),(918,604),(916,560)],
azul=[(642,577),(664,580),(720,594),(790,602),(850,596),(928,581),(928,804),(860,802),(800,804),(722,807),(692,798),(684,784),(699,764),(692,690),(674,652),(656,612)],
colcha=[(606,720),(540,722),(478,738),(446,760),(418,792),(396,828),(373,880),(352,922),(339,962),(316,1012),(288,1074),(289,1092),(330,1114),(343,1138),(364,1162),(354,1182),(344,1204),(337,1232),(928,1232),(928,780),(700,780),(690,750),(600,742)],
moldura=[(91,-2),(179,-2),(176,240),(173,300),(171,520),(168,740),(168,760),(82,760),(84,620),(88,300)],
hoja1=[(0,636),(20,620),(38,622),(66,634),(74,647),(66,657),(71,673),(62,686),(54,692),(56,705),(40,715),(26,719),(0,718)],
hoja2=[(0,724),(28,709),(54,718),(74,734),(74,763),(62,776),(61,798),(47,837),(33,812),(20,818),(17,840),(6,914),(0,920)],
vent=[(0,914),(36,924),(60,962),(66,1010),(70,1050),(52,1110),(34,1146),(28,1142),(44,1106),(34,1097),(0,1108)],
cesta=[(0,1106),(38,1100),(46,1110),(36,1146),(60,1152),(74,1147),(71,1166),(42,1206),(26,1230),(0,1232)])
M={k:poli(v) for k,v in P.items()}
def afina(k,b=4,it=3):
    m=M[k]>.5; ys,xs=np.nonzero(m); x0,x1,y0,y1=max(0,xs.min()-14),min(W,xs.max()+15),max(0,ys.min()-14),min(H,ys.max()+15); q=m[y0:y1,x0:x1]; tr=np.full(q.shape,cv2.GC_PR_BGD,np.uint8); tr[q]=cv2.GC_PR_FGD; tr[nd.binary_erosion(q,iterations=b,border_value=1)]=cv2.GC_FGD; tr[~nd.binary_dilation(q,iterations=b)]=cv2.GC_BGD
    cv2.grabCut((foto[y0:y1,x0:x1]*255).astype(np.uint8),tr,None,np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_MASK); r=(tr==1)|(tr==3); r=nd.binary_opening(nd.binary_closing(r,iterations=1),iterations=1); l,n=nd.label(r); s=nd.sum(r,l,range(1,n+1)); r=l==(1+np.argmax(s)); r=nd.binary_fill_holes(r) if k!='mesa' else r; o=np.zeros((H,W),np.float32); o[y0:y1,x0:x1]=r; M[k]=cv2.GaussianBlur(o,(0,0),.8)
for k in ('lamp','cosas','taza','joya','cabec','azul','colcha','hoja1','hoja2'): afina(k)
OR=['moldura','cabec','rosa2','rosa','fleco2','fleco','azul','mesa','lamp','cosas','taza','joya','hoja2','hoja1','cesta','vent','colcha']
# ---- pared limpia
tapa=np.max([M[k] for k in OR],0); tapa=np.maximum(tapa,(xx<92)*1.); tapa=np.maximum(tapa,((yy>738)&(xx<470))*1.); lib=tapa<.02; lib=nd.binary_erosion(lib,iterations=3)
def rellena(I,ok,s1=9,s2=60):
    def g(s): w=cv2.GaussianBlur(ok.astype(np.float32),(0,0),s)[...,None]; return cv2.GaussianBlur(I*ok[...,None],(0,0),s)/(w+1e-6),w
    a,wa=g(s1); b,wb=g(s2); c,_=g(220); t=np.clip(wa/.10,0,1); u=np.clip(wb/.04,0,1); return a*t+(b*u+c*(1-u))*(1-t)
azul_=lib&(foto[...,0]>foto[...,2]*1.25)&(foto[...,0]>.25); hf=foto-cv2.GaussianBlur(foto,(0,0),6); T=aspero(H,W,77)
pared=np.where(lib[...,None],foto,np.clip(rellena(foto,azul_)+T[:H,:W],0,1)); s=cv2.GaussianBlur(lib.astype(np.float32),(0,0),2)[...,None]; pared=(foto*s+np.clip(rellena(foto,azul_)+T[:H,:W],0,1)*(1-s)).astype(np.float32)
os_=cv2.GaussianBlur(((yy>754)&(xx>372)&(xx<476)).astype(np.float32),(0,0),1.5)[...,None]; pared=pared*(1-os_)+os_*np.array([.075,.05,.055],np.float32)*(1+.25*ru(H,W,60,3,2)[...,None]); pared=np.clip(pared,0,1).astype(np.float32)
# ---- cada objeto con lo que le tapan los de adelante
C={}
def extiende(k,encima,clon=None):
    m=M[k]>.5; mas=nd.binary_dilation(m,iterations=2); tap=np.zeros((H,W),bool)
    for q in encima: tap|=nd.binary_dilation(M0[q]>.5,iterations=3)
    val=nd.binary_erosion(m,iterations=1,border_value=1)&~tap; r=rellena(foto,val,5,40); usa=mas&~tap; s=cv2.GaussianBlur(usa.astype(np.float32),(0,0),.7)[...,None]; s=np.where(tap[...,None],np.minimum(s,.0+cv2.GaussianBlur((~tap).astype(np.float32),(0,0),.7)[...,None]),1.*mas[...,None]); C[k]=np.clip(foto*s+r*(1-s),0,1).astype(np.float32); M[k]=cv2.GaussianBlur(mas.astype(np.float32),(0,0),.6)
M0={k:v.copy() for k,v in M.items()}
fr={'moldura':['mesa','lamp','cosas','hoja1','hoja2'],'cabec':['rosa','rosa2','fleco','fleco2','azul','colcha'],'rosa2':['fleco','fleco2','azul'],'rosa':['fleco','colcha'],'fleco2':['azul'],'fleco':['azul','colcha'],'azul':[],'mesa':['lamp','cosas','taza','joya','colcha','vent','cesta','hoja2'],'lamp':['taza'],'cosas':['taza','joya'],'taza':[],'joya':[],'hoja2':['hoja1'],'hoja1':[],'cesta':['vent'],'vent':[],'colcha':['azul']}
for k,v in fr.items(): extiende(k,v)
np.savez('capas.npz',pared=pared,lib=lib,**{'m_'+k:v for k,v in M.items()},**{'c_'+k:v for k,v in C.items()})
if __name__=='__main__':
    z=lambda k,x0,y0,x1,y1,e: cv2.resize((C[k]*M[k][...,None]+np.array([1,0,1.])*(1-M[k][...,None]))[y0:y1,x0:x1].astype(np.float32),(int((x1-x0)*e),int((y1-y0)*e)),interpolation=cv2.INTER_CUBIC)
    a=np.hstack([z('lamp',150,255,460,785,1.5),z('cosas',85,620,280,800,2.2)[:0+396].repeat(1,0) if 0 else cv2.copyMakeBorder(z('cosas',85,620,280,800,2.),0,795-360,0,0,0),cv2.copyMakeBorder(z('taza',170,690,280,790,2.),0,795-200,0,0,0),z('mesa',30,730,400,1232,1.584)[:795]]); cv2.imwrite('v.jpg',(np.clip(a,0,1)*255).astype(np.uint8)); b=np.hstack([z('colcha',280,710,928,1232,1.2),z('cabec',380,340,928,770,1.2)[:626] if 0 else cv2.copyMakeBorder(z('cabec',380,340,928,770,1.2),0,626-516,0,0,0)]); cv2.imwrite('w.jpg',(np.clip(b,0,1)*255).astype(np.uint8))
