"""Small independent fp32 parity check against the upstream architecture."""
import torch
from tokenizers import Tokenizer
from transformers import AutoModel
from vibeweights.qwen11az import acquire,Qwen,Path,json,np,URL,subprocess
root=Path('reference')
acquire(root)
for name in ['config.json','model.safetensors.index.json']:
    subprocess.run(['curl','-fsSL','--retry','3','-o',str(root/name),URL+name],check=True)
enc=Tokenizer.from_file(str(root/'tokenizer.json'))
texts=['Äpfel','How many apples altogether?', 'Welche Strecke legt der Wagen in drei Minuten zurück?']
ids=[enc.encode(t,add_special_tokens=False).ids+[151645] for t in texts]
q=Qwen(root)
out=q.forward(ids)['final']
hf=AutoModel.from_pretrained(root,trust_remote_code=False,local_files_only=True,
    dtype=torch.bfloat16,attn_implementation='eager',device_map='cpu').eval()
# Cast only the active module to float32. Storing both full copies would exceed runner RAM.
def up(m,inputs):
    m.float()
def down(m,inputs,outputs):
    m.bfloat16()
for m in [hf.embed_tokens,*hf.layers,hf.norm]:
    m.register_forward_pre_hook(up)
    m.register_forward_hook(down)
with torch.no_grad():
    ref=np.stack([hf(torch.tensor([i]),use_cache=False).last_hidden_state[0,-1].float().numpy() for i in ids])
sim=(out*ref).sum(1)/np.linalg.norm(out,axis=1)/np.linalg.norm(ref,axis=1)
res=dict(texts=texts,ids=ids,cosine=sim.tolist(),relative_l2=(np.linalg.norm(out-ref,axis=1)/np.linalg.norm(ref,axis=1)).tolist())
print(res)
(root/'result.json').write_text(json.dumps(res,indent=2)+'\n')
assert min(sim)>.9999
