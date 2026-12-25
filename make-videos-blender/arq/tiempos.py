"""tiempos.py — V(frase, palabra[, n]) → segundo de la voz en que se dice. Los eventos de cada escena se atan con esto, nunca con números a mano.
Crear frases.json:  python3 tiempos.py words.json   (words.json = {"beat": [[palabra, segundo], …]}, el que escribe soma/voz.py)
Se lee de FRASES, de ./frases.json o de la carpeta de la escena."""
import json,os,re,sys
def parte(w):
    W=[(int(b),x,t) for b in sorted(w,key=int) for x,t in w[b]]; o=[]; k=0
    for i,(b,x,t) in enumerate(W): o.append([b,k,x,t]); k+=x[-1] in '.?!:' or (i+1<len(W) and W[i+1][0]!=b)
    return o
def _lee():
    for p in (os.environ.get('FRASES'),'frases.json',os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'frases.json')):
        if p and os.path.exists(p): return json.load(open(p))
    raise SystemExit('falta frases.json: python3 tiempos.py words.json')
_w=None
def V(s,p=None,n=0):
    global _w; _w=_w or _lee(); q=[(x,t) for b,k,x,t in _w if k==s]
    return q[0][1] if p is None else [t for x,t in q if re.sub(r'\W','',x).lower()==p.lower()][n]
if __name__=='__main__':
    o=parte(json.load(open(sys.argv[1]))); json.dump(o,open('frases.json','w'),ensure_ascii=False); k=None
    for b,s,x,t in o: print(('' if s==k else f'\n{s:3d}  beat {b:<3d}{t:8.2f}  ')+x,end=' '); k=s
    print()
