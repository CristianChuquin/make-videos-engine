"""catalogo — cada pieza con su llamada real. `python3 catalogo.py salida.jpg` dibuja todas; sirve de prueba y de referencia visual.
Las líneas de C son ejecutables tal cual dentro de una escena (x=y=0 → centro de la cámara)."""
from piezas import *
C=[ # (nombre, llamada, zoom)
('cell','cell(st,0,0,170,t,STEM,seed=2)',1),('dividing','dividing(st,0,0,150,t,.55,seed=4)',1),('asymdiv','asymdiv(st,t,0,0,140,.7)',1),('apop','apop(st,0,0,170,t,.6,seed=4)',1),('necro','necro(st,0,0,120,t,.8,seed=4)',1),
('cluster','cluster(st,0,0,62,30,t,STEM,yaw=t*.3)',1),('blast','blast(st,0,0,190,t,1.,yaw=t*.2)',1),('egg + sperm','egg(st,40,0,130,t); sperm(st,-190,20,1.6,t,0)',1),('zygote','zygote(st,0,0,170,t,(1,2,3))',1),('gastr','gastr(st,t,k_end=1,k_mes=1,col=1)',.33),
('gut','gut(st,t)',.42),('skin','skin(st,t)',.42),('follicle','follicle(st,0,120,1.2,t,1.)',.6),('bone','bone(st,0,0,.62,t,ang=.2)',1),('bloodstream','bloodstream(st,t)',.42),
('rbc wbc platelet','rbc(st,-140,0,80,.5,.3,t); wbc(st,40,0,80,t); platelet(st,190,0,50,t)',1),('neuron','neuron(st,-90,0,1.15,t)',.8),('muscle','muscle(st,0,0,1.7,t,ang=-.3)',1),('epith','epith(st,0,0,2.1,t)',1),('pigment','pigment(st,0,0,2.,t)',1),
('minivillus','minivillus(st,0,20,1.6,t)',.8),('dish + colonies',"dish(st,0,0,.55,t,part='back'); colonies(st,0,0,.55,t,.9); dish(st,0,0,.55,t,part='front')",.8),('mouse','mouse(st,0,0,1.3,t)',.8),('vial','vial(st,0,0,1.,t)',.8),('fibro','fibro(st,0,0,2.6,.3,t)',1),
('heart','heart(st,0,0,2.6,t)',1),('lungs','lungs(st,0,0,2.4,t)',1),('liver','liver(st,0,0,2.2,t)',1),('brainS','brainS(st,0,0,2.4,t)',1),('brain (corte)','brain(st,0,0,.62,t,dmg=1,heal=.2)',.85),
('tooth','tooth(st,0,-30,.55,t)',.85),('ntube','ntube(st,0,0,130,t,crest=1.)',1),('meristem','meristem(st,t)',.38),('leaf + plant','plant(st,0,190,.55,t)',.8),('sequoia','sequoia(st,0,250,.50,t)',.62),
('htree','htree(st,t,full=True)',.42),('fig1 (árbol de linaje)','fig1(st,t)',.40),('casp','casp(st,0,0,110,t,1)',1),('bigmito','bigmito(st,0,0,220,130,t)',.9),('balance','balance(st,t,full=True)',.38),
('switch + catenin','switch(st,0,0,1.5,t,1.)',.8),('mol','mol(st,0,0,90,"#ff7ab8",t)',1),('bilayer','bilayer(st,[(-300+j*30,20*math.sin(j*.5)) for j in range(21)],t)',.8),('actin','actin(st,(-190,0),(190,0),t,s=2.2)',1),('diamond','diamond(st,0,0,130,t)',1)]
def pinta(st,i,t): n,c,z=C[i]; st.cam(0,0,z*1.9); bgd(st,[DARK,PLUM,TEAL][i%3],n=0); exec(c,globals(),dict(st=st,t=t))
if __name__=='__main__':
    import sys; st=Stage(prev=.2); o=[]
    for i,(n,c,z) in enumerate(C):
        try:
            st.fade=1.; st.alpha=1.; st.begin(6.); pinta(st,i,6.); f=st.end().copy()
        except Exception as e: print('FALLA',n,type(e).__name__,e); f=np.zeros((st.H,st.W,3),np.uint8)
        cv2.putText(f,n,(8,st.H-10),0,.5,(255,255,255),1,cv2.LINE_AA); o.append(f)
    while len(o)%5: o.append(o[0]*0)
    cv2.imwrite(sys.argv[1] if len(sys.argv)>1 else 'catalogo.jpg',np.vstack([np.hstack(o[i:i+5]) for i in range(0,len(o),5)]),[1,86])
