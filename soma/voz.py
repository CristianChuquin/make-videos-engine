"""voz.py <audio> <guion.md|narracion.txt> → asr.json y words.json {beat: [[palabra, segundo], …]}
Reconoce con Parakeet TDT v3 (sherpa-onnx, modelo de GitHub) y alinea con el guion literal. Beats: `**Beat N** … NARRACIÓN: …`; en un .txt, cada párrafo es un beat."""
import sys,os,re,json,glob,subprocess,unicodedata,difflib,numpy as np
AU,GU=sys.argv[1:3]; AQ=os.path.dirname(os.path.abspath(__file__)); MD=os.path.expanduser('~/.soma'); U='https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2'
if not os.path.exists('asr.json'):
    import sherpa_onnx
    if not glob.glob(MD+'/sherpa*parakeet*int8'): os.makedirs(MD,exist_ok=True); subprocess.run(f'curl -sL -f {U} | tar xj -C {MD}',shell=True,check=True)
    d=glob.glob(MD+'/sherpa*parakeet*int8')[0]; r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'/encoder.int8.onnx',decoder=d+'/decoder.int8.onnx',joiner=d+'/joiner.int8.onnx',tokens=d+'/tokens.txt',num_threads=2,model_type='nemo_transducer')
    sr=16000; a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',AU,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32); hop=160; e=np.sqrt(np.convolve(a**2,np.ones(3200)/3200,'same')[::hop]); cuts=[0]; words=[]
    while cuts[-1]+28*sr<len(a): s,t=(cuts[-1]+16*sr)//hop,(cuts[-1]+28*sr)//hop; cuts.append((s+int(np.argmin(e[s:t])))*hop)   # corta en silencios
    cuts.append(len(a))
    for i in range(len(cuts)-1):
        st=r.create_stream(); st.accept_waveform(sr,a[cuts[i]:cuts[i+1]]); r.decode_stream(st)
        for tk,ts in zip(st.result.tokens,st.result.timestamps):
            if tk.startswith((' ','▁')) or not words: words.append([tk.strip(' ▁'),cuts[i]/sr+ts])
            else: words[-1][0]+=tk
    json.dump(words,open('asr.json','w'),ensure_ascii=False)
norm=lambda s: re.sub(r'[^a-z0-9ñ]','',unicodedata.normalize('NFD',s.lower().replace('ñ','~')).encode('ascii','ignore').decode().replace('~','ñ'))
g=open(GU,encoding='utf8').read(); B=[(int(n),x) for n,x in re.findall(r'\*\*Beat (\d+)\*\*.*?NARRACIÓN: (.*?)\n',g,re.S)] or [(i+1,p) for i,p in enumerate(q for q in re.split(r'\n\s*\n',g) if q.strip())]
A=[(norm(w),t) for w,t in json.load(open('asr.json'))]; A=[a for a in A if a[0]]; W=[(norm(w),b,w) for b,x in B for w in x.split() if norm(w)]; T=[None]*len(W)
for a,b,n in difflib.SequenceMatcher(None,[w[0] for w in W],[a[0] for a in A],autojunk=False).get_matching_blocks():
    for i in range(n): T[a+i]=A[b+i][1]
K=[i for i,t in enumerate(T) if t is not None]; hit=len(K); T=[float(x) for x in np.interp(range(len(T)),K,[T[i] for i in K])]; out={}
for (n,b,w),t in zip(W,T): out.setdefault(b,[]).append([w,round(t,3)])
json.dump(out,open('words.json','w'),ensure_ascii=False); s=[out[b][0][1] for b in sorted(out)]; d=[b-a for a,b in zip(s,s[1:])]
print(f'palabras {len(W)} · exactas {hit} ({100*hit/len(W):.0f} %) · beats {len(out)} · beat más corto {min(d):.1f} s, más largo {max(d):.1f} s')
open('tiempos.txt','w').write('\n'.join(f'[{b}] '+' '.join(f'{w}@{t:.1f}' for w,t in out[b]) for b in sorted(out)))   # se lee para escribir las escenas
