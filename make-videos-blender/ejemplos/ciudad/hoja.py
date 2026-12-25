"""4. dos capas mas: el pilar del grafiti y el follaje -> t_pilar, t_follaje, y la mascara del aire lejano para la neblina"""
# capas extra: pilar y follaje
from resto import *
pil=pol([(667,798),(712,798),(712,985),(690,990),(667,975)]); hp=(mg>0)&(pil>0)&(yy>940); fu=~(pil>0)
bp=rellena(a,hp,bad=fu,plano=14,kd=.1,ky=.02,ener=2,seed=3,iters=(6,3)); bp=np.where(fu[...,None],membrana(bp,dil(fu.astype(np.uint8)*255,1)>0),bp); capa('t_pilar.png',bp,cv2.GaussianBlur(pil,(0,0),.6))
top=np.interp(xx[0],[380,425,475,522,562,595,640,700,760,816],[1456,1400,1340,1282,1218,1180,1205,1262,1300,1335]); m=np.clip((yy-top[None])/22,0,1); 
lum=a.astype(np.float32); cal=lum[...,2]-.7*lum[...,0]; vent=np.clip((cal-55)/35,0,1); vent=cv2.GaussianBlur(cv2.dilate(vent.astype(np.float32),np.ones((3,3))),(0,0),.8); br=np.clip((lum.max(2)-95)/40,0,1)*((xx>700)&(yy<1330)); m=m*(1-vent)*(1-cv2.GaussianBlur(cv2.dilate(br.astype(np.float32),np.ones((3,3))),(0,0),1.)); casa=pol(box(700,1262,830,1330))/255.; m=m*(1-casa*np.clip((lum.max(2)-50)/18,0,1))
m*=np.clip((xx-385)/30,0,1); capa('t_follaje.png',membrana(a,vent>.3),(m*255).astype(np.uint8))
A=np.ones((H,W),np.float32)
for n in ('viaducto','estribo','casas','pared','follaje','pilar'): A*=1-cv2.resize(cv2.imread(f't_{n}.png',-1)[...,3],(W,H),interpolation=cv2.INTER_AREA)/255.
A[(yy>985)|((yy>893)&(xx>470))]=0; np.save('m_aire.npy',A)
