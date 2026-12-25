"""amplia una imagen x2,5 con nitidez (Real-ESRGAN general x4v3 por ONNX, CPU; unos 50 s para 816x1456). Sin pesos usa Lanczos"""
import zipfile,pickle,numpy as np,cv2,os,sys,collections
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'')
def pesos():
    z=zipfile.ZipFile(P+'pesos_x4.pth'); root=[n for n in z.namelist() if n.endswith('data.pkl')][0][:-8]
    T={'FloatStorage':np.float32,'HalfStorage':np.float16}
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if n=='_rebuild_tensor_v2': return lambda st,off,size,stride,*r: np.lib.stride_tricks.as_strided(st[off:],size,[x*st.itemsize for x in stride]).copy()
            if n=='OrderedDict': return collections.OrderedDict
            if n in T: return n
            raise pickle.UnpicklingError(m+'.'+n)
        def persistent_load(s,p): return np.frombuffer(z.read(root+'data/'+p[2]),T[p[1]])
    d=U(z.open(root+'data.pkl')).load(); return d.get('params',d.get('params_ema',d))
def onnxm():
    import onnx; from onnx import helper as h,numpy_helper as nh,TensorProto as TP
    w=pesos(); ini=[];nod=[];x='x'; i=0
    while f'body.{i}.weight' in w:
        a=w[f'body.{i}.weight'].astype(np.float32)
        if a.ndim==4: ini+= [nh.from_array(a,f'w{i}'),nh.from_array(w[f'body.{i}.bias'].astype(np.float32),f'b{i}')]; nod.append(h.make_node('Conv',[x,f'w{i}',f'b{i}'],[f'o{i}'],pads=[1,1,1,1]))
        else: ini.append(nh.from_array(a.reshape(-1,1,1),f'w{i}')); nod.append(h.make_node('PRelu',[x,f'w{i}'],[f'o{i}']))
        x=f'o{i}'; i+=1
    nod.append(h.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD')); ini.append(nh.from_array(np.array([1,1,4,4],np.float32),'sc')); nod.append(h.make_node('Resize',['x','','sc'],['up'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor')); nod.append(h.make_node('Add',['ps','up'],['y']))
    g=h.make_graph(nod,'g',[h.make_tensor_value_info('x',TP.FLOAT,[1,3,None,None])],[h.make_tensor_value_info('y',TP.FLOAT,[1,3,None,None])],ini); m=h.make_model(g,opset_imports=[h.make_opsetid('',17)]); m.ir_version=8; onnx.save(m,P+'pesos_x4.onnx'); print('capas',i)
S=None
def amplia(a,f=2.5,mez=.8,t=256,o=12):
    "a uint8 BGR -> f veces, mezcla con lanczos"
    global S
    if not os.path.exists(P+"pesos_x4.pth"): return cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_LANCZOS4)
    import onnxruntime as ort
    if S is None:
        if not os.path.exists(P+'pesos_x4.onnx'): onnxm()
        S=ort.InferenceSession(P+'pesos_x4.onnx',providers=['CPUExecutionProvider'])
    h,w=a.shape[:2]; out=np.zeros((h*4,w*4,3),np.float32); p=cv2.copyMakeBorder(a,o,o,o,o,cv2.BORDER_REFLECT)[...,::-1].astype(np.float32)/255
    for y in range(0,h,t):
        for x in range(0,w,t):
            hh=min(t,h-y);ww=min(t,w-x); q=p[y:y+hh+2*o,x:x+ww+2*o].transpose(2,0,1)[None].copy(); r=S.run(None,{'x':q})[0][0].transpose(1,2,0); out[y*4:(y+hh)*4,x*4:(x+ww)*4]=r[o*4:(o+hh)*4,o*4:(o+ww)*4]
    s=(int(round(w*f)),int(round(h*f))); r=cv2.resize(np.clip(out[...,::-1]*255,0,255),s,interpolation=cv2.INTER_AREA); l=cv2.resize(a.astype(np.float32),s,interpolation=cv2.INTER_LANCZOS4); return np.clip(r*mez+l*(1-mez),0,255).astype(np.uint8)
if __name__=='__main__': cv2.imwrite(sys.argv[2],amplia(cv2.imread(sys.argv[1]),float(sys.argv[3]) if len(sys.argv)>3 else 2.5))   # python3 sr.py foto.png foto25.png [2.5]
