"""Read-only dev437 saved-data audit; no native model or tokenizer execution."""
import hashlib,json,math,os,struct,subprocess,tempfile,zipfile
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
RUN=49032432825
HEAD='31e7205c54b901e7996b27b1212c120b8b19937e'
REPO='Griggelor/VibeWeights'
CONTRACT='dev438-independent-functional-audit-v1'
PINS={16643225648:'37dbb6762e8f941e4b99a5d4122d557a10a14ec5088c1b182a0158514b558874',16641454555:'5d012ccad84824ad8e41957f9e1707817b09adb352ac83814b3711f4ed73a501',16640259285:'4edd2bae81d02a440eaefc6ae509cf8c23c1ceecad36fc03ef20eb2d459b2e68',16635561894:'bdc87f35771076243b0df4f4017f440f94066402aae8287d5f8795963f5aacc6',16522982341:'41916f08675f1b46fb76248670eb3c19e42e82c0393616a28f30def1e104b6ab',16613518138:'d8a7fe95a50a595843eb30db3a5740b58659318f935c30487f1352c22ab08cb5',16640384473:'6a1683e00e40a526b0950491d25f936860fddc04beee5b3989e4dfe11fcc7b15'}
SOURCE_PINS={'scripts/probe_phi_saved_fit_functional.py':'79b0fbabe9d9b3d55bc2b1b524a36a5a9671d3d5','evidence/v08-dev437-saved-fit-functional.json':'f9b714f6b08717fc1858a784ee6b4493a54e936d','src/vibeweights/causal_instruction.py':'7681f1265fade4a15b8a610d1afaba1c083507b6'}
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(x):return hashlib.sha256(x).hexdigest()
def sources():
    for k,v in SOURCE_PINS.items():
        b=(ROOT/k).read_bytes();require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==v,'exact source '+k)
def readzip(folder,i):
    p=folder/f'github-actions-artifact-{i}.zip'
    with p.open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==PINS[i],'exact outer SHA')
    with zipfile.ZipFile(p) as z:
        require(len(z.namelist())==len(set(z.namelist())) and z.testzip() is None,'unique ZIP/CRC')
        return {k:z.read(k) for k in z.namelist()}
def j(d,k='report.json'):return json.loads(d[k])
def bf(x):return (x.astype('<u4')<<16).view('<f4')
def round_bf(x):
    u=np.ascontiguousarray(x,dtype='<f4').view('<u4');return ((u+np.uint32(0x7fff)+((u>>16)&1))>>16).astype('<u2')
def parse(raw,hashes=None):
    n=struct.unpack('<Q',raw[:8])[0];require(0<n<=min(1024**2,len(raw)-8),'bounded header')
    def unique(p):
        d=dict(p);require(len(d)==len(p),'unique JSON keys');return d
    h=json.loads(raw[8:8+n],object_pairs_hook=unique);d=memoryview(raw)[8+n:];ranges=[];out={};hs={}
    require(hashes is None or set(h)==set(hashes),'exact inventory')
    for k,v in h.items():
        a,b=v['data_offsets'];dt,ts={'BF16':('<u2','torch.bfloat16'),'F32':('<f4','torch.float32'),'I64':('<i8','torch.int64'),'I8':('i1','torch.int8')}[v['dtype']];shape=v['shape']
        require(set(v)=={'dtype','shape','data_offsets'} and 0<=a<b<=len(d) and b-a==math.prod(shape)*np.dtype(dt).itemsize,'exact tensor ABI')
        x=np.frombuffer(d[a:b],dtype=dt).reshape(shape);require(np.isfinite(bf(x) if dt=='<u2' else x).all(),'finite tensor')
        hh=hashlib.sha256(ts.encode()+json.dumps(shape).encode());hh.update(d[a:b]);hs[k]=hh.hexdigest()
        require(hashes is None or hs[k]==hashes[k],'exact tensor hash '+k);out[k]=x;ranges.append((a,b))
    pos=0
    for a,b in sorted(ranges):
        require(a==pos,'no gaps or overlap');pos=b
    require(pos==len(d),'no unbound trailing bytes')
    return out,hs
