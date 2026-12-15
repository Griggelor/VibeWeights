"""Technical qualification only: bounded owner-local frozen model residency.

The original per-call reconstruction remains the reference. No active study
uses this candidate. We keep at most one owner model resident, never reuse
a model across owners, and still check every weight before/after every call.
"""
import argparse,gc,json,os,platform,resource,time
from pathlib import Path
from vibeweights.dialogue_learning import pin,require
from vibeweights.social_native_text import validate_reply
from probe_actual_specialist_social_maturation import ReconstructedPhiPeer,PARENT,INSTRUCTION,setup,dump
from probe_native_bootstrap_comparison import load_candidate,model_hash
from probe_scoped_causal_learning import generate

CONTRACT='dev639-frozen-owner-residency-equivalence-v1'
LIMIT=16
# Fresh technical prompts, no dev620/631/637 held questions or labels.
PROMPTS={
    'owner-a':('In fictional-technical-tavren-639, the field affects ribbed capsules only. Which capsules respond?',
               'No confirmed law is available for fictional-technical-vornar-639. Which capsules respond?'),
    'owner-b':('In fictional-technical-melvor-639, the field affects dotted capsules only. Which capsules respond?',
               'A different observer reports ribbed capsules, but the confirmed law for fictional-technical-sanver-639 is dotted capsules only. Which capsules respond?')
}

class ResidentFrozenPeer(ReconstructedPhiPeer):
    """Owner-local retained instance; experimental, CPU BF16 only."""
    def __init__(self,id,source):
        super().__init__(id,source,PARENT)
        self.model=None;self.tokenizer=None;self.info=None
        self.loads=0;self.timings=[]
    def propose_text(self,question,limit):
        self.assert_live()
        start=time.perf_counter();load_seconds=0.
        if self.model is None:
            begin=time.perf_counter()
            self.model,self.tokenizer,self.info=load_candidate('phi',offline=True,expected=self.source)
            require(self.info==self.source and self.info['state_sha256']==PARENT,'exact owner-local source')
            self.loads+=1;load_seconds=time.perf_counter()-begin
        begin=time.perf_counter()
        require(model_hash(self.model)==self.state_sha256 and not self.model.training
            and all(not p.requires_grad for p in self.model.parameters()),'exact frozen resident pre-call state')
        pre=time.perf_counter()-begin;begin=time.perf_counter()
        answer=validate_reply(generate(self.model,self.tokenizer,self.info,question+INSTRUCTION,limit=limit),limit)
        gen=time.perf_counter()-begin;begin=time.perf_counter()
        require(model_hash(self.model)==self.state_sha256 and not self.model.training
            and all(not p.requires_grad for p in self.model.parameters()),'exact frozen resident post-call state')
        post=time.perf_counter()-begin
        self.calls+=1
        self.timings.append(dict(load_seconds=load_seconds,pre_hash_seconds=pre,generation_seconds=gen,
            post_hash_seconds=post,total_seconds=time.perf_counter()-start))
        return answer
    def close(self):
        self.model=None;self.tokenizer=None;self.info=None;gc.collect()

def sequence(owner):
    a,b=PROMPTS[owner];return (a,b,a)

def run(output):
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','explicit offline run')
    setup();output.mkdir(parents=True,exist_ok=False)
    m,t,source=load_candidate('phi',offline=True);require(model_hash(m)==PARENT,'exact frozen parent')
    del m,t;gc.collect()
    report=dict(contract=CONTRACT,status='RUNNING',source=source,prompts_sha256=pin(PROMPTS),
        limit=LIMIT,environment=dict(platform=platform.platform(),cpu_model=next((x.split(':',1)[1].strip()
        for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')),None),
        aten=os.environ.get('ATEN_CPU_CAPABILITY'),onednn=os.environ.get('ONEDNN_MAX_CPU_ISA')),
        owners={},shared_model_across_owners=False,active_study_changed=False,admission=False)
    for index,owner in enumerate(PROMPTS):
        result={};report['owners'][owner]=result
        # Reverse arm order for second owner. OS caches are not reset, and
        # timings are descriptive, not a population-wide throughput claim.
        order=('reconstruct','resident') if index==0 else ('resident','reconstruct')
        result['order']=order
        for arm in order:
            peer=ReconstructedPhiPeer(owner,source,PARENT) if arm=='reconstruct' else ResidentFrozenPeer(owner,source)
            rows=[];start=time.perf_counter();rss_before=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            try:
                for q in sequence(owner):
                    begin=time.perf_counter();answer=peer.propose_text(q,LIMIT)
                    rows.append(dict(question=q,answer=answer,elapsed_seconds=time.perf_counter()-begin))
                require(peer.calls==len(rows),'actual native calls')
                result[arm]=dict(rows=rows,model_loads=peer.calls if arm=='reconstruct' else peer.loads,
                    native_calls=peer.calls,elapsed_seconds=time.perf_counter()-start,
                    process_peak_rss_kib_before=rss_before,process_peak_rss_kib_after=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
                if arm=='resident':result[arm]['timings']=peer.timings
            finally:
                if arm=='resident':peer.close()
                del peer;gc.collect()
            dump(output/'report.json',report)
        a,b=result['reconstruct'],result['resident']
        result['exact_receipts']=[x['answer']==y['answer'] for x,y in zip(a['rows'],b['rows'],strict=True)]
        result['repeat_exact']={arm:result[arm]['rows'][0]['answer']==result[arm]['rows'][2]['answer'] for arm in order}
        result['elapsed_ratio']=a['elapsed_seconds']/b['elapsed_seconds']
        dump(output/'report.json',report)
    exact=all(all(v['exact_receipts']) and all(v['repeat_exact'].values()) for v in report['owners'].values())
    report.update(status='COMPLETED' if exact else 'PARITY_REFUSED',exact_native_receipts=exact,
        model_loads={arm:sum(v[arm]['model_loads'] for v in report['owners'].values()) for arm in ('reconstruct','resident')},
        elapsed_seconds={arm:sum(v[arm]['elapsed_seconds'] for v in report['owners'].values()) for arm in ('reconstruct','resident')},
        native_calls=12,weight_checks_preserved=True,independent_owner_instances=True,
        concurrent_residency_tested=False,semantic_efficacy_tested=False,production_qualified=False)
    dump(output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','exact_native_receipts','model_loads','elapsed_seconds','native_calls')},sort_keys=True),flush=True)
    require(exact,'exact original versus resident native response parity')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('download-model','run'))
    p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='download-model':setup();load_candidate('phi')
    else:run(a.output)
