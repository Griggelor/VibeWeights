"""Actually trained inner span admitted additively, with preserved usage provenance."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import FragmentStore,_hash
from vibeweights.fragment_adapters import FrozenPrefix
from vibeweights.fragment_social_ports import pack_tokens
from vibeweights.social_learning import SocialPopulation
from vibeweights.inner_span_task import InnerSpan,InnerSpanCompetence,fit_inner_experiment
from vibeweights.inner_span_social import InnerSpanPortCore
from vibeweights.usage_adapters import collect_usage,validate_usage
from test_inner_span_task import TokenCore
from test_qwen3_a0 import snapshot,build


@pytest.mark.parametrize('latent',[False,True])
def test_inner_span_actual_admission_growth_and_live_guard(snapshot,tmp_path,latent):
    root=tmp_path/'fragments';build(snapshot,root)
    core=InnerSpan(FrozenPrefix(FragmentStore(root),1),2,4)
    db=Cooperation(tmp_path/'usage.sqlite')
    try:
        p=SocialPopulation(db,[TokenCore(0),TokenCore(1)],width=4 if latent else 3,
            credit_policy='isolated-activation-v2',impulse_source_sha256='1'*64 if latent else None)
        def run(pop,ep,x,label,**kw):
            sign=2*label-1;target=(float(sign),.25*sign)
            def oracle(v):return v==target,max(-1.,1.-sum(abs(a-b) for a,b in zip(v,target))/2)
            return pop.run('s',ep,[.5,.5,.5,.5] if latent else [0.,0.,1.],pack_tokens(x,x),oracle,oracle_id='source',**kw)
        train=[([7],0),([7,7],0),([9],1),([9,9],1)]
        ids=[]
        for i in range(24):
            ep=f'usage-{i}';x,y=train[i%4]
            assert run(p,ep,x,y,all_active=True)['verified']
            if i<4:ids.append(ep)
        _,proof=collect_usage(db,'s',ids,port=0,oracle_id='source')
        held=[([7]*3,0),([7]*4,0),([9]*3,1),([9]*4,1)]
        out=tmp_path/'candidate'
        m=fit_inner_experiment(core,db,proof,held,holdout_oracle='fresh',output=out,rank=4,epochs=1)
        assert m['report']['admitted'],m['report']
        e=InnerSpanCompetence(core,out,evidence_store=db)
        c=InnerSpanPortCore('inner',e)
        assert c.port==0 and c.contribute(pack_tokens(held[0][0],held[0][0]))==(-1.,0.)
        before=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
        grown=p.extend('s',[c],expected_sha=_hash(p.spec))
        assert before==db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
        assert validate_usage(db,proof)
        assert grown.spec.get('impulse_source_sha256')==('1'*64 if latent else None)
        r=run(grown,'neutral',*held[0],learn=False,proposal_policy='exact-alternatives-v1')
        assert r['scores']['inner']==0 and 'inner' not in r['evaluated_members']
        r=run(grown,'all',*held[1],learn=False,all_active=True,proposal_policy='exact-alternatives-v1')
        assert r['verified'] and r['core_calls']==3 and 'inner' in r['evaluated_members']
        assert len(r['members'])==2
        with db.db:db.db.execute("UPDATE social_episodes_v1 SET receipt_sha='bad' WHERE episode='usage-0'")
        with pytest.raises(ContractError,match='receipt integrity'):
            c.contribute(pack_tokens(held[0][0],held[0][0]))
    finally:db.close()