def state_hash(h):return sha(b''.join(k.encode()+b'\0'+v.encode()+b'\0' for k,v in sorted(h.items())))
def norm(x):return np.sqrt(np.sum(x*x,axis=-1,dtype=np.float64))
def eq(a,b):return a.dtype==b.dtype and a.shape==b.shape and a.tobytes()==b.tobytes()
def ce(logits,target,torch):
    v=bf(logits);x=v.astype(np.float64);m=x.max(axis=1);lp=x[np.arange(len(target)),target]-m-np.log(np.exp(x-m[:,None]).sum(axis=1))
    value=float(torch.nn.functional.cross_entropy(torch.from_numpy(v.copy()),torch.tensor(target)))
    return value,float(-lp.mean()),dict(target_logp=lp.tolist(),argmax=x.argmax(axis=1).tolist(),first_token_rank_min=int(np.count_nonzero(x[0]>x[0,target[0]]))+1,first_token_probability=math.exp(float(lp[0])))
def initial_hashes(torch):
    from torch import nn
    torch.manual_seed(374)
    m=nn.Module();m.query=nn.Linear(3072,64,bias=False);m.key=nn.Linear(3072,64,bias=False);m.value=nn.Linear(3072,64,bias=False)
    m.instruction=nn.Parameter(torch.zeros(64));m.mix=nn.Linear(128,64);m.output=nn.Linear(64,3072,bias=False);nn.init.zeros_(m.output.weight)
    result={}
    for k,v in m.state_dict().items():
        v=v.detach().contiguous().cpu();h=hashlib.sha256(str(v.dtype).encode()+json.dumps(list(v.shape)).encode());h.update(v.reshape(-1).view(torch.uint8).numpy());result[k]=h.hexdigest()
    return result

