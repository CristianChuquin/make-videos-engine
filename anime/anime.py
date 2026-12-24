#!/usr/bin/env python3
"""anime.py - motor de make-videos-anime. Uso: python3 anime.py <orden> plan.json [salida]
ordenes: check | guion | hoja | animatic | prueba | laminas | prompts | srt | montar | letreros
sin plan: medir clip.mp4 | lut reglas.json salida.cube"""
import re,sys,json,os,subprocess,math,base64,textwrap,glob
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
from xml.sax.saxutils import escape as X
LIMITE=6000 # caracteres: con unos 5800 y 6350 Higgsfield genero; con unos 9500 fallo
AQUI=os.path.dirname(os.path.abspath(__file__)); TAM={"16:9":(1920,1080),"9:16":(1080,1920),"1:1":(1080,1080),"4:3":(1440,1080),"3:4":(1080,1440),"21:9":(2520,1080)}
KANA_CHICA="ゃゅょぁぃぅぇぉャュョァィゥェォ"
def sh(c): 
    r=subprocess.run(c,capture_output=True,text=True)
    if r.returncode: sys.exit("ERROR: "+" ".join(c[:6])+"\n"+r.stderr[-900:])
    return r.stdout
def carga(p):
    d=json.load(open(p,encoding="utf8")); d["_dir"]=os.path.dirname(os.path.abspath(p))
    ini={}
    for s in d["planos"]: ini.setdefault(s["clip"],s["ini"])
    d["_ini"]=ini; return d
def total(d): return d["planos"][-1]["fin"]
def refs_ok(d):
    """El storyboard es solo para verlo antes de gastar: jamas entra como referencia de Kling."""
    E=[]
    for r in d["refs"]:
        a=r["archivo"].replace("\\","/").lower()
        if not a.endswith((".png",".jpg",".jpeg",".webp")): E.append(f"referencia {r['n']}: {r['archivo']} no es un frame (solo png, jpg o webp; nunca svg ni video)")
        if any(x in ("storyboard","revision") for x in a.split("/")[:-1]) or re.match(r"(hoja \d|linea de tiempo|borrador|animacion)",a.split("/")[-1]): E.append(f"referencia {r['n']}: {r['archivo']} es del storyboard, no puede ir a Kling")
    return E
def moras(k): return sum(1 for c in k if ("ぁ"<=c<="ヶ" or c=="ー") and c not in KANA_CHICA)
def letras(d):
    for s in d["planos"]:
        for l in s.get("letreros",[]): yield s,l
# ---------------------------------------------------------------- borrador: solo los planos con duda
def prueba_info(d):
    """(planos con duda, segundos de esta prueba, segundos ya gastados, errores)"""
    q=[s for s in d["planos"] if s.get("duda")]; T=total(d); E=[]; seg=math.ceil(sum(s["fin"]-s["ini"] for s in q)-1e-6); ya=sum(b["seg"] for b in d.get("borradores",[]))
    if q: seg=max(3,seg)
    for s in q:
        v=sum(g["dur"] for g in s.get("dialogo",[]))/(s["fin"]-s["ini"])
        if v>=.5: E.append(f"P{s['id']:02d}: es escena de dialogo, nunca lleva borrador")
        if not isinstance(s["duda"],str) or len(s["duda"])<12: E.append(f"P{s['id']:02d}: escribe en duda que es lo que no sabes si saldra")
    if not ya and seg>T*.25+.001 and q: E.append(f"borrador de {seg} s: el primero no pasa del 25 % ({T*.25:g} s); deja solo las dudas mayores")
    if ya+seg>T*.5+.001 and q: E.append(f"borradores: {ya}+{seg} s pasan del 50 % del video ({T*.5:g} s); PARA y replantea los planos")
    if seg>45: E.append("el borrador no puede pasar de 45 s")
    r=[]
    for s in q: r+=[x for x in s.get("refs",[]) if x not in r]
    if len(r)>10: E.append(f"el borrador usa {len(r)} referencias, maximo 10")
    return q,seg,ya,sorted(r),E
def prueba(d,out):
    """un solo prompt con todos los planos dudosos seguidos, con el mismo texto y duracion que en el video"""
    q,seg,ya,refs,E=prueba_info(d); E=refs_ok(d)+E
    if E: sys.exit("ERROR "+"\nERROR ".join(E))
    if not q: print("sin dudas: este video no necesita borrador"); return
    os.makedirs(out,exist_ok=True); t=0; ps=[]
    for s in q:
        n=json.loads(json.dumps(s)); D=s["fin"]-s["ini"]; n.update(ini=t,fin=t+D,clip=1,dialogo=[]); t+=D; ps.append(n)
    e=dict(d,planos=ps,clips=[{"id":1,"refs":refs}],_ini={1:0}); f=escribe_prompt(e,e["clips"][0],f"{out}/prompt borrador {len(d.get('borradores',[]))+1}.txt",seg)
    a=0
    for s in q: b=a+s["fin"]-s["ini"]; print(f"  borrador {a:g}-{b:g} s = plano {s['id']:02d} ({tc(s['ini'])}): {s['duda']}"); a=b
    print(f"{seg} s de {total(d):g} s ({100*seg/total(d):.0f} %), acumulado {ya+seg} s de {total(d)*.5:g} s permitidos")
