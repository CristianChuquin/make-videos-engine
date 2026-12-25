"""acuarela por codigo + telas rectificadas de la foto. Todo BGR 0-1"""
import cv2,numpy as np
from scipy import ndimage as nd
foto=cv2.imread('foto.png').astype(np.float32)/255; FH,FW=foto.shape[:2]
def hx(s): s=s.lstrip('#'); return np.array([int(s[i:i+2],16) for i in (4,2,0)],np.float32)/255
def ru(h,w,f,sem,oct=3):
    r=np.random.RandomState(sem); o=np.zeros((h,w),np.float32); a=1.
    for k in range(oct): g=max(2,int(f*2**k)); n=r.normal(0,1,(int(g*h/max(h,w))+3,int(g*w/max(h,w))+3)).astype(np.float32); o+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); a*=.5
    return o/o.std()
def acua(col,h,w,sem,var=.065,grano=.012,borde=.085,tono=.018,asp=.9):
    c=hx(col) if isinstance(col,str) else np.array(col,np.float32); a=ru(h,w,3,sem,4); b=ru(h,w,9,sem+1,3); r=np.random.RandomState(sem+2); g=r.normal(0,1,(h,w)).astype(np.float32); g1=cv2.GaussianBlur(g,(0,0),1.1); g1/=g1.std(); g2=cv2.GaussianBlur(g,(0,0),2.6); g2/=g2.std()
    n1=ru(h,w,2.2,sem+11,3); lv=sum(np.clip((n1-q)/.035+.5,0,1) for q in (-.8,.1,.95)); lv=(lv-1.45)/1.1; ln_=sum(np.exp(-((n1-q)/.030)**2) for q in (-.8,.1,.95)); a=.55*a+.62*lv
    v=1+var*a-borde*.30*ln_+var*.4*b+grano*g1+grano*.8*np.minimum(g2,.6); s=np.abs(((a*1.2+.35*b)%1.)-.5); v-=borde*np.exp(-(s/.035)**2)*.55
    t=ru(h,w,2,sem+5,2); I=c*v[...,None]; I=I+tono*t[...,None]*np.array([1.,-.1,-.8],np.float32); A_=aspero(max(h,130),max(w,130),sem+7)[:h,:w].mean(2,keepdims=True); I=I*(1+asp*A_*1.6); return np.clip(I,0,1).astype(np.float32)
_hf=foto-cv2.GaussianBlur(foto,(0,0),6)
def aspero(h,w,sem,src=(slice(10,120),slice(192,280))):
    """ruido con el mismo grano del pigmento de la foto, sin repeticion"""
    p=_hf[src]; p=p-p.mean((0,1)); k=np.outer(np.hanning(p.shape[0]),np.hanning(p.shape[1]))[...,None]**.5; p=p*k; r=np.random.RandomState(sem).normal(0,1,(h,w)).astype(np.float32); o=np.stack([np.fft.irfft2(np.fft.rfft2(r)*np.fft.rfft2(p[...,c],(h,w)),(h,w)) for c in range(3)],-1); return (o*(_hf[src].std()/o.std())).astype(np.float32)