def audit(folder):
    sources()
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1)
    require(torch.__version__=='2.10.0+cpu' and torch.backends.cpu.get_cpu_capability()=='AVX2','explicit original CPU arithmetic profile')
    pre=readzip(folder,16641454555);fin=readzip(folder,16643225648);r=j(fin)
    require(set(pre)=={'report.json','raw.safetensors'} and set(fin)==set(pre)|{'cold.json'} and all(pre[k]==fin[k] for k in pre),'byte-exact pre/final');del pre
    raw=fin['raw.safetensors'];require(sha(raw)==r['raw_sha256'] and j(fin,'cold.json')==dict(cold_exact=True,report_sha256=sha(fin['report.json']),raw_sha256=sha(raw),actual=r,training_steps=0),'exact cold')
    require(r['contract']=='dev437-saved-fit-functional-v1' and r['status']=='COMPLETED' and r['all_transient_states_discarded'] and r['complete_fixed_grid'] and all(r[k]==0 for k in ('training_steps','fitting_steps','retained_training_updates')) and not any(r[k] for k in ('admission','held_model_read','validation_model_read','semantic_gain_pass','historical_cause_proven')),'original scope')
    old=readzip(folder,16640259285);dr=readzip(folder,16635561894);b=j(readzip(folder,16522982341))['baseline'];a=j(readzip(folder,16640384473),'audit.json');seg=readzip(folder,16613518138)
    ro=j(old);rd=j(dr)
    require(r['source']==ro['source']==rd['source']==b['source'] and a['raw_sha256']==sha(old['raw.safetensors']) and a['report_sha256']==sha(old['report.json']) and a['cold_sha256']==sha(old['cold.json']) and a['conditional_fp32_error_bound_pass'] and j(old,'cold.json')['cold_exact'] and j(dr,'cold.json')['cold_exact'],'exact prior evidence')
    t,_=parse(raw,r['raw_tensor_hashes']);o,oh=parse(old['raw.safetensors'],ro['raw_tensor_hashes']);_,sh=parse(seg['step-15/state.safetensors']);ih=initial_hashes(torch)
    require(state_hash(sh)=='4d794bfa87a185ec97c2ca109244b28e736a4d4d53af001b0d9cb1c0765c23fe' and state_hash(ih)==b['initial_adapter_sha256'],'exact original material identity')
    used=set();errors=[];sums=[];fit_exact=direct_exact=fitdelta_exact=states=checks=0
    def get(k,shape,dt):
        require(k in t and k not in used,'exact tensor use');used.add(k);v=t[k];require(v.shape==shape and v.dtype==np.dtype(dt),'exact expected shape and dtype');return v
    def capture(key,n,target,rec):
        nonlocal checks
        shape=(1,n+1,3072);v={k:get(key+'.'+k,shape,'<f4' if k in ('delta','source') else '<u2') for k in ('native','delta','original','actual','source')};v['logits']=get(key+'.logits',(2,200064),'<u2')
        h=bf(v['native']);q=bf(v['actual']);cast=np.where(v['delta']==0,v['native'],round_bf(h+v['delta']));require(eq(cast,v['original']),'exact BF16 cast')
        res=norm(q.astype(np.float64)-h.astype(np.float64));require(np.all(res<=norm(h.astype(np.float64))*.125+1e-12) and math.isclose(float(res.max()),rec['realized'],rel_tol=1e-10,abs_tol=1e-10),'exact recorded norm and physical cap')
        loss,ref,info=ce(v['logits'],target,torch);require(loss==rec['loss'],'exact AVX2 saved CE '+key)
        errors.append(abs(ref-loss));v['ce']=loss;v['fp64_ce']=ref;v['info']=info;checks+=1;return v
    require([c['step'] for c in r['cases']]==[1,16],'exact two fixed cases')
    for c,oc,dc in zip(r['cases'],ro['cases'],rd['cases']):
        step=c['step'];tag=f'step{step}';n=len(c['prompt_tokens']);h0=ih if step==1 else sh
        require(c['row']==oc['row']==dc['row'] and c['prompt_tokens']==oc['prompt_tokens']==dc['prompt_tokens']==b['practice_tokens'][c['row']] and c['incoming_state']==oc['incoming_state']==dc['incoming_state']==state_hash(h0) and c['eligible_for_fixed_grid'],'exact practice inputs and incoming material')
        base={};summary={'step':step,'rows':[],'baseline':{}}
        for name in ('positive','negative'):
            target=c['target_tokens'][name];require(target==b['target_tokens'][c[name]],'target ABI')
            v=capture(f'{tag}.{name}.base',n,target,c['baseline'][name]);base[name]=v;require(eq(v['actual'],v['original']),'base cast')
            k=f'{tag}.{name}';comp=dict(native=eq(v['native'],o[k+'.native']),delta=eq(v['delta'],o[k+'.delta']),realized=eq(v['actual'],o[k+'.realized']),source=eq(v['source'],o[k+'.source_input']),loss_equals_dev430=c['baseline'][name]['loss']==dc['rows'][0]['targets'][name]['loss_before'])
            require(comp==c['historical_boundary_comparison'][name] and all(comp[v] for v in ('native','realized','source')),'historical comparison')
            summary['baseline'][name]=dict(loss=v['ce'],**v['info'])
        require([(row['arm'],row['ulps']) for row in c['rows']]==[(a,u) for a in ('descent','ascent','permuted') for u in (1,4,16)],'fixed full grid')
        for row,orow,drow in zip(c['rows'],oc['rows'],dc['rows']):
            arm,u=row['arm'],row['ulps'];require((arm,u)==(orow['arm'],orow['ulps'])==(drow['arm'],drow['ulps']),'fixed row')
            prefix=f'{tag}.{arm}.{u}';res={'arm':arm,'ulps':u,'targets':{}}
            h=dict(h0);h['output.weight']=oh[prefix+'.fitted_output_weight'];require(state_hash(h)==row['fit_state_sha256'],'exact full fitted state hash');states+=1
            for name in ('positive','negative'):
                rec=row['targets'][name];v=base[name];target=c['target_tokens'][name];k=prefix+'.'+name
                z=capture(k+'.direct',n,target,rec['direct'])
                require(all(eq(z[x],v[x]) for x in ('native','delta','source','original')) and eq(z['actual'],o[k+'.target']) and rec['direct']['loss']==drow['targets'][name]['loss_after'],'exact direct target and prior loss');direct_exact+=1
                pdelta=get(k+'.preflight.delta',(1,n+1,3072),'<f4');pq=get(k+'.preflight.realized',(1,n+1,3072),'<u2')
                require(eq(pq,np.where(pdelta==0,v['native'],round_bf(bf(v['native'])+pdelta))) and rec['fit_cap_pass'] is True,'exact preflight')
                zf=capture(k+'.fitted',n,target,rec['fitted'])
                require(eq(zf['native'],v['native']) and eq(zf['source'],v['source']) and eq(zf['delta'],pdelta) and eq(zf['actual'],pq) and eq(zf['original'],pq),'exact fitted execution/preflight')
                exact=eq(pq,o[k+'.realized']);de=eq(pdelta,o[k+'.delta'])
                require(exact==rec['historical_fitted_realized_exact'] and de==rec['historical_fitted_delta_exact'],'historical fitted comparison');fit_exact+=exact;fitdelta_exact+=de
                for kind in ('direct','fitted'):require(rec[kind]['loss_delta']==rec[kind]['loss']-c['baseline'][name]['loss'],'exact delta')
                res['targets'][name]={kind:dict(loss_delta=x['ce']-v['ce'],**x['info']) for kind,x in [('direct',z),('fitted',zf)]}
            for kind in ('direct','fitted'):
                p,nr=row['targets']['positive'][kind],row['targets']['negative'][kind];require(row[kind+'_margin_delta']==nr['loss_delta']-p['loss_delta'],'exact preference margin');res[kind+'_margin_delta']=row[kind+'_margin_delta']
            summary['rows'].append(res)
        sums.append(summary)
    require(used==set(t) and checks==76 and len(t)==528 and states==18 and direct_exact==36,'complete exact audit')
    return dict(contract=CONTRACT,status='COMPLETED',run=RUN,head=HEAD,raw_tensors=len(t),exact_avx2_loss_receipts=checks,max_fp64_ce_difference=max(errors),direct_historical_loss_exact=direct_exact,fitted_realized_exact=fit_exact,fitted_delta_exact=fitdelta_exact,full_fitted_state_hashes_verified=states,report_sha256=sha(fin['report.json']),raw_sha256=sha(raw),cold_sha256=sha(fin['cold.json']),cold_exact=True,cases=sums,model_reexecution=False,held_model_read=False,training_steps=0,admission=False)