def laminas(d,out,src,modo=""):
    """todos los fotogramas del video, con segundo y numero: 20 por lamina, u 84 con modo densa (clips largos)"""
    den=modo=="densa"; N=84 if den else 20
    os.makedirs(out,exist_ok=True); v=cv2.VideoCapture(src); fps=v.get(5) or 30; n=k=0; L=[]
    def guarda():
        nonlocal k
        if not L: return
        h,w=L[0].shape[:2]; col=(7 if w>h else 12) if den else (5 if w>h else 7); fil=math.ceil(len(L)/col); g=np.zeros((fil*h,col*w,3),np.uint8)
        for i,x in enumerate(L): g[i//col*h:(i//col+1)*h,i%col*w:(i%col+1)*w]=x
        k+=1; cv2.imwrite(f"{out}/lamina {k:03d}.jpg",g,[1,88]); L.clear()
    while True:
        ok,x=v.read()
        if not ok: break
        h,w=x.shape[:2]; W=(270 if w>h else 150) if den else (384 if w>h else 270); x=cv2.resize(x,(W,int(h*W/w)),interpolation=cv2.INTER_AREA); tx=f"{n/fps:.2f}" if den else f"{n/fps:.2f}s f{n}"; z=.42 if den else .55
        cv2.putText(x,tx,(6,20),0,z,(0,0,0),4,cv2.LINE_AA); cv2.putText(x,tx,(6,20),0,z,(0,255,255),1,cv2.LINE_AA); L.append(x); n+=1
        if len(L)==N: guarda()
    guarda(); print(n,"fotogramas en",k,"laminas, carpeta",out)
# ---------------------------------------------------------------- medir movimiento
def medir(src,*_):
    """porcentaje de fotogramas casi iguales al anterior y tramos quietos de mas de 0.6 s"""
    v=cv2.VideoCapture(src); fps=v.get(5) or 24; p=None; L=[]
    while True:
        ok,x=v.read()
        if not ok: break
        h,w=x.shape[:2]; e=240/max(h,w); x=cv2.GaussianBlur(cv2.resize(x,(int(w*e),int(h*e)),interpolation=cv2.INTER_AREA),(3,3),0).astype(np.int16)
        if p is not None: L.append(np.abs(x-p).mean())
        p=x
    if not L: sys.exit("ERROR: no pude leer "+src)
    q=np.array(L)<.5; k=100*q.mean(); print(f"{src}: {len(L)+1} fotogramas, {fps:g} fps, {k:.0f} % casi iguales al anterior:", "PLANO, animacion de camara fija" if k>40 else "revisar los tramos quietos" if k>20 else "movimiento moderno")
    i=0
    while i<len(q):
        j=i
        while j<len(q) and q[j]: j+=1
        if j-i>.6*fps: print(f"  quieto {i/fps:.2f}-{j/fps:.2f} s")
        i=max(j,i+1)
def lut(reglas,out):
    """tabla de color .cube. reglas: [{"tono":[190,212],"borde":14,"sat_min":0.3,"girar":14,"sat":1.1,"brillo":0.5}] en grados de tono"""
    import colorsys; r=json.load(open(reglas,encoding="utf8")); N=33; L=[f"LUT_3D_SIZE {N}"]; f=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
    for b in range(N):
        for g in range(N):
            for a in range(N):
                h,s,v=colorsys.rgb_to_hsv(a/(N-1),g/(N-1),b/(N-1)); h*=360; dh=0; ks=kv=1
                for q in r:
                    lo,hi=q["tono"]; e=q.get("borde",12); m=q.get("sat_min",.3); c=(lo+hi)/2; dist=abs((h-c+180)%360-180)-(hi-lo)/2; w=f(1-dist/e)*f((s-m+.1)/.2)
                    dh+=w*q.get("girar",0); ks*=1+w*(q.get("sat",1)-1); kv*=1+w*(q.get("brillo",1)-1)
                L.append("%.5f %.5f %.5f"%colorsys.hsv_to_rgb(((h+dh)%360)/360,min(1,s*ks),min(1,v*kv)))
    open(out,"w").write("\n".join(L)); print(out)
# ---------------------------------------------------------------- check
def check(d,_=None):
    E,A=refs_ok(d),[]; ps=d["planos"]; t=0
    if d["ratio"] not in TAM: E.append(f"ratio {d['ratio']} no existe en Kling 4.5")
    for i,s in enumerate(ps):
        n=f"P{s['id']:02d}"
        if abs(s["ini"]-t)>.001: E.append(f"{n}: empieza en {s['ini']} y debia empezar en {t}")
        if s["fin"]<=s["ini"]: E.append(f"{n}: duracion nula")
        t=s["fin"]
        if s["ini"]%1 and not s.get("rapido"): A.append(f"{n}: el corte no cae en segundo entero ({s['ini']})")
        if s["fin"]-s["ini"]<1 and not s.get("rapido"): A.append(f"{n}: dura menos de 1 s; marca rapido:true si es a proposito")
        if not s.get("en"): E.append(f"{n}: falta el texto en ingles para el prompt (en)")
        if not s.get("final"): E.append(f"{n}: falta el estado final")
        a=[x[0] for x in s.get("accion",[])]
        if not a: E.append(f"{n}: sin acciones cronometradas")
        if a!=sorted(a) or any(not s["ini"]<=x<=s["fin"] for x in a): E.append(f"{n}: acciones fuera de orden o de tiempo")
        fin=0
        for g in s.get("dialogo",[]):
            if g["t"]<s["ini"] or g["t"]+g["dur"]>s["fin"]+.001: E.append(f"{n}: el dialogo se sale del plano")
            if g["t"]<fin: E.append(f"{n}: dos voces a la vez")
            fin=g["t"]+g["dur"]; m=moras(g["kana"]); v=m/g["dur"]
            if v>9: E.append(f"{n}: {m} moras en {g['dur']} s = {v:.1f}/s, imposible de decir")
            elif v>7.5: A.append(f"{n}: {v:.1f} moras/s, habla muy rapida")
        for l in s.get("letreros",[]):
            if l["t"]<s["ini"] or l["t"]+l["dur"]>s["fin"]+.001: E.append(f"{n}: letrero {l['ja']} cruza el corte")
            if l["dur"]<.4: A.append(f"{n}: letrero {l['ja']} dura menos de 0.4 s")
        c=next((c for c in d["clips"] if c["id"]==s["clip"]),None)
        if not c: E.append(f"{n}: clip {s['clip']} no existe"); continue
        for r in s.get("refs",[]):
            if r not in c["refs"]: E.append(f"{n}: usa la referencia {r} y el clip {c['id']} no la lleva")
    R={r["n"]:r for r in d["refs"]}; cost=0
    for r in d["refs"]:
        if not r.get("aporta") or not r.get("ignorar"): E.append(f"referencia {r['n']}: declara que aporta y que ignorar")
        if not os.path.exists(os.path.join(d["_dir"],r["archivo"])): E.append(f"referencia {r['n']}: no encuentro {r['archivo']}")
    for c in d["clips"]:
        q=[s for s in ps if s["clip"]==c["id"]]; u=q[-1]["fin"]-q[0]["ini"]; g=math.ceil(u+c.get("margen",0)); c["gen"]=g
        if not 3<=g<=45: E.append(f"clip {c['id']}: {g} s, fuera de 3-45")
        if len(c["refs"])>10: E.append(f"clip {c['id']}: {len(c['refs'])} referencias, maximo 10")
        if any(r not in R for r in c["refs"]): E.append(f"clip {c['id']}: referencia inexistente")
        if c is not d["clips"][-1] and not c.get("union"): E.append(f"clip {c['id']}: falta como se esconde la union")
        try:
            n=len(texto_prompt(d,c)) if q and all(s.get("en") for s in q) and all(r in R for r in c["refs"]) else 0
            if n>LIMITE*1.08: E.append(f"clip {c['id']}: el prompt tiene {n} caracteres, compactalo a {LIMITE} o menos")
            elif n>LIMITE: A.append(f"clip {c['id']}: prompt de {n} caracteres; apunta a {LIMITE}")
        except SystemExit as x: E.append(str(x))
        cost+=g; print(f"clip {c['id']}: {u:g} s utiles, {g} s a generar, {len(q)} planos, {len(c['refs'])} referencias")
    q,seg,ya,_r,e=prueba_info(d); E+=e
    print(f"borrador: {'ninguno, no hay planos con duda' if not q else f'{seg} s ({100*seg/total(d):.0f} %) con los planos '+', '.join(str(s['id']) for s in q)}; ya usados {ya} s, tope {total(d)*.5:g} s")
    print(f"total {total(d):g} s, {len(ps)} planos, media {total(d)/len(ps):.2f} s; estimado {seg} cr borrador + {cost*2.5:g} cr 1080p (cotizar siempre)")
    if not 60<=total(d)<=120 and not d.get("prueba"): A.append("fuera de 1-2 minutos")
    for a in A: print("AVISO",a)
    for e in E: print("ERROR",e)
    print("CHECK", "FALLA" if E else "OK"); 
    if E: sys.exit(1)
# ---------------------------------------------------------------- guion y subtitulos
def tc(t): return f"{int(t//60)}:{t%60:04.1f}"
def guion(d,out):
    L=[f"# {d['titulo']}","",f"**Duración:** {total(d):g} s · **Planos:** {len(d['planos'])} · **Clips:** {len(d['clips'])}",""]
    for s in d["planos"]:
        L+= [f"## Plano {s['id']:02d} · {tc(s['ini'])}–{tc(s['fin'])} · {s['fin']-s['ini']:g} s · Clip {s['clip']}",
             f"**Encuadre:** {s['encuadre']}  ",f"**Cámara:** {s['camara_txt']}  "]
        if s.get("luz"): L.append(f"**Luz:** {s['luz']['es']}  ")
        if s.get("refs"): L.append("**Referencias:** "+", ".join(map(str,s["refs"]))+"  ")
        ev=[(t,"- **%s** %s"%(tc(t),x)) for t,x in s["accion"]]
        ev+=[(g["t"],f"- **{tc(g['t'])}–{tc(g['t']+g['dur'])}** {g['quien']}: 「{g['ja']}」 *{g['romaji']}* · «{g['es']}» ({g['tono']})") for g in s.get("dialogo",[])]
        ev+=[(l["t"],f"- **{tc(l['t'])}** Letrero {l['tipo']}: {l['ja']} *{l['romaji']}* · {l['es']}") for l in s.get("letreros",[])]
        ev+=[(t,f"- **{tc(t)}** Sonido: {x}") for t,x in s.get("sonido",[])]
        L+=[""]+[x for _,x in sorted(ev,key=lambda e:e[0])]+["",f"**Estado final:** {s['final']}  ",f"**Corte:** {s.get('corte','seco')}",""]
    open(out,"w",encoding="utf8").write("\n".join(L)); print(out)
def srt(d,out):
    f=lambda t:"%02d:%02d:%02d,%03d"%(t//3600,t%3600//60,t%60,round(t%1*1000)%1000); n=0; L=[]
    for s in d["planos"]:
        for g in s.get("dialogo",[]):
            n+=1; L.append(f"{n}\n{f(g['t'])} --> {f(max(g['t']+g['dur'],min(s['fin'],g['t']+1)))}\n{g['es']}\n")
    open(out,"w",encoding="utf8").write("\n".join(L)); print(out)
# ---------------------------------------------------------------- vinetas SVG
def figura(o,W,H):
    h=o.get("h",.7)*H; x=o["x"]*W; y=o["y"]*H; c=o.get("color","#e8e4da"); r=h*.13; p=o.get("pose","pie"); f=-1 if o.get("mira")=="izq" else 1
    st=f'fill="{c}" stroke="#111" stroke-width="{max(3,h*.012):.1f}" stroke-linejoin="round" stroke-linecap="round"'; li=f'fill="none" stroke="#111" stroke-width="{h*.075:.1f}" stroke-linecap="round" stroke-linejoin="round"'; lc=li.replace("#111",c).replace(f'{h*.075:.1f}',f'{h*.05:.1f}')
    def ext(pts): q=" ".join(f"{a*h*f:.0f},{b*h:.0f}" for a,b in pts); return f'<polyline points="{q}" {li}/><polyline points="{q}" {lc}/>'
    cara="" if p=="espalda" else f'<ellipse cx="{r*.35*f:.0f}" cy="{-h*.86:.0f}" rx="{r*.13:.1f}" ry="{r*.22:.1f}" fill="#111"/><ellipse cx="{r*.8*f*.95:.0f}" cy="{-h*.86:.0f}" rx="{r*.09:.1f}" ry="{r*.2:.1f}" fill="#111"/>'
    cab=f'<circle cx="0" cy="{-h*.87:.0f}" r="{r:.0f}" {st}/>{cara}'
    tor=lambda b:f'<path d="M{-h*.11:.0f},{-h*.72:.0f} Q0,{-h*.77:.0f} {h*.11:.0f},{-h*.72:.0f} L{h*.09:.0f},{b*h:.0f} L{-h*.09:.0f},{b*h:.0f} Z" {st}/>'
    if p=="busto": g=f'<path d="M{-h*.42:.0f},0 Q{-h*.38:.0f},{-h*.36:.0f} 0,{-h*.4:.0f} Q{h*.38:.0f},{-h*.36:.0f} {h*.42:.0f},0 Z" {st}/><circle cx="0" cy="{-h*.66:.0f}" r="{h*.28:.0f}" {st}/>'+"".join(f'<ellipse cx="{h*(.09*f+e):.0f}" cy="{-h*.66:.0f}" rx="{h*.03:.0f}" ry="{h*.05:.0f}" fill="#111"/>' for e in(-.1,.1))
    elif p=="corre": g=ext([(0,-.45),(.2,-.28),(.12,-.02)])+ext([(0,-.45),(-.16,-.25),(-.36,-.2)])+tor(-.42)+ext([(.05,-.68),(.24,-.6),(.32,-.76)])+ext([(-.05,-.68),(-.22,-.55),(-.14,-.42)])+cab
    elif p=="sentado": g=tor(-.4)+ext([(0,-.4),(.26,-.4),(.26,-.05)])+ext([(.04,-.68),(.16,-.5),(.32,-.52)])+cab
    elif p=="tumbado": return f'<g transform="translate({x:.0f},{y:.0f}) rotate({-90*f})">'+tor(-.42)+ext([(-.04,-.42),(-.05,-.02)])+ext([(.05,-.42),(.08,-.02)])+cab+"</g>"
    else: g=ext([(-.05,-.42),(-.07,-.02)])+ext([(.05,-.42),(.07,-.02)])+tor(-.4)+ext([(-.09,-.68),(-.16,-.52),(-.13,-.38)])+ext([(.09,-.68),(.16,-.52),(.13,-.38)])+cab
    return f'<g transform="translate({x:.0f},{y:.0f})">{g}</g>'
def pieza(o,W,H):
    k=o["tipo"]; x,y=o.get("x",.5)*W,o.get("y",.5)*H; w,h=o.get("w",.2)*W,o.get("h",.2)*H; c=o.get("color","#8b8f98"); b='stroke="#111" stroke-width="4"'
    if k=="figura": return figura(o,W,H)
    if k=="suelo": return f'<rect x="0" y="{y:.0f}" width="{W}" height="{H-y:.0f}" fill="{c}"/><line x1="0" y1="{y:.0f}" x2="{W}" y2="{y:.0f}" {b}/>'
    if k=="caja": return f'<rect x="{x-w/2:.0f}" y="{y-h/2:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{o.get("r",6)}" fill="{c}" {b}/>'
    if k=="circulo": return f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w/2:.0f}" ry="{h/2:.0f}" fill="{c}" {b}/>'
    if k=="ciudad": return "".join(f'<rect x="{i*W/14:.0f}" y="{y-H*(.12+.2*((i*7)%5)/5):.0f}" width="{W/14:.0f}" height="{H}" fill="{c}" {b}/>' for i in range(14))
    if k=="ojo": return f'<path d="M{x-w/2:.0f},{y:.0f} Q{x:.0f},{y-h:.0f} {x+w/2:.0f},{y:.0f} Q{x:.0f},{y+h*.8:.0f} {x-w/2:.0f},{y:.0f}Z" fill="#fff" stroke="#111" stroke-width="10"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{h*.42:.0f}" fill="{c}" {b}/><circle cx="{x:.0f}" cy="{y:.0f}" r="{h*.16:.0f}" fill="#111"/>'
    if k=="mano": return f'<g transform="translate({x:.0f},{y:.0f}) scale({(-1 if o.get("mira")=="izq" else 1)*h/100:.2f},{h/100:.2f})" fill="{c}" stroke="#111" stroke-width="3" stroke-linejoin="round"><rect x="-90" y="-16" width="70" height="38" rx="8"/><rect x="-34" y="-30" width="62" height="60" rx="18"/>'+"".join(f'<rect x="16" y="{-29+i*15}" width="{[46,54,50,38][i]}" height="14" rx="7"/>' for i in range(4))+'<rect x="-14" y="-52" width="16" height="36" rx="8" transform="rotate(24 -6 -30)"/></g>'
    if k=="velocidad": return "".join(f'<line x1="{x+math.cos(a)*W*.22:.0f}" y1="{y+math.sin(a)*W*.22:.0f}" x2="{x+math.cos(a)*W:.0f}" y2="{y+math.sin(a)*W:.0f}" stroke="{c}" stroke-width="{4+(i%3)*5}"/>' for i,a in enumerate(np.linspace(0,2*math.pi,40,False)))
    sys.exit(f"pieza desconocida: {k}")
def flecha(cam,W,H):
    s='stroke="#ff2d2d" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"'; L=lambda a,b,c,e:(lambda an:f'<path d="M{a:.0f},{b:.0f} L{c:.0f},{e:.0f} M{c+34*math.cos(an+2.5):.0f},{e+34*math.sin(an+2.5):.0f} L{c:.0f},{e:.0f} L{c+34*math.cos(an-2.5):.0f},{e+34*math.sin(an-2.5):.0f}" {s}/>')(math.atan2(e-b,c-a))
    m=.07; e=[(m,m),(1-m,m),(1-m,1-m),(m,1-m)]
    if cam in("acerca","aleja"):
        q=[((a*W,b*H),((a+(.5-a)*.3)*W,(b+(.5-b)*.3)*H)) for a,b in e]; return "".join(L(*(p+r)) if cam=="acerca" else L(*(r+p)) for p,r in q)
    if cam=="pan_der": return L(W*.3,H*.92,W*.7,H*.92)
    if cam=="pan_izq": return L(W*.7,H*.92,W*.3,H*.92)
    if cam=="sube": return L(W*.94,H*.72,W*.94,H*.28)
    if cam=="baja": return L(W*.94,H*.28,W*.94,H*.72)
    if cam=="orbita": return f'<path d="M{W*.25:.0f},{H*.86:.0f} Q{W*.5:.0f},{H*1.02:.0f} {W*.75:.0f},{H*.86:.0f}" {s}/>'+L(W*.72,H*.89,W*.76,H*.85)
    if cam=="sigue": return L(W*.2,H*.92,W*.5,H*.92)+L(W*.5,H*.92,W*.8,H*.92)
    return ""
def vineta(d,s,con_flecha=True,letr=True):
    W,H=TAM[d["ratio"]]; k=s.get("luz",{}).get("color","#cfd3da"); g=f'<rect width="{W}" height="{H}" fill="{k}"/>'
    if s.get("base"):
        r=next(r for r in d["refs"] if r["n"]==s["base"]); im=Image.open(os.path.join(d["_dir"],r["archivo"])).convert("RGB"); im.thumbnail((960,960)); q="/tmp/_b.jpg"; im.save(q,quality=80)
        g+=f'<image href="data:image/jpeg;base64,{base64.b64encode(open(q,"rb").read()).decode()}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice" opacity=".55"/>'
    if s.get("base_img"):
        im=Image.open(os.path.join(d["_dir"],s["base_img"])).convert("RGB"); r=s.get("base_rec",[0,0,1,1]); im=im.crop((int(r[0]*im.width),int(r[1]*im.height),int(r[2]*im.width),int(r[3]*im.height))); im.thumbnail((1080,1440),Image.LANCZOS); q="/tmp/_b.jpg"; im.save(q,quality=84)
        g+=f'<image href="data:image/jpeg;base64,{base64.b64encode(open(q,"rb").read()).decode()}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice" opacity="{s.get("base_op",.93)}"/>'
    if s.get("svg"): z=open(os.path.join(d["_dir"],s["svg"]),encoding="utf8").read(); g+=z[z.index(">",z.index("<svg"))+1:z.rindex("</svg>")]
    g+="".join(pieza(o,W,H) for o in s.get("composicion",[]))
    if letr:
        for l in s.get("letreros",[]):
            z=l.get("tam",.2)*H; x,y=l["x"]*W,l["y"]*H; n=len(l["ja"]); at=f'font-family="Noto Sans CJK JP" font-weight="900" font-size="{z:.0f}" text-anchor="middle" fill="{l.get("color","#ffd400")}" stroke="{l.get("borde","#111")}" stroke-width="{z*.12:.0f}" paint-order="stroke" stroke-linejoin="round"'
            cs=[(x,y+(i-(n-1)/2)*z*1.02+z*.36,{"ー":"｜"}.get(ch,ch)) for i,ch in enumerate(l["ja"])] if l.get("vertical") else [(x,y+z*.36,l["ja"])]
            g+=f'<g transform="rotate({l.get("giro",0)} {x:.0f} {y:.0f})">'+"".join(f'<text x="{a:.0f}" y="{b:.0f}" {at}>{X(c)}</text>' for a,b,c in cs)+"</g>"
    if con_flecha: g+=flecha(s.get("camara","fija"),W,H)
    return g
def hoja(d,out,rev="revision"):
    os.makedirs(out,exist_ok=True); os.makedirs(rev,exist_ok=True); W,H=TAM[d["ratio"]]; PW=1920; cw=900; ph=cw*H/W; 
    if ph>900: ph=900
    pw=ph*W/H; col=2; F='font-family="Noto Sans CJK JP"'; pags=[]; ps=d["planos"]; ch=int(ph+330)
    for i in range(0,len(ps),4):
        g=""; 
        for j,s in enumerate(ps[i:i+4]):
            x=40+(j%2)*940; y=110+(j//2)*ch
            g+=f'<svg x="{x}" y="{y}" width="{pw:.0f}" height="{ph:.0f}" viewBox="0 0 {W} {H}">{vineta(d,s)}</svg><rect x="{x}" y="{y}" width="{pw:.0f}" height="{ph:.0f}" fill="none" stroke="#111" stroke-width="5"/>'
            ty=y+ph+46; g+=f'<text x="{x}" y="{ty:.0f}" {F} font-weight="900" font-size="38">{s["id"]:02d} · {tc(s["ini"])}–{tc(s["fin"])} · {s["fin"]-s["ini"]:g} s · clip {s["clip"]}</text>'
            t=[("#111",x_) for x_ in textwrap.wrap(s["encuadre"]+". "+s["camara_txt"],50)[:2]]
            t+=[("#0a4fb3",x_) for q in s.get("dialogo",[])[:1] for x_ in [q["quien"]+"「"+q["ja"]+"」","«"+q["es"]+"»"]]
            t+=[("#b3261e",l["ja"]+" = "+l["es"]) for l in s.get("letreros",[])[:2]]
            t+=[("#555","Refs: "+", ".join(map(str,s.get("refs",[]))))]
            for n,(c,x_) in enumerate(t[:6]): g+=f'<text x="{x}" y="{ty+44+n*40:.0f}" {F} font-size="30" fill="{c}">{X(x_)}</text>'
        fil=(len(ps[i:i+4])+1)//2; alto=130+fil*ch; f=f"{out}/hoja {i//4+1:02d}.svg"
        open(f,"w",encoding="utf8").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW} {alto}" width="{PW}" height="{alto}"><rect width="100%" height="100%" fill="#fff"/><text x="40" y="72" {F} font-weight="900" font-size="48">{X(d["titulo"])} · hoja {i//4+1}</text>{g}</svg>'); pags.append(f)
    # linea de tiempo
    T=total(d); fila=30.0; nf=math.ceil(T/fila); g=""; px=1800/fila
    for r in range(nf):
        y0=130+r*400
        for s in ps:
            a,b=max(s["ini"],r*fila),min(s["fin"],(r+1)*fila)
            if b<=a: continue
            x=60+(a-r*fila)*px; g+=f'<rect x="{x:.0f}" y="{y0}" width="{(b-a)*px:.1f}" height="110" fill="{s.get("luz",{}).get("color","#ccc")}" stroke="#111" stroke-width="4"/>'
            if (b-a)*px>44: g+=f'<text x="{x+(b-a)*px/2:.0f}" y="{y0+72}" {F} font-weight="900" font-size="36" text-anchor="middle" fill="#fff" stroke="#111" stroke-width="7" paint-order="stroke">{s["id"]}</text>'
            for q in s.get("dialogo",[]):
                if r*fila<=q["t"]<(r+1)*fila: g+=f'<rect x="{60+(q["t"]-r*fila)*px:.0f}" y="{y0+130}" width="{q["dur"]*px:.0f}" height="36" fill="#0a4fb3"/>'
            for l in s.get("letreros",[]):
                if r*fila<=l["t"]<(r+1)*fila: lx=60+(l["t"]-r*fila)*px; g+=f'<path d="M{lx:.0f},{y0+186} l14,26 h-28 z" fill="#b3261e"/>'+f'<text x="{lx:.0f}" y="{y0+246}" {F} font-weight="900" font-size="28" text-anchor="middle" fill="#b3261e">{X(l["ja"])}</text>'
        for c in d["clips"][1:]:
            u=d["_ini"][c["id"]]
            if r*fila<=u<(r+1)*fila: ux=60+(u-r*fila)*px; g+=f'<line x1="{ux:.0f}" y1="{y0-24}" x2="{ux:.0f}" y2="{y0+176}" stroke="#ff2d2d" stroke-width="10"/><text x="{ux+12:.0f}" y="{y0-10}" {F} font-weight="900" font-size="28" fill="#ff2d2d">unión</text>'
        for k in range(0,31,5): g+=f'<text x="{60+k*px:.0f}" y="{y0+290}" {F} font-size="28" text-anchor="middle">{tc(r*fila+k)}</text>'
    alto=130+nf*400; f=f"{out}/linea de tiempo.svg"
    open(f,"w",encoding="utf8").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 {alto}" width="1920" height="{alto}"><rect width="100%" height="100%" fill="#fff"/><text x="60" y="70" {F} font-weight="900" font-size="44">Línea de tiempo · color = luz · azul = diálogo · rojo = letrero</text>{g}</svg>'); pags.append(f)
    for f in pags: sh(["rsvg-convert",f,"-w","1920","-o",os.path.join(rev,os.path.basename(f)[:-4]+".png")])
    print(len(pags),"SVG en",out,"; copias PNG para revisar en",rev)
# ---------------------------------------------------------------- letreros animados
def fuente(d,z):
    f=d.get("fuente_letreros","ReggaeOne"); c=glob.glob(f"{AQUI}/fuentes/*{f}*.ttf") or glob.glob("/usr/share/fonts/**/NotoSansCJK-Black.ttc",recursive=True)
    return ImageFont.truetype(c[0],int(z))
def arte(d,l,H):
    z=l.get("tam",.2)*H; f=fuente(d,z); b=int(z*.07); B=int(z*.13); m=B*2+10; v=l.get("vertical")
    pos=[]; x=y=m
    for ch in l["ja"]:
        w=f.getlength(ch); pos.append((x,y,ch)); 
        if v: y+=z*1.02
        else: x+=w*.96
    W_=int((z if v else x-m)+2*m+z*.1); H_=int((y-m if v else z*1.2)+2*m+z*.1); im=Image.new("RGBA",(W_,H_)); dr=ImageDraw.Draw(im)
    for sw,co in((B,l.get("borde2","#ffffff")),(b,l.get("borde","#111111")),(0,l.get("color","#ffd400"))):
        for x,y,ch in pos: dr.text((x,y),"｜" if v and ch=="ー" else ch,font=f,fill=co,stroke_width=sw,stroke_fill=co)
    a=np.array(im.rotate(-l.get("giro",0),expand=True,resample=Image.BICUBIC)); return a
def pinta(fr,art,l,t,semilla):
    H,W=fr.shape[:2]; k=t-l["t"]; D=l["dur"]; e=l.get("efecto","golpe"); al=1.0; es=1.0; dx=dy=0; rev=1.0
    if e=="golpe": es=1+1.4*max(0,1-k/.1)**2 if k<.1 else 1-.06*math.sin(min(1,(k-.1)/.12)*math.pi); al=min(1,k/.05+.35)
    elif e=="tiembla": rg=np.random.default_rng(semilla+int(t*15)); dx,dy=rg.uniform(-1,1,2)*H*.006; es=1+.12*k/D; al=min(1,k/.08)
    elif e=="crece": q=min(1,k/max(.25,D*.6)); es=.35+.65*(1-(1-q)**3); al=min(1,k/.12)
    elif e=="escribe": rev=min(1,k/max(.2,D*.45))
    if D-k<.12: al*=max(0,(D-k)/.12)
    a=cv2.resize(art,None,fx=es,fy=es,interpolation=cv2.INTER_AREA if es<1 else cv2.INTER_LINEAR); h,w=a.shape[:2]
    if rev<1:
        a=a.copy()
        if l.get("vertical"): a[int(h*rev):]=0
        else: a[:,int(w*rev):]=0
    x=int(l["x"]*W+dx-w/2); y=int(l["y"]*H+dy-h/2); x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    a=a[y0-y:y1-y,x0-x:x1-x]; m=(a[...,3:].astype(np.float32)/255*al); r=fr[y0:y1,x0:x1]; r[:]=(r*(1-m)+a[...,2::-1]*m).astype(np.uint8)
def escritor(out,W,H,fps,audio=None):
    c=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(fps),"-i","-"]+(["-i",audio,"-map","0:v","-map","1:a?","-c:a","aac","-b:a","256k"] if audio else [])
    return subprocess.Popen(c+["-c:v","libx264","-preset","medium","-crf","21","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
def letreros(d,out,src):
    j=json.loads(sh(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,avg_frame_rate","-of","json",src]))["streams"][0]; W,H=j["width"],j["height"]; a,b=map(int,j["avg_frame_rate"].split("/")); fps=a/b
    LL=[(l,arte(d,l,H),i*97) for i,(_,l) in enumerate(letras(d))]; r=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE); w=escritor(out,W,H,j["avg_frame_rate"],src); n=0
    while True:
        q=r.stdout.read(W*H*3)
        if len(q)<W*H*3: break
        t=n/fps; on=[x for x in LL if x[0]["t"]<=t<x[0]["t"]+x[0]["dur"]]
        if on:
            fr=np.frombuffer(q,np.uint8).reshape(H,W,3).copy()
            for l,art,s in on: pinta(fr,art,l,t,s)
            q=fr.tobytes()
        w.stdin.write(q); n+=1
    w.stdin.close(); w.wait(); print(out,n,"fotogramas,",len(LL),"letreros")
# ---------------------------------------------------------------- borrador con tiempos
def animatic(d,out):
    W0,H0=TAM[d["ratio"]]; e=1280/max(W0,H0); W,H=int(W0*e)//2*2,int(H0*e)//2*2; fps=30; T=total(d); sr=48000; au=np.zeros(int(T*sr)+sr,np.float32); rg=np.random.default_rng(1)
    for s in d["planos"]:
        for l in s.get("letreros",[]):
            if l["tipo"]=="sfx": n=int(.35*sr); i=int(l["t"]*sr); k=np.arange(n)/sr; au[i:i+n]+=(.5*np.sin(2*np.pi*(150*k-140*k*k))+.25*rg.standard_normal(n)*np.exp(-k*30))*np.exp(-k*9)
        for q in s.get("dialogo",[]): n=int(q["dur"]*sr); i=int(q["t"]*sr); k=np.arange(n)/sr; au[i:i+n]+=.1*np.sin(2*np.pi*(330 if sum(map(ord,q["quien"]))%2 else 220)*k)*(.5+.5*np.sin(2*np.pi*6*k))
    wv="/tmp/_a.wav"; import wave; w=wave.open(wv,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(au[:int(T*sr)],-1,1)*32000).astype(np.int16).tobytes()); w.close()
    p=escritor(out,W,H,fps,wv); ft=ImageFont.truetype(glob.glob("/usr/share/fonts/**/NotoSansCJK-Bold.ttc",recursive=True)[0],int(H*.042) if W>H else int(W*.045)); A={}
    for i,s in enumerate(d["planos"]):
        f="/tmp/_v.svg"; open(f,"w",encoding="utf8").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W0} {H0}" width="{W0}" height="{H0}">{vineta(d,s,False,False)}</svg>'); sh(["rsvg-convert",f,"-w",str(int(W*1.3)),"-o","/tmp/_v.png"]); im=cv2.imread("/tmp/_v.png"); ih,iw=im.shape[:2]; cam=s.get("camara","fija")
        n0,n1=round(s["ini"]*fps),round(s["fin"]*fps)
        for n in range(n0,n1):
            t=n/fps; k=(n-n0)/max(1,n1-n0-1); k=k*k*(3-2*k); z,cx,cy=1.0,.5,.5
            if cam=="acerca": z=1-.23*k
            elif cam=="aleja": z=.77+.23*k
            elif cam!="fija": z=.8; mx=.1; cx+={"pan_der":1,"sigue":1,"orbita":1,"pan_izq":-1}.get(cam,0)*mx*(2*k-1); cy+={"baja":1,"sube":-1}.get(cam,0)*mx*(2*k-1)
            w_,h_=iw*z,ih*z; x=min(max(cx*iw-w_/2,0),iw-w_); y=min(max(cy*ih-h_/2,0),ih-h_); fr=cv2.resize(im[int(y):int(y+h_),int(x):int(x+w_)],(W,H),interpolation=cv2.INTER_AREA)
            for m,l in enumerate(s.get("letreros",[])):
                if l["t"]<=t<l["t"]+l["dur"]: A.setdefault((i,m),None); A[(i,m)]=arte(d,l,H) if A[(i,m)] is None else A[(i,m)]; pinta(fr,A[(i,m)],l,t,m)
            pi=Image.fromarray(fr[...,::-1]); dr=ImageDraw.Draw(pi); dr.text((14,8),f"{s['id']:02d}  {t:05.1f} s  clip {s['clip']}",font=ft,fill="#fff",stroke_width=4,stroke_fill="#000")
            for q in s.get("dialogo",[]):
                if d.get("subtitulos",True) and q["t"]<=t<q["t"]+q["dur"]: dr.multiline_text((W/2,H*.95),q["ja"]+"\n"+q["es"],font=ft,fill="#fff",stroke_width=4,stroke_fill="#000",anchor="md",align="center")
            p.stdin.write(np.array(pi)[...,::-1].tobytes())
    p.stdin.close(); p.wait(); print(out)
# ---------------------------------------------------------------- prompts para Kling 4.5
def texto_prompt(d,c,g=None):
    q=[s for s in d["planos"] if s["clip"]==c["id"]]; o=q[0]["ini"]; u=q[-1]["fin"]-o; g=g or math.ceil(u+c.get("margen",0)); R={r["n"]:r for r in d["refs"]}; loc={r:i+1 for i,r in enumerate(c["refs"])}; e=d["estilo_en"]; P=lambda x:x if x.rstrip()[-1:] in ".?!\"" else x.rstrip()+"."
    L=[f"FORMAT: {g}-second anime, {d['ratio']}, {str(len(q))+' shots, hard cuts at the exact times listed. No morphs or dissolves.' if len(q)>1 else 'one single shot, no cuts.'}","","REFERENCES"]
    for r in c["refs"]:
        z=R[r]["ignorar_en"].strip(); L.append(f"<<<image_{loc[r]}>>>: {P(R[r]['aporta_en'])}"+("" if z.lower() in ("","nothing","none") else f" Ignore {P(z)}"))
    L+=["","STYLE (every shot)"]+[f"{k}: {P(v)}" for k,v in e.items()]+["","SHOTS"]
    for i,s in enumerate(q,1):
        b=s["fin"]-o if s is not q[-1] else g; t=s["en"]
        for r in sorted(loc,reverse=True): t=t.replace(f"[ref{r}]",f"<<<image_{loc[r]}>>>")
        t=re.sub(r"\{\+([\d.]+)\}",lambda m:f"{s['ini']-o+float(m[1]):g}s",t)
        if "[ref" in t: sys.exit(f"P{s['id']}: el texto en ingles cita una referencia que el clip no lleva")
        x=f"{i}. [{s['ini']-o:g}-{b:g}s] {P(t)}"
        for k in s.get("dialogo",[]): x+=f" At {k['t']-o:g}s {k['quien_en']}, {k['tono_en']}: \"{k['ja']}\"."
        if s.get("sonido_en"): x+=f" Sound: {P(s['sonido_en'])}"
        if s.get("final_en"): x+=f" End: {P(s['final_en'])}"
        L.append(x)
    return "\n".join(L+["","SOUND: "+P(d["sonido_en"]),"NEVER: text, subtitles or logos on screen; duplicated limbs; "+P(d["nunca_en"])])
def escribe_prompt(d,c,f,g=None):
    tx=texto_prompt(d,c,g); R={r["n"]:r for r in d["refs"]}
    if len(tx)>LIMITE*1.08: sys.exit(f"ERROR {f}: {len(tx)} caracteres; compacta a {LIMITE} o menos")
    open(f,"w",encoding="utf8").write(tx); print(f,len(tx),"caracteres; imagenes en orden:",[R[r]["archivo"] for r in c["refs"]])
def prompts(d,out):
    if refs_ok(d): sys.exit("ERROR "+"; ".join(refs_ok(d)))
    os.makedirs(out,exist_ok=True)
    for c in d["clips"]: escribe_prompt(d,c,f"{out}/prompt clip {c['id']}.txt")
# ---------------------------------------------------------------- montaje
def montar(d,out,mj):
    """mj: {"tramos":[{"archivo","ini","fin","dur"|"vel","gan","filtro","lut","audio_ini"}],"silencios":[[a,b]]}. audio_ini: el sonido sale de otro segundo del mismo clip (recorta imagen sin perder la voz). silencios: en segundos del video final."""
    m=json.load(open(mj,encoding="utf8")); W,H=TAM[d["ratio"]]; b=os.path.dirname(os.path.abspath(mj)); F=[]; I=[]; T=0; fps=m.get("fps")
    if not fps: a,c=map(int,sh(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=avg_frame_rate","-of","csv=p=0",os.path.join(b,m["tramos"][0]["archivo"])]).strip().strip(",").split("/")); fps=a/c
    for i,s in enumerate(m["tramos"]):
        v=s.get("vel") or ((s["fin"]-s["ini"])/s["dur"] if s.get("dur") else 1.0)
        if not .9<=v<=1.12: print(f"AVISO tramo {i+1}: velocidad {v:.2f}, se nota")
        n=round((s["fin"]-s["ini"])/v*fps); D=n/fps; fa=min(.03,D/4); ai=s.get("audio_ini",s["ini"]); I+=["-i",os.path.join(b,s["archivo"])]
        ex=(",lut3d='"+os.path.join(b,s["lut"])+"'" if s.get("lut") else "")+(","+s["filtro"] if s.get("filtro") else "")
        F.append(f"[{i}:v]trim={s['ini']}:{s['fin']},setpts=(PTS-STARTPTS)/{v},fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1{ex},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n},format=yuv420p[v{i}]")
        F.append(f"[{i}:a]atrim={ai}:{ai+(s['fin']-s['ini'])},asetpts=PTS-STARTPTS,atempo={v},aresample=48000,aformat=channel_layouts=stereo,volume={s.get('gan',0)}dB,apad,atrim=duration={D:.5f},afade=t=in:d={fa},afade=t=out:st={D-fa:.5f}:d={fa}[a{i}]")
        print(f"  tramo {i+1}: {s['archivo']} {s['ini']:g}-{s['fin']:g} -> final {T:.2f}-{T+D:.2f}"+(f" (sonido desde {ai:g})" if "audio_ini" in s else "")); T+=D
    n=len(m["tramos"]); F.append("".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[v][a0]")
    si="".join(f",volume=eval=frame:volume='if(between(t,{a},{c}),max(0.03,1-(t-{a})*3),1)'" for a,c in m.get("silencios",[])); F.append(f"[a0]anull{si}[a]"); tmp=out+".tmp.mov"
    sh(["ffmpeg","-v","error","-y"]+I+["-filter_complex",";".join(F),"-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","12","-c:a","pcm_s16le",tmp])
    r=subprocess.run(["ffmpeg","-hide_banner","-i",tmp,"-vn","-af","loudnorm=I=-14:TP=-1.5:print_format=json","-f","null","-"],capture_output=True,text=True).stderr; z=float(json.loads(r[r.rindex("{"):r.rindex("}")+1])["input_i"]); g=min(20,-14-z) if math.isfinite(z) else 0
    sh(["ffmpeg","-v","error","-y","-i",tmp,"-c:v","copy","-af",f"volume={g:.2f}dB,alimiter=limit=0.84:level=false","-c:a","aac","-b:a","320k","-movflags","+faststart",out]); os.remove(tmp); print(f"{out} {T:.2f} s, {fps:g} fps, ganancia {g:.1f} dB (guion {total(d):g} s)")
if __name__=="__main__":
    if len(sys.argv)<3: sys.exit(__doc__)
    o,p,*r=sys.argv[1:]
    if o in ("medir","lut"): {"medir":medir,"lut":lut}[o](p,*r); sys.exit()
    {"check":check,"guion":guion,"hoja":hoja,"animatic":animatic,"prueba":prueba,"laminas":laminas,"prompts":prompts,"srt":srt,"montar":montar,"letreros":letreros}[o](carga(p),*r)
