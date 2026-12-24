"""letras — tipografía cinética con efectos de After Effects para Soma.
Cada letra es una lámina con desenfoque de foco, desenfoque de movimiento (submuestras del obturador), giro 3D y calor;
la frase recibe materia (volumen, degradado, barrido de luz) y emite luz real en el búfer lineal de la escena.
Regla: el efecto nunca compromete la lectura. La letra se reconoce desde que aparece y la frase se lee en menos de 0,5 s (prueba: legible.py).
Entradas (fx): membrane · focus · flip · drop · slam · trace · dust · slice   (texto pequeño: lumen · glide · scan)
Salidas (out): evaporate · melt · fall · through · sink · leaf (hojas: caída lenta de 2,5 s)"""
import math,cv2,cairo,numpy as np,zlib
from collections import OrderedDict
TAU=2*math.pi
VOL=1.   # relieve de la letra: 1 = materia Soma, 0.2 = tinta plana de anime
def _bind(ns): globals().update({k:ns[k] for k in 'face gpath hexrgb lin ramp ss eo eio back lerp clamp h1 despeja'.split()})
def fblur(m,s):
    """gaussiano rápido: los radios grandes se hacen a menor resolución"""
    if s<.35: return m
    f=int(min(8,max(1,s//2.5)))
    if f==1 or min(m.shape[:2])<f*4: return cv2.GaussianBlur(m,(0,0),s)
    h,w=m.shape[:2]; q=cv2.resize(m,(max(2,w//f),max(2,h//f)),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q,(0,0),max(s/f,.4)),(w,h),interpolation=cv2.INTER_LINEAR)
# ---------- pincel: la letra se pinta, el frente avanza en diagonal con cerdas
_RV={}
def _rev(sh,at,sd):
    K=(sh,sd%5)
    if K not in _RV:
        h,w=sh; rs=np.random.RandomState(sd%5+3); y,x=np.mgrid[0:h,0:w].astype(np.float32); u=(x/w*.42+y/h*.58); n=cv2.resize(rs.rand(max(4,h//7),max(2,w//90)).astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR); m=cv2.resize(rs.rand(5,5).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); _RV[K]=u+.13*(n-.5)+.16*(m-.5)
        if len(_RV)>60: _RV.pop(next(iter(_RV)))
    return np.clip((at*1.32-.12-_RV[K])/.045,0,1)
# ---------- láminas de letra
_G=OrderedDict()
def _raster(F,ch,size,k,fx,fy,stroke=0):
    n,p,w=F.g(ch); q=size/F.u*k; pad=int(size*k*.10)+3; W=int(w*q)+2*pad+int(size*k*.25); asc=int(size*k*1.08)+pad; H=asc+int(size*k*.36)+pad
    s=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(s); c.translate(pad+fx,asc+fy); gpath(c,p,q)
    if stroke: c.set_line_width(stroke*k); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    else: c.fill()
    s.flush(); a=np.frombuffer(s.get_data(),np.uint8).reshape(H,s.get_stride())[:,:W].astype(np.float32)/255; return a,pad,asc
def _sheet(st,txt,x,y,size,f,w,track,anchor):
    """láminas de la frase colocadas en su píxel exacto: en reposo no se remuestrean"""
    K=(txt,round(x,2),round(y,2),size,f,w,track,anchor,st.k)
    if K in _G: _G.move_to_end(K); return _G[K]
    F=face(f,w); lay,tw=F.layout(txt,size,track); x0=x-(tw/2 if anchor=='m' else (tw if anchor=='r' else 0)); k=st.k; L_=[]; n=0
    for i,(ch,gx,gw) in enumerate(lay):
        if ch==' ': continue
        X=(x0+gx)*k; Y=y*k; ix,iy=math.floor(X),math.floor(Y); a,pad,asc=_raster(F,ch,size,k,X-ix,Y-iy); L_.append(dict(a=a,x=ix-pad,y=iy-asc,cx=X+gw*k/2,cy=Y-size*k*.34,by=Y,i=i,n=n,ch=ch,gw=gw*k)); n+=1
    ys=int(y*k)
    def box(m): return (max(0,int(x0*k)-m),max(0,int(ys-size*k*1.05)-m),min(st.W,int((x0+tw)*k)+m),min(st.H,int(ys+size*k*.34)+m))
    S=dict(L=L_,tw=tw,x0=x0,box=box(int(size*k*.55)+10),big=box(int(size*k*1.7)+16),F=F,seed=zlib.crc32(txt.encode())%9973,c={}); _G[K]=S
    while len(_G)>90: _G.popitem(last=False)
    return S
def _put(M,a,x,y,g=1.,mode='max'):
    """pega una lámina con recorte"""
    h,w=a.shape; H,W=M.shape; X0,Y0=max(0,x),max(0,y); X1,Y1=min(W,x+w),min(H,y+h)
    if X1<=X0 or Y1<=Y0: return
    s=a[Y0-y:Y1-y,X0-x:X1-x]*g; d=M[Y0:Y1,X0:X1]
    if mode=='max': np.maximum(d,s,out=d)
    else: d+=s
def _warp(a,l,s,ox,oy):
    """lámina transformada: (matriz, x, y). s: dx dy sx sy ro fl(giro en Y) tl(giro en X)"""
    dx,dy,sx,sy,ro,fl,tl=s; sx*=math.cos(fl); sy*=math.cos(tl); sk=math.sin(fl)*.16; c,n=math.cos(ro),math.sin(ro); A=np.array([[c*sx,-n*sy],[n*sx+sk*sx,c*sy]],np.float64)
    h,w=a.shape; cx,cy=l['cx']-l['x'],l['cy']-l['y']; P=np.array([[0,0],[w,0],[0,h],[w,h]],float)-(cx,cy); Q=P@A.T; X,Y=l['cx']-ox+dx,l['cy']-oy+dy
    x0,y0=math.floor(Q[:,0].min()+X)-1,math.floor(Q[:,1].min()+Y)-1; W,H=int(Q[:,0].max()+X-x0)+3,int(Q[:,1].max()+Y-y0)+3
    if W<2 or H<2 or W>4000 or H>2400: return None
    t=np.array([X-x0,Y-y0])-A@np.array([cx,cy]); return cv2.warpAffine(a,np.c_[A,t],(W,H),flags=cv2.INTER_LINEAR if max(abs(sx),abs(sy))>.6 else cv2.INTER_AREA),x0,y0
# ---------- gramática: estado de la letra según a∈[0,1]; devuelve (dx,dy,sx,sy,ro,fl,tl, foco, alfa, calor, gota)
def _in(fx,a,l,z,sd):
    """La letra se reconoce desde que aparece: poco recorrido, poco desenfoque y nunca glifos falsos."""
    n=l['n']; e=1-(1-a)**3.4; i=1-e; r=h1(n,sd)-.5; al=min(1,a*4.5); hot=(1-a)**1.6
    if fx=='membrane': b=1+math.exp(-6*a)*math.sin(a*11)*.10; return (0,i*z*.12,b*lerp(.80,1,e),(2-b)*lerp(.80,1,e),0,0,0,0,min(1,a*7),hot*.4,i*.62)
    if fx=='focus': return ((n-l['N']/2)*z*.022*i,0,1+.10*i,1+.10*i,0,0,0,i**1.3*z*.040,al,hot*.5,0)
    if fx=='flip': g=1-_sp(a); return (-z*.08*i,z*.05*i,1,1,r*.08*i,g*.95,0,0,al,hot*.4,0)
    if fx=='drop':
        p=min(1,a/.50); y=-(1-p*p)*z*.42; q=max(0,a-.50)/.50; sq=math.exp(-5*q)*math.sin(q*12)*.13 if q>0 else -.05*p; return (0,y,1+sq,1-sq,r*.12*(1-p),0,0,0,min(1,a*6),(math.exp(-7*q) if q>0 else .1)*.5,0)
    if fx=='slam': p=min(1,a/.45); s=lerp(1.32,1,p**2.2); q=max(0,a-.45); k=math.exp(-9*q)*math.sin(q*46)*.016*(q>0); return ((l['cx']-l['mx'])*(s-1),k*z,s,s,0,0,0,(1-p)*z*.015,min(1,a*6),(math.exp(-6*q) if q>0 else .2)*.6,0)
    if fx=='slice': d=1 if n%2 else -1; return (0,d*i*z*.42,1,1+.10*i,0,0,0,0,al,hot*.4,0)
    if fx=='dust': return (0,z*.05*i,1,1,0,0,0,(1-a)*z*.018,ss(a,.0,.40),hot*.6,0)
    if fx=='pincel': return (0,0,1,1,0,0,0,0,1,0,0)
    if fx=='trace': return (0,0,1,1,0,0,0,0,ss(a,.10,.50),hot*.4,0)
    if fx=='glide': return (z*.45*i,0,1,1,0,0,0,0,al,hot*.4,0)
    if fx=='scan': return (0,z*.28*i,1,1,0,0,-.8*i,0,al,hot*.4,0)
    return (0,z*.10*i,1,1,0,0,0,0,min(1,a*5),hot*.9,0)   # lumen: cada letra se enciende en su sitio
def _out(fx,o,l,z,sd):
    n=l['n']; r=h1(n,sd+5)-.5; e=o*o
    if fx=='melt': return (0,z*.06*e,1-.12*o,1-.12*o,0,0,0,0,1-ss(o,.45,1),0,o*.6)
    if fx=='fall': return (r*z*.35*o,z*1.5*e,1,1,r*1.3*e,0,0,0,1-ss(o,.45,1),0,0)
    if fx=='leaf': return (math.sin(o*7+n)*z*.22*o+r*z*.5*o,z*(.35*o+3.0*e),1,1,math.sin(o*6+n*2)*.7*o+r*1.4*o,0,0,0,1-ss(o,.75,1),0,0)
    if fx=='through': s=1+.30*e; return ((l['cx']-l['mx'])*(s-1),0,s,s,0,0,0,e*z*.05,(1-o)**1.2,o*.3,0)
    if fx=='sink': return (0,z*.45*e,1,1-.2*e,0,0,.8*o*o,0,1-o,0,0)
    return (r*z*.08*e,-z*.20*e,1,1,r*.1*o,0,0,e*z*.04,(1-o)**1.1,.2*o,0)   # evaporate
def _sp(a): return 1-math.exp(-6.2*a)*math.cos(a*9.5) if a<1 else 1.
DISP=['membrane','focus','membrane','drop','flip','slice']; SMALL=['glide','lumen','scan']; PAIR=dict(membrane='melt',focus='evaporate',flip='evaporate',drop='fall',slam='through',slice='sink',trace='evaporate',dust='evaporate',glide='evaporate',lumen='evaporate',scan='sink',pincel='evaporate')
def pick(txt,tin,small): """elección estable: la misma frase en el mismo segundo sale siempre igual, en cualquier tramo del render"""; L_=SMALL if small else DISP; return L_[int(h1(int(round(tin*10)),zlib.crc32(txt.encode())%97)*len(L_))%len(L_)]
def _light(st,bx,g,col,amt):
    """suma luz a la escena (lineal): el texto ilumina lo que tiene detrás"""
    x0,y0,x1,y1=bx; w,h=x1-x0,y1-y0; q=max(8,int(min(w,h)*.22)); e=lambda n,a,b: np.minimum(1 if a else np.minimum(1,np.arange(n)/q),1 if b else np.minimum(1,np.arange(n)[::-1]/q))
    ex=(e(w,x0==0,x1==st.W)*np.ones(w)).astype(np.float32); ey=(e(h,y0==0,y1==st.H)*np.ones(h)).astype(np.float32); ex=ex*ex*(3-2*ex); ey=ey*ey*(3-2*ey)
    st.S[y0:y1,x0:x1,:3]+=(g*ey[:,None]*ex[None,:])[:,:,None]*(lin(col)*amt).astype(np.float32)
def flare(st,x,y,w,col,a,h=5.):
    """destello anamórfico horizontal"""
    if a<=.01: return
    k=st.k; X,Y=x*k,y*k; R=int(h*9*k)+2; y0,y1=max(0,int(Y)-R),min(st.H,int(Y)+R)
    if y1<=y0: return
    u=(np.arange(st.W)-X)/(w*k); v=(np.arange(y0,y1)-Y)/(h*k); gx=(np.exp(-np.abs(u)*3.2)*.8+np.exp(-(u*9)**2)*1.1).astype(np.float32); gy=(1/(1+v*v*2.2)*np.clip(1-np.abs(v)/9,0,1)).astype(np.float32); st.S[y0:y1,:,:3]+=(gy[:,None]*gx[None,:])[:,:,None]*(lin(col)*a).astype(np.float32)
def _over(st,bx,rgb,al):
    x0,y0,x1,y1=bx; st.ov.flush(); O=np.ndarray((st.H,st.W,4),np.uint8,st.ov.get_data())[y0:y1,x0:x1]; A=al[:,:,None]; src=np.concatenate([rgb[:,:,::-1]*A,A],2)*255; O[:]=np.clip(src+O*(1-A)+.5,0,255).astype(np.uint8); st.ov.mark_dirty()
def text(st,txt,x,y,size,t,tin=0.,tout=1e9,f='d',w=600,col='#fff6ec',anchor='m',track=None,step=None,dur=None,mode=None,op=1.,shadow=.55,hl=None,fx=None,out=None,acc=None,sweep=False):
    """x,y en px de 1920x1080 (línea base). fx/out: nombre del efecto o None (elección estable). hl=(i0,i1,color) resalta letras."""
    if t<tin or t>tout+(3.8 if out=='leaf' else .95) or op<=0 or not txt.strip(): return 0
    small=f=='s'; track=(-.012 if f=='d' else .005) if track is None else track; S=_sheet(st,txt,x,y,size,f,w,track,anchor); L_=S['L']; N=len(L_)
    fx=fx or pick(txt,tin,small); out=out or PAIR[fx]; z=size*st.k; sd=S['seed']; dur=dur or (dict(membrane=.70,drop=.62,flip=.65,slam=.60,trace=.95,dust=.85).get(fx,.55) if not small else .40); step=step if step is not None else (.030 if not small else .014); step=min(step,(.36 if not small else .30)/max(N,1)); 
    if fx=='slam': step=0
    mx=(L_[0]['cx']+L_[-1]['cx'])/2; T1=tin+step*(N-1)+dur; ost=min(.02,.25/max(N,1)); od=2.5 if out=='leaf' else .42; rest=t>=T1 and t<=tout; bx=S['box'] if rest else ((0,0,st.W,st.H) if (fx=='slam' and t<T1) or (out in('through','leaf') and t>tout) else S['big']); ox,oy,X1,Y1=bx; W_,H_=X1-ox,Y1-oy
    if W_<4 or H_<4: return S['tw']
    if getattr(st,'_cielo',None): despeja(st,S['x0'],y-size*.80,S['x0']+S['tw'],y+size*.24,ss(t,tin,tin+.25)*(1-ss(t,tout,tout+.3))*op)
    ac=acc or (col if col.lower() not in('#fff6ec','#ffffff') else '#ffcf94')
    if not rest or 'M' not in S['c']:
        M=np.zeros((H_,W_),np.float32); Hm=None; Gs=None; Qn=None; goo=False
        for l in L_:
            l['mx']=mx; l['N']=N
        if not rest:
            Hm=np.zeros_like(M); Gs=np.zeros_like(M); Qn=np.zeros_like(M)
            for l in L_:
                ta=tin+l['n']*step; to=tout+(h1(l['n'],sd+3)*1.2 if out=='leaf' else l['n']*ost)
                def state(tt):
                    o=ramp(tt,to,to+od)
                    if o>0: return _out(out,o,l,z,sd)
                    return _in(fx,ramp(tt,ta,ta+dur),l,z,sd)
                if t<ta: continue
                s=state(t); al=s[8]
                if al<=.01: continue
                a=l['a']; at=ramp(t,ta,ta+dur)
                if fx=='pincel' and t<=tout and at<1: a=a*_rev(a.shape,at,sd+l['n'])
                if t<=tout and at>=1: _put(M,a,l['x']-ox,l['y']-oy); continue
                p=state(t-1/45); v=math.hypot(s[0]-p[0],s[1]-p[1])+abs(s[2]-p[2])*z*.6+abs(s[5]-p[5])*z*.3; ns=1 if v<1.6 else int(min(22 if N<16 and fx=='slam' else 9,3+v/(3 if fx=='slam' else 7))); R=None
                for j in range(ns):   # obturador de 1/45 s
                    q=s if j==0 else state(t-j/ns/45); g=_warp(a,l,q[:7],ox,oy)
                    if g is None: continue
                    if ns==1: R=[g[0],g[1],g[2]]; break
                    if R is None: m=int(v)+4; R=[np.zeros((g[0].shape[0]+2*m,g[0].shape[1]+2*m),np.float32),g[1]-m,g[2]-m]
                    _put(R[0],g[0],g[1]-R[1],g[2]-R[2],1/ns,'add')
                if R is None: continue
                r,rx,ry=R; bl=s[7]+s[10]*z*.105
                if bl>.35: m=int(bl*2.6)+2; r=cv2.copyMakeBorder(r,m,m,m,m,cv2.BORDER_CONSTANT); r=fblur(r,bl); rx-=m; ry-=m
                if fx=='slice' and t<=tout: c0=int(l['by']-z*1.02)-oy-ry; c1=int(l['by']+z*.26)-oy-ry; r[:max(0,c0)]=0; r[max(0,c1):]=0
                if s[10]>.01: goo=True; _put(Gs,r,rx,ry,al*(1+s[10]*1.35),'add'); _put(Qn,r,rx,ry,al*(.5*min(1,1.5/(bl+.6))),'add')
                else: _put(M,r,rx,ry,al)
                if s[9]>.02: _put(Hm,r,rx,ry,al*s[9])
            if goo:   # gotas: las letras vecinas se funden y se separan como células
                for l in L_:
                    if t<=tout and ramp(t,tin+l['n']*step,tin+l['n']*step+dur)>=1: _put(Gs,l['a'],l['x']-ox,l['y']-oy,1.,'add'); _put(Qn,l['a'],l['x']-ox,l['y']-oy,.5,'add')
                q=np.clip(Qn/np.maximum(Gs,1e-3),.06,.5); u=np.clip((Gs-.5+q)/(2*q),0,1); M=np.maximum(M,u*u*(3-2*u))
        else:
            for l in L_: _put(M,l['a'],l['x']-ox,l['y']-oy)
        c0=lin2s(hexrgb(col)); C=np.empty((H_,W_,3),np.float32); yy=np.clip((np.arange(H_)+oy-(y-size*.74)*st.k)/(size*.80*st.k),0,1).astype(np.float32); hi=np.minimum(1,np.array(c0)*1.04+.05); lo=np.array(c0)*np.array([1.,.92,.90]) if not small else np.array(c0); C[:]=(hi[None]*(1-yy[:,None])+lo[None]*yy[:,None])[:,None,:]
        if hl:
            for l in L_:
                if hl[0]<=l['i']<hl[1]: a0,b0=max(0,l['x']-ox),min(W_,int(l['cx']+l['gw']/2)-ox+2); hc=np.array(hexrgb(hl[2]),np.float32); C[:,max(0,int(l['cx']-l['gw']/2)-ox-1):b0]=(np.minimum(1,hc*1.05+.03)[None]*(1-yy[:,None])+hc[None]*np.array([.92,.84,.84])*yy[:,None])[:,None,:]
        if size*st.k>34 and not small:   # volumen: la letra se ilumina desde la misma luz que las células
            h=fblur(M,max(1.,z*.034)); gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3); lt=(gx*.50+gy*.80)*max(1,z*.034)*.5*VOL; sh=np.clip(-lt,0,.5)[:,:,None]*.46; C*=1-sh*(1-np.array(hexrgb(ac),np.float32)*np.array([.80,.52,.56],np.float32)); C+=(1-C)*np.clip(lt,0,.5)[:,:,None]*.9
        if Hm is not None and Hm.max()>.02: hh=np.clip(Hm,0,1)[:,:,None]; C+=(np.array([1.,.99,.96],np.float32)-C)*hh*.55
        np.clip(C,0,1,out=C); aura=cv2.resize(fblur(cv2.resize(M,(max(2,W_//4),max(2,H_//4)),interpolation=cv2.INTER_AREA),z*.035+.6),(W_,H_)) if not small else None
        if rest: S['c'].update(M=M,C=C,aura=aura)
    else: Hm=None; M,C,aura=S['c']['M'],S['c']['C'],S['c']['aura']
    vis=1-ramp(t,tout,tout+.4)
    if aura is not None: _light(st,bx,aura,ac,.07*op*vis*(1+.25*math.sin(t*1.7+sd)))
    if Hm is not None and Hm.max()>.02: g=cv2.resize(fblur(cv2.resize(Hm,(max(2,W_//4),max(2,H_//4)),interpolation=cv2.INTER_AREA),z*.030+.5),(W_,H_)); _light(st,bx,g,ac,(.60 if not small else .30)*op); _light(st,bx,cv2.resize(fblur(cv2.resize(Hm,(max(2,W_//8),max(2,H_//8)),interpolation=cv2.INTER_AREA),z*.05+.5),(W_,H_)),ac,(.26 if not small else .12)*op)
    CC=C
    if sweep and not small:   # barrido de luz al asentarse y, después, uno tenue cada 5 s
        for t0,am in ((T1-.15,.50),)+tuple((T1+7+8*j,.24) for j in range(int(max(0,(t-T1-7)//8)),int(max(0,(t-T1-7)//8))+1)):
            u=(t-t0)/.95
            if 0<u<1 and t<tout+.3:
                wv=W_+H_*.5; p=lerp(-.12,1.12,eio(u,0,1,2))*wv; X=np.arange(W_,dtype=np.float32)[None]+np.arange(H_,dtype=np.float32)[:,None]*.45; b=np.exp(-((X-p)/(z*.20+6))**2)*am; CC=np.minimum(1,CC+(np.array([1.,.97,.90],np.float32)*1.0-CC*.35)*b[:,:,None]); g=cv2.resize(fblur(cv2.resize(M*b,(max(2,W_//4),max(2,H_//4)),interpolation=cv2.INTER_AREA),z*.02+.5),(W_,H_)); _light(st,bx,g,ac,.4*op)
    if fx=='trace' and t<T1+.2 and t<=tout: _trace(st,S,t,tin,step,dur,ac,size,op)
    if (fx=='dust' and t<T1) or (out in('evaporate',) and not small and t>tout): _dust(st,S,t,tin,step,dur,tout,ac,size,op,fx)
    if fx=='slam' and t<tin+1.4: e=t-tin-.42*dur; flare(st,mx/st.k,(L_[0]['cy'])/st.k,900,ac,.55*math.exp(-5*e)*(e>0),4); 
    _over(st,bx,CC,np.clip(M*op,0,1)); return S['tw']
def lin2s(c): return c
def _trace(st,S,t,tin,step,dur,ac,size,op):
    """el contorno se dibuja con una chispa que lo recorre"""
    k=st.k; cx=st.cx; cx.save(); F=S['F']; pts=[]
    for l in S['L']:
        a=ramp(t,tin+l['n']*step,tin+l['n']*step+dur*.72); b=1-ss(t,tin+l['n']*step+dur*.6,tin+l['n']*step+dur*1.05)
        if a<=0 or b<=0: continue
        n,p,_=F.g(l['ch']); cx.save(); cx.translate(l['cx']-l['gw']/2,l['by']); gpath(cx,p,size/F.u*k); pa=cx.copy_path_flat(); cx.restore(); cx.new_path(); subs=[]; cur=[]
        for ty,q in pa:
            if ty==0: cur=[q]; subs.append(cur)
            elif ty==1: cur.append(q)
            elif cur: cur.append(cur[0])
        X=l['cx']-l['gw']/2; e=eio(a,0,1,2)
        for sb in subs:
            if len(sb)<3: continue
            d=[math.dist(u,v) for u,v in zip(sb,sb[1:])]; tot=sum(d)*e; cx.new_path(); cx.move_to(X+sb[0][0],l['by']+sb[0][1]); hx=None
            for (u,v),dd in zip(zip(sb,sb[1:]),d):
                q=min(1,tot/dd) if dd>0 else 1; hx=(X+u[0]+(v[0]-u[0])*q,l['by']+u[1]+(v[1]-u[1])*q); cx.line_to(*hx); tot-=dd
                if tot<=0: break
            r,g,bb=hexrgb(ac); cx.set_line_width(max(1.4,size*.014)*k); cx.set_line_join(cairo.LINE_JOIN_ROUND); cx.set_source_rgba(min(1,r*.4+.6),min(1,g*.4+.6),min(1,bb*.4+.6),b*op); cx.stroke()
            if hx and e<1: pts.append((hx[0]/k,hx[1]/k,2.2+size*.008,3+size*.045,*(lin(ac)*2.6),op,0))
    if pts: st.dots(pts,world=False)
    cx.restore()
def _dust(st,S,t,tin,step,dur,tout,ac,size,op,fx):
    """polvo luminoso que forma la frase o se desprende de ella"""
    k=st.k; c=S['c']
    if 'pts' not in c:
        P=[]; rs=np.random.RandomState(S['seed'])
        for l in S['L']:
            ys,xs=np.nonzero(l['a']>.6)
            if len(xs): j=rs.randint(0,len(xs),int(min(34,8+size*.10))); P+=[(l['x']+xs[q],l['y']+ys[q],l['n']) for q in j]
        P=np.array(P,np.float32); c['pts']=P; c['rnd']=rs.rand(len(P),4).astype(np.float32)
    P,R=c['pts'],c['rnd']; X,Y=P[:,0]/k,P[:,1]/k; ang=R[:,0]*TAU; far=size*(.3+.9*R[:,1])
    if t<=tout: u=np.clip((t-tin-P[:,2]*step-R[:,2]*.22)/(dur*.78),0,1); e=1-(1-u)**3; A=np.maximum(0,np.sin(u*math.pi))**.7; d=(1-e)
    else: u=np.clip((t-tout-R[:,2]*.18)/.75,0,1); d=u**1.5*.7; A=(1-u)**1.3*np.clip(u*6,0,1)
    sw=ang+d*2.6; x=X+np.cos(sw)*far*d; y=Y+np.sin(sw)*far*d*.75-(0 if t<=tout else 1)*size*.8*d; q=lin(ac); n=len(X); D=np.zeros((n,9),np.float32); D[:,0]=x; D[:,1]=y; D[:,2]=1.2+2.4*R[:,3]+size*.006; D[:,3]=.8+d*3; D[:,4:7]=q*2.4; D[:,7]=A*op*.55; st.dots(D[A>.02],world=False)
def glass(st,x0,y0,w,h,r=16,a=1.,tint='#0a0716',dark=.62,edge='#ffffff',bar=None):
    """placa de vidrio esmerilado: desenfoca y oscurece la escena detrás (x,y,w,h en px de 1920)"""
    if a<=.01 or w<4: return
    k=st.k; X0,Y0,X1,Y1=[int(round(v*k)) for v in (x0,y0,x0+w,y0+h)]; X0,Y0=max(0,X0),max(0,Y0); X1,Y1=min(st.W,X1),min(st.H,Y1)
    if X1-X0<6 or Y1-Y0<6: return
    W,H=X1-X0,Y1-Y0; s=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(s); R=min(r*k,W/2,H/2); _rr(c,0,0,W,H,R); c.fill(); s.flush(); m=(np.frombuffer(s.get_data(),np.uint8).reshape(H,-1)[:,:W].astype(np.float32)/255*a)[:,:,None]; q=st.S[Y0:Y1,X0:X1,:3]; b=fblur(q.copy(),13*k)*(1-dark)+lin(tint).astype(np.float32)*dark*1.4; b+=np.linspace(.022,0,H,dtype=np.float32)[:,None,None]; q+=(b-q)*m
    cx=st.cx; cx.save(); cx.scale(k,k); _rr(cx,x0+.8,y0+.8,w-1.6,h-1.6,r); g=cairo.LinearGradient(x0,y0,x0+w*.6,y0+h); e=hexrgb(edge); g.add_color_stop_rgba(0,*e,.42*a); g.add_color_stop_rgba(.5,*e,.08*a); g.add_color_stop_rgba(1,*e,.20*a); cx.set_source(g); cx.set_line_width(1.6); cx.stroke()
    cx.restore()
def _rr(c,x,y,w,h,r): r=max(0,min(r,w/2,h/2)); c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def label(st,txt,wx,wy,dx,dy,t,tin,tout=1e9,size=36,col='#fff6ec',acc='#ffd27d',world=True,w=600,sub=None,plate=0.):
    """etiqueta: latido en la estructura, guía que corre con una chispa, vidrio que se abre desde la guía y texto que se descifra"""
    if t<tin or t>tout+.6: return
    F=face('s',w); px,py=(st.P(wx,wy) if world else (wx*st.k,wy*st.k)); px/=st.k; py/=st.k; o=1-ss(t,tout,tout+.4); a=eio(t,tin,tin+.55,2)*o; cx=st.cx; cx.save(); cx.scale(st.k,st.k); r,g,b=hexrgb(acc); ex,ey=px+dx,py+dy; sg=1 if dx>=0 else -1; kx=px+sg*min(abs(dx),abs(dy))*.75; pts=[(px,py),(kx,ey),(ex,ey)]; tot=[math.hypot(kx-px,ey-py),abs(ex-kx)]; rem=sum(tot)*a; q=[pts[0]]; rr=rem
    for (p0,p1),d in zip(zip(pts,pts[1:]),tot):
        u=clamp(rr/d if d>0 else 1); q.append((p0[0]+(p1[0]-p0[0])*u,p0[1]+(p1[1]-p0[1])*u)); rr-=d
        if rr<=0: break
    for lw,co in ((6.5,(0,0,.02,.42*a)),(2.6,(r,g,b,.95*a))): cx.move_to(*q[0]); [cx.line_to(*v) for v in q[1:]]; cx.set_source_rgba(*co); cx.set_line_width(lw); cx.set_line_join(cairo.LINE_JOIN_ROUND); cx.stroke()
    pu=1+.45*math.exp(-3*(t-tin))*math.sin(9*(t-tin)); cx.arc(px,py,7*pu*min(1,a*3+.01),0,TAU); cx.set_source_rgba(min(1,r+.2),min(1,g+.2),min(1,b+.2),a); cx.fill()
    for j in range(2): e=ramp(t,tin+j*.16,tin+.95+j*.16); cx.new_path(); cx.arc(px,py,7+34*(1-(1-e)**3),0,TAU); cx.set_source_rgba(r,g,b,.8*(1-e)*o*(e>0)); cx.set_line_width(2.4*(1-e)+.5); cx.stroke()
    cx.restore(); c=lin(acc); D=[(px,py,9,16,*(c*1.5),a*.8,0)]
    if t<tin+.6: D.append((*q[-1],6,13,*(c*5),1,0))   # chispa que recorre la guía
    st.dots(D,world=False); W_=max(twidth_(txt,size,w),twidth_(sub,size*.74,500) if sub else 0)
    if plate>0:
        H_=size*(2.15 if sub else 1.25)+14; e=eio(t,tin+.30,tin+.75,2)*(1-eio(t,tout+.05,tout+.4,2)); ww=(W_+36)*e; x0=ex+sg*(-3) if sg>0 else ex+3-ww; y0=ey-size*.62-7; glass(st,x0,y0,ww,H_,14,min(1,e*3),dark=min(.82,plate+.18),edge=acc)
        if e>.05: cx=st.cx; cx.save(); cx.scale(st.k,st.k); h=H_*eo(t,tin+.45,tin+.9)*e; _rr(cx,(x0 if sg>0 else x0+ww-5),y0+(H_-h)/2,5,h,2.5); cx.set_source_rgba(r,g,b,.95*e); cx.fill(); cx.restore()
    A='l' if sg>0 else 'r'; text(st,txt,ex+sg*14,ey+size*.34,size,t,tin+.38,tout,f='s',w=w,col=col,anchor=A,fx='lumen',acc=acc,dur=.42)
    if sub: text(st,sub,ex+sg*14,ey+size*.34+size*.98,size*.74,t,tin+.62,tout,f='s',w=500,col=acc,anchor=A,fx='glide',dur=.42)
def twidth_(txt,size,w): return face('s',w).layout(txt,size,.005)[1]