def api(path):
    require(os.environ.get('GITHUB_REPOSITORY')==REPO and path.startswith('repos/'+REPO+'/'),'exact API scope')
    return subprocess.check_output(['gh','api',path])
def run():
    live=json.loads(api(f'repos/{REPO}/actions/runs/{RUN}'));require(live['head_sha']==HEAD and live['status']=='completed' and live['conclusion']=='success','exact completed original run')
    meta=json.loads(api(f'repos/{REPO}/actions/runs/{RUN}/artifacts?per_page=100'))
    require(meta['total_count']==len(meta['artifacts'])==2 and {x['id'] for x in meta['artifacts']}=={16643225648,16641454555} and all(x['digest']=='sha256:'+PINS[x['id']] and not x['expired'] for x in meta['artifacts']),'exact live original pair')
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d)
        for i in PINS:
            f=folder/f'github-actions-artifact-{i}.zip'
            with f.open('wb') as out:subprocess.run(['gh','api',f'repos/{REPO}/actions/artifacts/{i}/zip'],stdout=out,check=True)
        result=audit(folder);out=Path('independent-functional-audit');out.mkdir()
        (out/'audit.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
        print(json.dumps({k:v for k,v in result.items() if k!='cases'},sort_keys=True))
if __name__=='__main__':run()
