"""Small, read-only NumPy backend for the pinned Qwen3-Embedding-4B model."""
from pathlib import Path
import hashlib,json,math,subprocess
import numpy as np

REV='5cf2132abc99cad020ac570b19d031efec650f2b'
URL='https://huggingface.co/Qwen/Qwen3-Embedding-4B/resolve/'+REV+'/'
FILES={'tokenizer.json':'83cdf8c3a34f68862319cb1810ee7b1e2c0a44e0864ae930194ddb76bb7feb8d',
 'model-00001-of-00002.safetensors':'e70bfe3c970523fb7ef4eddffed2254ce3f1e7150c3de2af4342de129dd756f8',
 'model-00002-of-00002.safetensors':'ed1b87c8e9eb7e535a1a155e4fd00d9f4dba80e58a6db48a4c9f82cede7079c1'}


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def acquire(root):
    root.mkdir(exist_ok=True,parents=True)
    for name,expected in FILES.items():
        path=root/name
        if path.exists():
            if digest(path)!=expected:
                raise ValueError('Different existing file '+str(path))
            continue
        print('Downloading',name,flush=True)
        tmp=root/(name+'.part')
        subprocess.run(['curl','-fsSL','--proto','=https','--proto-redir','=https','--retry','3',
            '--retry-all-errors','--connect-timeout','20','--max-time','720','-o',str(tmp),URL+name],check=True)
        if digest(tmp)!=expected:
            raise ValueError('Unexpected file '+name)
        tmp.replace(path)
        print(name,path.stat().st_size,expected,flush=True)


def norm(x,w):
    return x*(1/np.sqrt((x*x).mean(-1,keepdims=True)+np.float32(1.e-6)))*w


def rotate(x,c,s):
    a,b=np.split(x,2,axis=-1)
    return np.concatenate([a*c-b*s,b*c+a*s],axis=-1)


class Qwen:
    def __init__(self,root):
        self.map={}
        self.count=0
        for name,expected in FILES.items():
            path=root/name
            if digest(path)!=expected:
                raise ValueError('Unverified material '+name)
            if name.endswith('.json'):
                continue
            with path.open('rb') as f:
                n=int.from_bytes(f.read(8),'little')
                if not 1<=n<2000000:
                    raise ValueError('header')
                header=json.loads(f.read(n))
            for key,info in header.items():
                if key=='__metadata__':
                    continue
                key=key.removeprefix('model.')
                a,b=info['data_offsets']
                shape=tuple(info['shape'])
                if key in self.map or info['dtype']!='BF16' or b-a!=2*math.prod(shape):
                    raise ValueError((key,info))
                self.map[key]=(path,n+8+a,shape)
                self.count+=math.prod(shape)
        self.root=root

    def get(self,k,ids=None):
        path,start,shape=self.map[k+'.weight']
        v=np.memmap(path,dtype='<u2',mode='r',offset=start,shape=shape)
        if ids is not None:
            v=v[ids]
        return (np.asarray(v,dtype=np.uint32)<<16).view(np.float32)

    def forward(self,rows,save=(0,12,24,36),trace=False):
        lengths=np.array(list(map(len,rows)))
        if not len(rows) or min(lengths)<1 or max(lengths)>40960:
            raise ValueError('input size')
        ends=np.cumsum(lengths)
        start=ends-lengths
        pos=np.arange(ends[-1])-np.repeat(start,lengths)
        angles=pos[:,None,None]*(1.e6**(-np.arange(64)/64))[None,None,:]
        c=np.cos(angles).astype('f')
        s=np.sin(angles).astype('f')
        x=self.get('embed_tokens',np.concatenate(rows))
        bands={}
        def mean(z):
            return np.add.reduceat(z,start,axis=0)/lengths[:,None].astype('f')
        if 0 in save:
            bands['raw']=mean(x)
        masks={n:np.triu(np.full((n,n),-np.inf,'f'),1) for n in np.unique(lengths)}
        for i in range(36):
            def get(k):
                return self.get(f'layers.{i}.'+k)
            z=norm(x,get('input_layernorm'))
            def project(letter):
                return (z@get('self_attn.'+letter+'_proj').T).reshape(len(x),-1,128)
            q=rotate(norm(project('q'),get('self_attn.q_norm')),c,s)
            k=rotate(norm(project('k'),get('self_attn.k_norm')),c,s)
            v=project('v')
            att=np.empty_like(q)
            for a,b,n in zip(start,ends,lengths):
                queries=q[a:b].transpose(1,0,2).reshape(8,4*n,128)
                dots=(queries@k[a:b].transpose(1,2,0)).reshape(32,n,n)*np.float32(128**-.5)
                dots+=masks[n]
                prob=np.exp(dots-dots.max(-1,keepdims=True))
                prob/=prob.sum(-1,keepdims=True)
                values=prob.reshape(8,4*n,n)@v[a:b].transpose(1,0,2)
                att[a:b]=values.reshape(32,n,128).transpose(1,0,2)
            x+=att.reshape(len(x),-1)@get('self_attn.o_proj').T
            del q,k,v,att,z
            z=norm(x,get('post_attention_layernorm'))
            gate=z@get('mlp.gate_proj').T
            gate/=1+np.exp(np.clip(-gate,-70,70))
            gate*=z@get('mlp.up_proj').T
            x+=gate@get('mlp.down_proj').T
            del gate,z
            if i+1 in save:
                bands['last'+str(i+1)]=x[ends-1].copy()
                bands['avg'+str(i+1)]=mean(x)
            if trace:
                print('layer',i+1,round(float(np.linalg.norm(x[0])),3),flush=True)
        bands['final']=norm(x[ends-1],self.get('norm'))
        if not all(np.isfinite(v).all() for v in bands.values()):
            raise ValueError('nonfinite')
        return bands
