"""dev422: prospective separate full dev325 replication, same host, pinned profile."""
import argparse
import hashlib
import json
import os
import platform
from pathlib import Path

CONTRACT='dev422-granite-controlled-same-host-v1'
ROOT=Path(__file__).resolve().parents[1]
CORE='58b687b376a442790a66237cf12efcd012657231'
DISPATCH={'ATEN_CPU_CAPABILITY':'avx2','ONEDNN_MAX_CPU_ISA':'AVX2','DNNL_MAX_CPU_ISA':'AVX2',
          'OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2'}
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def dump(p,r):p.write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def check_core():
    p=ROOT/'scripts/probe_granite_paired_relevance.py';b=p.read_bytes()
    require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==CORE,'exact original scorer')
    return p
def context():
    import torch,transformers
    require(all(os.environ.get(k)==v for k,v in DISPATCH.items()),'explicit fixed dispatch profile')
    require(torch.get_num_threads()==2 and torch.get_num_interop_threads()==1 and torch.backends.cpu.get_cpu_capability()=='AVX2','actual threads and dispatch')
    return dict(cpu_model=next(l.split(':',1)[1].strip()
        for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        torch=torch.__version__,transformers=transformers.__version__,python=platform.python_version(),
        machine=platform.machine(),capability=torch.backends.cpu.get_cpu_capability(),threads=torch.get_num_threads(),
        interop=torch.get_num_interop_threads(),profile=DISPATCH,
        config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest(),
        runner=os.environ.get('RUNNER_NAME'),job=os.environ.get('GITHUB_JOB'))
def files(folder,exclude=()):
    require(folder.is_dir() and all(p.is_file() for p in folder.iterdir()),'flat original material set')
    return {p.name:sha(p) for p in sorted(folder.iterdir()) if p.name not in exclude}
def verify_pre(folder,receipt,env):
    require(receipt['contract']==CONTRACT and receipt['phase']=='run' and receipt['status']=='COMPLETED'
        and receipt['environment']==env and receipt['original_scorer']==CORE
        and receipt['files']==files(folder,('replication-run.json',))
        and not receipt['historical_gate_waived'] and not receipt['admission'],'exact frozen same-host preheld snapshot')
    r=read(folder/'report.json')
    require(r['status']=='COMPLETED' and sha(folder/'preheld.json')==r['preheld_sha256']
        and r['source_and_frozen_unchanged'] and not any(r[k] for k in ('admission','autonomous_growth_pass','assimilation_pass','general_semantic_gain_pass')),'completed original experiment scope')
    require('cold.json' not in receipt['files'],'cold phase has not executed')
    return r
def execute(a):
    p=check_core()
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1)
    import probe_granite_paired_relevance as core
    require(Path(core.__file__).resolve()==p.resolve(),'exact imported scorer')
    torch.manual_seed(core.SEED)
    env=context()
    if a.phase=='run':
        require(all(getattr(a,k) is not None for k in ('old','growth','unknown')),'original frozen dependencies')
        require(not a.output.exists(),'fresh independent output')
        core.run(a.output,a.old,a.growth,a.unknown)
        q=dict(contract=CONTRACT,phase='run',status='COMPLETED',environment=env,original_scorer=CORE,
            files=files(a.output),historical_gate_waived=False,admission=False)
        verify_pre(a.output,q,env)
        dump(a.output/'replication-run.json',q)
    else:
        require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline cold')
        q=read(a.output/'replication-run.json')
        r=verify_pre(a.output,q,env)
        core.cold(a.output)
        require(files(a.output,('replication-run.json','cold.json'))==q['files'],'all original preheld files byte-exact')
        c=read(a.output/'cold.json')
        require(c['cold_exact'] and c['training_steps']==0 and c['held']==r['held'] and c['rows']==r['rows'],'strict original cold equality')
        dump(a.output/'replication-cold.json',dict(contract=CONTRACT,phase='cold',status='COMPLETED',
            environment=env,original_scorer=CORE,run_receipt_sha256=sha(a.output/'replication-run.json'),
            cold_sha256=sha(a.output/'cold.json'),cold_exact=True,
            bounded_domain_relevance_gate=r['bounded_domain_relevance_gate'],historical_gate_waived=False,
            original_failed_run_recovered=False,admission=False))
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('old','growth','unknown','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args();require(a.output is not None,'explicit output');execute(a)
if __name__=='__main__':main()