def nitida(I,k,nc=9,bl=.55):
    """amplia una tela pequena: separa sus tintas y redibuja cada mancha con borde limpio"""
    h,w=I.shape[:2]; I=I.astype(np.float32); L=cv2.cvtColor(I,cv2.COLOR_BGR2LAB); Z_=cv2.bilateralFilter(L,0,6,1.6).reshape(-1,3); cv2.setRNGSeed(3); _,lb,ce=cv2.kmeans(Z_.astype(np.float32),nc,None,(3,40,.2),3,cv2.KMEANS_PP_CENTERS); lb=lb.reshape(h,w); H_,W_=h*k,w*k
    P=np.stack([cv2.GaussianBlur(cv2.resize((lb==i).astype(np.float32),(W_,H_),interpolation=cv2.INTER_CUBIC),(0,0),k*bl) for i in range(nc)],-1); P=np.exp(P*26); P/=P.sum(-1,keepdims=True); cb=cv2.cvtColor(ce.reshape(1,-1,3).astype(np.float32),cv2.COLOR_LAB2BGR)[0]; A=P@cb
    lo=cv2.resize(cv2.GaussianBlur(I,(0,0),7),(W_,H_),interpolation=cv2.INTER_CUBIC); la=cv2.GaussianBlur(A.astype(np.float32),(0,0),7*k); A=A*np.clip(lo/np.maximum(la,.05),.8,1.25); e=1-P.max(-1); e=cv2.GaussianBlur(e.astype(np.float32),(0,0),k*.35)[...,None]; A=A*(1-.35*e)
    A=A*(1+.05*ru(H_,W_,9,w+h,3)[...,None]); return np.clip(A*(1+1.3*aspero(max(140,H_),max(140,W_),w+h)[:H_,:W_].mean(2,keepdims=True)),0,1).astype(np.float32)
def rect(q,w,h): return cv2.warpPerspective(foto,cv2.getPerspectiveTransform(np.float32(q),np.float32([[0,0],[w,0],[w,h],[0,h]])),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).clip(0,1)
Q=dict(lunar=[(622,966),(764,918),(836,1012),(668,1046)],palitos=[(680,1086),(846,1040),(912,1180),(756,1214)],rojo=[(490,1040),(586,968),(634,1068),(530,1165)],espiga=[(576,862),(676,844),(742,890),(612,928)],verde=[(556,1176),(640,1108),(698,1216),(556,1222)],escama=[(456,852),(524,830),(536,856),(464,908)],crema=[(460,930),(544,880),(566,926),(482,992)],azulito=[(542,800),(632,800),(674,826),(562,846)],noche=[(712,840),(832,838),(880,900),(785,904)],vino=[(800,924),(922,918),(922,1004),(872,1006)],teja=[(434,1040),(456,1036),(458,1150),(438,1150)],rosa=[(345,950),(385,890),(372,1010),(330,1050)],cuadros=[(705,650),(922,620),(922,765),(712,772)],jardin=[(592,540),(828,530),(832,588),(645,578)],flores=[(792,6),(922,6),(922,226),(798,226)],pantalla=[(262,322),(352,322),(392,450),(214,450)],azulrayas=[(465,1095),(500,1110),(518,1220),(462,1200)])
TEL={k:rect(v,256,256) for k,v in Q.items()}; TEL['jardin']=cv2.resize(np.concatenate([rect(Q['jardin'],512,140),rect(Q['jardin'],512,140)[::-1]],0),(512,256))[:,:256]
NIT={k:nitida(v,3) for k,v in TEL.items()}
def patch(n=8,px=170,sem=3,orden=None):
    r=np.random.RandomState(sem); ks=['lunar','palitos','rojo','espiga','verde','escama','crema','azulito','noche','vino','teja','rosa']; I=np.zeros((n*px,n*px,3),np.float32); ant=None; M=[[None]*n for _ in range(n)]
    for j in range(n):
        for i in range(n):
            op=[k for k in ks if k not in (M[j][i-1] if i else None,M[j-1][i] if j else None,M[j-1][i-1] if i and j else None)]; k=op[r.randint(len(op))]; M[j][i]=k; t=NIT[k]; t=np.rot90(t,r.randint(4)); t=t[:,::-1] if r.rand()<.5 else t; I[j*px:(j+1)*px,i*px:(i+1)*px]=cv2.resize(NIT[k][::1],(px,px),interpolation=cv2.INTER_AREA)*(1+.05*r.normal()) if 0 else cv2.resize(t,(px,px),interpolation=cv2.INTER_AREA)*(1+.05*r.normal())
    y,x=np.mgrid[0:n*px,0:n*px].astype(np.float32); w1,w2=ru(n*px,n*px,14,sem+1,2)*2.2,ru(n*px,n*px,14,sem+2,2)*2.2; I=cv2.remap(I,x+w1,y+w2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); u=np.minimum(np.abs(((x+w1)/px+.5)%1-.5),np.abs(((y+w2)/px+.5)%1-.5))*px; s=np.exp(-(u/(px*.0085))**2)*.78+np.exp(-(u/(px*.06))**2)*.20; return np.clip(I*(1-s[...,None])+s[...,None]*np.array([.10,.08,.09]),0,1).astype(np.float32)
