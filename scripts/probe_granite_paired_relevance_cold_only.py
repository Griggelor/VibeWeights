"""dev416: cold-only recovery of completed frozen dev325 report, no new training."""
import argparse,hashlib,json
from pathlib import Path
CONTRACT='dev416-granite-paired-relevance-cold-only-v1'
CORE='58b687b376a442790a66237cf12efcd012657231'
REPORT='39489840a4635247c9478be460aafc3ae40ac5a98917ffc26de8c6a277bab0a0'
PREHELD='831b4172c60c1fb27e7ac2cb8e6f0f1a5078f871ed0c06b0edac9be2fdd3ae7e'
PINS={'warm':('a0edfed9bebf9b847551878809be56eaf40892fb5bb782ff753211c53359948b','dd5128d1c92539c34702236b3df470bb1ce042e643198b09ad919231c985ed35'),
      'fresh':('7a4c7441cc5ecff617f1c968599abe529ce141e2b84a9404464244c3dc5fdaaf','ed5402339c7d73ff776384c9d66ee72151d0b899fb1f9460a24359965e726927')}
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def blob(p):
    b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def check_core():
    require(blob(Path(__file__).with_name('probe_granite_paired_relevance.py'))==CORE,'exact dev325 scorer and cold code')
def load_core():
    check_core()
    import probe_granite_paired_relevance as core
    require(Path(core.__file__).resolve()==Path(__file__).with_name('probe_granite_paired_relevance.py').resolve(),'exact imported core path')
    return core
def verify(folder):
    check_core()
    names={'report.json','preheld.json',*(k+'.safetensors' for k in ('world-a','world-b','new-a','new-b','domain','renderer',*PINS))}
    require(set(p.name for p in folder.iterdir())==names,'exact frozen original members, no cold receipt yet')
    core=load_core()
    require(set(core.PINS)=={'new-a','new-b','domain','renderer'},'exact frozen dependency names')
    r=json.loads((folder/'report.json').read_bytes())
    require(core.sha_file(folder/'report.json')==REPORT and core.sha_file(folder/'preheld.json')==PREHELD
        and r['preheld_sha256']==PREHELD and r['contract']=='dev325-paired-domain-relevance-v1'
        and r['cohort']==core.COHORT and r['status']=='COMPLETED' and r['selected']=='warm'
        and r['source_and_frozen_unchanged'] and not any(r[k] for k in ('admission','autonomous_growth_pass','assimilation_pass','general_semantic_gain_pass')),'exact audited saved report')
    require(all(r[k]==v for k,v in json.loads((folder/'preheld.json').read_bytes()).items()),'exact preheld binding')
    pins={'world-'+k:v for k,v in core.PRIOR_PINS.items()};pins.update(core.PINS);pins.update(PINS)
    for k,v in pins.items():
        require(core.sha_file(folder/(k+'.safetensors'))==v[0],'exact frozen input file '+k)
    require(r['materials']=={k:dict(file=v[0],state=v[1]) for k,v in PINS.items()},'exact candidate state pins')
    return {p.name:core.sha_file(p) for p in folder.iterdir()}
def run(folder,out):
    before=verify(folder)
    core=load_core()
    import torch,shutil
    torch.set_num_threads(2);torch.manual_seed(core.SEED)
    require(not out.exists(),'fresh output')
    shutil.copytree(folder,out)
    core.cold(out)
    require(all(core.sha_file(out/k)==v for k,v in before.items()),'original report and material bytes unchanged')
    c=json.loads((out/'cold.json').read_bytes())
    r=json.loads((out/'report.json').read_bytes())
    require(c['cold_exact'] and c['training_steps']==0 and c['rows']==r['rows'] and c['held']==r['held'],'exact cold result')
    core.dump(out/'recovery.json',dict(contract=CONTRACT,status='COMPLETED',original_run=48900520698,
        original_artifact=16587086467,original_report_sha256=REPORT,original_preheld_sha256=PREHELD,
        original_files=before,cold_sha256=core.sha_file(out/'cold.json'),cold_exact=True,training_steps=0,
        original_workflow_cancelled=True,historical_gate_waived=False,admission=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('prepare','cold'))
    p.add_argument('--frozen',type=Path,required=True);p.add_argument('--output',type=Path)
    a=p.parse_args();verify(a.frozen)
    if a.phase=='prepare':
        core=load_core()
        model,tok,_=core.load_source()
        require(core.model_hash(model)==core.SOURCE,'exact prepared frozen source')
    else:run(a.frozen,a.output)
if __name__=='__main__':main()