def tejado(k,n,px=200,flip=True):
    t=cv2.resize(TEL[k],(px,px),interpolation=cv2.INTER_AREA); a=np.hstack([t,t[:,::-1]]); a=np.vstack([a,a[::-1]]); return np.tile(a,(n,n,1))
def linea(I,p,q,c=(.09,.07,.09),g=2,j=1.2,sem=0):
    r=np.random.RandomState(sem+int(p[0]*7+p[1]*13+q[0]*3)&0xffff); n=max(3,int(np.hypot(q[0]-p[0],q[1]-p[1])/22)); t=np.linspace(0,1,n); P=np.outer(1-t,p)+np.outer(t,q)+r.normal(0,j,(n,2)); P[0]=p; P[-1]=q; cv2.polylines(I,[np.round(P*8).astype(np.int32)],False,[float(v) for v in c],g,cv2.LINE_AA,3)
def caja2(I,x0,y0,x1,y1,g=2,c=(.09,.07,.09),j=1.): [linea(I,a,b,c,g,j,k) for k,(a,b) in enumerate((((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))))]
def ciudad(h=1100,w=2000,sem=5):
    """noche de acuarela con casas en fila"""
    r=np.random.RandomState(sem); y,x=np.mgrid[0:h,0:w].astype(np.float32); a=acua('#1b2a63',h,w,sem,.16,.05,.16); b=acua('#5a6fb8',h,w,sem+9,.14,.05,.14); k=np.clip((y/h-.05)/.75,0,1)[...,None]**1.4; I=a*(1-k)+b*k
    n=ru(h,w,4,sem+3,4); nub=np.clip((n-.5)/.35,0,1)*np.exp(-((y/h-.42)/.16)**2); I=I*(1-.45*nub[...,None])+.45*nub[...,None]*acua('#8d8fc9',h,w,sem+4)
    mx,my,mr=int(w*.60),int(h*.33),66; d=np.hypot(x-mx,y-my); I=I+np.exp(-(d/190)**2)[...,None]*np.array([.22,.24,.22]); m=np.clip((mr-d)/1.5+.5,0,1)[...,None]; I=I*(1-m)+m*np.clip(acua('#fbf0c9',h,w,3,.06,.03)-.07*np.clip(ru(h,w,26,8,2)-.6,0,1)[...,None],0,1); I=I.astype(np.float32).copy(); cv2.circle(I,(mx,my),mr,(.35,.30,.32),2,cv2.LINE_AA)
    for _ in range(90): px,py=r.randint(0,w),int(h*.5*r.rand()**1.3); (np.hypot(px-mx,py-my)>120) and cv2.circle(I,(px,py),r.randint(1,4),(.85,.92,.98),-1,cv2.LINE_AA)
    cols=['#b4362c','#2f6b52','#d98a2b','#3f5fae','#8b3a62','#c96a4a','#4c8f96','#d9b23a','#6a4a8c','#a3b04a']; 
    for fila,(base,esc) in enumerate(((h*.86,.72),(h*1.02,1.))):
        X=-30
        while X<w:
            W=int(r.uniform(150,240)*esc); Hc=int(r.uniform(330,520)*esc*(.95 if fila else 1.05)); c=hx(cols[r.randint(len(cols))])*(.62 if fila==0 else .85); y0=int(base-Hc); y1=min(h,int(base)); x0,x1=max(0,X),min(w,X+W)
            if x1-x0>8:
                I[max(0,y0):y1,x0:x1]=acua(c,y1-max(0,y0),x1-x0,r.randint(9999),.10,.05,.12); tp=r.randint(3); tc=[float(v) for v in hx('#2a2338')*(1.1 if fila else .9)]
                if tp==0: cv2.fillPoly(I,[np.array([(X-8,y0),(X+W+8,y0),(X+W//2,y0-int(95*esc))],np.int32)],tc,cv2.LINE_AA); [linea(I,a,b,g=2) for a,b in (((X-8,y0),(X+W//2,y0-int(95*esc))),((X+W//2,y0-int(95*esc)),(X+W+8,y0)))]
                elif tp==1: cv2.rectangle(I,(X-7,y0-int(20*esc)),(X+W+7,y0),tc,-1); [cv2.rectangle(I,(xx,y0),(xx+7,y0+9),tc,-1) for xx in range(X,X+W,18)]
                else: cv2.fillPoly(I,[np.array([(X-6,y0),(X+14,y0-int(60*esc)),(X+W-14,y0-int(60*esc)),(X+W+6,y0)],np.int32)],[float(v) for v in hx('#3b4a6b')],cv2.LINE_AA); cv2.rectangle(I,(X+W//2-16,y0-int(80*esc)),(X+W//2+16,y0-int(20*esc)),[float(v) for v in c*1.1],-1)
                nx=2 if W<200*esc else 3; ny=max(2,int(Hc/(125*esc))); ww,hh=int(34*esc),int(58*esc)
                for j in range(ny):
                    for i in range(nx):
                        cx=int(X+(i+.5)*W/nx); cy=int(y0+(j+.55)*Hc/ny); luz=r.rand()<.62; cc=hx(['#ffd25a','#ffb43c','#fff0a8','#ff9a4a'][r.randint(4)]) if luz else hx('#22325e'); xa,ya=cx-ww//2,cy-hh//2
                        if xa<2 or xa+ww>w-2 or ya+hh>h-2 or ya<2: continue
                        I[ya:ya+hh,xa:xa+ww]=acua(cc,hh,ww,r.randint(9999),.08,.03,.05); caja2(I,xa,ya,xa+ww,ya+hh,2); linea(I,(cx,ya),(cx,ya+hh),g=1); linea(I,(xa,cy),(xa+ww,cy),g=1); cv2.rectangle(I,(xa-4,ya+hh),(xa+ww+4,ya+hh+5),[float(v) for v in hx('#e9dcc0')*(.8 if luz else .45)],-1)
                [linea(I,(q,max(0,y0)),(q,y1),g=2) for q in (X,X+W)]; linea(I,(X,y0),(X+W,y0),g=2)
            X+=W
    return np.clip(I,0,1)
def cuadro_art(k,w=360,h=460,sem=1):
    """laminas originales para los marcos"""
    r=np.random.RandomState(sem); I=acua(['#f4e7cf','#f2dfc4','#e9e3d2'][sem%3],h,w,sem,.03,.02,.02)
    if k=='sol':
        I[:]=acua('#f2b84b',h,w,sem); cv2.circle(I,(w//2,int(h*.42)),int(w*.27),[float(v) for v in hx('#d9472b')],-1,cv2.LINE_AA)
        for j,c in enumerate(('#2f6b8f','#27508a','#1f3a70')): p=[(x,int(h*(.60+.12*j)+18*np.sin(x/38.+j*1.7))) for x in range(0,w+8,8)]+[(w,h),(0,h)]; cv2.fillPoly(I,[np.array(p,np.int32)],[float(v) for v in hx(c)],cv2.LINE_AA); cv2.polylines(I,[np.array(p[:-2],np.int32)],False,(.1,.08,.1),2,cv2.LINE_AA)
    elif k=='jarron':
        I[:]=acua('#e98a86',h,w,sem); I[int(h*.72):]=acua('#3f7d6a',h-int(h*.72),w,sem+1); p=np.array([(w*.36,h*.52),(w*.64,h*.52),(w*.72,h*.68),(w*.62,h*.84),(w*.38,h*.84),(w*.28,h*.68)],np.int32); cv2.fillPoly(I,[p],[float(v) for v in hx('#2f57a6')],cv2.LINE_AA); cv2.polylines(I,[p],True,(.1,.08,.1),3,cv2.LINE_AA)
        for a in np.linspace(-.9,.9,7): x1,y1=int(w*.5+170*np.sin(a)),int(h*.52-190*np.cos(a)*(.8+.2*r.rand())); linea(I,(w*.5,h*.52),(x1,y1),hx('#23513b'),4); cv2.circle(I,(x1,y1),r.randint(18,30),[float(v) for v in hx(['#f4c542','#d9472b','#f3efe0','#f08a3c'][r.randint(4)])],-1,cv2.LINE_AA); cv2.circle(I,(x1,y1),7,(.12,.16,.35),-1,cv2.LINE_AA)
    elif k=='arcos':
        for j,c in enumerate(('#2f6b52','#f0a03c','#d9472b','#f3d9b8','#3f5fae')): cv2.ellipse(I,(w//2,int(h*.86)),(int(w*(.42-.08*j)),int(h*(.70-.13*j))),0,180,360,[float(v) for v in hx(c)],-1,cv2.LINE_AA); cv2.ellipse(I,(w//2,int(h*.86)),(int(w*(.42-.08*j)),int(h*(.70-.13*j))),0,180,360,(.1,.08,.1),2,cv2.LINE_AA)
    elif k=='fruta':
        I[:]=acua('#2f5f8f',h,w,sem); I[int(h*.62):]=acua('#f0d9a8',h-int(h*.62),w,sem+1)
        for (a,b,c) in ((.34,.60,'#e8622c'),(.60,.58,'#d9472b'),(.47,.44,'#f0b03c'),(.72,.70,'#7fa03c')): q=(int(w*a),int(h*b)); cv2.circle(I,q,58,[float(v) for v in hx(c)],-1,cv2.LINE_AA); cv2.circle(I,q,58,(.1,.08,.1),2,cv2.LINE_AA); cv2.ellipse(I,(q[0]-16,q[1]-18),(12,18),30,0,360,[float(min(1,v*1.5+.1)) for v in hx(c)],-1,cv2.LINE_AA)
    else: I=cv2.resize(TEL[k],(w,h),interpolation=cv2.INTER_CUBIC)
    I=np.clip(I*(1+.05*ru(h,w,30,sem+3,2)[...,None]),0,1); return I.astype(np.float32)
def enmarca(A,m='#c0502f',pp='#f3ead6',b=.09,p=.14):
    h,w=A.shape[:2]; B,Pp=int(w*b),int(w*p); H,W=h+2*(B+Pp),w+2*(B+Pp); I=acua(m,H,W,h+w,.10,.05,.12); I[B:H-B,B:W-B]=acua(pp,H-2*B,W-2*B,w,.03,.02,.02); I[B+Pp:B+Pp+h,B+Pp:B+Pp+w]=A; I=I.copy(); sh=int(Pp*.35); I[B:B+sh,B:W-B]*=.82; I[B:H-B,B:B+sh]*=.88; [caja2(I,*q,2) for q in ((2,2,W-3,H-3),(B,B,W-B,H-B),(B+Pp,B+Pp,W-B-Pp,H-B-Pp))]; return I
if __name__=='__main__': cv2.imwrite('v.jpg',(np.vstack([np.hstack([cv2.resize(NIT[k],(460,460),interpolation=cv2.INTER_AREA) for k in list(NIT)[i:i+4]]) for i in range(0,16,4)])*255).astype(np.uint8))
